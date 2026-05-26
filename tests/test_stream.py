import io
import json
import os
import unittest
import urllib.error
from unittest import mock

from rag import llm


def sse(*texts):
    out = []
    for t in texts:
        payload = {"type": "content_block_delta", "index": 0,
                   "delta": {"type": "text_delta", "text": t}}
        out.append("event: content_block_delta\ndata: " + json.dumps(payload) + "\n\n")
    out.append('event: message_stop\ndata: {"type": "message_stop"}\n\n')
    return "".join(out).encode("utf-8")


class FakeStream(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


@mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"})
class StreamCompleteTests(unittest.TestCase):
    def test_yields_pieces_in_order(self):
        with mock.patch("urllib.request.urlopen", return_value=FakeStream(sse("a", "b", "c"))):
            self.assertEqual(list(llm.stream_complete("sys", "hi")), ["a", "b", "c"])

    def test_request_asks_for_streaming(self):
        with mock.patch("urllib.request.urlopen", return_value=FakeStream(sse("x"))) as m:
            list(llm.stream_complete("sys", "hi"))
        req = m.call_args[0][0]
        self.assertTrue(json.loads(req.data)["stream"])
        self.assertEqual(req.get_header("X-api-key"), "test-key")

    def test_http_error_becomes_llmerror(self):
        body = io.BytesIO(json.dumps({"error": {"message": "bad key"}}).encode())
        err = urllib.error.HTTPError("http://x", 401, "no", {}, body)
        with mock.patch("urllib.request.urlopen", side_effect=err):
            with self.assertRaisesRegex(llm.LLMError, "401.*bad key"):
                list(llm.stream_complete("sys", "hi"))

    def test_error_event_becomes_llmerror(self):
        data = b'event: error\ndata: {"error": {"message": "overloaded"}}\n\n'
        with mock.patch("urllib.request.urlopen", return_value=FakeStream(data)):
            with self.assertRaisesRegex(llm.LLMError, "overloaded"):
                list(llm.stream_complete("sys", "hi"))

    def test_no_key(self):
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": ""}):
            with self.assertRaises(llm.LLMError):
                list(llm.stream_complete("sys", "hi"))


@mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"})
@mock.patch("rag.llm.time.sleep")
class StreamRetryTests(unittest.TestCase):
    def test_retries_connect_then_streams(self, sleep):
        err = urllib.error.HTTPError("http://x", 529, "busy", {}, io.BytesIO(b"{}"))
        calls = [err, FakeStream(sse("ok"))]
        with mock.patch("urllib.request.urlopen", side_effect=calls):
            self.assertEqual(list(llm.stream_complete("s", "u")), ["ok"])
        self.assertEqual(sleep.call_count, 1)

    def test_gives_up_after_max_retries(self, sleep):
        def boom(*a, **k):
            raise urllib.error.HTTPError("http://x", 503, "down", {}, io.BytesIO(b"{}"))
        with mock.patch("urllib.request.urlopen", side_effect=boom):
            with self.assertRaisesRegex(llm.LLMError, "503"):
                list(llm.stream_complete("s", "u"))
        self.assertEqual(sleep.call_count, llm.MAX_RETRIES)

    def test_client_error_not_retried(self, sleep):
        err = urllib.error.HTTPError("http://x", 400, "bad", {}, io.BytesIO(b"{}"))
        with mock.patch("urllib.request.urlopen", side_effect=err):
            with self.assertRaises(llm.LLMError):
                list(llm.stream_complete("s", "u"))
        sleep.assert_not_called()


if __name__ == "__main__":
    unittest.main()
