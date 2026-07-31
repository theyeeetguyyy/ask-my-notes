"""Maximal marginal relevance: pick results that are relevant but not
near-duplicates of each other."""
from typing import List, Set, Tuple

from .chunker import Chunk
from .text import tokenize

Result = Tuple[float, Chunk]


def jaccard(a: Set[str], b: Set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def mmr_rerank(results: List[Result], k: int, lam: float = 0.7) -> List[Result]:
    """Greedy MMR over `results` (best first). lam=1 keeps the original order,
    lower values trade relevance for variety."""
    if not results:
        return []
    top = results[0][0] or 1.0
    rel = [score / top for score, _ in results]
    tokens = [set(tokenize(c.text)) for _, c in results]
    chosen: List[int] = []
    remaining = list(range(len(results)))
    while remaining and len(chosen) < k:
        def value(i: int) -> float:
            redundancy = max((jaccard(tokens[i], tokens[j]) for j in chosen), default=0.0)
            return lam * rel[i] - (1 - lam) * redundancy
        best = max(remaining, key=value)
        chosen.append(best)
        remaining.remove(best)
    return [results[i] for i in chosen]
