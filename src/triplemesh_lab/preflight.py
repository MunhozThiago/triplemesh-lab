"""Read-only environment checks for the simulator laboratory."""

from __future__ import annotations

import importlib.util
import shutil
from dataclasses import dataclass


@dataclass(frozen=True)
class Check:
    name: str
    available: bool
    detail: str
    safe: bool = True


def run_preflight() -> list[Check]:
    """Return read-only checks; never opens ports or enumerates serial devices."""

    return [
        Check(
            "python",
            True,
            "running in the current Python interpreter",
        ),
        Check(
            "rns",
            importlib.util.find_spec("RNS") is not None,
            "optional Reticulum host package",
        ),
        Check(
            "lxmf",
            importlib.util.find_spec("LXMF") is not None,
            "optional Reticulum messaging package",
        ),
        Check(
            "docker",
            shutil.which("docker") is not None,
            "optional container runtime; daemon is not contacted",
        ),
        Check(
            "physical-io",
            False,
            "disabled by policy during simulator phase",
            safe=True,
        ),
    ]


def format_preflight(checks: list[Check] | None = None) -> str:
    checks = checks if checks is not None else run_preflight()
    return "\n".join(
        f"{'available' if check.available else 'missing ':9} {check.name}: {check.detail}"
        for check in checks
    )
