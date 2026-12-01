"""A 'pod' (application instance). Usage: python3 pod.py <port> <app> <version>"""

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = int(sys.argv[1])
APP = sys.argv[2]
VER = sys.argv[3]


class PodHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"app": APP, "version": VER, "port": PORT}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", PORT), PodHandler).serve_forever()
