"""Create a signed, reproducible image manifest without modifying hardware."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from triplemesh_lab.image_contract import ImageManifest, ImageRole, sign_manifest


def package_image(args: argparse.Namespace) -> dict[str, object]:
    image_path = Path(args.image).resolve()
    key_path = Path(args.private_key).resolve()
    image = image_path.read_bytes()
    private_key = serialization.load_pem_private_key(key_path.read_bytes(), password=None)
    manifest = ImageManifest(
        board_id=args.board_id,
        role=ImageRole(args.role),
        version=args.version,
        partition_schema=args.partition_schema,
        image_size=len(image),
        sha256=hashlib.sha256(image).hexdigest(),
        signature="",
        capabilities=frozenset(args.capability),
        min_bootloader=args.min_bootloader,
        rollback_index=args.rollback_index,
    )
    signed = sign_manifest(manifest, private_key)
    output = Path(args.output).resolve()
    output.write_text(json.dumps(signed.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return signed.to_dict()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True, help="firmware .bin")
    parser.add_argument("--private-key", required=True, help="PEM Ed25519 signing key; never commit this file")
    parser.add_argument("--output", required=True, help="manifest JSON output")
    parser.add_argument("--board-id", default="HELTEC_V4")
    parser.add_argument("--role", choices=[role.value for role in ImageRole], required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--partition-schema", type=int, default=1)
    parser.add_argument("--min-bootloader", type=int, default=1)
    parser.add_argument("--rollback-index", type=int, required=True)
    parser.add_argument("--capability", action="append", default=[])
    args = parser.parse_args()
    package_image(args)
    print(f"manifest written: {Path(args.output).resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
