"""Protocol-adapter contracts and an in-memory implementation.

The in-memory adapter is a test double, not a Meshtastic/MeshCore/RNode
implementation. Real protocol adapters must implement this same boundary and
declare their simulator provenance explicitly.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Protocol

from .control import Mode
from .simulator import SimEndpoint


class AdapterProvenance(str, Enum):
    TEST_DOUBLE = "test-double"
    EMULATOR = "emulator"
    NATIVE_SIMULATOR = "native-simulator"
    EXTERNAL_TESTNET = "external-testnet"


@dataclass(frozen=True)
class AdapterInfo:
    mode: Mode
    name: str
    provenance: AdapterProvenance
    tx_supported: bool = False


class ProtocolAdapter(Protocol):
    info: AdapterInfo

    def send(self, destination: str, payload: bytes) -> None: ...

    def receive(self) -> list[bytes]: ...


class InMemoryAdapter:
    """Mode-labelled adapter used for contract tests only."""

    def __init__(self, endpoint: SimEndpoint, mode: Mode) -> None:
        self.endpoint = endpoint
        self.info = AdapterInfo(
            mode=mode,
            name=f"{mode.value}-in-memory",
            provenance=AdapterProvenance.TEST_DOUBLE,
            tx_supported=True,
        )

    def send(self, destination: str, payload: bytes) -> None:
        delivery = self.endpoint.send(destination, payload, self.info.mode)
        if not delivery.delivered:
            raise RuntimeError(f"virtual delivery failed: {delivery.reason.value}")

    def receive(self) -> list[bytes]:
        return [frame.payload for frame in self.endpoint.receive_all()]
