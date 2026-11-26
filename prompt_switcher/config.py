"""Configuration for prompt-switcher: endpoints, models, and storage paths."""
from __future__ import annotations

import json
import os
from pathlib import Path

ENV_HOME = "PROMPT_SWITCHER_HOME"
ENV_ENDPOINT = "PROMPT_SWITCHER_ENDPOINT"
ENV_MODEL = "PROMPT_SWITCHER_MODEL"

DEFAULT_ENDPOINT = "http://localhost:11434/v1"
DEFAULT_MODEL = "llama3.2"
CONFIG_NAME = "config.json"


def home_dir() -> Path:
    """Return the prompt-switcher data directory, honoring PROMPT_SWITCHER_HOME."""
    return Path(os.environ.get(ENV_HOME, Path.home() / ".prompt-switcher"))


def config_path() -> Path:
    return home_dir() / CONFIG_NAME


def prompts_dir() -> Path:
    return home_dir() / "prompts"


def load_config() -> dict:
    """Load config from disk, falling back to defaults and environment overrides."""
    config: dict = {}
    path = config_path()
    if path.exists():
        try:
            config = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            config = {}
    if not isinstance(config, dict):
        config = {}
    config.setdefault("endpoint", os.environ.get(ENV_ENDPOINT, DEFAULT_ENDPOINT))
    config.setdefault("model", os.environ.get(ENV_MODEL, DEFAULT_MODEL))
    return config


def save_config(config: dict) -> None:
    """Persist config to disk, creating the data directory as needed."""
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")


def get_endpoint() -> str:
    return load_config()["endpoint"]


def get_model() -> str:
    return load_config()["model"]


def set_endpoint(endpoint: str) -> None:
    config = load_config()
    config["endpoint"] = endpoint
    save_config(config)


def set_model(model: str) -> None:
    config = load_config()
    config["model"] = model
    save_config(config)
