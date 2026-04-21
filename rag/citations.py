"""Check that an answer only cites sources that exist."""
import re
from typing import List

_CITE = re.compile(r"\[(\d+)\]")


def cited_numbers(answer: str) -> List[int]:
    """Citation numbers in order of first appearance, e.g. [2][1] -> [2, 1]."""
    seen = []
    for m in _CITE.finditer(answer):
        n = int(m.group(1))
        if n not in seen:
            seen.append(n)
    return seen


def invalid_citations(answer: str, num_sources: int) -> List[int]:
    """Numbers cited in the answer that are not in 1..num_sources."""
    return [n for n in cited_numbers(answer) if n < 1 or n > num_sources]
