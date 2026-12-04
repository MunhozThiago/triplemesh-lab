# TripleMesh Lab Product Specification

Status: Draft 0.1
Owner: Meshtastic Lab
Hardware target: Heltec WiFi LoRa 32 V4 (`HELTEC_V4`, PlatformIO environment
`heltec-v4`), SX1262; read-only baseline in `docs/HARDWARE_BASELINE.md`

## 1. Product goal

Deliver a stable, recoverable product for the Heltec V4 that supports three selectable operating modes:

1. Meshtastic mode.
2. MeshCore mode.
3. Reticulum/RNode mode, with Reticulum running on a host and the board acting as an RNode radio interface.

The product must be validated in simulators and host-side tests before any firmware is installed on the real node.

The repository is an independent, shareable GitHub project. It shall remain
compatible with evolving Meshtastic, MeshCore, and Reticulum upstreams through
versioned adapters and compatibility tests, without becoming a fork of any of
those projects.

The first public release is a simulator-first bootloader laboratory. It does
not redistribute modified upstream firmware and does not claim that a
production ESP-IDF bootloader is implemented until Gate C has passed.

## 2. Non-goals

- Simultaneous operation of all three RF protocols on one SX1262.
- Transparent packet-level interoperability between protocols without an explicit translation policy.
- Automatic flashing, factory reset, configuration overwrite, or firmware replacement of the real node.
- Modifying or silently redistributing official upstream firmware artifacts.
- Treating a software simulator as evidence of RF, antenna, regulatory, or power performance.

## 3. Safety invariants

- The real Heltec is never contacted by automated tests.
- No destructive device command is present in the simulator test path.
- The known Meshtastic firmware and full configuration backup remain available before hardware work.
- Each mode has an independent configuration namespace and identity.
- Mode changes require an explicit operator action and a visible confirmation.
- A failed mode boot must fall back to a safe recovery mode, not transmit.
- Regional frequency, duty-cycle, bandwidth, power, and antenna constraints are validated before TX is enabled.

## 4. Functional requirements

### FR-01: Mode selection

The product shall expose `meshtastic`, `meshcore`, and `rnode` as explicit modes. Only one mode may own the SX1262 at a time.

Acceptance: a host test can select each mode, inspect the active mode, and prove that the other protocol engines are not transmitting.

### FR-02: Configuration isolation

The product shall store separate configuration and identity data for each mode. Importing Meshtastic configuration must not overwrite MeshCore or Reticulum identity data.

Acceptance: round-trip tests preserve each mode's configuration across restart and mode changes.

### FR-03: Meshtastic compatibility

The product shall preserve a supported Meshtastic mode with a documented firmware/configuration compatibility target.

Acceptance: simulator tests cover device discovery, configuration read, receive, send-disabled startup, and controlled send enablement.

### FR-04: MeshCore compatibility

The product shall use the MeshCore companion radio role for the first release,
subject to the simulator gate and final hardware compatibility review.

Acceptance: the selected role passes protocol fixtures and simulator integration tests without real RF.

### FR-05: Reticulum compatibility

The product shall expose an RNode-compatible interface to a host Reticulum stack. The board itself is not required to run the full Reticulum stack in the first release.

Acceptance: a host-side Reticulum test exchanges framed traffic with an emulated RNode and exercises interface bring-up, receive, transmit-disabled startup, and shutdown.

### FR-06: Safe lifecycle

The product shall support boot, mode selection, configuration validation, radio ownership, shutdown, and recovery as explicit state transitions.

Acceptance: state-machine tests cover invalid configuration, timeout, protocol crash, and recovery without an unintended transmit.

### FR-07: Observability

The product shall provide structured diagnostics containing mode, state, radio profile, configuration validation result, RX/TX counters, and failure reason. Secrets must never appear in logs.

Acceptance: log contract tests reject private keys, Wi-Fi passwords, MQTT passwords, and bridge tokens.

