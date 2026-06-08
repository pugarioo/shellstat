import json
from pathlib import Path


CONFIG_DIR = Path.home() / ".shellstat"
CONFIG_PATH = CONFIG_DIR / "config.json"


class ConfigManager:
    def __init__(self) -> None:
        ...
