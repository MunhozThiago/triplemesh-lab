# Signing-key policy

## Development key

`secrets/triplemesh-dev-release-key.pem` is for local simulator and candidate
artifacts only. It must not be trusted by a production bootloader or used for a
public release.

## Production key

`secrets/triplemesh-prod-release-key.pem` is a separate local key generated for
production-signing design work. It is not yet authorized for a hardware device,
and the current firmware candidate does not embed it.

The production key must remain outside Git, logs, CI output, screenshots, and
published artifacts. Before Gate E, choose a stronger custody model if this
becomes a real product key: encrypted hardware-backed storage, offline signing,
or a dedicated release-signing service. A plain file on this PC is acceptable
for simulator work but is not a sufficient long-term production control.

## Required separation

- Development and production public keys must differ.
- Development signatures must be rejected by a production verifier.
- Production signing must be an explicit release action, never an automatic CI
  side effect.
- Key rotation and compromise recovery must be documented before provisioning
  secure boot on hardware.
