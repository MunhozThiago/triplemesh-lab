"""Run a two-process Reticulum packet smoke test over localhost only.

This is a host-stack test, not an RNode or RF test. It refuses non-loopback
hosts and uses temporary Reticulum directories that are removed on exit.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path


HOST = "127.0.0.1"


def write_config(directory: Path, *, server: bool, port: int) -> None:
    interface = """
[[LoopbackServer]]
  type = TCPServerInterface
  enabled = Yes
  listen_ip = 127.0.0.1
  listen_port = {port}
""" if server else """
[[LoopbackClient]]
  type = TCPClientInterface
  enabled = Yes
  target_host = 127.0.0.1
  target_port = {port}
"""
    (directory / "config").write_text(
        """[reticulum]
  enable_transport = No
  share_instance = No
  instance_control = No
  panic_on_interface_error = Yes

[interfaces]
""".replace("{port}", str(port))
        + interface.replace("{port}", str(port)),
        encoding="utf-8",
    )


def run_receiver(config_dir: str, metadata_path: str, result_path: str, port: int) -> int:
    import RNS

    try:
        RNS.Reticulum(configdir=config_dir, loglevel=RNS.LOG_VERBOSE)
        identity = RNS.Identity()
        destination = RNS.Destination(
            identity, RNS.Destination.IN, RNS.Destination.SINGLE, "triplemesh", "loopback"
        )

        def received(data: bytes, _packet: object) -> None:
            Path(result_path).write_text(data.decode("utf-8"), encoding="utf-8")

        destination.set_packet_callback(received)
        Path(metadata_path).write_text(
            json.dumps({"public_key": base64.b64encode(identity.get_public_key()).decode()}),
            encoding="utf-8",
        )

        deadline = time.monotonic() + 45
        while time.monotonic() < deadline and not Path(result_path).exists():
            destination.announce()
            time.sleep(0.5)
        return 0 if Path(result_path).exists() else 1
    finally:
        shutdown_rns(RNS)


def run_sender(config_dir: str, metadata_path: str, port: int) -> int:
    import RNS

    try:
        RNS.Reticulum(configdir=config_dir, loglevel=RNS.LOG_VERBOSE)
        deadline = time.monotonic() + 15
        while not Path(metadata_path).exists() and time.monotonic() < deadline:
            time.sleep(0.1)
        if not Path(metadata_path).exists():
            return 2

        public_key = base64.b64decode(json.loads(Path(metadata_path).read_text())["public_key"])
        identity = RNS.Identity(create_keys=False)
        if not identity.load_public_key(public_key):
            return 5
        destination = RNS.Destination(
            identity, RNS.Destination.OUT, RNS.Destination.SINGLE, "triplemesh", "loopback"
        )

        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            if RNS.Transport.has_path(destination.hash):
                receipt = RNS.Packet(destination, b"triplemesh-rns-loopback").send()
                return 0 if receipt is not None else 3
            RNS.Transport.request_path(destination.hash)
            time.sleep(0.1)
        return 4
    finally:
        shutdown_rns(RNS)


def shutdown_rns(rns: object) -> None:
    """Close RNS-owned databases and interfaces before a child exits."""

    rns.Transport.detach_interfaces()
    rns.Transport.exit_handler()
    rns.Identity.exit_handler()
    if getattr(rns.Transport, "announce_cache", None) is not None:
        rns.Transport.announce_cache.close()
    if getattr(rns.Identity, "known_destinations_store", None) is not None:
        rns.Identity.known_destinations_store.close()


def run_self_test() -> int:
    """Orchestrate both localhost-only nodes and return a diagnostic code."""

    with tempfile.TemporaryDirectory(prefix="triplemesh-rns-") as temp:
        root = Path(temp)
        receiver_dir = root / "receiver"
        sender_dir = root / "sender"
        receiver_dir.mkdir()
        sender_dir.mkdir()
        metadata = root / "metadata.json"
        result = root / "result.txt"
        receiver_log = root / "receiver.log"
        sender_log = root / "sender.log"
        port = 49094
        write_config(receiver_dir, server=True, port=port)
        write_config(sender_dir, server=False, port=port)
        script = str(Path(__file__).resolve())
        receiver = subprocess.Popen(
            [sys.executable, "-u", script, "--role", "receiver", "--config-dir", str(receiver_dir),
             "--metadata", str(metadata), "--result", str(result), "--port", str(port)],
            stdout=receiver_log.open("w", encoding="utf-8"),
            stderr=subprocess.STDOUT,
            text=True,
        )
        try:
            sender = subprocess.Popen(
                [sys.executable, "-u", script, "--role", "sender", "--config-dir", str(sender_dir),
                 "--metadata", str(metadata), "--port", str(port)],
                stdout=sender_log.open("w", encoding="utf-8"),
                stderr=subprocess.STDOUT,
                text=True,
            )
            deadline = time.monotonic() + 55
            while time.monotonic() < deadline and not result.exists():
                time.sleep(0.1)
            delivered = result.exists() and result.read_text(encoding="utf-8") == "triplemesh-rns-loopback"
            if not delivered:
                print("RNS loopback timed out", file=sys.stderr)
                for log in (sender_log, receiver_log):
                    if log.exists():
                        print(f"--- {log.name} ---", file=sys.stderr)
                        print(log.read_text(encoding="utf-8", errors="replace"), file=sys.stderr)
                for child in (locals().get("sender"), receiver):
                    if child is not None:
                        print(f"{child.args[3]}-returncode={child.poll()}", file=sys.stderr)
                return 10
            print("RNS localhost loopback delivered one packet")
            return 0
        finally:
            for child in (locals().get("sender"), receiver):
                if child is not None and child.poll() is None:
                    child.terminate()
                    try:
                        child.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        child.kill()
                        child.wait()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--role", choices=("receiver", "sender"))
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--config-dir")
    parser.add_argument("--metadata")
    parser.add_argument("--result", required=False)
    parser.add_argument("--port", type=int)
    args = parser.parse_args()
    if args.self_test:
        return run_self_test()
    if args.role is None:
        raise SystemExit("--role or --self-test is required")
    if args.config_dir is None or args.metadata is None or args.port is None:
        raise SystemExit("--role requires --config-dir, --metadata and --port")
    if HOST != "127.0.0.1" or not (49000 <= args.port <= 49100):
        raise SystemExit("refusing non-loopback or unexpected port")
    if args.role == "receiver":
        if not args.result:
            raise SystemExit("receiver requires --result")
        return run_receiver(args.config_dir, args.metadata, args.result, args.port)
    return run_sender(args.config_dir, args.metadata, args.port)


if __name__ == "__main__":
    # RNS owns daemon threads; terminate the short-lived child explicitly so
    # the parent does not wait on maintenance threads after the result exists.
    code = main()
    print(f"rns-loopback-exit={code}", flush=True)
    os._exit(code)
