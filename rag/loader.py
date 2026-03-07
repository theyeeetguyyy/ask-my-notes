"""Find and read note files."""
import os
from dataclasses import dataclass
from typing import List

EXTENSIONS = (".md", ".txt")


@dataclass
class Document:
    path: str
    text: str


def load_documents(folder: str) -> List[Document]:
    """Walk `folder` and return a Document for every non-empty note."""
    docs = []
    for root, dirs, files in os.walk(folder):
        dirs.sort()
        for name in sorted(files):
            if not name.lower().endswith(EXTENSIONS):
                continue
            path = os.path.join(root, name)
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
            if text.strip():
                docs.append(Document(os.path.relpath(path, folder), text))
    return docs
