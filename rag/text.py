"""Tokenizing helpers."""
import hashlib
import re
from typing import Iterable, List

from .stemmer import stem

STOPWORDS = frozenset("""
a an and are as at be but by for from has have how i if in into is it its
me my of on or so that the their then there these they this to was we were
what when where which who why will with you your do does did can should
""".split())

_active = STOPWORDS

_WORD = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")


def read_stopword_file(path: str) -> List[str]:
    """One word per line (or several per line); '#' starts a comment."""
    words = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            words.extend(line.split("#", 1)[0].lower().split())
    return words


def set_stopwords(extra: Iterable[str] = (), replace: bool = False) -> None:
    """Add to (or with replace=True, swap out) the default stopword list."""
    global _active
    base = frozenset() if replace else STOPWORDS
    _active = base | frozenset(w.lower() for w in extra)


def stopword_signature() -> str:
    """Stable string describing the active list, used to invalidate caches."""
    if _active == STOPWORDS:
        return "default"
    return hashlib.md5(" ".join(sorted(_active)).encode("utf-8")).hexdigest()[:8]


def tokenize(text: str, use_stem: bool = True) -> List[str]:
    """Lowercase, pull out words, drop stopwords, stem what is left."""
    tokens = [t for t in _WORD.findall(text.lower()) if t not in _active]
    if use_stem:
        tokens = [stem(t) for t in tokens]
    return tokens
