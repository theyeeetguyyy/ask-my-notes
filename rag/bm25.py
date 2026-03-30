"""Okapi BM25 retriever."""
import math
from collections import Counter
from dataclasses import asdict
from typing import Dict, List, Tuple

from .chunker import Chunk
from .text import tokenize


class BM25Index:
    def __init__(self, chunks: List[Chunk], k1: float = 1.5, b: float = 0.75):
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self.term_freqs: List[Dict[str, int]] = []
        self.doc_lens: List[int] = []
        self.idf: Dict[str, float] = {}
        self.avg_len = 0.0
        self._build()

    def _build(self) -> None:
        df = Counter()
        for c in self.chunks:
            tokens = tokenize(c.heading + " " + c.text)
            self.term_freqs.append(dict(Counter(tokens)))
            self.doc_lens.append(len(tokens))
            df.update(set(tokens))
        n = len(self.chunks)
        self.avg_len = sum(self.doc_lens) / n if n else 0.0
        for term, d in df.items():
            self.idf[term] = math.log(1 + (n - d + 0.5) / (d + 0.5))

    def score(self, query_terms: List[str], i: int) -> float:
        tf = self.term_freqs[i]
        norm = 1 - self.b + self.b * self.doc_lens[i] / (self.avg_len or 1.0)
        total = 0.0
        for term in query_terms:
            f = tf.get(term)
            if not f:
                continue
            total += self.idf[term] * f * (self.k1 + 1) / (f + self.k1 * norm)
        return total

    def search(self, query: str, k: int = 4,
               min_score: float = 0.0) -> List[Tuple[float, Chunk]]:
        """Return up to k (score, chunk) pairs, best first."""
        terms = tokenize(query)
        if not terms:
            return []
        scored = []
        for i, chunk in enumerate(self.chunks):
            s = self.score(terms, i)
            if s > min_score:
                scored.append((s, chunk))
        scored.sort(key=lambda s: s[0], reverse=True)
        return scored[:k]

    def to_dict(self) -> dict:
        return {"chunks": [asdict(c) for c in self.chunks], "k1": self.k1, "b": self.b}

    @classmethod
    def from_dict(cls, data: dict) -> "BM25Index":
        chunks = [Chunk(**c) for c in data["chunks"]]
        return cls(chunks, data.get("k1", 1.5), data.get("b", 0.75))
