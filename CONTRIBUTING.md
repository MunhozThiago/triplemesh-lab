# Contributing to TripleMesh Lab

TripleMesh Lab is an independent, simulator-first project for selectable
Meshtastic, MeshCore, and Reticulum/RNode modes on compatible Heltec hardware.
Contributions should keep the project useful as upstream protocols evolve.

## Before opening a change

- Read `SPEC.md`, the ADRs, and `docs/UPSTREAM_POLICY.md`.
- Do not include node exports, private keys, Wi-Fi credentials, channel keys,
  MQTT credentials, or firmware images containing personal data.
- Do not add automated flashing, factory reset, configuration writes, or
  physical endpoint access to simulator tests.

## Compatibility changes

When Meshtastic, MeshCore, or Reticulum changes, update the relevant pinned
version/commit, adapter fixture, compatibility note, and test evidence in the
same pull request. Keep protocol-specific behavior behind an adapter boundary.

## Required checks

```powershell
python -m pytest -q
python -u tools\simulator_gate.py
```

The native MeshCore C++ gate is documented in
`docs/NATIVE_MESHCORE_GATE.md`. Hardware flashing is never a CI step.

## Pull requests

Describe the upstream version tested, simulator evidence, changed safety
invariants, and any remaining hardware assumptions. If a change affects image
selection or rollback, include both success and failure-path tests.
