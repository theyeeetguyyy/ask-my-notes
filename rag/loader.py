"""Find and read note files."""
import fnmatch
import os
from dataclasses import dataclass
from typing import Iterator, List

from .htmltext import html_to_text

EXTENSIONS = (".md", ".txt", ".html", ".htm")
HTML_EXTENSIONS = (".html", ".htm")
IGNORE_FILE = ".askignore"


@dataclass
class Document:
    path: str
    text: str


def read_ignore_patterns(folder: str) -> List[str]:
    """Patterns from <folder>/.askignore; blank lines and # comments skipped."""
    try:
        with open(os.path.join(folder, IGNORE_FILE), "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f]
    except OSError:
        return []
    return [line for line in lines if line and not line.startswith("#")]


def is_ignored(rel_path: str, patterns: List[str]) -> bool:
    """fnmatch against the whole relative path and against the file name.

    A pattern ending in "/" ignores everything under that directory.
    """
    rel_path = rel_path.replace(os.sep, "/")
    name = rel_path.rsplit("/", 1)[-1]
    for pat in patterns:
        if pat.endswith("/"):
            if rel_path.startswith(pat) or ("/" + pat) in ("/" + rel_path):
                return True
        elif fnmatch.fnmatch(rel_path, pat) or fnmatch.fnmatch(name, pat):
            return True
    return False


def iter_note_files(folder: str) -> Iterator[str]:
    """Yield the path of every note file under `folder`, in a stable order."""
    patterns = read_ignore_patterns(folder)
    for root, dirs, files in os.walk(folder):
        dirs.sort()
        for name in sorted(files):
            path = os.path.join(root, name)
            if not name.lower().endswith(EXTENSIONS):
                continue
            if is_ignored(os.path.relpath(path, folder), patterns):
                continue
            yield path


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
