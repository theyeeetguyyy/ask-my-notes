"""A tiny web UI: one html page plus a few JSON endpoints (http.server)."""
import json
import logging
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from .llm import LLMError
from .output import results_as_dicts
from .stats import index_stats

log = logging.getLogger(__name__)
PAGE = os.path.join(os.path.dirname(__file__), "web", "index.html")


def read_page() -> bytes:
    with open(PAGE, "rb") as f:
        return f.read()


def parse_k(value):
    """A positive int, or None when the value is not usable."""
    try:
        k = int(value)
    except (TypeError, ValueError):
        return None
    return k if 1 <= k <= 50 else None


def make_handler(index, answer_fn=None):
    """answer_fn(question, results) returns the answer text; without it the
    server only retrieves."""
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urlparse(self.path)
            if url.path == "/":
                self._send(200, read_page(), "text/html; charset=utf-8")
            elif url.path == "/api/search":
                params = parse_qs(url.query)
                query = params.get("q", [""])[0]
                k = parse_k(params.get("k", ["4"])[0])
                if k is None:
                    self._json(400, {"error": "k must be a positive integer"})
                    return
                self._json(200, results_as_dicts(index.search(query, k=k)))
            elif url.path == "/api/stats":
                self._json(200, index_stats(index))
            else:
                self._send(404, b"not found", "text/plain")

        def do_POST(self):
            if urlparse(self.path).path != "/api/ask":
                self._send(404, b"not found", "text/plain")
                return
            try:
                length = int(self.headers.get("Content-Length") or 0)
                payload = json.loads(self.rfile.read(length) or b"{}")
                question = str(payload["question"])
            except (ValueError, KeyError, TypeError, AttributeError):
                self._json(400, {"error": 'send JSON like {"question": "..."}'})
                return
            k = parse_k(payload.get("k", 4))
            if k is None:
                self._json(400, {"error": "k must be a positive integer"})
                return
            results = index.search(question, k=k)
            answer = None
            if answer_fn and results:
                try:
                    answer = answer_fn(question, results)
                except LLMError as e:
                    self._json(502, {"error": str(e)})
                    return
            self._json(200, {"question": question, "answer": answer,
                             "sources": results_as_dicts(results)})

        def _json(self, status, payload):
            body = json.dumps(payload).encode("utf-8")
            self._send(status, body, "application/json")

        def log_message(self, fmt, *args):
            log.info("%s - %s", self.address_string(), fmt % args)

        def _send(self, status, body, content_type):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return Handler


def serve(index, host="127.0.0.1", port=8000, answer_fn=None):
    server = ThreadingHTTPServer((host, port), make_handler(index, answer_fn))
    print(f"serving on http://{host}:{port}/  (ctrl-c to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()
    finally:
        server.server_close()
