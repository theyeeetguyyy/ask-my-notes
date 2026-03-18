"""TF-IDF index with sparse vectors stored as dicts."""
import math
from collections import Counter
from dataclasses import asdict
from typing import Dict, List, Optional, Tuple

from .chunker import Chunk
from .text import tokenize

Vector = Dict[str, float]


MIN_SCORE = 0.05  # ignore chunks that only share a stray word with the query


class Index:
    def __init__(self, chunks: List[Chunk], idf: Optional[Dict[str, float]] = None,
                 vectors: Optional[List[Vector]] = None):
        self.chunks = chunks
        self.idf = idf or {}
        self.vectors = vectors or []
        if not self.vectors:
            self._build()

    def to_dict(self) -> dict:
        return {"chunks": [asdict(c) for c in self.chunks], "idf": self.idf, "vectors": self.vectors}

    @classmethod
    def from_dict(cls, data: dict) -> "Index":
        chunks = [Chunk(**c) for c in data["chunks"]]
        return cls(chunks, data["idf"], data["vectors"])

    def _build(self) -> None:
        token_lists = [tokenize(c.heading + " " + c.text) for c in self.chunks]
        n = len(token_lists)
        df = Counter()
        for tokens in token_lists:
            df.update(set(tokens))
        # smoothed idf, always positive
        self.idf = {t: math.log((1 + n) / (1 + d)) + 1 for t, d in df.items()}
        self.vectors = [self._vectorize(tokens) for tokens in token_lists]

    def _vectorize(self, tokens: List[str]) -> Vector:
        """Return an L2-normalised tf-idf dict for a token list."""
        tf = Counter(tokens)
        vec = {}
        for term, count in tf.items():
            if term in self.idf:
                vec[term] = (1 + math.log(count)) * self.idf[term]
        norm = math.sqrt(sum(v * v for v in vec.values()))
        if norm:
            vec = {t: v / norm for t, v in vec.items()}
        return vec

    def search(self, query: str, k: int = 4,
               min_score: float = MIN_SCORE) -> List[Tuple[float, Chunk]]:
        """Return up to k (score, chunk) pairs, best first."""
        if not query.strip():
            return []
        qvec = self._vectorize(tokenize(query))
        scored = []
        for vec, chunk in zip(self.vectors, self.chunks):
            score = cosine(qvec, vec)
            if score >= min_score:
                scored.append((score, chunk))
        scored.sort(key=lambda s: s[0], reverse=True)
        return scored[:k]


def cosine(a: Vector, b: Vector) -> float:
    """Dot product of two sparse vectors (already normalised)."""
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b.get(t, 0.0) for t, v in a.items())
