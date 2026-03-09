"""Cache the built index on disk, keyed by note file mtimes."""
import json
import os
from typing import Dict, Optional

from .index import Index
from .loader import EXTENSIONS

CACHE_FILE = ".index_cache.json"


def fingerprint(folder: str) -> Dict[str, float]:
    """Map relative path -> mtime for every note file."""
    stamps = {}
    for root, _, files in os.walk(folder):
        for name in files:
            if name.lower().endswith(EXTENSIONS):
                path = os.path.join(root, name)
                stamps[os.path.relpath(path, folder)] = os.path.getmtime(path)
    return stamps


def load_cached(folder: str, cache_path: str = CACHE_FILE) -> Optional[Index]:
    """Return a cached Index if it still matches the notes, else None."""
    try:
        with open(cache_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return None
    if data.get("files") != fingerprint(folder):
        return None
    return Index.from_dict(data["index"])


def save_cache(folder: str, index: Index, cache_path: str = CACHE_FILE) -> None:
    data = {"files": fingerprint(folder), "index": index.to_dict()}
    try:
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(data, f)
    except OSError:
        pass  # caching is only an optimisation
