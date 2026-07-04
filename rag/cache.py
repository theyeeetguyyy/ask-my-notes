"""Cache the built index on disk, keyed by note file mtimes."""
import json
import os
from typing import Dict, List, Optional, Sequence, Union

from .text import stopword_signature
from .retrievers import DEFAULT_RETRIEVER, retriever_from_dict
from .loader import note_paths

CACHE_FILE = ".index_cache.json"
CACHE_VERSION = 3  # bump when tokenizing/chunking changes


def as_folders(folders: Union[str, Sequence[str]]) -> List[str]:
    return [folders] if isinstance(folders, str) else list(folders)


def fingerprint(folders: Union[str, Sequence[str]]) -> Dict[str, float]:
    """Map document path -> mtime for every note file."""
    return {key: os.path.getmtime(path)
            for key, path in note_paths(as_folders(folders)).items()}


def load_cached(folder: Union[str, Sequence[str]], retriever: str = DEFAULT_RETRIEVER,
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


def save_cache(folder: Union[str, Sequence[str]], index, retriever: str = DEFAULT_RETRIEVER,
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


def clear_caches(extra_paths=()) -> list:
    """Delete the index, chunk and answer caches; return the files removed."""
    from .answers import ANSWER_CACHE_FILE
    from .chunkcache import CHUNK_CACHE_FILE
    removed = []
    for path in (CACHE_FILE, CHUNK_CACHE_FILE, ANSWER_CACHE_FILE, *extra_paths):
        try:
            os.remove(path)
        except FileNotFoundError:
            continue
        removed.append(path)
    return removed
