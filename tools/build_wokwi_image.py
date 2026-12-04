"""Merge bootloader, partition table, recovery, and A/B apps for Wokwi only."""

from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bootloader", required=True, type=Path)
    parser.add_argument("--partitions", required=True, type=Path)
    parser.add_argument("--recovery", required=True, type=Path)
    parser.add_argument("--ota-a", required=True, type=Path)
    parser.add_argument("--ota-b", required=True, type=Path)
    parser.add_argument("--output", type=Path, default=Path("artifacts/wokwi/triplemesh-full.bin"))
    parser.add_argument("--elf", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        "esptool", "merge-bin", "-o", str(output), "--flash-size", "16MB",
        "0x0", str(args.bootloader), "0x8000", str(args.partitions),
        "0x20000", str(args.recovery), "0x320000", str(args.ota_a),
        "0x720000", str(args.ota_b),
    ], check=True)
    if args.elf:
        shutil.copy2(args.elf, output.with_suffix(".elf"))
    print(f"Wokwi image written: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
