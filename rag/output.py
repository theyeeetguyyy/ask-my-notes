"""Terminal output helpers: colors and passage formatting."""
import os
import re
import sys
from typing import List, Tuple

from .chunker import Chunk

RESET = "\033[0m"
CODES = {"bold": "1", "dim": "2", "red": "31", "green": "32", "yellow": "33", "cyan": "36"}


def use_color(stream=None) -> bool:
    """Colors only on a real terminal, and never when NO_COLOR is set."""
    if os.environ.get("NO_COLOR"):
        return False
    stream = stream or sys.stdout
    return hasattr(stream, "isatty") and stream.isatty()


def paint(text: str, style: str, enabled: bool = None) -> str:
    if enabled is None:
        enabled = use_color()
    if not enabled:
        return text
    return f"\033[{CODES[style]}m{text}{RESET}"


def location(chunk: Chunk) -> str:
    return chunk.source + (f" > {chunk.heading}" if chunk.heading else "")


def highlight(text: str, terms, enabled: bool = None) -> str:
    """Bold the query words inside a passage."""
    for term in terms:
        text = re.sub(f"(?i)\b({re.escape(term)})\b",
                      lambda m: paint(m.group(1), "bold", enabled), text)
    return text


def format_passages(results: List[Tuple[float, Chunk]], color: bool = None) -> str:
    blocks = []
    for score, chunk in results:
        head = f"{paint(f'[{score:.3f}]', 'yellow', color)} {paint(location(chunk), 'cyan', color)}"
        blocks.append(f"{head} (chunk {chunk.id})\n{chunk.text}\n")
    return "\n".join(blocks)


def results_as_dicts(results):
    return [
        {"score": round(score, 4), "source": c.source, "heading": c.heading,
         "chunk": c.id, "text": c.text}
        for score, c in results
    ]
