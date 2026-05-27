"""Per-file chunk cache so an edit only re-chunks the file that changed."""
import json
from dataclasses import asdict
from typing import Dict, List

from .chunker import Chunk

CHUNK_CACHE_FILE = ".chunk_cache.json"
CHUNK_CACHE_VERSION = 1

# TODO: store the chunk size/overlap too, otherwise changing them goes unnoticed


def read_entries(path: str = CHUNK_CACHE_FILE) -> Dict[str, dict]:
    """Return {doc path: {"mtime": float, "chunks": [dict, ...]}}."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict) or data.get("version") != CHUNK_CACHE_VERSION:
        return {}
    files = data.get("files")
    return files if isinstance(files, dict) else {}


def write_entries(entries: Dict[str, dict], path: str = CHUNK_CACHE_FILE) -> None:
    data = {"version": CHUNK_CACHE_VERSION, "files": entries}
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f)
    except OSError:
        pass  # only an optimisation
