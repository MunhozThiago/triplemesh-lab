from pathlib import Path


def test_meshtasticator_wrapper_is_no_gui_and_bounded():
    source = Path("tools/meshtasticator_smoke.py").read_text(encoding="utf-8")
    assert '"--no-gui"' in source
    assert "args.nodes > 32" in source
    assert "args.seconds > 300" in source
    assert "serial" not in source.lower()
    assert "192.168.1.162" not in source
