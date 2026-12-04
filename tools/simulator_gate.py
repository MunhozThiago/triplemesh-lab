"""Run the simulator release gate without opening physical radio endpoints."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = ("203.0.113.162", "COM7", "serial://", "tcp://192.")


def run(label: str, command: list[str], cwd: Path = ROOT, env: dict[str, str] | None = None) -> int:
    print(f"\n=== {label} ===", flush=True)
    result = subprocess.run(command, cwd=cwd, env=env, check=False)
    print(f"=== {label}: exit {result.returncode} ===", flush=True)
    return result.returncode


def assert_safe_sources() -> None:
    """Keep the release gate from accidentally targeting the real node."""

    # Tests may mention forbidden endpoints as negative controls; executable
    # source is the relevant surface for this guard.
    for path in (ROOT / "src", ROOT / "tools"):
        for source in path.rglob("*.py"):
            text = source.read_text(encoding="utf-8", errors="replace").lower()
            for forbidden in FORBIDDEN:
                if forbidden.lower() in text and source.name != "simulator_gate.py":
                    raise SystemExit(f"unsafe endpoint literal in gate source: {source}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-meshtasticator", action="store_true")
    parser.add_argument("--skip-rnode", action="store_true")
    args = parser.parse_args()
    assert_safe_sources()
    for path in (ROOT / "vendor" / "meshcore_sim", ROOT / "vendor" / "Meshtasticator"):
        if not path.is_dir():
            raise SystemExit("Simulator sources missing; run tools/bootstrap_simulators.py first")

    python = sys.executable
    steps: list[tuple[str, list[str]]] = [
        ("project tests", [python, "-m", "pytest", "-q"]),
        ("MeshCore portable simulator", [python, "-u", "tools/meshcore_sim_smoke.py"]),
    ]
    if not args.skip_meshtasticator:
        steps.append(("Meshtasticator no-GUI", [python, "-u", "tools/meshtasticator_smoke.py"]))
    if not args.skip_rnode:
        rns_python = ROOT / ".venv" / "Scripts" / "python.exe"
        if not rns_python.is_file():
            raise SystemExit(f"Reticulum environment missing: {rns_python}")
        steps.append(("Reticulum RNode emulator", [str(rns_python), "-u", "tools/rnode_protocol_smoke.py", "--self-test"]))

    for label, command in steps:
        if run(label, command) != 0:
            return 1
    print("\nSIMULATOR GATE: PASS", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
