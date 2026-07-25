"""Read a small YAML-ish header (key: value lines between --- fences)."""
from typing import Dict, Tuple

FENCE = "---"


def split_frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    """Return (meta, body). Without a header, meta is empty and body is text."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != FENCE:
        return {}, text
    for end in range(1, len(lines)):
        if lines[end].strip() == FENCE:
            meta = {}
            for line in lines[1:end]:
                if ":" in line:
                    key, value = line.split(":", 1)
                    meta[key.strip().lower()] = value.strip()
            return meta, "\n".join(lines[end + 1:])
    return {}, text
