# Recovery runbook: stock Meshtastic

This is a manual-only recovery procedure. The laboratory must not flash, erase,
reset, or reconfigure the physical Heltec automatically.

## Before any hardware work

1. Confirm the target board against the captured baseline: `HELTEC_V4` /
   PlatformIO environment `heltec-v4`.
2. Verify that the known-good Meshtastic firmware binary and the full export
   [`heltec-v4-config-20261201-110436.yaml`](C:\Users\HOMELAB\Code\meshtastic-lab\heltec-v4-config-20261201-110436.yaml)
   are readable and stored separately from the firmware project.
3. Record the current node identity and radio region without publishing private
   keys or credentials in logs or source control.
4. Have a second, known-good USB cable and a spare board or alternate recovery
   path available.

## Manual recovery sequence

1. Stop all TripleMesh processes and disconnect any host protocol client.
2. Use the official Meshtastic release and flasher instructions for the exact
   Heltec revision; do not use an image built by this project unless Gate C has
   been explicitly approved.
3. Flash only after operator confirmation, then boot with the antenna attached
   and leave transmit disabled where the official tooling permits it.
4. Reconnect using the official Meshtastic client, validate region/profile, and
   restore the saved configuration only after checking that the target node is
   the intended device.
5. Confirm read-back configuration and basic receive behavior before enabling
   normal operation.

## Evidence to retain

- board revision and serial identifier recorded by the operator;
- firmware version and checksum;
- pre-change and post-recovery configuration checksums;
- operator, date, and any recovery deviations.

Never paste private keys, Wi-Fi passwords, MQTT credentials, or bridge tokens
into this runbook or test output.
