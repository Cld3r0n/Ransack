"""Configuración de Ransack: motor por defecto, wordlist, hilos y timeout."""
import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path

CONFIG_DIR = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "ransack"
CONFIG_FILE = CONFIG_DIR / "config.json"

# Wordlist que viene instalada por defecto en Kali con seclists/dirb
DEFAULT_WORDLIST = "/usr/share/wordlists/dirb/common.txt"

DEFAULTS = {
    "engine": "ffuf",          # ffuf | gobuster (solo para el modo Rutas)
    "wordlist": DEFAULT_WORDLIST,
    "threads": 40,
    "timeout": 180,             # segundos máximo por escaneo
    "theme_accent": "crimson",
}


@dataclass
class RansackConfig:
    engine: str = DEFAULTS["engine"]
    wordlist: str = DEFAULTS["wordlist"]
    threads: int = DEFAULTS["threads"]
    timeout: int = DEFAULTS["timeout"]
    theme_accent: str = DEFAULTS["theme_accent"]

    @classmethod
    def load(cls) -> "RansackConfig":
        if not CONFIG_FILE.exists():
            return cls()
        data = json.loads(CONFIG_FILE.read_text())
        return cls(**{**DEFAULTS, **data})

    def save(self) -> None:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text(json.dumps(asdict(self), indent=2))
