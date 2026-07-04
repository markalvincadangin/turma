import json
import os
from pathlib import Path

CONFIG_FILE = Path.home() / ".turma" / "config.json"

def get_config() -> dict:
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_config(config: dict):
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=4)

def get_api_key() -> str | None:
    # First check env var for CI/CD or temporary overrides
    key = os.getenv("OPENROUTER_API_KEY")
    if key:
        return key
    
    # Fallback to config file
    config = get_config()
    return config.get("OPENROUTER_API_KEY")
