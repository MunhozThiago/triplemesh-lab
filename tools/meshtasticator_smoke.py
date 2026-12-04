"""Run the vendored Meshtasticator in a bounded, no-GUI configuration."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SIMULATOR_ROOT = PROJECT_ROOT / "vendor" / "Meshtasticator"
SIMULATOR_PYTHON = PROJECT_ROOT / "vendor" / ".venv-meshtasticator" / "Scripts" / "python.exe"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--nodes", type=int, default=3)
    parser.add_argument("--seconds", type=float, default=10.0)
    parser.add_argument("--period", type=float, default=0.5)
    args = parser.parse_args()
    if args.nodes < 2 or args.nodes > 32:
        parser.error("nodes must be between 2 and 32")
    if args.seconds <= 0 or args.seconds > 300:
        parser.error("seconds must be between 0 and 300")
    if args.period <= 0:
        parser.error("period must be positive")
    if not SIMULATOR_PYTHON.is_file():
        raise SystemExit(
            f"Meshtasticator environment missing: {SIMULATOR_PYTHON}. "
            "Create vendor/.venv-meshtasticator with Python 3.12."
        )

    env = os.environ.copy()
    env["MPLCONFIGDIR"] = str(SIMULATOR_ROOT / "out" / "mplconfig")
    command = [
        str(SIMULATOR_PYTHON),
        "-u",
        "loraMesh.py",
        str(args.nodes),
        "--no-gui",
        "--simtime-seconds",
        str(args.seconds),
        "--period-seconds",
        str(args.period),
    ]
    return subprocess.run(command, cwd=SIMULATOR_ROOT, env=env, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
