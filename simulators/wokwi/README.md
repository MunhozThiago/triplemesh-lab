# Wokwi ESP32-S3 bootloader laboratory

This is the safe software-only target for experimenting with the TripleMesh
flash layout. It models the Heltec V4's ESP32-S3 class, 16 MB flash, and 2 MB
PSRAM. It does not emulate the SX1262 RF path or irreversible eFuses.

It validates complete image loading, the proposed recovery + OTA A + OTA B
layout, and boot-selection behavior once the real TripleMesh bootloader exists.
It does not validate Secure Boot v2, physical flash encryption, display, PA,
GPIO, power, thermal, or LoRa behavior.

## Build a complete image

The repository currently has no production TripleMesh bootloader binary. When
the bootloader and application images are available:

```powershell
python tools\build_wokwi_image.py `
  --bootloader path\to\bootloader.bin `
  --partitions path\to\partitions.bin `
  --recovery path\to\recovery.bin `
  --ota-a path\to\meshtastic.bin `
  --ota-b path\to\meshcore.bin
```

The output is ignored under `artifacts/`. Point `wokwi.toml` at that output
and run it with Wokwi CLI or the Wokwi VS Code extension.

For CLI execution, Wokwi requires a `WOKWI_CLI_TOKEN` from the Wokwi CI
Dashboard. Set it only in the local process environment; do not commit it:

```powershell
$env:WOKWI_CLI_TOKEN = "wok_..."
wokwi-cli . --timeout 10000
```
