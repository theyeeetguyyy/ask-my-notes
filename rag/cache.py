"""Cache the built index on disk, keyed by note file mtimes."""
import json
import os
from typing import Dict, Optional

from .text import stopword_signature
from .retrievers import DEFAULT_RETRIEVER, retriever_from_dict
from .loader import EXTENSIONS

CACHE_FILE = ".index_cache.json"
CACHE_VERSION = 2  # bump when tokenizing/chunking changes


def fingerprint(folder: str) -> Dict[str, float]:
    """Map relative path -> mtime for every note file."""
    stamps = {}
    for root, _, files in os.walk(folder):
        for name in files:
            if name.lower().endswith(EXTENSIONS):
                path = os.path.join(root, name)
                stamps[os.path.relpath(path, folder)] = os.path.getmtime(path)
    return stamps


def load_cached(folder: str, retriever: str = DEFAULT_RETRIEVER,
                cache_path: str = CACHE_FILE):
    """Return a cached Index if it still matches the notes, else None."""
    try:
        with open(cache_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return None
    if data.get("version") != CACHE_VERSION:
        return None
    if data.get("stopwords") != stopword_signature():
        return None
    if data.get("files") != fingerprint(folder):
        return None
    if data.get("retriever", DEFAULT_RETRIEVER) != retriever:
        return None
    try:
        return retriever_from_dict(retriever, data["index"])
    except (KeyError, TypeError):
        return None


def save_cache(folder: str, index, retriever: str = DEFAULT_RETRIEVER,
               cache_path: str = CACHE_FILE) -> None:
    data = {
        "version": CACHE_VERSION,
        "stopwords": stopword_signature(),
        "files": fingerprint(folder),
        "retriever": retriever,
        "index": index.to_dict(),
    }
    try:
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(data, f)
    except OSError:
        pass  # caching is only an optimisation
