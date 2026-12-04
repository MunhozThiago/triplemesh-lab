import argparse
import json

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from triplemesh_lab.image_contract import Ed25519Verifier, ImageSlotManager, ImageRole, ImageManifest
from tools.package_image import package_image


def test_package_image_creates_verifiable_manifest(tmp_path):
    image_path = tmp_path / "firmware.bin"
    key_path = tmp_path / "release-key.pem"
    output_path = tmp_path / "firmware.manifest.json"
    image_path.write_bytes(b"candidate-firmware")
    private_key = Ed25519PrivateKey.generate()
    key_path.write_bytes(private_key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ))
    package_image(argparse.Namespace(
        image=str(image_path), private_key=str(key_path), output=str(output_path),
        board_id="HELTEC_V4", role=ImageRole.MESHCORE.value, version="0.2.0",
        partition_schema=1, min_bootloader=1, rollback_index=7,
        capability=["wifi", "sx1262"],
    ))
    payload = json.loads(output_path.read_text(encoding="utf-8"))
    manifest = ImageManifest(**{**payload, "role": ImageRole(payload["role"]),
                                "capabilities": frozenset(payload["capabilities"])})
    manager = ImageSlotManager(verifier=Ed25519Verifier(private_key.public_key()))
    manager.install_pending("b", manifest, image_path.read_bytes())
