import hashlib
from dataclasses import replace

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from triplemesh_lab.image_contract import (
    ImageCompatibilityError,
    ImageManifest,
    ImageRole,
    ImageSlotManager,
    SlotState,
    Ed25519Verifier,
    sign_manifest,
    SimulatedPowerLoss,
)


PRIVATE_KEY = Ed25519PrivateKey.generate()
VERIFIER = Ed25519Verifier(PRIVATE_KEY.public_key())


def manifest(image: bytes, **overrides):
    values = dict(
        board_id="HELTEC_V4",
        role=ImageRole.MESHCORE,
        version="0.1.0",
        partition_schema=1,
        image_size=len(image),
        sha256=hashlib.sha256(image).hexdigest(),
        signature="test-signature",
    )
    values.update(overrides)
    return sign_manifest(ImageManifest(**values), PRIVATE_KEY)


def test_pending_image_becomes_healthy():
    image = b"meshcore-image"
    manager = ImageSlotManager(verifier=VERIFIER)
    manager.install_pending("b", manifest(image), image)
    assert manager.boot("b").role is ImageRole.MESHCORE
    assert manager.slots["b"].state is SlotState.PENDING
    manager.confirm_healthy()
    assert manager.slots["b"].state is SlotState.HEALTHY


@pytest.mark.parametrize("field", ["board_id", "partition_schema"])
def test_incompatible_manifest_is_rejected(field):
    image = b"firmware"
    value = "OTHER_BOARD" if field == "board_id" else 99
    with pytest.raises(ImageCompatibilityError):
        ImageSlotManager(verifier=VERIFIER).install_pending("a", manifest(image, **{field: value}), image)


def test_bad_hash_or_signature_is_rejected():
    image = b"firmware"
    manager = ImageSlotManager(verifier=VERIFIER)
    with pytest.raises(ImageCompatibilityError, match="hash"):
        manager.install_pending("a", manifest(image, sha256="00" * 32), image)
    with pytest.raises(ImageCompatibilityError, match="signature"):
        manager.install_pending("a", ImageManifest(**{**manifest(image).__dict__, "signature": "invalid"}), image)


@pytest.mark.parametrize("field,value", [
    ("version", "9.9.9"),
    ("role", ImageRole.RNODE),
    ("capabilities", frozenset({"different-capability"})),
])
def test_signed_manifest_fields_cannot_be_tampered(field, value):
    image = b"firmware"
    signed = manifest(image)
    tampered = replace(signed, **{field: value})
    with pytest.raises(ImageCompatibilityError, match="signature"):
        ImageSlotManager(verifier=VERIFIER).install_pending("a", tampered, image)


def test_failed_pending_boot_rolls_back_to_previous_healthy_slot():
    old = b"old-image"
    new = b"new-image"
    manager = ImageSlotManager(verifier=VERIFIER)
    manager.install_pending("a", manifest(old, version="1.0.0"), old)
    manager.boot("a")
    manager.confirm_healthy()
    manager.install_pending("b", manifest(new, version="2.0.0"), new)
    manager.boot("b")
    assert manager.rollback() == "a"
    assert manager.slots["b"].state is SlotState.INVALID


def test_healthy_image_sets_anti_rollback_floor():
    old = b"old-image"
    new = b"new-image"
    manager = ImageSlotManager(verifier=VERIFIER)
    manager.install_pending("a", manifest(old, rollback_index=4), old)
    manager.boot("a")
    manager.confirm_healthy()
    with pytest.raises(ImageCompatibilityError, match="rollback index"):
        manager.install_pending("b", manifest(new, rollback_index=3), new)


def test_power_loss_during_staged_write_preserves_existing_slots():
    old = b"old-image"
    new = b"new-image-that-is-long-enough-for-chunks"
    manager = ImageSlotManager(verifier=VERIFIER)
    manager.install_pending("a", manifest(old), old)
    before = manager.slots["b"]
    with pytest.raises(SimulatedPowerLoss):
        manager.install_pending_simulated("b", manifest(new), new, chunk_size=4, interrupt_after_bytes=8)
    assert manager.slots["b"] is before
    assert manager.slots["b"].state is SlotState.EMPTY
    assert manager.slots["a"].state is SlotState.PENDING


def test_corruption_after_staged_write_is_rejected_without_commit():
    image = b"firmware-image"
    manager = ImageSlotManager(verifier=VERIFIER)
    with pytest.raises(ImageCompatibilityError, match="hash"):
        manager.install_pending_simulated("b", manifest(image), image, corrupt_at=3)
    assert manager.slots["b"].state is SlotState.EMPTY


def test_pending_slot_rolls_back_after_boot_loop_budget():
    old = b"old-image"
    new = b"new-image"
    manager = ImageSlotManager(verifier=VERIFIER)
    manager.install_pending("a", manifest(old, rollback_index=1), old)
    manager.boot("a")
    manager.confirm_healthy()
    manager.install_pending("b", manifest(new, rollback_index=2), new)
    for _ in range(3):
        manager.boot("b")
        assert manager.recover_after_failed_boot(max_attempts=3) in {"a", "b"}
    assert manager.active_slot == "a"
    assert manager.slots["b"].state is SlotState.INVALID
