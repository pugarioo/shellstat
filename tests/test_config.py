import json
import tempfile
from pathlib import Path

from app.config import ConfigManager, CONFIG_DIR, CONFIG_PATH, DEFAULT_CONFIG


def test_default_config_when_no_file(monkeypatch, tmp_path):
    config_dir = tmp_path / ".shellstat"
    monkeypatch.setattr("app.config.CONFIG_DIR", config_dir)
    monkeypatch.setattr("app.config.CONFIG_PATH", config_dir / "config.json")
    cm = ConfigManager()
    assert cm.get("theme") == "dark"
    assert cm.last_file_path == ""
    assert cm.recent_files == []


def test_load_existing_config(monkeypatch, tmp_path):
    config_dir = tmp_path / ".shellstat"
    config_dir.mkdir()
    config_path = config_dir / "config.json"
    config_path.write_text(json.dumps({"theme": "light", "last_file_path": "/data.csv"}))
    monkeypatch.setattr("app.config.CONFIG_DIR", config_dir)
    monkeypatch.setattr("app.config.CONFIG_PATH", config_path)
    cm = ConfigManager()
    assert cm.theme == "light"
    assert cm.last_file_path == "/data.csv"


def test_save_and_reload(monkeypatch, tmp_path):
    config_dir = tmp_path / ".shellstat"
    config_path = config_dir / "config.json"
    monkeypatch.setattr("app.config.CONFIG_DIR", config_dir)
    monkeypatch.setattr("app.config.CONFIG_PATH", config_path)
    cm = ConfigManager()
    cm.set("theme", "light")
    cm2 = ConfigManager()
    assert cm2.theme == "light"


def test_last_file_path_updates_recent(monkeypatch, tmp_path):
    config_dir = tmp_path / ".shellstat"
    monkeypatch.setattr("app.config.CONFIG_DIR", config_dir)
    monkeypatch.setattr("app.config.CONFIG_PATH", config_dir / "config.json")
    cm = ConfigManager()
    cm.last_file_path = "/data.csv"
    assert cm.last_file_path == "/data.csv"
    assert "/data.csv" in cm.recent_files


def test_recent_files_max_five(monkeypatch, tmp_path):
    config_dir = tmp_path / ".shellstat"
    monkeypatch.setattr("app.config.CONFIG_DIR", config_dir)
    monkeypatch.setattr("app.config.CONFIG_PATH", config_dir / "config.json")
    cm = ConfigManager()
    for i in range(7):
        cm.add_recent_file(f"/file_{i}.csv")
    assert len(cm.recent_files) == 5
    assert cm.recent_files[0] == "/file_6.csv"


def test_recent_files_dedup(monkeypatch, tmp_path):
    config_dir = tmp_path / ".shellstat"
    monkeypatch.setattr("app.config.CONFIG_DIR", config_dir)
    monkeypatch.setattr("app.config.CONFIG_PATH", config_dir / "config.json")
    cm = ConfigManager()
    cm.add_recent_file("/data.csv")
    cm.add_recent_file("/other.csv")
    cm.add_recent_file("/data.csv")
    assert cm.recent_files.count("/data.csv") == 1
    assert cm.recent_files[0] == "/data.csv"


def test_theme_setter_valid(monkeypatch, tmp_path):
    config_dir = tmp_path / ".shellstat"
    monkeypatch.setattr("app.config.CONFIG_DIR", config_dir)
    monkeypatch.setattr("app.config.CONFIG_PATH", config_dir / "config.json")
    cm = ConfigManager()
    cm.theme = "light"
    assert cm.theme == "light"
    cm.theme = "invalid"
    assert cm.theme == "light"


def test_corrupted_config_file(monkeypatch, tmp_path):
    config_dir = tmp_path / ".shellstat"
    config_dir.mkdir()
    config_path = config_dir / "config.json"
    config_path.write_text("{invalid json}")
    monkeypatch.setattr("app.config.CONFIG_DIR", config_dir)
    monkeypatch.setattr("app.config.CONFIG_PATH", config_path)
    cm = ConfigManager()
    assert cm.theme == "dark"


def test_list_returns_copy(monkeypatch, tmp_path):
    config_dir = tmp_path / ".shellstat"
    monkeypatch.setattr("app.config.CONFIG_DIR", config_dir)
    monkeypatch.setattr("app.config.CONFIG_PATH", config_dir / "config.json")
    cm = ConfigManager()
    data = cm.list()
    assert "theme" in data
    data["theme"] = "light"
    assert cm.theme == "dark"
