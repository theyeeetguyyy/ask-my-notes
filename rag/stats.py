"""Numbers about a built index."""


def index_stats(index) -> dict:
    chunks = index.chunks
    words = [len(c.text.split()) for c in chunks]
    return {
        "files": len({c.source for c in chunks}),
        "chunks": len(chunks),
        "avg_words_per_chunk": round(sum(words) / len(words), 1) if words else 0,
        "max_words_per_chunk": max(words, default=0),
    }
