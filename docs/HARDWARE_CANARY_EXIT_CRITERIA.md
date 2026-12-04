# Hardware-canary exit criteria

The configured Heltec node must not be used as the first hardware target.
Simulator confidence and hardware safety are tracked separately.

## Required before any sacrificial-board test

- Full project tests and simulator gate pass from a clean checkout.
- Image signature, hash, board, partition, capability, and anti-rollback tests
  pass with the production public key.
- Fault-injection tests cover staged-write interruption, corruption, watchdog
  reset, boot-loop rollback, and recovery without Wi-Fi.
- Exact ESP32-S3 flash size, partition table, bootloader version, NVS layout,
  display variant, PA path, and GPIO map are independently verified.
- The current MeshCore candidate is build-only and uses the standard 16 MB
  two-OTA-slot table; it is not yet the TripleMesh recovery/A/B layout and is
  therefore not approved for hardware.
- A known-good stock firmware, configuration backup, checksum, USB cable, and
  recovery procedure are available and manually reviewed.
- A physical power-loss plan exists that does not require guessing or rapid
  button timing.
- The first hardware image is receive-only, has TX disabled by default, and
  has a non-transmitting recovery image.
- No production key is provisioned until secure-boot and flash-encryption
  behavior has been tested with a disposable development key.

## Confidence rule

We may claim greater than 95% confidence only for the specific tested software
and procedure, based on passing automated tests plus a reviewed hardware
matrix. We must not claim greater than 95% confidence that an untested physical
board will not be bricked or damaged. The configured user node remains outside
the canary scope until a sacrificial board has completed the recovery drill.

## Stop conditions

Stop immediately and do not continue to hardware if any of these occur:

- board identity, flash geometry, display, PA, or GPIO mapping is uncertain;
- partition addresses overlap or exceed flash size;
- the image was built against the standard two-slot table instead of the
  reviewed TripleMesh recovery/A/B table;
- signature or anti-rollback validation differs between host and target;
- recovery image transmits or cannot be selected without the application;
- power, USB, reset, or serial behavior is unexplained;
- the operator cannot restore the stock image independently.
