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


def tag_counts(index) -> dict:
    """tag -> number of notes (not chunks) carrying it, most common first."""
    seen = {}
    for c in index.chunks:
        for tag in c.tags:
            seen.setdefault(tag, set()).add(c.source)
    ordered = sorted(seen.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    return {tag: len(files) for tag, files in ordered}
