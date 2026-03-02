"""Build the system prompt and the context block sent to the model."""

SYSTEM = (
    "You answer questions about the user's personal notes. "
    "Use ONLY the numbered context passages provided. "
    "Cite the passages you use with their numbers, like [1] or [2][3]. "
    "If the context does not contain the answer, say you could not find it "
    "in the notes instead of guessing."
)


def build_user_prompt(question, results):
    """results is a list of (score, chunk) from Index.search."""
    parts = []
    for n, (_, chunk) in enumerate(results, start=1):
        parts.append(f"[{n}] (source: {chunk['source']})\n{chunk['text']}")
    context = "\n\n".join(parts)
    return f"Context:\n\n{context}\n\nQuestion: {question}"
