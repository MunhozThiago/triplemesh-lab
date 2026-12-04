"""Virtual firmware runtime used before a board-specific implementation exists."""

from __future__ import annotations

from dataclasses import dataclass

from .adapters import ProtocolAdapter
from .control import Mode, ModeConfig, ModeController, State


@dataclass(frozen=True)
class BootResult:
    state: State
    tx_enabled: bool
    mode: Mode | None


class VirtualFirmware:
    """Model the product lifecycle without opening a physical radio endpoint."""

    def __init__(self, configs: dict[Mode, ModeConfig]) -> None:
        self.controller = ModeController(configs)
        self.adapter: ProtocolAdapter | None = None

    def boot(self) -> BootResult:
        # Boot never selects a mode and therefore cannot transmit.
        return BootResult(self.controller.state, False, self.controller.mode)

    def start_mode(self, mode: Mode, adapter: ProtocolAdapter) -> BootResult:
        if adapter.info.mode is not mode:
            raise ValueError("adapter mode does not match selected mode")
        self.controller.select(mode)
        self.controller.validate()
        self.controller.start()
        self.adapter = adapter
        return BootResult(self.controller.state, False, self.controller.mode)

    def fail(self, reason: str) -> BootResult:
        self.controller.fail(reason)
        self.adapter = None
        return BootResult(self.controller.state, False, self.controller.mode)

    def shutdown(self) -> BootResult:
        self.adapter = None
        self.controller.stop()
        return self.boot()

    def diagnostics(self, failure_reason: str | None = None) -> dict[str, object]:
        result = self.controller.diagnostics(failure_reason)
        result["adapter"] = self.adapter.info.name if self.adapter else None
        result["physical_io"] = False
        return result
