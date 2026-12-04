"""Fetch pinned simulator sources for local Gate B runs."""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / "vendor"
CHECKOUTS = {
    "Meshtasticator": ("https://github.com/meshtastic/Meshtasticator.git", "17ceb8231079d87b070abc6132181e4c6b20202d"),
    "meshcore_sim": ("https://github.com/matthewdgreen/meshcore_sim.git", "1897175422a8128ccf7b6d81d40b99ff53ef4bb3"),
}


def main() -> int:
    VENDOR.mkdir(exist_ok=True)
    for name, (url, commit) in CHECKOUTS.items():
        destination = VENDOR / name
        if not (destination / ".git").exists():
            subprocess.run(["git", "clone", "--filter=blob:none", url, str(destination)], check=True)
        subprocess.run(["git", "-C", str(destination), "fetch", "--depth", "1", "origin", commit], check=True)
        subprocess.run(["git", "-C", str(destination), "checkout", "--detach", commit], check=True)
        print(f"{name}: {commit}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
