"""Parse a Server-Sent Events stream (as sent by the Messages API)."""
import json
from typing import Iterable, Iterator, Tuple


def iter_events(lines: Iterable[bytes]) -> Iterator[Tuple[str, str]]:
    """Yield (event, data) pairs from an iterable of raw lines.

    A blank line ends an event. Lines starting with ":" are comments.
    Multiple data: lines in one event are joined with a newline.
    """
    event = "message"
    data = []
    for raw in lines:
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        if not line:
            if data:
                yield event, "\n".join(data)
            event, data = "message", []
            continue
        if line.startswith(":"):
            continue
        field, _, value = line.partition(":")
        value = value[1:] if value.startswith(" ") else value
        if field == "event":
            event = value
        elif field == "data":
            data.append(value)
    if data:  # stream ended without a trailing blank line
        yield event, "\n".join(data)


def iter_text_deltas(lines: Iterable[bytes]) -> Iterator[str]:
    """Yield the text pieces of a streamed Messages API reply.

    Raises ValueError if the stream carries an error event.
    """
    for event, data in iter_events(lines):
        try:
            payload = json.loads(data)
        except ValueError:
            continue
        if event == "error":
            err = payload.get("error", {})
            raise ValueError(err.get("message", "stream error"))
        if event == "content_block_delta":
            delta = payload.get("delta", {})
            if delta.get("type") == "text_delta":
                yield delta.get("text", "")
        elif event == "message_stop":
            return