### FR-08: Image selection and rollback

The product shall use a board-compatible image contract and A/B application
slots with a non-transmitting recovery image. An image must be verified before
boot and confirmed healthy before becoming active; failed confirmation shall
roll back automatically.

Acceptance: host tests reject wrong board IDs, invalid hashes/signatures, and
incompatible partition/capability manifests, and simulate pending→healthy and
pending→rollback lifecycles.

### FR-09: Secure product update

Production images shall be authenticated, versioned, board-compatible, and
protected against downgrade. Update transactions shall survive power loss and
must not activate an image until it has passed hash/signature validation and
reported healthy. Recovery shall remain available without Wi-Fi.

Acceptance: release-mode tests reject unsigned, incorrectly signed,
downgraded, wrong-board, wrong-schema, and capability-incompatible images;
fault-injection tests cover interruption at every write/activation boundary.

## 5. Simulator-first test strategy

The laboratory shall have independent adapters for:

- Meshtasticator or an equivalent Meshtastic native simulator.
- MeshCore Web emulator and/or native MeshCore simulator.
- Reticulum host stack with virtual/RNode test transport.
- A deterministic virtual SX1262/radio boundary for timing, collision, and packet-loss tests where available.

The first simulator milestone must prove protocol-engine contracts and mode isolation. It does not claim RF equivalence.

## 6. Required artifacts

- Normative product specification.
- Architecture decision records.
- Mode and state-machine model.
- Protocol adapter contracts and test vectors.
- Simulator harness with a no-hardware safety guard.
- Recovery/runbook for restoring stock Meshtastic.
- Hardware qualification checklist, kept separate from simulator acceptance.

## 7. Release gates

### Gate A — Specification

- Open decisions are recorded.
- Hardware revision is confirmed.
- Selected MeshCore role is confirmed.
- Protocol and licensing boundaries are documented.

### Gate B — Simulator laboratory

- Repeatable setup on the development machine.
- Tests for all three protocol adapters.
- Negative tests prove no real serial/TCP radio endpoint is touched.
- Mode isolation and secret-redaction tests pass.

### Gate C — Firmware candidate

- Builds reproducibly for the exact Heltec revision.
- Boots into non-transmitting recovery mode.
- Supports mode selection and config validation.
- Passes host integration tests against emulated endpoints.

### Gate D — Hardware canary

- Current Meshtastic firmware, binary, and configuration backup are verified.
- Physical recovery procedure is tested on a spare board or documented as a manual-only operation.
- First flash is operator-confirmed and receive-only where possible.

### Gate E — Production release

- Secure boot, flash encryption, anti-rollback, signed updates, and recovery
  have passed on a sacrificial board and are documented.
- Hardware, RF, thermal, power, display, PA, and regional compliance evidence
  exists for the exact accepted board variant.
- CI publishes provenance, SBOM, licenses, checksums, and a reproducible-build
  comparison for release artifacts.
- Provisioning, staged rollout, rollback, support-bundle redaction, and
  emergency recovery have been rehearsed.
- The release checklist in `docs/PRODUCTION_READINESS.md` is fully signed off.

## 8. Open decisions

- MeshCore first role: companion (provisional decision; see ADR 0002).
- Are modes selected at boot, through a local UI, or through a signed host command?
- Is the first hardware integration USB serial, Wi-Fi TCP, or both?
- Exact hardware model: `HELTEC_V4` confirmed; board-specific pinout and
  display/PA options still require firmware-source verification before flashing.
- First host transport: Wi-Fi TCP is the primary candidate, with USB serial as
  recovery/fallback.
- What is the first translation scope, if any: telemetry, position, broadcast text, direct messages, or none?
- Which licenses and upstream changes are acceptable for a redistributable product?
- Who owns release signing keys and the emergency compromise/revocation plan?
- Which exact Heltec V4 board/display/PA variants are in the support matrix?
- What is the supported update channel and minimum rollback/recovery path?
