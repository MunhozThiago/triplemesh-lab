# Simulator laboratory plan

The simulator phase has two layers:

1. **Protocol-neutral safety harness** — the current in-memory `SimulatedAir`
   tests mode ownership, deterministic loss, missing receivers, and no-hardware
   operation.
2. **Protocol adapters** — future adapters will connect the harness to
   Meshtasticator, MeshCore emulation/native builds, and a Reticulum virtual or
   testnet transport. They must preserve the same endpoint boundary and may not
   open physical serial/TCP radio endpoints in CI.

## Evidence boundary

The neutral harness proves control-plane behavior only. It does not prove
wire-format compatibility, cryptography, RF airtime, antenna performance, or
regulatory compliance. Those claims require protocol-specific tests and later
hardware qualification.

Gate B is now executable as `python -u tools/simulator_gate.py`. The native
MeshCore C++ gate is documented separately in `docs/NATIVE_MESHCORE_GATE.md`
because its Linux binary cannot run on the Windows host.

## First adapter milestone

- Pin and discover the Meshtasticator invocation on this host. The upstream
  source is present at `vendor/Meshtasticator` at commit
  `17ceb8231079d87b070abc6132181e4c6b20202d`; the bounded wrapper now passes.
- Add a MeshCore emulator adapter using a no-radio browser/native test path.
  `vendor/meshcore_sim` is pinned by its shallow checkout and its MeshCore
  submodule is initialized, but its full integration gate requires a POSIX
  environment and CMake/OpenSSL build. That gate now passes in the isolated
  `gcc:12-bookworm` Docker image: the native C++ suite is 9/9, and the Python
  orchestrator runs 393 tests with the real `node_agent` binary (12 optional
  adaptive variants skipped).
- Add an RNS adapter using a local virtual transport or isolated testnet profile.
  The current two-process TCP probe is retained as diagnostic evidence only;
  its Windows path/announce delivery is not a release gate yet. The RNode KISS
  emulator remains the passing Reticulum boundary test.
- Mark each adapter as `simulated`, `emulated`, or `external-testnet`.
- Add a CI guard that fails if a physical endpoint scheme is requested.
