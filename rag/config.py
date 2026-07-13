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


def _folders(value: Any) -> List[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return [str(v) for v in value]
    return []


def resolve(config: Dict[str, Any], env=None) -> Dict[str, Any]:
    """Merge defaults < ask.toml < environment into one settings dict.

    Recognised keys: notes (str or list), retriever, k, memory, stopwords.
    Environment: ASK_NOTES (os.pathsep separated), ASK_RETRIEVER, ASK_K.
    """
    env = os.environ if env is None else env
    settings: Dict[str, Any] = {
        "notes": _folders(config.get("notes")) or ["notes"],
        "retriever": config.get("retriever"),
        "k": config.get("k", 4),
        "memory": config.get("memory", 3),
        "stopwords": config.get("stopwords"),
    }
    if env.get("ASK_NOTES"):
        settings["notes"] = [p for p in env["ASK_NOTES"].split(os.pathsep) if p]
    if env.get("ASK_RETRIEVER"):
        settings["retriever"] = env["ASK_RETRIEVER"]
    if env.get("ASK_K"):
        try:
            settings["k"] = int(env["ASK_K"])
        except ValueError:
            pass
    if not isinstance(settings["k"], int) or settings["k"] < 1:
        settings["k"] = 4  # ignore nonsense from the file
    settings["notes"] = [os.path.expanduser(p) for p in settings["notes"]]
    return settings
