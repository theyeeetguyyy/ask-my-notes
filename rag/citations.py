"""Check that an answer only cites sources that exist."""
import re
from typing import List

_CITE = re.compile(r"\[(\d+(?:\s*[,-]\s*\d+)*)\]")


def cited_numbers(answer: str) -> List[int]:
    """Citation numbers in order of first appearance, e.g. [2][1] -> [2, 1]."""
    seen = []
    for m in _CITE.finditer(answer):
        for n in _expand(m.group(1)):
            if n not in seen:
                seen.append(n)
    return seen


def _expand(group: str) -> List[int]:
    """"1, 3" -> [1, 3], "2-4" -> [2, 3, 4]."""
    nums: List[int] = []
    for part in group.split(","):
        if "-" in part:
            lo, hi = (int(x) for x in part.split("-"))
            nums.extend(range(lo, min(hi, lo + 50) + 1))
        else:
            nums.append(int(part))
    return nums


def invalid_citations(answer: str, num_sources: int) -> List[int]:
    """Numbers cited in the answer that are not in 1..num_sources."""
    return [n for n in cited_numbers(answer) if n < 1 or n > num_sources]
