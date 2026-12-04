# Heltec hardware baseline

Status: captured read-only on 2026-12-02 via the node's existing Wi-Fi TCP
connection. No configuration or transmit command was issued.

## Authoritative node metadata

| Field | Observed value |
|---|---|
| Meshtastic hardware model | `HELTEC_V4` |
| PlatformIO environment | `heltec-v4` |
| Current firmware | `2.7.26.54e0d8d` |
| Firmware edition | `VANILLA` |
| Wi-Fi capability | available and enabled |
| Bluetooth capability | available |
| Ethernet capability | unavailable |
| Local role | `CLIENT_BASE` |
| LoRa region | `EU_N_868` |
| Modem preset | `NARROW_FAST` |
| Bandwidth | 250 kHz |
| SX126x RX boosted gain | enabled |

## Evidence sources

- Read-only Meshtastic CLI query over the node's local Wi-Fi TCP endpoint on
  2026-12-02.
- Full configuration backup, earlier YAML export, and stored firmware are
  retained outside this public repository.

The stored `2.8.3` binary is a recovery artifact; the read-only node query
observed `2.7.26.54e0d8d` currently running. They must not be conflated.

## Design consequence

The target is now the Heltec V4 PlatformIO environment, not an unspecified V4
revision. Wi-Fi TCP is the first physical host-transport candidate, while USB
serial remains a recovery and fallback path. This does not authorize flashing
or configuration changes.

Private keys, Wi-Fi credentials, channel keys, and node database contents are
intentionally excluded from this document.

## Upstream board mapping (not a physical measurement)

The vendored MeshCore upstream contains `variants/heltec_v4` and a Wi-Fi
companion environment. Its board definition uses the SX1262 pins SCLK 9, MISO
11, MOSI 10, NSS 8, RESET 12, BUSY 13, DIO1 14, and a GC1109 PA control path
on GPIO 7/2/46. This is a source-level candidate mapping for Gate C, not a
permission to flash or a substitute for board schematic verification.

The upstream variant has separate OLED and TFT display environments. The
current Meshtastic metadata does not establish which display option is fitted,
so the firmware candidate must keep the display choice explicit until verified.
