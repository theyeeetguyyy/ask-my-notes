"""Pick a retriever by name."""
from typing import List

from .bm25 import BM25Index
from .chunker import Chunk
from .hybrid import HybridIndex
from .index import Index

RETRIEVERS = {"tfidf": Index, "bm25": BM25Index, "hybrid": HybridIndex}
DEFAULT_RETRIEVER = "tfidf"


def build_retriever(name: str, chunks: List[Chunk]):
    try:
        cls = RETRIEVERS[name]
    except KeyError:
        raise ValueError(
            f"unknown retriever {name!r} (choose from {', '.join(RETRIEVERS)})"
        ) from None
    return cls(chunks)


def retriever_from_dict(name: str, data: dict):
    return RETRIEVERS[name].from_dict(data)
