# ADR 0001: Selectable modes before multi-radio concurrency

Status: Accepted for simulator phase

## Decision

The first product boundary is one firmware with mutually exclusive Meshtastic, MeshCore, and RNode modes. The simulator laboratory must be completed before any real Heltec is flashed.

## Rationale

The Heltec V4 exposes one SX1262. The three protocol families have different framing, routing, identity, and potentially different LoRa profiles. A mode boundary makes radio ownership explicit and gives us a testable recovery path. A future dual-radio bridge remains possible without contaminating the first firmware design.

## Consequences

- The first release is not a simultaneous three-network gateway.
- Translation is a separate, policy-controlled layer rather than an implicit radio behavior.
- Configuration and identities must be isolated per mode.
- Hardware work is gated behind simulator and recovery evidence.
