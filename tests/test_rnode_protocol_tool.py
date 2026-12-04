from pathlib import Path


def test_rnode_emulator_is_loopback_only():
    source = Path("tools/rnode_protocol_smoke.py").read_text(encoding="utf-8")
    assert 'server.bind(("127.0.0.1", self.port))' in source
    assert "tcp://127.0.0.1" in source
    assert "port = 7633" in source
    assert "RNodeInterface" in source
