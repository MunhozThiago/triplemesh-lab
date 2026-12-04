from triplemesh_lab import ConfigStore, Mode, ModeConfig


def test_each_mode_round_trips_to_its_own_file(tmp_path):
    store = ConfigStore(tmp_path)
    meshtastic = ModeConfig("sim://meshtastic/0", profile="stock", metadata={"identity": "m"})
    meshcore = ModeConfig("virtual://meshcore/0", profile="companion", metadata={"identity": "c"})
    store.save(Mode.MESHTASTIC, meshtastic)
    store.save(Mode.MESHCORE, meshcore)

    assert store.load(Mode.MESHTASTIC) == meshtastic
    assert store.load(Mode.MESHCORE) == meshcore
    assert (tmp_path / "meshtastic.json").is_file()
    assert (tmp_path / "meshcore.json").is_file()


def test_saving_one_mode_does_not_overwrite_another(tmp_path):
    store = ConfigStore(tmp_path)
    original = ModeConfig("sim://rnode/0", profile="rnode", metadata={"identity": "r"})
    store.save(Mode.RNODE, original)
    store.save(Mode.MESHTASTIC, ModeConfig("sim://meshtastic/0"))
    assert store.load(Mode.RNODE) == original
