"""Keep the context sent to the model under a rough token budget."""
from dataclasses import replace
from typing import List, Tuple

from .chunker import Chunk

Result = Tuple[float, Chunk]
CHARS_PER_TOKEN = 4  # rough rule of thumb for English, no tokenizer available


def estimate_tokens(text: str) -> int:
    return -(-len(text) // CHARS_PER_TOKEN)  # ceil


def trim_to_budget(results: List[Result], max_tokens: int) -> List[Result]:
    """Drop the lowest ranked results that do not fit in `max_tokens`.

    The best result is always kept; if it alone is over budget its text is
    cut on a word boundary.
    """
    kept: List[Result] = []
    used = 0
    for score, chunk in results:
        cost = estimate_tokens(chunk.text)
        if used + cost > max_tokens:
            if not kept:
                words = chunk.text[: max_tokens * CHARS_PER_TOKEN].rsplit(" ", 1)[0]
                kept.append((score, replace(chunk, text=words + " ...")))
            break
        kept.append((score, chunk))
        used += cost
    return kept
