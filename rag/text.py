"""Tokenizing helpers."""
import re
from typing import List

STOPWORDS = frozenset("""
a an and are as at be but by for from has have how i if in into is it its
me my of on or so that the their then there these they this to was we were
what when where which who why will with you your do does did can should
""".split())

_WORD = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")


def tokenize(text: str) -> List[str]:
    """Lowercase, pull out words, drop stopwords."""
    return [t for t in _WORD.findall(text.lower()) if t not in STOPWORDS]
