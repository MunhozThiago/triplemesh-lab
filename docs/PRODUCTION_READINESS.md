# Production-readiness plan

This document separates the current simulator prototype from the controls
required for a product that can be installed, updated, supported, and safely
operated on Heltec V4 hardware.

## Current assessment

The repository is suitable for continued simulator work and architecture
review. It is not yet a production firmware distribution. The image manager is
a host-side contract model, not an implemented secure bootloader, and the
current MeshCore Heltec build is a build-only candidate. No physical flash is
authorized by this document.

The current candidate also uses the framework's standard 16 MB two-OTA-slot
partition table. That is useful build evidence, but it is not yet the reviewed
TripleMesh layout with a non-transmitting recovery image and two application
slots.

## P0: release blockers

These must be complete before a first hardware canary:

- Implement the actual recovery/application partition layout for the exact
  flash size, bootloader version, NVS layout, and display/PA variant.
- Replace the test boolean signature result with real image signature
  verification using an embedded product public key.
- Define key custody, signing access, rotation, revocation, compromise
  recovery, and a development-vs-release key separation.
- Enable and test secure boot, flash encryption, anti-rollback, and debug-port
  policy on a sacrificial board before touching the configured node.
- Make updates resumable and power-loss safe: staged download, hash check,
  atomic activation, pending/healthy confirmation, timeout, and rollback.
- Provide a non-transmitting recovery path that works when the application is
  corrupt, configuration is invalid, Wi-Fi is unavailable, or an update is
  interrupted.
- Verify every GPIO, radio control line, display type, PA path, flash/PSRAM
  assumption, reset behavior, and thermal/current limit against real hardware.
- Define the legal RF profile for the intended countries, including region,
  duty cycle, power, bandwidth, antenna gain, and continuous-TX safeguards.

## P1: product hardening

### Firmware and boot

- Version the image manifest and partition schema independently from the
  application version.
- Reject wrong board, radio, partition, capability, minimum-bootloader, and
  downgrade combinations before writing or booting an image.
- Add watchdog and boot-loop limits with a deterministic recovery decision.
- Preserve calibration and per-mode identities across upgrades; migrate NVS
  data with explicit schema versions and rollback-safe migrations.
- Ensure every mode releases the radio, timers, GPIO ownership, and transport
  before another mode starts.
- Default to RX-only and require an explicit, auditable TX enable decision.

### Security and privacy

- Threat-model USB, Wi-Fi TCP, BLE, local serial, recovery commands, and any
  future remote update path.
- Authenticate administrative commands and protect them against replay;
  never treat a LAN address as authorization.
- Keep private keys and credentials outside logs, crash reports, CI artifacts,
  fixtures, screenshots, and Git history.
- Disable or protect production debug interfaces and document the irreversible
  consequences of secure-boot/flash-encryption provisioning.
- Add fuzzing and malformed-input tests for manifests, frames, configuration,
  and mode-switch commands.

### Reliability and recovery

- Test brownouts, reset during erase/write, interrupted downloads, corrupted
  manifests, full flash, invalid NVS, watchdog resets, and repeated boot loops.
- The host simulator now injects interruption during staged writes, post-write
  corruption, and repeated pending-image boot failures; the destination slot
  must remain uncommitted and the last healthy slot must remain bootable.
- Test recovery without Wi-Fi and without the host application.
- Keep a tested stock-Meshtastic recovery procedure and a known-good spare
  board. Record evidence without recording secrets.
- Add health metrics, bounded logs, crash reason, reset counter, active slot,
  last-known-good version, and update transaction ID.

### RF and hardware qualification

- Use a conducted or shielded test setup where appropriate; do not infer RF
  performance from simulators.
- Measure receive sensitivity, packet error rate, frequency error, output
  power, current, thermal behavior, and long-duration duty-cycle behavior.
- Validate antenna connection and PA control before any sustained transmit.
- Test USB power, battery power, brownout behavior, sleep/wake, OLED/TFT
  behavior, buttons, reset, and Wi-Fi coexistence.
- Document the exact board revision and accepted component variants.

### Supply chain and releases

- Pin toolchains, platforms, libraries, simulator commits, and container
  digests; generate an SBOM and retain build provenance.
- Make release builds reproducible or document and investigate differences.
- Run static analysis, dependency/license checks, secret scanning, CI tests,
  simulator gates, image validation, and artifact checksum generation.
- Publish source, license notices, third-party attributions, release notes,
  upgrade instructions, rollback instructions, and supported-version policy.
- Keep development firmware, test keys, user backups, and release artifacts in
  separate namespaces and repositories where appropriate.

## P2: operability and support

- Define semantic versioning and a compatibility matrix for firmware,
  bootloader, partition schema, host client, and each upstream protocol.
- Provide a first-boot provisioning flow that creates unique per-device
  identities; prohibit shared production credentials and default admin secrets.
- Provide a documented support bundle that is redacted by construction.
- Define update channels (development, canary, stable), staged rollout,
  minimum supported version, end-of-life, and emergency rollback policy.
- Add reproducible installation instructions for Windows and Linux, including
  USB recovery and Wi-Fi update prerequisites.
- Add a hardware acceptance record for each production batch.

## Required verification matrix

Before release, every row needs an automated test or retained lab evidence:

| Area | Evidence |
| --- | --- |
| Image security | Signature, hash, board/schema/capability checks, anti-rollback |
| Power loss | Interrupted erase/write/download recovery |
| Boot safety | Boot-loop limit, watchdog, non-TX recovery |
| Configuration | Versioned migration and rollback-safe NVS tests |
| Protocols | Pinned Meshtastic, MeshCore, and RNode compatibility matrix |
| RF | Conducted/shielded measurements and regional profile review |
| Hardware | GPIO, display, PA, flash, PSRAM, power, thermal evidence |
| Supply chain | SBOM, licenses, provenance, reproducible-build comparison |
| Operations | Provisioning, update, rollback, support bundle, recovery drill |

## Release sequence

1. Finish simulator and host integration gates.
2. Implement and test the real bootloader/partition/security design on a
   sacrificial board.
3. Perform receive-only hardware bring-up and record the hardware matrix.
4. Perform controlled RF tests with the correct regional configuration.
5. Run a canary release with signed artifacts and rollback evidence.
6. Publish only after the release checklist, SBOM, licenses, hashes, and
   recovery procedure are complete.

The project should remain simulator-first until steps 1 and 2 have passed.

## Signed-manifest tooling

The host-side packaging tool creates a manifest from a firmware binary and an
operator-provided Ed25519 PEM key:

```powershell
python tools/package_image.py `
  --image path\to\firmware.bin `
  --private-key path\outside\the\repo\release-key.pem `
  --output path\to\firmware.manifest.json `
  --role meshcore-companion `
  --version 0.2.0 `
  --rollback-index 7 `
  --capability wifi `
  --capability sx1262
```

The private key must stay outside source control and must eventually be held
by a dedicated release-signing process. This tool signs metadata only; it does
not flash, upload, or contact a radio.

Development and production signing keys are intentionally separate; see
`docs/KEY_POLICY.md`. Hardware work is additionally gated by
`docs/HARDWARE_CANARY_EXIT_CRITERIA.md`.

The independent verifier can be used by CI or an installer before staging an
image:

```powershell
python tools/verify_image.py `
  --image path\to\firmware.bin `
  --manifest path\to\firmware.manifest.json `
  --public-key path\to\release-public.pem
```
