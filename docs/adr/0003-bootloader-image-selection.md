# ADR 0003: A/B image selection bootloader

Status: Proposed for Gate C

## Decision

Use the ESP32-S3 bootloader and partition-table model to select complete,
signed application images. The first implementation will have a recovery image
and two application slots; it will not dynamically load protocol modules.

The selectable applications are Meshtastic, MeshCore companion, and RNode.
Only one owns the SX1262 after boot. Reticulum remains host-side in RNode mode.

## Image contract

Every image must declare and validate:

- board ID `HELTEC_V4`;
- compatible partition-table/schema version;
- application role and protocol version;
- image length, SHA-256, and signature;
- required capabilities, including OLED/TFT choice and radio/PA mapping;
- minimum bootloader version and anti-rollback counter.

The bootloader never boots an image whose board, partition, signature, or
capability contract does not match the device.

## Lifecycle

1. Bootloader verifies the selected image and enters recovery on failure.
2. An update is written only to the inactive slot.
3. The slot is marked `pending`, then booted once.
4. The application confirms `healthy` only after radio ownership, configuration
   validation, and watchdog services are ready.
5. A crash, reset loop, or missing confirmation rolls back to the last-known
   good slot.

Recovery is non-transmitting and can select the known-good Meshtastic image.
Firmware transfer is USB or Wi-Fi only; LoRa transfer is out of scope.

## Constraints

The flash size, display variant, secure-boot policy, and exact partition table
must be measured/verified before Gate C. The current running firmware is
preserved as evidence; no bootloader replacement or flash operation is
authorized by this ADR.
