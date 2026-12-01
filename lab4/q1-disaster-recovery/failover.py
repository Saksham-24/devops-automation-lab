"""Health-check based failover: route to primary, switch to standby after 3 failed checks."""

import json
import time
import urllib.request

NODES = [
    ("PRIMARY", "http://127.0.0.1:8001/health"),
    ("STANDBY", "http://127.0.0.1:8002/health"),
]
THRESH = 3


def check(url: str):
    try:
        with urllib.request.urlopen(url, timeout=1) as resp:
            return json.loads(resp.read())
    except Exception:
        return None


def main():
    active = 0
    fails = 0
    t_fail = None

    for _ in range(12):
        name, url = NODES[active]
        res = check(url)
        ts = time.strftime("%H:%M:%S")
        if res:
            fails = 0
            print(f"{ts} [lb] traffic -> {name}: {res}")
            if t_fail is not None:
                print(f"{ts} [lb] FAILOVER COMPLETE in {time.time() - t_fail:.2f}s")
                t_fail = None
        else:
            fails += 1
            t_fail = t_fail or time.time()
            print(f"{ts} [lb] health check FAILED on {name} ({fails}/{THRESH})")
            if fails >= THRESH and active == 0:
                active = 1
                fails = 0
                print(f"{ts} [lb] *** promoting STANDBY to active ***")
                continue
        time.sleep(0.5)


if __name__ == "__main__":
    main()
