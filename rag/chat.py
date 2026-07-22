"""Chat session state: remembers the last few turns and the last sources."""
from collections import deque
from typing import Deque, List, Optional, Tuple

from .chunker import Chunk
from .output import location

HELP = """commands:
  /sources   list the passages used for the last answer
  /history   show the turns being remembered
  /clear     forget the conversation so far
  /help      show this help
  exit       leave (or an empty line)"""


class ChatSession:
    def __init__(self, memory_turns: int = 3):
        self.turns: Deque[Tuple[str, str]] = deque(maxlen=max(memory_turns, 0))
        self.last_results: List[Tuple[float, Chunk]] = []

    def remember(self, question: str, answer: str) -> None:
        if self.turns.maxlen:
            self.turns.append((question, answer))

    def history_messages(self) -> List[dict]:
        messages = []
        for question, answer in self.turns:
            messages.append({"role": "user", "content": question})
            messages.append({"role": "assistant", "content": answer})
        return messages

    def clear(self) -> None:
        self.turns.clear()
        self.last_results = []

    def run_command(self, line: str) -> Optional[str]:
        """Return output for a /command, or None if `line` is not one."""
        if not line.startswith("/"):
            return None
        cmd = line.split()[0].lower()
        if cmd == "/help":
            return HELP
        if cmd == "/clear":
            self.clear()
            return "conversation cleared"
        if cmd == "/sources":
            if not self.last_results:
                return "no sources yet, ask something first"
            return "\n".join(
                f"[{n}] {location(chunk)}"
                for n, (_, chunk) in enumerate(self.last_results, start=1)
            )
        if cmd == "/history":
            if not self.turns:
                return "nothing remembered yet"
            lines = [f"{n}. {q}" for n, (q, _) in enumerate(self.turns, start=1)]
            return "\n".join(lines)
        return f"unknown command {cmd}, try /help"
