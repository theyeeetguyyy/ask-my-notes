"""Split documents into overlapping word chunks."""
from dataclasses import dataclass
from typing import List


@dataclass
class Chunk:
    source: str
    id: int
    text: str


def chunk_text(text: str, size: int = 120, overlap: int = 30) -> List[str]:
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


def _join(words: List[str]) -> str:
    return " ".join(words)


def chunk_documents(docs, size: int = 120, overlap: int = 30) -> List[Chunk]:
    """Turn Documents into Chunks."""
    out = []
    for doc in docs:
        for i, piece in enumerate(chunk_text(doc.text, size, overlap)):
            out.append(Chunk(doc.path, i, piece))
    return out
