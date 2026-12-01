"""Tiny HTTP service with /health endpoint. Usage: python3 server.py <port> <name>"""

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = int(sys.argv[1])
NAME = sys.argv[2]


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"server": NAME, "status": "UP"}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", PORT), HealthHandler).serve_forever()
