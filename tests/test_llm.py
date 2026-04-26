import io
import json
import os
import unittest
import urllib.error
from unittest import mock

from rag import llm


def http_error(code, headers=None):
    body = io.BytesIO(json.dumps({"error": {"message": f"boom {code}"}}).encode())
    return urllib.error.HTTPError("http://x", code, "err", headers or {}, body)


class FakeResponse:
    def __init__(self, payload):
        self._payload = json.dumps(payload).encode()

    def read(self):
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


OK = {"content": [{"type": "text", "text": "hello"}]}


@mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test"})
@mock.patch("rag.llm.time.sleep")
class RetryTests(unittest.TestCase):
    def test_retries_then_succeeds(self, sleep):
        calls = [http_error(429), http_error(503), FakeResponse(OK)]
        with mock.patch("urllib.request.urlopen", side_effect=calls):
            self.assertEqual(llm.complete("s", "u"), "hello")
        self.assertEqual(sleep.call_count, 2)

    def test_gives_up_after_max_retries(self, sleep):
        calls = [http_error(500)] * (llm.MAX_RETRIES + 1)
        with mock.patch("urllib.request.urlopen", side_effect=calls):
            with self.assertRaises(llm.LLMError):
                llm.complete("s", "u")

    def test_400_is_not_retried(self, sleep):
        with mock.patch("urllib.request.urlopen", side_effect=[http_error(400)]) as m:
            with self.assertRaises(llm.LLMError) as ctx:
                llm.complete("s", "u")
        self.assertEqual(m.call_count, 1)
        self.assertIn("boom 400", str(ctx.exception))
        sleep.assert_not_called()

    def test_retry_after_header_used(self, sleep):
        calls = [http_error(429, {"retry-after": "7"}), FakeResponse(OK)]
        with mock.patch("urllib.request.urlopen", side_effect=calls):
            llm.complete("s", "u")
        sleep.assert_called_once_with(7.0)

    def test_history_is_sent(self, sleep):
        with mock.patch("urllib.request.urlopen", return_value=FakeResponse(OK)) as m:
            llm.complete("s", "now", history=[{"role": "user", "content": "before"}])
        req = m.call_args[0][0]
        sent = json.loads(req.data.decode())
        self.assertEqual([x["content"] for x in sent["messages"]], ["before", "now"])


if __name__ == "__main__":
    unittest.main()
