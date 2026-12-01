"""App version. Usage: python3 app.py <port> <version> <error_rate> <extra_latency_ms>"""

import json
import random
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(sys.argv[1])
VER = sys.argv[2]
ERR = float(sys.argv[3])
LAT = float(sys.argv[4])


class AppHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        time.sleep(random.uniform(0.003, 0.008) + LAT / 1000.0)
        if random.random() < ERR:
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"error":"internal"}')
            return

        body = json.dumps({"version": VER}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", PORT), AppHandler).serve_forever()
