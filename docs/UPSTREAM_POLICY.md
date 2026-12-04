# Upstream and compatibility policy

TripleMesh Lab is independent and is designed to evolve alongside three
external protocol families:

- Meshtastic;
- MeshCore;
- Reticulum, including the RNode interface.

## Ownership boundary

TripleMesh owns the mode controller, virtual firmware runtime, configuration
isolation, image contract, recovery behavior, endpoint safety guard, and test
harness. Protocol projects remain the source of truth for their wire formats,
cryptography, firmware semantics, and licenses.

## Versioning

Each external simulator or library is pinned to a commit or package version for
reproducibility. An update is a compatibility event, not an incidental vendor
refresh. The update must record:

1. old and new upstream identifiers;
2. relevant release notes or protocol changes;
3. adapter/fixture changes;
4. simulator and negative-safety test results;
5. whether the image contract or hardware assumptions changed.

## Integration strategy

Prefer, in order:

1. official APIs, protocol fixtures, and documented transports;
2. a small adapter in this repository;
3. a vendored simulator pinned to a commit;
4. a local compatibility shim only when it is narrowly scoped and clearly
   marked as non-production.

Do not silently fork protocol implementations or claim interoperability merely
because two modes use LoRa. Packet translation is out of scope until an
explicit policy and test vectors exist.

## Licensing and attribution

Before redistribution, review the license of every upstream source, library,
fixture, and generated artifact. Keep attribution and source links in `vendor`
documentation. The repository must not publish the user's node backup,
credentials, private identities, or proprietary firmware artifacts.
