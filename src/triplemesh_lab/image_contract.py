"""Host-side model of the signed image contract and A/B rollback lifecycle."""

from __future__ import annotations

import hashlib
import base64
import json
from dataclasses import dataclass, field
from enum import Enum

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey


class ImageRole(str, Enum):
    RECOVERY = "recovery"
    MESHTASTIC = "meshtastic"
    MESHCORE = "meshcore-companion"
    RNODE = "rnode"


class SlotState(str, Enum):
    EMPTY = "empty"
    PENDING = "pending"
    HEALTHY = "healthy"
    INVALID = "invalid"


class ImageCompatibilityError(ValueError):
    """Image does not satisfy the board/bootloader contract."""


class SimulatedPowerLoss(RuntimeError):
    """Injected interruption before a staged update becomes bootable."""


@dataclass(frozen=True)
class ImageManifest:
    board_id: str
    role: ImageRole
    version: str
    partition_schema: int
    image_size: int
    sha256: str
    signature: str
    capabilities: frozenset[str] = field(default_factory=frozenset)
    min_bootloader: int = 1
    rollback_index: int = 0

    def to_dict(self) -> dict[str, object]:
        return {
            "board_id": self.board_id,
            "role": self.role.value,
            "version": self.version,
            "partition_schema": self.partition_schema,
            "image_size": self.image_size,
            "sha256": self.sha256.lower(),
            "signature": self.signature,
            "capabilities": sorted(self.capabilities),
            "min_bootloader": self.min_bootloader,
            "rollback_index": self.rollback_index,
        }

    def signing_bytes(self) -> bytes:
        """Stable payload covered by the release signature."""
        payload = {
            "board_id": self.board_id,
            "role": self.role.value,
            "version": self.version,
            "partition_schema": self.partition_schema,
            "image_size": self.image_size,
            "sha256": self.sha256.lower(),
            "capabilities": sorted(self.capabilities),
            "min_bootloader": self.min_bootloader,
            "rollback_index": self.rollback_index,
        }
        return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sign_manifest(manifest: ImageManifest, private_key: Ed25519PrivateKey) -> ImageManifest:
    """Sign a manifest using a release/tooling key; private keys never belong in firmware."""
    signature = base64.b64encode(private_key.sign(manifest.signing_bytes())).decode("ascii")
    return ImageManifest(**{**manifest.__dict__, "signature": signature})


class Ed25519Verifier:
    """Verifies release signatures using only the embedded product public key."""

    def __init__(self, public_key: Ed25519PublicKey) -> None:
        self.public_key = public_key

    def __call__(self, manifest: ImageManifest) -> bool:
        try:
            signature = base64.b64decode(manifest.signature, validate=True)
            self.public_key.verify(signature, manifest.signing_bytes())
            return True
        except (ValueError, InvalidSignature):
            return False


@dataclass
class ImageSlot:
    manifest: ImageManifest | None = None
    state: SlotState = SlotState.EMPTY
    boot_attempts: int = 0


class ImageSlotManager:
    """Deterministic A/B slot manager; it never writes device flash."""

    def __init__(self, *, board_id: str = "HELTEC_V4", partition_schema: int = 1,
                 bootloader_version: int = 1, verifier: Ed25519Verifier | None = None) -> None:
        self.board_id = board_id
        self.partition_schema = partition_schema
        self.bootloader_version = bootloader_version
        self.slots = {"a": ImageSlot(), "b": ImageSlot()}
        self.active_slot: str | None = None
        self.verifier = verifier
        self.minimum_rollback_index = 0

    def _validate(self, manifest: ImageManifest, image: bytes) -> None:
        if manifest.board_id != self.board_id:
            raise ImageCompatibilityError("board ID mismatch")
        if manifest.partition_schema != self.partition_schema:
            raise ImageCompatibilityError("partition schema mismatch")
        if manifest.min_bootloader > self.bootloader_version:
            raise ImageCompatibilityError("bootloader is too old")
        if manifest.rollback_index < self.minimum_rollback_index:
            raise ImageCompatibilityError("image rollback index is too old")
        if manifest.image_size != len(image):
            raise ImageCompatibilityError("image size mismatch")
        if manifest.sha256.lower() != hashlib.sha256(image).hexdigest():
            raise ImageCompatibilityError("image hash mismatch")
        if self.verifier is None or not self.verifier(manifest):
            raise ImageCompatibilityError("image signature rejected")

    def install_pending(self, slot: str, manifest: ImageManifest, image: bytes) -> None:
        if slot not in self.slots:
            raise ValueError("slot must be a or b")
        self._validate(manifest, image)
        self.slots[slot] = ImageSlot(manifest, SlotState.PENDING, 0)

    def install_pending_simulated(
        self,
        slot: str,
        manifest: ImageManifest,
        image: bytes,
        *,
        chunk_size: int = 4096,
        interrupt_after_bytes: int | None = None,
        corrupt_at: int | None = None,
    ) -> None:
        """Exercise staged writes and fault boundaries without device flash.

        The destination slot is changed only after the complete staged image
        passes the same validation as a normal install.
        """
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        staged = bytearray()
        for offset in range(0, len(image), chunk_size):
            staged.extend(image[offset:offset + chunk_size])
            if interrupt_after_bytes is not None and len(staged) >= interrupt_after_bytes:
                raise SimulatedPowerLoss("power loss during staged write")
        if corrupt_at is not None:
            if not 0 <= corrupt_at < len(staged):
                raise ValueError("corrupt_at outside image")
            staged[corrupt_at] ^= 0xFF
        self.install_pending(slot, manifest, bytes(staged))

    def recover_after_failed_boot(self, *, max_attempts: int = 3) -> str | None:
        """Rollback a pending slot after its boot-loop budget is exhausted."""
        if max_attempts <= 0:
            raise ValueError("max_attempts must be positive")
        if self.active_slot is None:
            return None
        candidate = self.slots[self.active_slot]
        if candidate.state is SlotState.PENDING and candidate.boot_attempts >= max_attempts:
            return self.rollback()
        return self.active_slot

    def boot(self, slot: str) -> ImageManifest:
        candidate = self.slots.get(slot)
        if candidate is None or candidate.manifest is None or candidate.state not in {
            SlotState.PENDING, SlotState.HEALTHY
        }:
            raise ImageCompatibilityError("slot is not bootable")
        candidate.boot_attempts += 1
        self.active_slot = slot
        return candidate.manifest

    def confirm_healthy(self) -> None:
        if self.active_slot is None:
            raise RuntimeError("no active slot")
        slot = self.slots[self.active_slot]
        slot.state = SlotState.HEALTHY
        self.minimum_rollback_index = max(
            self.minimum_rollback_index,
            slot.manifest.rollback_index if slot.manifest else 0,
        )

    def rollback(self) -> str | None:
        if self.active_slot is not None:
            self.slots[self.active_slot].state = SlotState.INVALID
        healthy = [name for name, slot in self.slots.items() if slot.state == SlotState.HEALTHY]
        self.active_slot = healthy[0] if healthy else None
        return self.active_slot
