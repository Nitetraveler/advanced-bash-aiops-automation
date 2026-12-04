#!/usr/bin/env python3
"""Local webhook receiver for AIOps alert delivery."""
import json
import sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer

DATA = Path("/data")
ALERTS = DATA / "alerts.jsonl"


class Handler(BaseHTTPRequestHandler):
    def respond(self, code, body):
        raw = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/health":
            self.respond(200, {"status": "ok"})
        elif self.path == "/alerts":
            raw = ALERTS.read_bytes() if ALERTS.exists() else b""
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        else:
            self.respond(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/alert":
            self.respond(404, {"error": "not found"})
            return

        if (DATA / "FAIL").exists():
            self.respond(503, {"error": "simulated outage"})
            return

        try:
            size = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(size))
            if not isinstance(payload, dict):
                raise ValueError("expected JSON object")
        except (ValueError, TypeError):
            self.respond(400, {"error": "invalid JSON"})
            return

        with ALERTS.open("a") as f:
            f.write(json.dumps(payload) + "\n")

        self.respond(200, {"status": "accepted"})

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" %
                         (self.address_string(), fmt % args))


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
