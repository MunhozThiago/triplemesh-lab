import json
from pathlib import Path

from tools.package_image import package_image
from tools.verify_image import verify_image
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import argparse


def test_independent_verifier_accepts_packaged_image(tmp_path: Path):
    image = tmp_path / "firmware.bin"
    private = tmp_path / "private.pem"
    public = tmp_path / "public.pem"
    manifest = tmp_path / "manifest.json"
    image.write_bytes(b"firmware-for-verifier")
    key = Ed25519PrivateKey.generate()
    private.write_bytes(key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ))
    public.write_bytes(key.public_key().public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    ))
    package_image(argparse.Namespace(
        image=str(image), private_key=str(private), output=str(manifest),
        board_id="HELTEC_V4", role="meshcore-companion", version="0.1.0",
        partition_schema=1, min_bootloader=1, rollback_index=1,
        capability=["sx1262"],
    ))
    result = verify_image(image, manifest, public)
    assert result.board_id == "HELTEC_V4"
