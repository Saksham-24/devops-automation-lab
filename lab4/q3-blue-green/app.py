"""Application node. Usage: python3 app.py <port> <color> <version>"""

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(sys.argv[1])
COLOR = sys.argv[2]
VER = sys.argv[3]


class AppHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"env": COLOR, "version": VER}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", PORT), AppHandler).serve_forever()
