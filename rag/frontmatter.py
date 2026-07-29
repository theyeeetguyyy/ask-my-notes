"""Read a small YAML-ish header (key: value lines between --- fences)."""
from typing import Dict, List, Tuple, Union

FENCE = "---"


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _parse_value(value: str):
    """Plain string, or a list for [a, b] style values."""
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        items = [_unquote(v.strip()) for v in value[1:-1].split(",")]
        return [v for v in items if v]
    return _unquote(value)


def tags_of(meta: dict) -> List[str]:
    """Lowercased tags from a `tags:` (or `tag:`) key; a plain string is
    split on commas."""
    raw = meta.get("tags", meta.get("tag", []))
    if isinstance(raw, str):
        raw = raw.split(",")
    return [t.strip().lstrip("#").lower() for t in raw if t.strip()]


def split_frontmatter(text: str) -> Tuple[Dict[str, Union[str, List[str]]], str]:
    """Return (meta, body). Without a header, meta is empty and body is text.

    Supports `key: value`, `key: [a, b]` and block lists:

        tags:
          - a
          - b
    """
    lines = text.lstrip("﻿").split("\n")
    if not lines or lines[0].strip() != FENCE:
        return {}, text
    for end in range(1, len(lines)):
        if lines[end].strip() == FENCE:
            return _parse_block(lines[1:end]), "\n".join(lines[end + 1:])
    return {}, text


def _parse_block(lines: List[str]) -> Dict[str, Union[str, List[str]]]:
    meta: Dict[str, Union[str, List[str]]] = {}
    current = None
    for raw in lines:
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        stripped = line.strip()
        if stripped.startswith("- ") and current is not None:
            existing = meta[current]
            if not isinstance(existing, list):
                existing = meta[current] = [existing] if existing else []
            existing.append(_unquote(stripped[2:].strip()))
        elif ":" in line:
            key, value = line.split(":", 1)
            current = key.strip().lower()
            meta[current] = _parse_value(value)
    return meta
