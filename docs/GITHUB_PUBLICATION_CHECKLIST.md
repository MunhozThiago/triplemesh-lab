# GitHub publication checklist

## Recommended public scope

TripleMesh Lab should be published first as an independent simulator,
bootloader-design, image-packaging, and compatibility project. It should not
claim that a production bootloader is already implemented.

The repository owns:

- image metadata, compatibility checks, signatures, anti-rollback, and A/B
  lifecycle models;
- recovery and mode-selection design;
- host-side adapters and simulator gates;
- the future ESP-IDF bootloader integration;
- documentation and release tooling.

Meshtastic, MeshCore, and Reticulum remain upstream projects. Their source,
licenses, cryptography, protocol behavior, and official release artifacts are
not reimplemented or silently forked here.

## Official firmware integration

The bootloader package should contain a manifest and checksum for an official
firmware artifact, not an altered copy of that firmware. A release process may
either:

1. download the official artifact from its upstream release page and verify its
   published checksum before packaging; or
2. accept an operator-provided official binary and verify its expected hash.

TripleMesh then signs the package metadata and records the upstream project,
version, source URL, license, checksum, board target, and compatibility result.
It must never claim that a TripleMesh signature is the upstream project's
signature.

The ESP32 bootloader must verify both layers where applicable:

- upstream/native image validity, when the upstream format supports it;
- TripleMesh package signature and board/partition/capability contract.

If an upstream image cannot be safely wrapped without changing its expected
ESP-IDF image format, the integration remains simulator-only until an explicit
adapter is implemented.

## Must be completed before calling it a bootloader release

- Implement the actual ESP-IDF bootloader/recovery image and reviewed 16 MB
  partition table.
- Demonstrate recovery + two application slots on a sacrificial ESP32-S3.
- Define whether official images are copied, downloaded, or operator-supplied.
- Add CI checks for secret scanning, dependency/license inventory, SBOM,
  artifact hashes, and manifest verification.
- Add a compatibility matrix for each supported upstream release and board
  variant.
- Publish no user backups, node databases, private keys, Wi-Fi credentials,
  channel keys, or proprietary artifacts.
- Document rollback, key rotation, upstream image withdrawal, and emergency
  recovery.

## Current honest status

The project is ready for a public alpha repository labelled:

> Simulator-first bootloader and compatibility laboratory for Heltec V4.

It is not yet ready for a release labelled:

> Production bootloader for installing arbitrary official firmware.
