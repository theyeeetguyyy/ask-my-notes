"""Find and read note files."""
import os

EXTENSIONS = (".md", ".txt")


def load_documents(folder):
    """Walk `folder` and return a list of {"path", "text"} dicts."""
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
                docs.append({"path": os.path.relpath(path, folder), "text": text})
    return docs
