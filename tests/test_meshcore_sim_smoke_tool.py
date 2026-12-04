from pathlib import Path


def test_meshcore_smoke_is_simulator_only() -> None:
    source = (Path(__file__).parents[1] / "tools" / "meshcore_sim_smoke.py").read_text()
    assert "sim_tests" in source
    assert "serial" not in source.lower()
    assert "192.168.1.162" not in source
