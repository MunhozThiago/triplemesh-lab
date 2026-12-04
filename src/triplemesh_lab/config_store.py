"""Per-mode configuration persistence for the simulator and future firmware."""

from __future__ import annotations

import json
import os
from pathlib import Path

from .control import Mode, ModeConfig, assert_simulator_endpoint


class ConfigStore:
    """Store each mode in an independent JSON file."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def _path(self, mode: Mode) -> Path:
        return self.root / f"{mode.value}.json"

    def save(self, mode: Mode, config: ModeConfig) -> None:
        assert_simulator_endpoint(config.endpoint)
        payload = {
            "endpoint": config.endpoint,
            "region": config.region,
            "profile": config.profile,
            "tx_enabled": config.tx_enabled,
            "metadata": dict(config.metadata),
        }
        destination = self._path(mode)
        temporary = destination.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(temporary, destination)

    def load(self, mode: Mode) -> ModeConfig:
        payload = json.loads(self._path(mode).read_text(encoding="utf-8"))
        config = ModeConfig(
            endpoint=str(payload["endpoint"]),
            region=str(payload.get("region", "EU_N_868")),
            profile=str(payload.get("profile", "simulator-default")),
            tx_enabled=bool(payload.get("tx_enabled", False)),
            metadata={str(k): str(v) for k, v in payload.get("metadata", {}).items()},
        )
        assert_simulator_endpoint(config.endpoint)
        return config
