"""Build the system prompt and the context block sent to the model."""
from typing import List, Tuple

from .chunker import Chunk

SYSTEM = (
    "You answer questions about the user's personal notes. "
    "Use ONLY the numbered context passages provided. "
    "Cite the passages you use with their numbers, like [1] or [2][3]. "
    "If the context does not contain the answer, say you could not find it "
    "in the notes instead of guessing."
)


def build_user_prompt(question: str, results: List[Tuple[float, Chunk]]) -> str:
    """results is a list of (score, chunk) from Index.search."""
    parts = []
    for n, (_, chunk) in enumerate(results, start=1):
        label = chunk.source
        if chunk.heading:
            label += f" > {chunk.heading}"
        parts.append(f"[{n}] (source: {label})\n{chunk.text}")
    context = "\n\n".join(parts)
    return f"Context:\n\n{context}\n\nQuestion: {question}"
