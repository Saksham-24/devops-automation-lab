"""Simulated users: 500 distinct user IDs sending requests concurrently.
Usage: python3 traffic.py <seconds>"""

import random
import sys
import threading
import time
import urllib.request

end = time.time() + float(sys.argv[1])


def worker():
    while time.time() < end:
        req = urllib.request.Request(
            "http://127.0.0.1:8090/",
            headers={"X-User-Id": f"user-{random.randint(1, 500)}"},
        )
        try:
            urllib.request.urlopen(req, timeout=3).read()
        except Exception:
            pass


if __name__ == "__main__":
    threads = [threading.Thread(target=worker) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
