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


def split_frontmatter(text: str) -> Tuple[Dict[str, Union[str, List[str]]], str]:
    """Return (meta, body). Without a header, meta is empty and body is text."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != FENCE:
        return {}, text
    for end in range(1, len(lines)):
        if lines[end].strip() == FENCE:
            meta = {}
            for line in lines[1:end]:
                if ":" in line:
                    key, value = line.split(":", 1)
                    meta[key.strip().lower()] = _parse_value(value)
            return meta, "\n".join(lines[end + 1:])
    return {}, text
