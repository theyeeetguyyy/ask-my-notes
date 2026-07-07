"""Cache model answers on disk so repeated questions are free."""
import hashlib
import json
from typing import Dict, Optional

from .fsutil import write_json_atomic

ANSWER_CACHE_FILE = ".answer_cache.json"
MAX_ENTRIES = 200


def answer_key(question: str, context: str, model: str = "") -> str:
    h = hashlib.sha256()
    h.update(model.encode("utf-8"))
    h.update(b"\0")
    h.update(question.encode("utf-8"))
    h.update(b"\0")
    h.update(context.encode("utf-8"))
    return h.hexdigest()


def _read(path: str) -> Dict[str, str]:
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def get_answer(key: str, path: str = ANSWER_CACHE_FILE) -> Optional[str]:
    return _read(path).get(key)


def put_answer(key: str, answer: str, path: str = ANSWER_CACHE_FILE) -> None:
    data = _read(path)
    data.pop(key, None)
    data[key] = answer
    while len(data) > MAX_ENTRIES:
        data.pop(next(iter(data)))  # dicts keep insertion order: drop oldest
    try:
        write_json_atomic(path, data)
    except OSError:
        pass
