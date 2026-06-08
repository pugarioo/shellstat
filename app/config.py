import json
from pathlib import Path


CONFIG_DIR = Path.home() / ".shellstat"
CONFIG_PATH = CONFIG_DIR / "config.json"

DEFAULT_CONFIG = {
    "last_file_path": "",
    "theme": "dark",
    "recent_files": [],
}

MAX_RECENT_FILES = 5


class ConfigManager:
    def __init__(self) -> None:
        self._config = dict(DEFAULT_CONFIG)
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        self._load()

    def _load(self) -> None:
        try:
            if CONFIG_PATH.exists():
                with open(CONFIG_PATH) as f:
                    data = json.load(f)
                self._config = {**DEFAULT_CONFIG, **data}
        except (json.JSONDecodeError, OSError):
            self._config = dict(DEFAULT_CONFIG)

    def save(self) -> None:
        try:
            with open(CONFIG_PATH, "w") as f:
                json.dump(self._config, f, indent=2)
        except OSError:
            pass

    def get(self, key: str, default=None):
        return self._config.get(key, default)

    def set(self, key: str, value) -> None:
        self._config[key] = value
        self.save()

    @property
    def last_file_path(self) -> str:
        return self._config.get("last_file_path", "")

    @last_file_path.setter
    def last_file_path(self, path: str) -> None:
        self._config["last_file_path"] = path
        self.add_recent_file(path)
        self.save()

    @property
    def theme(self) -> str:
        return self._config.get("theme", "dark")

    @theme.setter
    def theme(self, value: str) -> None:
        if value in ("dark", "light"):
            self._config["theme"] = value
            self.save()

    @property
    def recent_files(self) -> list[str]:
        return list(self._config.get("recent_files", []))

    def add_recent_file(self, path: str) -> None:
        files = self._config.get("recent_files", [])
        if path in files:
            files.remove(path)
        files.insert(0, path)
        self._config["recent_files"] = files[:MAX_RECENT_FILES]
        self.save()

    def list(self) -> dict:
        return dict(self._config)
