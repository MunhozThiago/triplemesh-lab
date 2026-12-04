"""Safe mode control for the simulator phase.

This module deliberately knows nothing about physical serial ports or radios.
Only simulator endpoints are accepted until the hardware release gate changes.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from urllib.parse import urlparse


class Mode(str, Enum):
    MESHTASTIC = "meshtastic"
    MESHCORE = "meshcore"
    RNODE = "rnode"


class State(str, Enum):
    OFF = "off"
    SELECTED = "selected"
    VALIDATED = "validated"
    ACTIVE = "active"
    FAILED = "failed"


class UnsafeEndpointError(ValueError):
    """Raised when simulator code attempts to open a physical endpoint."""


@dataclass(frozen=True)
class ModeConfig:
    """Configuration isolated to one protocol mode."""

    endpoint: str
    region: str = "EU_N_868"
    profile: str = "simulator-default"
    tx_enabled: bool = False
    metadata: dict[str, str] = field(default_factory=dict)


def assert_simulator_endpoint(endpoint: str) -> None:
    """Reject every non-simulator endpoint during the simulator phase."""

    parsed = urlparse(endpoint)
    if parsed.scheme not in {"sim", "virtual"}:
        raise UnsafeEndpointError(
            f"physical endpoint rejected during simulator phase: {endpoint!r}"
        )


class ModeController:
    """Small deterministic state machine for one radio owner at a time."""

    def __init__(self, configs: dict[Mode, ModeConfig] | None = None) -> None:
        self._configs: dict[Mode, ModeConfig] = {}
        for mode, config in (configs or {}).items():
            self.set_config(mode, config)
        self._mode: Mode | None = None
        self._state = State.OFF

    @property
    def mode(self) -> Mode | None:
        return self._mode

    @property
    def state(self) -> State:
        return self._state

    def set_config(self, mode: Mode, config: ModeConfig) -> None:
        """Replace only the selected mode's configuration."""

        assert_simulator_endpoint(config.endpoint)
        self._configs[mode] = config

    def select(self, mode: Mode) -> None:
        if self._state == State.ACTIVE:
            raise RuntimeError("stop the active mode before selecting another mode")
        if mode not in self._configs:
            raise KeyError(f"no configuration for mode {mode.value}")
        self._mode = mode
        self._state = State.SELECTED

    def validate(self) -> None:
        if self._mode is None or self._state != State.SELECTED:
            raise RuntimeError("select exactly one mode before validation")
        config = self._configs[self._mode]
        assert_simulator_endpoint(config.endpoint)
        if not config.region:
            raise ValueError("a radio region is required")
        self._state = State.VALIDATED

    def start(self) -> None:
        if self._state != State.VALIDATED:
            raise RuntimeError("validate the selected mode before starting")
        self._state = State.ACTIVE

    def stop(self) -> None:
        self._state = State.OFF
        self._mode = None

    def fail(self, reason: str) -> None:
        """Enter non-transmitting recovery state after a protocol failure."""

        if not reason.strip():
            raise ValueError("failure reason is required")
        self._state = State.FAILED

    def recover(self) -> None:
        """Clear the failed owner and return to safe, mode-less recovery."""

        if self._state != State.FAILED:
            raise RuntimeError("recovery is only valid after a failure")
        self._state = State.OFF
        self._mode = None

    def diagnostics(self, failure_reason: str | None = None) -> dict[str, object]:
        """Return structured, secret-redacted control-plane diagnostics."""

        mode = self._mode.value if self._mode else None
        config = self._configs.get(self._mode) if self._mode else None
        metadata = {}
        if config:
            for key, value in config.metadata.items():
                lowered = key.lower()
                if any(secret in lowered for secret in ("key", "password", "token", "secret")):
                    metadata[key] = "[REDACTED]"
                else:
                    metadata[key] = value
        return {
            "mode": mode,
            "state": self._state.value,
            "radio_profile": config.profile if config else None,
            "region": config.region if config else None,
            "tx_enabled": bool(config and config.tx_enabled),
            "configuration_valid": self._state in {State.VALIDATED, State.ACTIVE},
            "rx_count": 0,
            "tx_count": 0,
            "failure_reason": failure_reason,
            "metadata": metadata,
        }
