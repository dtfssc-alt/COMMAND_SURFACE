import http.client
import json
import tempfile
import threading
import unittest
from pathlib import Path
from http.server import HTTPServer
import dry_run_server as s

class DryRunTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        s.ROOT = Path(self.tmp.name)
        for name in set(s.ASSETS.values()):
            (s.ROOT / name).write_text("test")
        self.server = HTTPServer(("127.0.0.1", 0), s.Handler)
        self.port = self.server.server_port
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.tmp.cleanup()
    def request(self, method, path, body=None, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
        try:
            c.request(method, path, body, headers or {})
            r = c.getresponse()
            return r.status, r.read()
        finally:
            c.close()
    def test_status(self):
        code, body = self.request("GET", "/api/status")
        self.assertEqual(code, 200)
        self.assertFalse(json.loads(body)["execution"])
    def test_assets(self):
        self.assertEqual(self.request("GET", "/surface.js?v=003")[0], 200)
        self.assertEqual(self.request("GET", "/../bridge/probe.swift")[0], 404)
    def test_command(self):
        h = {"Origin": f"http://127.0.0.1:{self.port}", "Authorization": "Bearer " + s.TOKEN,
             "Content-Type": "application/json"}
        code, body = self.request("POST", "/api/command", '{"id":"play"}', h)
        self.assertEqual(code, 200)
        self.assertFalse(json.loads(body)["executed"])
        self.assertEqual(self.request("POST", "/api/command", '{"id":"unknown"}', h)[0], 422)
        self.assertEqual(self.request("POST", "/api/command", '{"id":[]}', h)[0], 400)
        self.assertEqual(self.request("POST", "/api/command", '{"id":"play"}', {**h, "Authorization":"Bearer wrong"})[0], 401)
        self.assertEqual(self.request("POST", "/api/command", '{"id":"play"}', {**h, "Origin":"https://example.com"})[0], 403)
        self.assertEqual(self.request("POST", "/api/command", '{"id":"play"}', {**h, "Host":"example.com"})[0], 403)

if __name__ == "__main__":
    unittest.main()
