"""Split documents into overlapping word chunks."""


def chunk_text(text, size=120, overlap=30):
    """Split text into chunks of roughly `size` words.

    Paragraphs are kept together when they fit; a paragraph longer than
    `size` is cut by words. Each new chunk starts with the last `overlap`
    words of the previous one.
    """
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")

    words = []
    for para in text.split("\n\n"):
        words.extend(para.split())
        if words:
            words.append("\n\n")  # paragraph marker, stripped below
    chunks = []
    current = []
    count = 0
    for w in words:
        if w == "\n\n":
            # close the chunk at a paragraph break once it is big enough
            if count >= size * 0.7:
                chunks.append(_join(current))
                current = current[-overlap:]
                count = len(current)
            continue
        current.append(w)
        count += 1
        if count >= size:
            chunks.append(_join(current))
            current = current[-overlap:]
            count = len(current)
    if count > overlap or (current and not chunks):
        chunks.append(_join(current))
    return chunks


def _join(words):
    return " ".join(words)


def chunk_documents(docs, size=120, overlap=30):
    """Turn documents into chunk dicts: {"source", "id", "text"}."""
    out = []
    for doc in docs:
        for i, piece in enumerate(chunk_text(doc["text"], size, overlap)):
            out.append({"source": doc["path"], "id": i, "text": piece})
    return out
