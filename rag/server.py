"""A tiny web UI: one html page plus a few JSON endpoints (http.server)."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from .output import results_as_dicts
from .stats import index_stats

PAGE = os.path.join(os.path.dirname(__file__), "web", "index.html")


def read_page() -> bytes:
    with open(PAGE, "rb") as f:
        return f.read()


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
                k = int(params.get("k", ["4"])[0])
                self._json(200, results_as_dicts(index.search(query, k=k)))
            elif url.path == "/api/stats":
                self._json(200, index_stats(index))
            else:
                self._send(404, b"not found", "text/plain")

        def do_POST(self):
            if urlparse(self.path).path != "/api/ask":
                self._send(404, b"not found", "text/plain")
                return
            length = int(self.headers.get("Content-Length") or 0)
            payload = json.loads(self.rfile.read(length) or b"{}")
            question = payload.get("question", "")
            results = index.search(question, k=int(payload.get("k", 4)))
            answer = answer_fn(question, results) if (answer_fn and results) else None
            self._json(200, {"question": question, "answer": answer,
                             "sources": results_as_dicts(results)})

        def _json(self, status, payload):
            body = json.dumps(payload).encode("utf-8")
            self._send(status, body, "application/json")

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
