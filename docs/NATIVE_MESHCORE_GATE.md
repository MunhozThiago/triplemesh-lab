# Native MeshCore gate

This command is intentionally separate from the Windows Gate B runner. It
builds and executes the native Linux simulator only inside Docker. The mounted
checkout contains source and generated build output; no serial device, radio
TCP endpoint, or Heltec address is passed to the container.

```powershell
$mount = (Resolve-Path vendor/meshcore_sim).Path.Replace('\','/')
docker run --rm -v "${mount}:/work" -w /work gcc:12-bookworm bash -lc 'set -eux; apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq cmake; cmake -S node_agent -B node_agent/build-docker -DCMAKE_BUILD_TYPE=Release; cmake --build node_agent/build-docker -j2; cmake -S tests -B tests/build-docker -DCMAKE_BUILD_TYPE=Release; cmake --build tests/build-docker -j2; ctest --test-dir tests/build-docker --output-on-failure'
```

For the full orchestrator integration suite, run the Python simulator image
with the resulting Linux binary available at `node_agent/build/node_agent` in
the container. The verified native evidence is 9/9 CTest tests and 393
orchestrator tests passing, with 12 optional adaptive tests skipped.

The Linux binary is not a Windows executable and must never be copied into the
Windows `node_agent/build` path.
