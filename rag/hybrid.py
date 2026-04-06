"""Hybrid retrieval: reciprocal rank fusion of tf-idf and BM25."""
from dataclasses import asdict
from typing import Dict, List, Tuple

from .bm25 import BM25Index
from .chunker import Chunk
from .index import Index

RRF_K = 60  # damping constant from the original RRF paper


def reciprocal_rank_fusion(rankings: List[List[int]], k: int = RRF_K) -> Dict[int, float]:
    """Each ranking is a list of chunk positions, best first."""
    fused: Dict[int, float] = {}
    for ranking in rankings:
        for rank, pos in enumerate(ranking, start=1):
            fused[pos] = fused.get(pos, 0.0) + 1.0 / (k + rank)
    return fused


class HybridIndex:
    def __init__(self, chunks: List[Chunk]):
        self.chunks = chunks
        self.tfidf = Index(chunks)
        self.bm25 = BM25Index(chunks)
        self._pos = {id(c): i for i, c in enumerate(chunks)}

    def search(self, query: str, k: int = 4) -> List[Tuple[float, Chunk]]:
        pool = max(k * 3, 10)
        rankings = []
        for retriever in (self.tfidf, self.bm25):
            hits = retriever.search(query, k=pool)
            rankings.append([self._pos[id(chunk)] for _, chunk in hits])
        fused = reciprocal_rank_fusion(rankings)
        best = sorted(fused.items(), key=lambda kv: kv[1], reverse=True)[:k]
        return [(score, self.chunks[pos]) for pos, score in best]

    def to_dict(self) -> dict:
        return {"chunks": [asdict(c) for c in self.chunks]}

    @classmethod
    def from_dict(cls, data: dict) -> "HybridIndex":
        return cls([Chunk(**c) for c in data["chunks"]])
