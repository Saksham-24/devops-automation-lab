"""Blue-Green router (like Nginx/ALB). Public port 8080; reads active env from active_env.txt on every request."""

import json
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UPSTREAM = {
    "blue": "http://127.0.0.1:9001",
    "green": "http://127.0.0.1:9002",
}


def active() -> str:
    with open("active_env.txt", "r", encoding="utf-8") as fh:
        return fh.read().strip()


class RouterHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            with urllib.request.urlopen(UPSTREAM[active()] + self.path, timeout=2) as resp:
                body, code = resp.read(), resp.status
        except Exception as err:
            body, code = json.dumps({"error": str(err)}).encode(), 502

        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8080), RouterHandler).serve_forever()
