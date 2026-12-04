# Simulator matrix

This matrix is part of the test plan. A simulator can validate only the rows
listed for it; it cannot prove real antenna, regulatory, power, or RF claims.

| Target | Candidate | Intended use | Status in this project |
|---|---|---|---|
| Meshtastic | [Meshtasticator](https://github.com/meshtastic/Meshtasticator) | Native Meshtastic simulation, topology, path loss, collisions | Bounded no-GUI smoke passes locally |
| MeshCore | [MeshCore Web emulator](https://github.com/RByers/meshcore-web) | Browser-level companion behavior and real packet/crypto exercises | Manual candidate |
| MeshCore | [meshcore_sim](https://github.com/matthewdgreen/meshcore_sim) | Native MeshCore routing and traffic simulation | Native gate passes in Docker GCC/OpenSSL: CTest 9/9 and integration suite 393 passed, 12 optional skips |
| MeshCore radio boundary | [virtual-sx1262](https://github.com/MeshBench/virtual-sx1262) | Real MeshCore driver against simulated SX1262/air | Evaluation candidate |
| Reticulum | [RNS testnet](https://github.com/zmef/reticulum#public-testnet) | Host-stack and LXMF experiments over TCP, no radio | Requires opt-in dependency; not used by release gate |
| Reticulum | `tools/rns_loopback_smoke.py` | Two local RNS processes over TCP, no radio | Experimental on Windows; socket connects but path/announce delivery is not yet stable |
| Reticulum/RNode | `tools/rnode_protocol_smoke.py` | Real RNS `RNodeInterface` against localhost KISS emulator | Implemented; handshake gate passes |
| Control plane | `triplemesh_lab.simulator` | Mode ownership, loss, missing receivers, safety | Implemented and tested |

## Adapter rules

- An adapter must declare its provenance (`emulator`, `native-simulator`, or
  `external-testnet`).
- A simulator adapter may use only `sim://` or `virtual://` endpoints.
- A testnet adapter must be opt-in and clearly marked as external network.
- No adapter may open a physical serial port or the Heltec TCP endpoint during
  the simulator release gate.
- Protocol-specific results must be reported separately from RF claims.
