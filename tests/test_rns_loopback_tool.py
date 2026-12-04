from pathlib import Path


def test_rns_smoke_tool_is_loopback_only():
    source = Path("tools/rns_loopback_smoke.py").read_text(encoding="utf-8")
    assert 'HOST = "127.0.0.1"' in source
    assert "refusing non-loopback" in source
    assert "49000 <= args.port <= 49100" in source
