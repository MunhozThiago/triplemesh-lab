import pytest

from triplemesh_lab import Mode, ModeConfig
from triplemesh_lab.adapters import InMemoryAdapter
from triplemesh_lab.runtime import VirtualFirmware
from triplemesh_lab.simulator import SimulatedAir


def configs():
    return {mode: ModeConfig(f"sim://{mode.value}/0") for mode in Mode}


def test_boot_is_safe_and_non_transmitting():
    firmware = VirtualFirmware(configs())
    result = firmware.boot()
    assert result.tx_enabled is False
    assert result.mode is None
    assert firmware.diagnostics()["physical_io"] is False


def test_mode_start_requires_matching_adapter_and_can_shutdown():
    firmware = VirtualFirmware(configs())
    air = SimulatedAir()
    endpoint = air.attach("meshcore")
    adapter = InMemoryAdapter(endpoint, Mode.MESHCORE)
    result = firmware.start_mode(Mode.MESHCORE, adapter)
    assert result.mode is Mode.MESHCORE
    assert firmware.diagnostics()["adapter"] == "meshcore-in-memory"
    assert firmware.shutdown().mode is None


def test_mismatched_adapter_is_rejected_without_starting():
    firmware = VirtualFirmware(configs())
    adapter = InMemoryAdapter(SimulatedAir().attach("meshtastic"), Mode.MESHTASTIC)
    with pytest.raises(ValueError, match="adapter mode"):
        firmware.start_mode(Mode.MESHCORE, adapter)
    assert firmware.boot().mode is None


def test_failure_drops_adapter_and_returns_non_transmitting_recovery():
    firmware = VirtualFirmware(configs())
    adapter = InMemoryAdapter(SimulatedAir().attach("rnode"), Mode.RNODE)
    firmware.start_mode(Mode.RNODE, adapter)
    result = firmware.fail("adapter crash")
    assert result.tx_enabled is False
    assert firmware.diagnostics()["adapter"] is None
