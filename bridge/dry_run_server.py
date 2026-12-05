"""Loopback-only dry-run reference server. Python 3 standard library.
No MIDI, keyboard, Logic execution, external binding, or remote access.
"""
import argparse
import json
import secrets
import hmac
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

COMMANDS = frozenset(("play", "stop", "play-stop", "cycle", "locators",
                     "rewind", "forward", "record", "play-selection",
                     "bounce-region", "save"))
ROOT = None
TOKEN = secrets.token_urlsafe(32)
ASSETS = {"/": "index.html", "/index.html": "index.html",
          "/catalog.js": "catalog.js", "/logic-catalog.js": "logic-catalog.js", "/surface.js": "surface.js",
          "/surface.css": "surface.css"}
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".css": "text/css; charset=utf-8"}

class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(3)
    def allowed_host(self):
        return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"
    def reply(self, code, body, mime="application/json"):
        if isinstance(body, dict):
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if not self.allowed_host():
            return self.reply(403, {"ok": False})
        path = self.path.split("?", 1)[0]
        if path == "/api/status":
            return self.reply(200, {"mode": "dry-run", "execution": False, "protocol": 1})
        name = ASSETS.get(path)
        if not name:
            return self.reply(404, {"ok": False})
        try:
            data = (ROOT / name).read_bytes()
        except OSError:
            return self.reply(404, {"ok": False})
        self.reply(200, data, TYPES[Path(name).suffix])
    def do_POST(self):
        origin = f"http://127.0.0.1:{self.server.server_port}"
        if not self.allowed_host() or self.headers.get("Origin") != origin:
            return self.reply(403, {"ok": False, "reason": "origin"})
        token = self.headers.get("Authorization", "")
        if not hmac.compare_digest(token.encode("utf-8"), ("Bearer " + TOKEN).encode("utf-8")):
            return self.reply(401, {"ok": False, "reason": "token"})
        if self.path != "/api/command":
            return self.reply(404, {"ok": False})
        if self.headers.get("Content-Type") != "application/json":
            return self.reply(415, {"ok": False})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 1 <= size <= 1024:
                raise ValueError()
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict) or set(data) != {"id"} or not isinstance(data["id"], str):
                raise ValueError()
        except (ValueError, UnicodeError, OSError):
            return self.reply(400, {"ok": False})
        if data["id"] not in COMMANDS:
            return self.reply(422, {"ok": False, "reason": "unsupported"})
        self.reply(200, {"ok": True, "id": data["id"], "executed": False, "mode": "dry-run"})

def main():
    global ROOT
    parser = argparse.ArgumentParser()
    parser.add_argument("--public", required=True, type=Path)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    ROOT = args.public.resolve()
    if not all((ROOT / name).is_file() for name in ASSETS.values()):
        parser.error("Specify the main branch public directory")
    with HTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"http://127.0.0.1:{server.server_port}/", flush=True)
        print("Dry-run token (local only): " + TOKEN, flush=True)
        server.serve_forever()

if __name__ == "__main__":
    main()
