"""Run meshcore_sim's portable Python test layer without radio hardware."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SIMULATOR_ROOT = PROJECT_ROOT / "vendor" / "meshcore_sim"
COMPAT_ROOT = PROJECT_ROOT / "tools" / "meshcore_resource_compat"


def main() -> int:
    if not (SIMULATOR_ROOT / "sim_tests" / "__main__.py").is_file():
        raise SystemExit(f"MeshCore simulator missing: {SIMULATOR_ROOT}")
    env = os.environ.copy()
    existing = env.get("PYTHONPATH")
    env["PYTHONPATH"] = os.pathsep.join(
        part for part in (str(COMPAT_ROOT), str(SIMULATOR_ROOT), existing) if part
    )
    return subprocess.run(
        [sys.executable, "-m", "sim_tests"],
        cwd=SIMULATOR_ROOT,
        env=env,
        check=False,
    ).returncode


if __name__ == "__main__":
    raise SystemExit(main())
