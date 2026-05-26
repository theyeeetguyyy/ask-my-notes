"""Minimal Claude Messages API client (urllib only)."""
import json
import logging
import os
import time
import urllib.error
import urllib.request
from typing import List, Optional

from .sse import iter_text_deltas

log = logging.getLogger(__name__)

API_URL = "https://api.anthropic.com/v1/messages"
DEFAULT_MODEL = "claude-sonnet-5-5"


class LLMError(Exception):
    pass


def have_api_key() -> bool:
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


RETRY_STATUS = (429, 500, 502, 503, 504, 529)
MAX_RETRIES = 3


def _retry_or_raise(e: urllib.error.HTTPError, attempt: int) -> None:
    """Sleep and return if the error is worth retrying, else raise LLMError."""
    detail = _error_detail(e)
    if e.code in RETRY_STATUS and attempt < MAX_RETRIES:
        delay = _retry_delay(e, attempt)
        log.warning("HTTP %s, retry %d/%d in %.0fs",
                    e.code, attempt + 1, MAX_RETRIES, delay)
        time.sleep(delay)
        return
    raise LLMError(f"API returned HTTP {e.code}: {detail}") from None


def _send_with_retry(req, timeout: int) -> dict:
    """POST the request, retrying 429/5xx with exponential backoff."""
    for attempt in range(MAX_RETRIES + 1):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            _retry_or_raise(e, attempt)
        except urllib.error.URLError as e:
            raise LLMError(f"could not reach the API: {e.reason}") from None
        except TimeoutError:
            raise LLMError(f"request timed out after {timeout}s") from None
    raise LLMError("gave up after retries")  # not reached


def _error_detail(err: urllib.error.HTTPError) -> str:
    detail = err.read().decode("utf-8", errors="replace")
    try:
        return json.loads(detail)["error"]["message"]
    except (ValueError, KeyError, TypeError):
        return detail


def _retry_delay(err: urllib.error.HTTPError, attempt: int) -> float:
    header = err.headers.get("retry-after") if err.headers else None
    try:
        return min(float(header), 30.0)
    except (TypeError, ValueError):
        return float(2 ** attempt)


def _build_request(system: str, user: str, max_tokens: int,
                   history: Optional[List[dict]], stream: bool = False):
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise LLMError("ANTHROPIC_API_KEY is not set")
    body = {
        "model": os.environ.get("ASK_MODEL", DEFAULT_MODEL),
        "max_tokens": max_tokens,
        "system": system,
        "messages": list(history or []) + [{"role": "user", "content": user}],
    }
    if stream:
        body["stream"] = True
    return urllib.request.Request(
        API_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "x-api-key": key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        method="POST",
    )


def complete(system: str, user: str, max_tokens: int = 1024,
             timeout: int = 60, history: Optional[List[dict]] = None) -> str:
    """Send one user message and return the reply text.

    `history` is an optional list of earlier {"role", "content"} messages.
    """
    req = _build_request(system, user, max_tokens, history)
    data = _send_with_retry(req, timeout)
    try:
        return data["content"][0]["text"]
    except (KeyError, IndexError, TypeError):
        raise LLMError(f"unexpected response shape: {str(data)[:200]}") from None


def _open_stream(req, timeout: int):
    """urlopen with the same retry rules; only the connect step is retried,
    once tokens are flowing a failure is reported as is."""
    for attempt in range(MAX_RETRIES + 1):
        try:
            return urllib.request.urlopen(req, timeout=timeout)
        except urllib.error.HTTPError as e:
            _retry_or_raise(e, attempt)
    raise LLMError("gave up after retries")  # not reached


def stream_complete(system: str, user: str, max_tokens: int = 1024,
                    timeout: int = 60, history: Optional[List[dict]] = None):
    """Yield the reply text piece by piece as the API streams it."""
    req = _build_request(system, user, max_tokens, history, stream=True)
    try:
        with _open_stream(req, timeout) as resp:
            yield from iter_text_deltas(resp)
    except urllib.error.URLError as e:
        raise LLMError(f"could not reach the API: {e.reason}") from None
    except TimeoutError:
        raise LLMError(f"stream timed out after {timeout}s") from None
    except ValueError as e:
        raise LLMError(f"stream error: {e}") from None
