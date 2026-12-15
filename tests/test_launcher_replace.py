"""The launcher replaces an office left running from an older version (it would answer the new screens with 404s)."""
import importlib.util
import os
import socket
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def load_launcher(port):
    os.environ["AI_OFFICE_PORT"] = str(port)
    spec = importlib.util.spec_from_file_location("launcher_under_test", os.path.join(ROOT, "packaging", "launcher.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class OldOffice:
    """A pretend office: serves the page with its session code, optionally its version, and quits on /api/quit."""

    def __init__(self, port, version=None, token="tok123"):
        office = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                self.send_response(200)
                if version:
                    self.send_header("X-Grit-Version", version)
                self.end_headers()
                self.wfile.write(('<script>window.GRIT_TOKEN = "%s";</script>' % token).encode())

            def do_POST(self):
                ok = self.path == "/api/quit" and self.headers.get("X-Grit-Token") == token
                self.send_response(200 if ok else 403)
                self.end_headers()
                if ok:
                    office.quit_asked = True
                    threading.Thread(target=office.server.shutdown).start()

        self.quit_asked = False
        self.server = ThreadingHTTPServer(("127.0.0.1", port), H)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.server_close()


class LauncherReplacesOldOffice(unittest.TestCase):
    def setUp(self):
        self._env = dict(os.environ)
        os.environ["NO_PROXY"] = "127.0.0.1,localhost"

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self._env)

    def test_reads_version_and_token(self):
        port = free_port()
        office = OldOffice(port, version="0.10.3")
        try:
            L = load_launcher(port)
            self.assertEqual(L.running_office(), ("0.10.3", "tok123"))
        finally:
            office.server.shutdown()
            office.close()

    def test_old_office_without_version_is_stopped(self):
        port = free_port()
        office = OldOffice(port)  # offices before this fix send no version
        try:
            L = load_launcher(port)
            v, token = L.running_office()
            self.assertEqual(v, "")
            self.assertNotEqual(v, L.version())
            self.assertTrue(L.stop_office(token))
            self.assertTrue(office.quit_asked)
            self.assertFalse(L.running())
        finally:
            office.close()

    def test_something_else_on_the_port_is_left_alone(self):
        port = free_port()
        srv = ThreadingHTTPServer(("127.0.0.1", port), BaseHTTPRequestHandler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            L = load_launcher(port)
            self.assertEqual(L.running_office(), (None, ""))
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
