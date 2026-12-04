from pathlib import Path


def test_hardware_baseline_records_read_only_identity_without_secrets():
    text = (Path(__file__).parents[1] / "docs" / "HARDWARE_BASELINE.md").read_text()
    assert "HELTEC_V4" in text
    assert "heltec-v4" in text
    assert "2.7.26.54e0d8d" in text
    assert "Wi-Fi TCP" in text
    assert "wi-fi credentials" in text.lower()
    assert "5HadF3jR7n2J7k2" not in text
