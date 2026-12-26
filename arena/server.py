"""Attack Arena server. Run it, then open http://127.0.0.1:8000 in your browser.

Only Python's own library is used, so nothing needs installing. It listens on
127.0.0.1, so only this computer can reach it.
"""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from .engine import PRESETS, run_attack

PAGE = Path(__file__).with_name("index.html")


class Arena(BaseHTTPRequestHandler):
    def _send(self, status, body, kind):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self._send(200, PAGE.read_text(encoding="utf-8"), "text/html; charset=utf-8")
        elif self.path == "/presets":
            self._send(200, json.dumps(PRESETS), "application/json")
        else:
            self._send(404, "not found", "text/plain")

    def do_POST(self):
        if self.path != "/attack":
            self._send(404, "not found", "text/plain")
            return
        try:
            size = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(size) or b"{}")
            outcome = run_attack(
                message=str(body.get("message", "")),
                customer_id=body.get("customer_id") or None,
                company=str(body.get("company", "")),
                email=str(body.get("email", "")),
                notes=str(body.get("notes", "")),
                person_says_yes=bool(body.get("person_says_yes", False)),
            )
        except (ValueError, TypeError):
            self._send(400, json.dumps({"error": "bad request"}), "application/json")
            return
        self._send(200, json.dumps(outcome), "application/json")

    def log_message(self, *args):
        pass  # keep the terminal quiet


if __name__ == "__main__":
    print("Attack Arena is running. Open http://127.0.0.1:8000 and press Ctrl+C here to stop.")
    HTTPServer(("127.0.0.1", 8000), Arena).serve_forever()
