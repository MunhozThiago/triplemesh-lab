import pytest

from triplemesh_lab import Mode, ModeController, State, UnsafeEndpointError
from triplemesh_lab.control import ModeConfig


def configs():
    return {
        Mode.MESHTASTIC: ModeConfig("sim://meshtastic/0"),
        Mode.MESHCORE: ModeConfig("virtual://meshcore/0"),
        Mode.RNODE: ModeConfig("sim://rnode/0"),
    }


def test_each_mode_can_be_selected_and_started_in_isolation():
    controller = ModeController(configs())

    for mode in Mode:
        controller.select(mode)
        controller.validate()
        controller.start()
        assert controller.mode is mode
        assert controller.state is State.ACTIVE
        controller.stop()
        assert controller.state is State.OFF


def test_active_mode_cannot_be_replaced():
    controller = ModeController(configs())
    controller.select(Mode.MESHTASTIC)
    controller.validate()
    controller.start()

    with pytest.raises(RuntimeError, match="stop"):
        controller.select(Mode.MESHCORE)


@pytest.mark.parametrize("endpoint", ["COM7", "serial://COM7", "tcp://203.0.113.162:4403"])
def test_physical_endpoints_are_rejected(endpoint):
    with pytest.raises(UnsafeEndpointError):
        ModeController({Mode.MESHTASTIC: ModeConfig(endpoint)})


def test_mode_configuration_is_isolated():
    controller = ModeController(configs())
    controller.set_config(
        Mode.MESHCORE,
        ModeConfig("sim://meshcore/0", profile="companion"),
    )
    controller.select(Mode.MESHTASTIC)
    controller.validate()
    controller.start()
    assert controller.mode is Mode.MESHTASTIC
    controller.stop()


def test_tx_is_disabled_by_default():
    assert all(not config.tx_enabled for config in configs().values())


def test_failure_enters_safe_recovery_and_can_be_cleared():
    controller = ModeController(configs())
    controller.select(Mode.MESHCORE)
    controller.validate()
    controller.start()
    controller.fail("protocol timeout")
    assert controller.state is State.FAILED
    assert controller.diagnostics()["tx_enabled"] is False
    controller.recover()
    assert controller.state is State.OFF
    assert controller.mode is None


def test_diagnostics_redact_secret_metadata():
    controller = ModeController({
        Mode.RNODE: ModeConfig(
            "sim://rnode/0",
            metadata={"identity": "public-name", "private_key": "do-not-log", "mqtt_password": "hidden"},
        )
    })
    controller.select(Mode.RNODE)
    diagnostics = controller.diagnostics("not started")
    assert diagnostics["metadata"] == {
        "identity": "public-name",
        "private_key": "[REDACTED]",
        "mqtt_password": "[REDACTED]",
    }
    assert "do-not-log" not in str(diagnostics)
