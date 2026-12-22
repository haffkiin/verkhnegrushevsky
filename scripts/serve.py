"""Local static HTTP server for the Verkhnegrushevsky portal (default: http://127.0.0.1:4173/)."""
import functools
import http.server
import socketserver
import sys
from pathlib import Path

SITE_DIR = Path(__file__).resolve().parent.parent / "site"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 4173


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".json": "application/json; charset=utf-8",
        ".js": "application/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".html": "text/html; charset=utf-8",
    }

    def log_message(self, fmt, *args):
        pass

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            pass


class FastServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    request_queue_size = 128
    daemon_threads = True


if __name__ == "__main__":
    handler = functools.partial(QuietHandler, directory=str(SITE_DIR))
    with FastServer(("127.0.0.1", PORT), handler) as httpd:
        print(f"Serving {SITE_DIR} on http://127.0.0.1:{PORT}/", flush=True)
        httpd.serve_forever()
