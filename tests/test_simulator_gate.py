from pathlib import Path

def test_gate_has_no_physical_radio_target():
    source = (Path(__file__).parents[1] / "tools" / "simulator_gate.py").read_text()
    assert "203.0.113.162" in source  # documentation-only negative-control guard
    assert "tools/meshtasticator_smoke.py" in source
    assert "tools/meshcore_sim_smoke.py" in source
    assert "rnode_protocol_smoke.py" in source

