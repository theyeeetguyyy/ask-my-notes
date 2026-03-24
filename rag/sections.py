"""Split markdown into sections, remembering the heading path."""
import re
from typing import List, Tuple

_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


def split_sections(text: str) -> List[Tuple[str, str]]:
    """Return (heading_path, body) pairs in document order.

    heading_path looks like "Git basics > Undoing things". Text before the
    first heading gets an empty path.
    """
    sections = []
    stack = []  # list of (level, title)
    body = []
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        m = None if in_fence else _HEADING.match(line)
        if m:
            sections.append((" > ".join(t for _, t in stack), "\n".join(body)))
            body = []
            level = len(m.group(1))
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, m.group(2)))
        else:
            body.append(line)
    sections.append((" > ".join(t for _, t in stack), "\n".join(body)))
    return [(p, b) for p, b in sections if b.strip()]
