"""TF-IDF index with sparse vectors stored as dicts."""
import math
from collections import Counter

from .text import tokenize


class Index:
    def __init__(self, chunks):
        self.chunks = chunks
        self.idf = {}
        self.vectors = []
        self._build()

    def _build(self):
        token_lists = [tokenize(c["text"]) for c in self.chunks]
        n = len(token_lists)
        df = Counter()
        for tokens in token_lists:
            df.update(set(tokens))
        # smoothed idf, always positive
        self.idf = {t: math.log((1 + n) / (1 + d)) + 1 for t, d in df.items()}
        self.vectors = [self._vectorize(tokens) for tokens in token_lists]

    def _vectorize(self, tokens):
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
