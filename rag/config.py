"""Settings from ask.toml, with environment variable overrides."""
import os
from typing import Any, Dict, List

try:
    import tomllib  # Python 3.11+
except ImportError:  # pragma: no cover
    tomllib = None

CONFIG_FILE = "ask.toml"


def load_config(path: str = CONFIG_FILE) -> Dict[str, Any]:
    """Return the parsed toml file, or {} when it is missing."""
    if tomllib is None:
        return {}
    try:
        with open(path, "rb") as f:
            return tomllib.load(f)
    except FileNotFoundError:
        return {}
