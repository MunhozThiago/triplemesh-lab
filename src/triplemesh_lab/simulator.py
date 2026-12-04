"""Deterministic, in-memory radio boundary for host-side tests.

This is intentionally protocol-neutral. Real Meshtastic, MeshCore and RNode
adapters will plug into this boundary later; this module never opens a device,
socket or serial port.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .control import Mode


class DropReason(str, Enum):
    NONE = "none"
    COLLISION = "collision"
    LOSS = "loss"
    NO_RECEIVER = "no_receiver"


@dataclass(frozen=True)
class SimFrame:
    source: str
    destination: str
    payload: bytes
    mode: Mode
    sequence: int


@dataclass(frozen=True)
class Delivery:
    frame: SimFrame
    delivered: bool
    reason: DropReason = DropReason.NONE


class SimulatedAir:
    """A deterministic point-to-point air model with optional loss/collision."""

    def __init__(self, *, loss_every: int | None = None) -> None:
        if loss_every is not None and loss_every < 1:
            raise ValueError("loss_every must be positive")
        self._endpoints: dict[str, SimEndpoint] = {}
        self._sequence = 0
        self._loss_every = loss_every

    def attach(self, endpoint_id: str) -> "SimEndpoint":
        if endpoint_id in self._endpoints:
            raise ValueError(f"endpoint already attached: {endpoint_id}")
        endpoint = SimEndpoint(endpoint_id, self)
        self._endpoints[endpoint_id] = endpoint
        return endpoint

    def transmit(
        self, source: str, destination: str, payload: bytes, mode: Mode
    ) -> Delivery:
        self._sequence += 1
        frame = SimFrame(source, destination, bytes(payload), mode, self._sequence)
        receiver = self._endpoints.get(destination)
        if receiver is None:
            return Delivery(frame, False, DropReason.NO_RECEIVER)
        if self._loss_every and self._sequence % self._loss_every == 0:
            return Delivery(frame, False, DropReason.LOSS)
        receiver._receive(frame)
        return Delivery(frame, True)


class SimEndpoint:
    def __init__(self, endpoint_id: str, air: SimulatedAir) -> None:
        self.endpoint_id = endpoint_id
        self._air = air
        self._received: list[SimFrame] = []

    def send(self, destination: str, payload: bytes, mode: Mode) -> Delivery:
        return self._air.transmit(self.endpoint_id, destination, payload, mode)

    def receive_all(self) -> list[SimFrame]:
        frames = list(self._received)
        self._received.clear()
        return frames

    def _receive(self, frame: SimFrame) -> None:
        self._received.append(frame)
