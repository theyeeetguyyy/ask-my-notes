import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from rag.bm25 import BM25Index
from rag.chunker import Chunk
from rag.llm import LLMError
from rag.server import make_handler, parse_k


def make_index():
    return BM25Index([
        Chunk("git.md", 0, "undo a commit with git reset", "Git"),
        Chunk("pasta.md", 0, "boil pasta in salted water"),
    ])


class ServerTests(unittest.TestCase):
    def start(self, answer_fn=None):
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(make_index(), answer_fn))
        thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
        thread.start()
        self.addCleanup(thread.join, 5)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return f"http://127.0.0.1:{server.server_address[1]}"

    def get(self, url):
        try:
            with urllib.request.urlopen(url) as resp:
                return resp.status, resp.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()

    def post(self, url, payload):
        req = urllib.request.Request(url, data=payload if isinstance(payload, bytes)
                                     else json.dumps(payload).encode(), method="POST")
        try:
            with urllib.request.urlopen(req) as resp:
                return resp.status, json.loads(resp.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_index_page(self):
        status, body = self.get(self.start() + "/")
        self.assertEqual(status, 200)
        self.assertIn(b"<form", body)

    def test_search(self):
        status, body = self.get(self.start() + "/api/search?q=pasta+water")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)[0]["source"], "pasta.md")

    def test_search_bad_k(self):
        status, _ = self.get(self.start() + "/api/search?q=pasta&k=abc")
        self.assertEqual(status, 400)

    def test_stats(self):
        status, body = self.get(self.start() + "/api/stats")
        self.assertEqual(json.loads(body)["chunks"], 2)

    def test_unknown_path(self):
        self.assertEqual(self.get(self.start() + "/nope")[0], 404)

    def test_ask_without_model(self):
        status, data = self.post(self.start() + "/api/ask", {"question": "undo commit"})
        self.assertEqual(status, 200)
        self.assertIsNone(data["answer"])
        self.assertEqual(data["sources"][0]["source"], "git.md")

    def test_ask_with_model(self):
        base = self.start(lambda q, results: f"answer to {q}")
        _, data = self.post(base + "/api/ask", {"question": "undo commit"})
        self.assertEqual(data["answer"], "answer to undo commit")

    def test_ask_llm_error(self):
        def boom(q, r):
            raise LLMError("no credit")
        status, data = self.post(self.start(boom) + "/api/ask", {"question": "undo commit"})
        self.assertEqual(status, 502)
        self.assertIn("no credit", data["error"])

    def test_ask_bad_body(self):
        status, _ = self.post(self.start() + "/api/ask", b"not json")
        self.assertEqual(status, 400)


class ParseKTests(unittest.TestCase):
    def test_values(self):
        self.assertEqual(parse_k("3"), 3)
        self.assertIsNone(parse_k("0"))
        self.assertIsNone(parse_k("x"))
        self.assertIsNone(parse_k(None))
        self.assertIsNone(parse_k(500))


if __name__ == "__main__":
    unittest.main()
