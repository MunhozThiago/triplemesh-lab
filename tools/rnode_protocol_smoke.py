"""Exercise Reticulum's real RNodeInterface against a localhost KISS emulator.

The emulator implements only the RNode control subset needed for interface
bring-up. It is not a LoRa or RF simulator. No non-loopback host is accepted.
"""

from __future__ import annotations

import argparse
import socket
import tempfile
import threading
import time
from pathlib import Path


FEND, FESC, TFEND, TFESC = 0xC0, 0xDB, 0xDC, 0xDD
CMD_DATA = 0x00
CMD_FREQUENCY, CMD_BANDWIDTH, CMD_TXPOWER = 0x01, 0x02, 0x03
CMD_SF, CMD_CR, CMD_RADIO_STATE = 0x04, 0x05, 0x06
CMD_DETECT, CMD_FW_VERSION = 0x08, 0x50
CMD_PLATFORM, CMD_MCU = 0x48, 0x49
DETECT_REQ, DETECT_RESP = 0x73, 0x46
RADIO_STATE_ON = 0x01


def escape(data: bytes) -> bytes:
    return data.replace(bytes([FESC]), bytes([FESC, TFESC])).replace(
        bytes([FEND]), bytes([FESC, TFEND])
    )


def frame(command: int, payload: bytes = b"") -> bytes:
    return bytes([FEND, command]) + escape(payload) + bytes([FEND])


class RNodeEmulator:
    def __init__(self, port: int) -> None:
        self.port = port
        self.commands: list[int] = []
        self._stop = threading.Event()
        self._ready = threading.Event()
        self._thread = threading.Thread(target=self._serve, daemon=True)

    def start(self) -> None:
        self._thread.start()
        if not self._ready.wait(5):
            raise TimeoutError("RNode emulator did not bind")

    def stop(self) -> None:
        self._stop.set()
        try:
            with socket.create_connection(("127.0.0.1", self.port), timeout=0.2):
                pass
        except OSError:
            pass
        self._thread.join(timeout=3)

    def _serve(self) -> None:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind(("127.0.0.1", self.port))
            server.listen(1)
            server.settimeout(0.2)
            self._ready.set()
            while not self._stop.is_set():
                try:
                    connection, _ = server.accept()
                except TimeoutError:
                    continue
                with connection:
                    connection.settimeout(0.2)
                    self._serve_connection(connection)

    def _serve_connection(self, connection: socket.socket) -> None:
        buffer = bytearray()
        in_frame = False
        while not self._stop.is_set():
            try:
                chunk = connection.recv(4096)
            except (TimeoutError, ConnectionResetError, ConnectionAbortedError):
                continue
            if not chunk:
                return
            for byte in chunk:
                if byte == FEND:
                    if in_frame and len(buffer) >= 1:
                        command, payload = buffer[0], self._unescape(bytes(buffer[1:]))
                        self.commands.append(command)
                        response = self._respond(command, payload)
                        if response:
                            connection.sendall(response)
                    buffer.clear()
                    in_frame = True
                elif in_frame:
                    buffer.append(byte)

    @staticmethod
    def _unescape(data: bytes) -> bytes:
        output = bytearray()
        escaped = False
        for byte in data:
            if escaped:
                output.append({TFEND: FEND, TFESC: FESC}.get(byte, byte))
                escaped = False
            elif byte == FESC:
                escaped = True
            else:
                output.append(byte)
        return bytes(output)

    def _respond(self, command: int, payload: bytes) -> bytes:
        if command == CMD_DETECT and payload == bytes([DETECT_REQ]):
            return frame(CMD_DETECT, bytes([DETECT_RESP]))
        if command == CMD_FW_VERSION:
            return frame(CMD_FW_VERSION, bytes([1, 85]))
        if command in (CMD_PLATFORM, CMD_MCU):
            return frame(command, bytes([0x80]))
        if command in (CMD_FREQUENCY, CMD_BANDWIDTH):
            return frame(command, payload[-4:])
        if command in (CMD_TXPOWER, CMD_SF, CMD_CR, CMD_RADIO_STATE):
            return frame(command, payload[-1:])
        if command == CMD_DATA:
            # A real modem would emit received frames asynchronously. Echoing
            # the KISS data frame is enough to test RNodeInterface framing.
            return frame(CMD_DATA, payload)
        return b""


def write_config(directory: Path, port: int) -> None:
    (directory / "config").write_text(
        f"""[reticulum]
  enable_transport = No
  share_instance = No
  instance_control = No

[interfaces]
  [[RNodeLoopback]]
    type = RNodeInterface
    enabled = Yes
    port = tcp://127.0.0.1
    frequency = 868000000
    bandwidth = 125000
    txpower = 10
    spreadingfactor = 7
    codingrate = 5
""",
        encoding="utf-8",
    )


def self_test() -> int:
    import RNS

    # RNodeInterface's official TCP transport uses its fixed TCP port 7633.
    port = 7633
    emulator = RNodeEmulator(port)
    emulator.start()
    result = 1
    with tempfile.TemporaryDirectory(prefix="triplemesh-rnode-") as temp:
        write_config(Path(temp), port)
        try:
            RNS.Reticulum(configdir=temp, loglevel=RNS.LOG_VERBOSE)
            deadline = time.monotonic() + 8
            while time.monotonic() < deadline:
                interfaces = [
                    interface
                    for interface in RNS.Transport.interfaces
                    if interface.name == "RNodeLoopback"
                ]
                if interfaces and interfaces[0].online and interfaces[0].interface_ready:
                    required = {CMD_DETECT, CMD_FW_VERSION, CMD_FREQUENCY, CMD_BANDWIDTH,
                                CMD_TXPOWER, CMD_SF, CMD_CR, CMD_RADIO_STATE}
                    missing = required.difference(emulator.commands)
                    if not missing:
                        print("RNodeInterface handshake/configuration passed on localhost")
                        result = 0
                        break
                time.sleep(0.1)
            if result != 0:
                print(f"RNodeInterface did not become ready; commands={emulator.commands}")
        finally:
            # Avoid Reticulum.exit_handler() here: it also detaches stdout,
            # which is inappropriate for a short-lived CI smoke process.
            RNS.Transport.detach_interfaces()
            RNS.Transport.exit_handler()
            RNS.Identity.exit_handler()
            if getattr(RNS.Transport, "announce_cache", None) is not None:
                RNS.Transport.announce_cache.close()
            if getattr(RNS.Identity, "known_destinations_store", None) is not None:
                RNS.Identity.known_destinations_store.close()
            emulator.stop()
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if not args.self_test:
        parser.error("only --self-test is supported")
    return self_test()


if __name__ == "__main__":
    # RNS registers a process-exit callback that detaches its background
    # interface threads. The smoke runner already performs that cleanup; use
    # an explicit process exit so a late callback cannot turn a successful
    # handshake into a false non-zero CI result.
    import os

    code = main()
    print(f"rnode-smoke-exit={code}", flush=True)
    os._exit(code)
