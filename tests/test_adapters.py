import pytest

from triplemesh_lab import Mode
from triplemesh_lab.adapters import AdapterProvenance, InMemoryAdapter
from triplemesh_lab.simulator import SimulatedAir


@pytest.mark.parametrize("mode", list(Mode))
def test_adapter_declares_mode_and_provenance(mode):
    air = SimulatedAir()
    adapter = InMemoryAdapter(air.attach("node-a"), mode)

    assert adapter.info.mode is mode
    assert adapter.info.provenance is AdapterProvenance.TEST_DOUBLE


def test_adapter_round_trip_uses_virtual_air():
    air = SimulatedAir()
    sender = InMemoryAdapter(air.attach("sender"), Mode.MESHCORE)
    receiver = InMemoryAdapter(air.attach("receiver"), Mode.MESHCORE)

    sender.send("receiver", b"simulated meshcore payload")

    assert receiver.receive() == [b"simulated meshcore payload"]


def test_adapter_surfaces_virtual_delivery_failure():
    air = SimulatedAir()
    sender = InMemoryAdapter(air.attach("sender"), Mode.RNODE)

    with pytest.raises(RuntimeError, match="virtual delivery failed"):
        sender.send("missing", b"not delivered")
