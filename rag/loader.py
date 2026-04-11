"""Find and read note files."""
import os
from dataclasses import dataclass
from typing import Iterator, List

from .htmltext import html_to_text

EXTENSIONS = (".md", ".txt", ".html", ".htm")
HTML_EXTENSIONS = (".html", ".htm")


@dataclass
class Document:
    path: str
    text: str


def iter_note_files(folder: str) -> Iterator[str]:
    """Yield the path of every note file under `folder`, in a stable order."""
    for root, dirs, files in os.walk(folder):
        dirs.sort()
        for name in sorted(files):
            if name.lower().endswith(EXTENSIONS):
                yield os.path.join(root, name)


def load_documents(folder: str) -> List[Document]:
    """Read every note under `folder` into a Document (empty notes skipped)."""
    docs = []
    for path in iter_note_files(folder):
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        if path.lower().endswith(HTML_EXTENSIONS):
            text = html_to_text(text)
        if text.strip():
            docs.append(Document(os.path.relpath(path, folder), text))
    return docs
