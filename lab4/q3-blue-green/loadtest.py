"""Sends continuous requests through the router and records every response."""

import collections
import json
import sys
import time
import urllib.request

dur = float(sys.argv[1])
ok = 0
fail = 0
seen = collections.Counter()
timeline = []
end = time.time() + dur
last = None

while time.time() < end:
    try:
        with urllib.request.urlopen("http://127.0.0.1:8080/", timeout=2) as resp:
            data = json.loads(resp.read())
            ok += 1
            tag = f"{data['env']} {data['version']}"
            seen[tag] += 1
            if tag != last:
                timeline.append(f"{time.strftime('%H:%M:%S')} now served by {tag}")
                last = tag
    except Exception:
        fail += 1
    time.sleep(0.005)

print("\n".join(timeline))
total = ok + fail
avail = (100 * ok / total) if total else 0.0
print(f"total requests={total} success={ok} failed={fail} availability={avail:.2f}%")
print("served by:", dict(seen))
