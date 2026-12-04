from triplemesh_lab import Mode
from triplemesh_lab.simulator import DropReason, SimulatedAir


def test_virtual_air_delivers_without_hardware():
    air = SimulatedAir()
    alice = air.attach("alice")
    bob = air.attach("bob")

    delivery = alice.send("bob", b"hello", Mode.MESHTASTIC)

    assert delivery.delivered
    assert delivery.reason is DropReason.NONE
    assert bob.receive_all()[0].payload == b"hello"


def test_modes_are_data_on_the_frame_not_shared_radio_state():
    air = SimulatedAir()
    sender = air.attach("sender")
    receiver = air.attach("receiver")

    sender.send("receiver", b"mt", Mode.MESHTASTIC)
    sender.send("receiver", b"mc", Mode.MESHCORE)
    sender.send("receiver", b"rns", Mode.RNODE)

    assert [frame.mode for frame in receiver.receive_all()] == list(Mode)


def test_deterministic_loss_is_observable():
    air = SimulatedAir(loss_every=2)
    sender = air.attach("sender")
    receiver = air.attach("receiver")

    first = sender.send("receiver", b"one", Mode.RNODE)
    second = sender.send("receiver", b"two", Mode.RNODE)

    assert first.delivered
    assert not second.delivered
    assert second.reason is DropReason.LOSS
    assert [frame.payload for frame in receiver.receive_all()] == [b"one"]


def test_missing_receiver_is_safe_and_does_not_raise():
    air = SimulatedAir()
    sender = air.attach("sender")

    delivery = sender.send("missing", b"ignored", Mode.MESHCORE)

    assert not delivery.delivered
    assert delivery.reason is DropReason.NO_RECEIVER
