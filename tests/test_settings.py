import json
from pathlib import Path

from showcode.settings import DEFAULTS, load_settings, save_settings


def test_load_missing_file_returns_defaults(tmp_path: Path):
    assert load_settings(tmp_path / "nao-existe.json") == DEFAULTS


def test_save_and_load_roundtrip(tmp_path: Path):
    config = tmp_path / "config.json"
    save_settings({"folder": "/musicas", "volume": 42, "recursive": False}, config)
    assert load_settings(config) == {"folder": "/musicas", "volume": 42, "recursive": False}


def test_load_corrupt_file_returns_defaults(tmp_path: Path):
    config = tmp_path / "config.json"
    config.write_text("{ isso nao e json", encoding="utf-8")
    assert load_settings(config) == DEFAULTS


def test_load_clamps_and_ignores_bad_types(tmp_path: Path):
    config = tmp_path / "config.json"
    config.write_text(
        json.dumps({"folder": 123, "volume": 500, "recursive": "sim"}), encoding="utf-8"
    )
    loaded = load_settings(config)
    assert loaded["folder"] == ""
    assert loaded["volume"] == 100
    assert loaded["recursive"] is True


def test_save_creates_parent_directory(tmp_path: Path):
    config = tmp_path / "sub" / "dir" / "config.json"
    save_settings({"volume": 10}, config)
    assert config.exists()
    assert load_settings(config)["volume"] == 10
