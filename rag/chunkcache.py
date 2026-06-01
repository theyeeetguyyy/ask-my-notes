"""Per-file chunk cache so an edit only re-chunks the file that changed."""
import json
import os
from dataclasses import asdict
from typing import Dict, List

from .chunker import Chunk, chunk_documents
from .loader import note_paths, read_document

CHUNK_CACHE_FILE = ".chunk_cache.json"
CHUNK_CACHE_VERSION = 1
SIZE, OVERLAP = 120, 30  # same defaults as chunk_documents


def read_entries(path: str = CHUNK_CACHE_FILE, params=None) -> Dict[str, dict]:
    """Return {doc path: {"mtime": float, "chunks": [dict, ...]}}."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict) or data.get("version") != CHUNK_CACHE_VERSION:
        return {}
    if data.get("params") != list(params or (SIZE, OVERLAP)):
        return {}
    files = data.get("files")
    return files if isinstance(files, dict) else {}


def write_entries(entries: Dict[str, dict], path: str = CHUNK_CACHE_FILE,
                  params=None) -> None:
    data = {"version": CHUNK_CACHE_VERSION, "params": list(params or (SIZE, OVERLAP)),
            "files": entries}
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f)
    except OSError:
        pass  # only an optimisation


def chunks_for(folders, cache_path: str = CHUNK_CACHE_FILE):
    """Chunk every note, reusing cached chunks for files whose mtime is unchanged.

    Returns (chunks, reused, rechunked) where the last two are file counts.
    """
    old = read_entries(cache_path)
    entries: Dict[str, dict] = {}
    chunks: List[Chunk] = []
    reused = rechunked = 0
    for key, path in note_paths(list(folders)).items():
        mtime = os.path.getmtime(path)
        hit = old.get(key)
        if hit and hit.get("mtime") == mtime:
            file_chunks = [Chunk(**c) for c in hit["chunks"]]
            reused += 1
        else:
            doc = read_document(path, key)
            file_chunks = chunk_documents([doc]) if doc else []
            rechunked += 1
        entries[key] = {"mtime": mtime, "chunks": [asdict(c) for c in file_chunks]}
        chunks.extend(file_chunks)
    write_entries(entries, cache_path)
    return chunks, reused, rechunked
