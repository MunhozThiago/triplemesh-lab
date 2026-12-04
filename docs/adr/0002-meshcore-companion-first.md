# ADR 0002: Start MeshCore as a companion radio

Status: Provisional decision for simulator phase

## Context

The first release must support MeshCore on the same single SX1262 used by the
other selectable modes. MeshCore offers distinct companion, repeater, and room
server roles. The laboratory already has a browser-level companion emulator
candidate and the upstream MeshCore source documents a companion protocol.

## Decision

Use the MeshCore companion radio role as the first implementation target. The
role is selectable only as the active mode; it is not a bridge or simultaneous
second protocol engine. The first protocol boundary will be the companion
serial/TCP framing contract, tested against an emulator before any Heltec I/O.

## Rationale

- It exercises authenticated radio commands and application traffic without
  requiring the board to be an unattended infrastructure relay.
- It aligns with the existing MeshCore Web emulator and companion protocol
  fixtures.
- It keeps repeater/room-server policy, routing exposure, and unattended TX
  behavior out of the first firmware candidate.

## Consequences

- Repeater and room-server modes remain future profiles, not hidden promises in
  the first release.
- The exact target is now confirmed as `HELTEC_V4` / `heltec-v4`; board-source
  pinout verification remains a Gate C prerequisite. Wi-Fi TCP is the first
  host-transport candidate, with USB serial retained for recovery.
- No protocol translation is enabled in the companion milestone.
