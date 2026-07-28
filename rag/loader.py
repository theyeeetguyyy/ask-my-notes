"""Find and read note files."""
import fnmatch
import logging
import os
from dataclasses import dataclass, field
from typing import Dict, Iterator, List, Optional, Sequence

from .frontmatter import split_frontmatter
from .htmltext import html_to_text

log = logging.getLogger(__name__)

EXTENSIONS = (".md", ".txt", ".html", ".htm")
HTML_EXTENSIONS = (".html", ".htm")
FRONTMATTER_EXTENSIONS = (".md", ".txt")
IGNORE_FILE = ".askignore"
MAX_FILE_BYTES = 5 * 1024 * 1024  # a note this big is almost certainly not a note


@dataclass
class Document:
    path: str
    text: str
    meta: dict = field(default_factory=dict)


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


def read_document(path: str, rel_path: str) -> Optional[Document]:
    """Read one note file; None when it has no text or is far too big."""
    if os.path.getsize(path) > MAX_FILE_BYTES:
        log.warning("skipping %s: larger than %d MB", rel_path, MAX_FILE_BYTES >> 20)
        return None
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()
    if path.lower().endswith(HTML_EXTENSIONS):
        text = html_to_text(text)
    meta = {}
    if path.lower().endswith(FRONTMATTER_EXTENSIONS):
        meta, text = split_frontmatter(text)
    if not text.strip():
        return None
    return Document(rel_path, text, meta)


def load_documents(folder: str) -> List[Document]:
    """Read every note under `folder` into a Document (empty notes skipped)."""
    docs = []
    for path in iter_note_files(folder):
        rel = os.path.relpath(path, folder).replace(os.sep, "/")
        doc = read_document(path, rel)
        if doc:
            docs.append(doc)
    return docs


def folder_label(folder: str) -> str:
    return os.path.basename(os.path.normpath(folder)) or folder


def note_paths(folders: Sequence[str]) -> Dict[str, str]:
    """Map document path (as it appears in results) -> file on disk."""
    found: Dict[str, str] = {}
    for folder in folders:
        prefix = folder_label(folder) + "/" if len(folders) > 1 else ""
        for path in iter_note_files(folder):
            rel = os.path.relpath(path, folder).replace(os.sep, "/")
            found[prefix + rel] = path
    return found


def load_from_folders(folders: Sequence[str]) -> List[Document]:
    """Load several note folders. With more than one, paths get the folder
    name as a prefix so identical file names do not collide."""
    if len(folders) == 1:
        return load_documents(folders[0])
    docs: List[Document] = []
    for folder in folders:
        prefix = folder_label(folder)
        for doc in load_documents(folder):
            docs.append(Document(f"{prefix}/{doc.path}", doc.text, doc.meta))
    return docs
