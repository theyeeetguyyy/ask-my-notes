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
