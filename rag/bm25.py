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
