"""Canary router (like Istio VirtualService / Nginx split_clients / Argo Rollouts).
Routes a SUBSET OF USERS (hash of X-User-Id) to the canary by weight; records per-version metrics.
Admin API: GET /_weight?w=N   GET /_metrics   GET /_reset"""

import hashlib
import json
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

UP = {
    "stable": "http://127.0.0.1:9101",
    "canary": "http://127.0.0.1:9102",
}
state = {"weight": 0}
lock = threading.Lock()
M = {}


def reset():
    global M
    with lock:
        M = {v: {"req": 0, "err": 0, "lat": []} for v in UP}


reset()


def bucket(user: str) -> int:
    # Deterministic 0-99: same user always gets same version (sticky)
    return int(hashlib.md5(user.encode()).hexdigest(), 16) % 100


class RouterHandler(BaseHTTPRequestHandler):
    def reply(self, code: int, obj: dict):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/_weight":
            state["weight"] = int(parse_qs(parsed.query)["w"][0])
            return self.reply(200, state)
        if parsed.path == "/_reset":
            reset()
            return self.reply(200, {"ok": True})
        if parsed.path == "/_metrics":
            out = {}
            with lock:
                for ver, metrics in M.items():
                    lat = sorted(metrics["lat"])
                    p95 = lat[max(0, int(len(lat) * 0.95) - 1)] if lat else 0
                    req = metrics["req"]
                    err = metrics["err"]
                    out[ver] = {
                        "requests": req,
                        "errors": err,
                        "error_rate": round(100 * err / req, 2) if req else 0,
                        "p95_ms": round(p95, 1),
                    }
            return self.reply(200, out)

        user = self.headers.get("X-User-Id", "anon")
        ver = "canary" if bucket(user) < state["weight"] else "stable"
        start = time.perf_counter()
        try:
            with urllib.request.urlopen(UP[ver] + parsed.path, timeout=3) as resp:
                code, body = resp.status, resp.read()
        except urllib.error.HTTPError as err:
            code, body = err.code, err.read()
        except Exception:
            code, body = 502, b"{}"

        ms = (time.perf_counter() - start) * 1000.0
        with lock:
            M[ver]["req"] += 1
            M[ver]["lat"].append(ms)
            M[ver]["err"] += int(code >= 500)

        self.send_response(code)
        self.send_header("X-Served-By", ver)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8090), RouterHandler).serve_forever()
