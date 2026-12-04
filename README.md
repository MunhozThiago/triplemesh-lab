# TripleMesh Lab

Simulator-first research project for a stable, installable Heltec V4 product that can provide selectable Meshtastic, MeshCore, and Reticulum/RNode modes.

## Current status

This repository is in simulator-laboratory phase. No real radio is touched by
the project yet. Meshtasticator, the native MeshCore simulator, and the RNode
Reticulum boundary have passing host-side evidence; firmware and hardware gates
remain intentionally open.

## Scope of the first release

- One product firmware with explicit, mutually exclusive protocol modes.
- Meshtastic, MeshCore, and Reticulum/RNode compatibility as separate modes.
- Host-side simulation and contract tests before hardware flashing.
- A safe recovery path back to the current Meshtastic firmware and configuration.

Simultaneous RF operation is explicitly out of scope for a single SX1262. A future dual-radio gateway may be evaluated separately.

## Independent open-source project

TripleMesh Lab is intended to be shared as an independent GitHub project. It
owns the hardware abstraction, mode lifecycle, image contract, safety guards,
simulator adapters, and compatibility tests. It does not claim ownership of or
replace Meshtastic, MeshCore, or Reticulum.

The protocol integrations are deliberately maintained as replaceable adapters.
Upstream projects are pinned for reproducible tests, but their updates should
be incorporated through compatibility branches, fixtures, and adapter changes
instead of copying protocol implementation into TripleMesh. See
[UPSTREAM_POLICY.md](docs/UPSTREAM_POLICY.md) and [CONTRIBUTING.md](CONTRIBUTING.md).

See [SPEC.md](SPEC.md) for the normative requirements and acceptance gates.
The production hardening and release checklist is in
[docs/PRODUCTION_READINESS.md](docs/PRODUCTION_READINESS.md).
Signing-key separation is documented in [docs/KEY_POLICY.md](docs/KEY_POLICY.md),
and hardware work is gated by [docs/HARDWARE_CANARY_EXIT_CRITERIA.md](docs/HARDWARE_CANARY_EXIT_CRITERIA.md).
The public-repository boundary for official upstream firmware is documented in
[docs/GITHUB_PUBLICATION_CHECKLIST.md](docs/GITHUB_PUBLICATION_CHECKLIST.md).
The Wokwi ESP32-S3 bootloader laboratory is in
[simulators/wokwi](simulators/wokwi/README.md).

## Simulator Gate B

Run the complete Windows-safe simulator gate from this directory:

```powershell
python -u tools\simulator_gate.py
```

The upstream simulators are intentionally not vendored into the public
repository. Fetch their pinned commits first:

```powershell
python tools\bootstrap_simulators.py
```

It runs the project tests, MeshCore's portable simulator layer, Meshtasticator
in no-GUI mode, and the Reticulum RNode emulator. It refuses physical endpoint
targets and never contacts the Heltec.

The native MeshCore C++ gate is run separately in the isolated
`gcc:12-bookworm` Docker image, where it builds `node_agent` and runs CTest plus
the orchestrator against the Linux binary. Do not copy that Linux binary into
the Windows `node_agent\build` path.

## Read-only preflight

From the project directory:

```text
python -m triplemesh_lab preflight
```

The preflight reports optional simulator dependencies and deliberately reports
physical I/O as disabled. It does not open serial ports, TCP radio endpoints,
or the Docker daemon.

## Optional Reticulum environment

The Reticulum host stack is intentionally isolated from the global Python
installation:

```powershell
uv venv .venv
uv pip install --python .venv\Scripts\python.exe ".[reticulum]"
```

This installs RNS/LXMF for host-side tests only. It does not flash firmware or
connect to an RNode.
