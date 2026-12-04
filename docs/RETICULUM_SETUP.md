# Reticulum simulator setup

The project pins the host-side Reticulum dependencies as an optional extra:

```powershell
uv venv .venv
uv pip install --python .venv\Scripts\python.exe ".[reticulum]"
```

Verify the environment without starting a stack or opening an interface:

```powershell
\.venv\Scripts\python.exe -c "import RNS, LXMF; print(RNS.__version__); print(LXMF.__version__)"
```

This is not yet an RNode integration test. The next adapter must use a virtual
transport or an explicitly opt-in TCP testnet profile, and must continue to
reject serial/physical radio endpoints.

## Local loopback smoke test

The repository includes a self-orchestrated two-process localhost-only test. It
uses ephemeral Reticulum config directories and does not use the Heltec, an
RNode, or the public testnet:

```powershell
\.venv\Scripts\python.exe tools\rns_loopback_smoke.py --self-test
```

The script refuses non-loopback hosts and ports outside its narrow test range.

## RNode protocol smoke test

This test uses Reticulum's real `RNodeInterface` against a narrow KISS/RNode
emulator implemented by the project. It validates detection, firmware version,
radio parameter configuration and readiness without a serial port or radio:

```powershell
\.venv\Scripts\python.exe tools\rnode_protocol_smoke.py --self-test
```

It does not claim LoRa airtime or RF behavior; those remain hardware tests.

The verified gate currently covers the RNode control plane: detection,
firmware-version response, frequency/bandwidth/TX/SF/CR configuration, radio
state, and interface readiness. It does not yet emulate a LoRa sky or prove a
Reticulum packet over RNode RF.
