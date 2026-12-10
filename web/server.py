"""AAC Context Agent — tiny stdlib web server.

    python web/server.py            # http://127.0.0.1:8765

Endpoints:
    GET  /                       the phrase-board UI (web/index.html)
    GET  /api/contexts           places + people + routines (JSON)
    GET  /api/board?routine=ID   ranked phrase board for a routine (JSON)
    POST /api/use                {phrase, routine} -> write the tap back
                                 into the graph, return the fresh board

No dependencies beyond the standard library and relate-db.
"""

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import agent  # noqa: E402
import seed  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

if not os.path.exists(agent.STORE):
    seed.build()
CONN = agent.connect()


def board_payload(routine_id):
    return {"routine": routine_id, "board": agent.get_board(CONN, routine_id)}


class Handler(BaseHTTPRequestHandler):
    def _json(self, payload, status=200):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/":
            with open(os.path.join(HERE, "index.html"), "rb") as fh:
                body = fh.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif url.path == "/api/contexts":
            self._json({"places": agent.list_contexts(CONN)})
        elif url.path == "/api/board":
            routine = parse_qs(url.query).get("routine", [""])[0]
            if not routine:
                return self._json({"error": "routine parameter required"}, 400)
            self._json(board_payload(routine))
        else:
            self._json({"error": "not found"}, 404)

    def do_POST(self):
        url = urlparse(self.path)
        if url.path != "/api/use":
            return self._json({"error": "not found"}, 404)
        length = int(self.headers.get("Content-Length", 0))
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
            phrase, routine = data["phrase"], data["routine"]
        except (ValueError, KeyError):
            return self._json({"error": "expected {phrase, routine}"}, 400)
        state = agent.record_use(CONN, phrase, routine)
        payload = board_payload(routine)
        payload["used"] = state
        self._json(payload)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8765"))
    print(f"AAC Context Agent at http://127.0.0.1:{port}")
    # Single-threaded on purpose: a Relate connection is thread-affine
    # and the embedded store allows one writer, so requests are served
    # serially on the thread that opened the connection.
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()
