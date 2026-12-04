from pathlib import Path


ROOT = Path(__file__).parents[1]
PARTITIONS = ROOT / "simulators" / "wokwi" / "partitions.csv"


def test_wokwi_targets_heltec_flash_geometry():
    diagram = (ROOT / "simulators" / "wokwi" / "diagram.json").read_text()
    assert '"type": "board-esp32-s3-devkitc-1"' in diagram
    assert '"flashSize": "16"' in diagram
    assert '"psramSize": "2"' in diagram


def test_wokwi_partition_layout_has_recovery_and_two_slots():
    text = PARTITIONS.read_text()
    assert "recovery,    app,  factory, 0x20000,  0x300000" in text
    assert "ota_0,       app,  ota_0,   0x320000, 0x400000" in text
    assert "ota_1,       app,  ota_1,   0x720000, 0x400000" in text
    assert "coredump,    data, coredump,0xff0000, 0x10000" in text
