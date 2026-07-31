"""Narrow search results down by tag or by how recently a note changed."""
from typing import Iterable, List, Sequence, Tuple

from .chunker import Chunk

Result = Tuple[float, Chunk]


def normalize_tags(tags: Iterable[str]) -> List[str]:
    return [t.strip().lstrip("#").lower() for t in tags if t.strip()]


def filter_by_tags(results: List[Result], tags: Sequence[str]) -> List[Result]:
    """Keep chunks that have at least one of `tags` (case-insensitive)."""
    wanted = set(normalize_tags(tags))
    if not wanted:
        return results
    return [(s, c) for s, c in results if wanted & set(c.tags)]


_UNITS = {"h": 3600, "d": 86400, "w": 7 * 86400}


def parse_since(text: str, now: float = None) -> float:
    """Turn "12h", "7d", "2w" or "2024-03-01" into a unix timestamp."""
    import re
    import time
    from datetime import datetime
    now = time.time() if now is None else now
    text = text.strip().lower()
    m = re.fullmatch(r"(\d+)([hdw])", text)
    if m:
        return now - int(m.group(1)) * _UNITS[m.group(2)]
    try:
        return datetime.strptime(text, "%Y-%m-%d").timestamp()
    except ValueError:
        raise ValueError(f"cannot read {text!r}, use 7d, 12h, 2w or YYYY-MM-DD") from None


def filter_since(results: List[Result], cutoff: float, mtimes) -> List[Result]:
    """Keep chunks whose note was modified at or after `cutoff`.

    `mtimes` maps document path -> mtime; unknown paths are dropped.
    """
    return [(s, c) for s, c in results if mtimes.get(c.source, 0) >= cutoff]
