"""Cache the built index on disk, keyed by note file mtimes."""
import json
import os
from typing import Dict, List, Optional, Sequence, Union

from .text import stopword_signature
from .retrievers import DEFAULT_RETRIEVER, retriever_from_dict
from .loader import folder_label, iter_note_files

CACHE_FILE = ".index_cache.json"
CACHE_VERSION = 2  # bump when tokenizing/chunking changes


def as_folders(folders: Union[str, Sequence[str]]) -> List[str]:
    return [folders] if isinstance(folders, str) else list(folders)


def fingerprint(folders: Union[str, Sequence[str]]) -> Dict[str, float]:
    """Map relative path -> mtime for every note file.

    With several folders the keys get the folder name prefix, like the
    document paths do.
    """
    folders = as_folders(folders)
    stamps = {}
    for folder in folders:
        prefix = folder_label(folder) + "/" if len(folders) > 1 else ""
        for path in iter_note_files(folder):
            stamps[prefix + os.path.relpath(path, folder).replace(os.sep, "/")] = os.path.getmtime(path)
    return stamps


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
