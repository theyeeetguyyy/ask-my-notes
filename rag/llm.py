"""Minimal Claude Messages API client (urllib only)."""
import json
import os
import urllib.error
import urllib.request
from typing import List, Optional

API_URL = "https://api.anthropic.com/v1/messages"
DEFAULT_MODEL = "claude-sonnet-5-5"


class LLMError(Exception):
    pass


def have_api_key() -> bool:
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


def complete(system: str, user: str, max_tokens: int = 1024,
             timeout: int = 60, history: Optional[List[dict]] = None) -> str:
    """Send one user message and return the reply text.

    `history` is an optional list of earlier {"role", "content"} messages.
    """
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise LLMError("ANTHROPIC_API_KEY is not set")
    body = {
        "model": os.environ.get("ASK_MODEL", DEFAULT_MODEL),
        "max_tokens": max_tokens,
        "system": system,
        "messages": list(history or []) + [{"role": "user", "content": user}],
    }
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "x-api-key": key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")
        try:
            detail = json.loads(detail)["error"]["message"]
        except (ValueError, KeyError, TypeError):
            pass
        raise LLMError(f"API returned HTTP {e.code}: {detail}") from None
    except urllib.error.URLError as e:
        raise LLMError(f"could not reach the API: {e.reason}") from None
    except TimeoutError:
        raise LLMError(f"request timed out after {timeout}s") from None
    try:
        return data["content"][0]["text"]
    except (KeyError, IndexError, TypeError):
        raise LLMError(f"unexpected response shape: {str(data)[:200]}") from None
