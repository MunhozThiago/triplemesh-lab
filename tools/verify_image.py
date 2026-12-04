"""Verify a firmware binary and signed manifest without opening hardware endpoints."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives import serialization

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from triplemesh_lab.image_contract import Ed25519Verifier, ImageManifest, ImageRole, ImageSlotManager


def load_manifest(path: Path) -> ImageManifest:
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["role"] = ImageRole(payload["role"])
    payload["capabilities"] = frozenset(payload.get("capabilities", []))
    return ImageManifest(**payload)


def verify_image(image_path: Path, manifest_path: Path, public_key_path: Path) -> ImageManifest:
    manifest = load_manifest(manifest_path)
    public_key = serialization.load_pem_public_key(public_key_path.read_bytes())
    manager = ImageSlotManager(verifier=Ed25519Verifier(public_key))
    manager.install_pending("b", manifest, image_path.read_bytes())
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--public-key", required=True)
    args = parser.parse_args()
    manifest = verify_image(Path(args.image), Path(args.manifest), Path(args.public_key))
    print(f"verified: board={manifest.board_id} role={manifest.role.value} version={manifest.version}")
    print(f"verified: size={manifest.image_size} rollback_index={manifest.rollback_index}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
