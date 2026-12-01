"""Progressive canary controller (like Argo Rollouts / Flagger).
For each step: set weight -> send traffic -> analyse canary vs stable -> promote or roll back."""

import json
import subprocess
import sys
import urllib.request

STEPS = [10, 25, 50, 100]
STEP_SECONDS = 4

# Rollback triggers (SLO-based analysis)
MAX_ERROR_RATE = 2.0   # % absolute
MAX_ERROR_DELTA = 1.0  # percentage points worse than stable
MAX_P95_MS = 60.0      # absolute latency SLO
MAX_P95_RATIO = 1.5    # canary p95 must be <= 1.5x stable p95
MIN_REQUESTS = 100     # need enough samples before judging


def api(path: str) -> dict:
    with urllib.request.urlopen("http://127.0.0.1:8090" + path, timeout=3) as resp:
        return json.loads(resp.read())


def analyse(metrics: dict) -> list[str]:
    c = metrics["canary"]
    s = metrics["stable"]
    fails = []

    if c["requests"] < MIN_REQUESTS:
        return ["INSUFFICIENT_DATA"]
    if c["error_rate"] > MAX_ERROR_RATE:
        fails.append(f"error_rate {c['error_rate']}% > {MAX_ERROR_RATE}%")
    if s["requests"] and c["error_rate"] - s["error_rate"] > MAX_ERROR_DELTA:
        fails.append(f"error_rate +{c['error_rate'] - s['error_rate']:.2f}pp vs stable")
    if c["p95_ms"] > MAX_P95_MS:
        fails.append(f"p95 {c['p95_ms']}ms > {MAX_P95_MS}ms")
    if s["requests"] and s["p95_ms"] > 0 and c["p95_ms"] > MAX_P95_RATIO * s["p95_ms"]:
        fails.append(f"p95 {c['p95_ms'] / s['p95_ms']:.1f}x stable")
    return fails


def fmt_stats(x: dict) -> str:
    if x["requests"]:
        return f"{x['requests']:>10} {x['error_rate']:>6} {x['p95_ms']:>6}"
    return f"{'-':>10} {'-':>6} {'-':>6}"


def main():
    print(
        f"{'step':>5} | {'canary req':>10} {'err%':>6} {'p95ms':>6} | "
        f"{'stable req':>10} {'err%':>6} {'p95ms':>6} | decision"
    )
    for w in STEPS:
        api(f"/_weight?w={w}")
        api("/_reset")
        subprocess.run([sys.executable, "traffic.py", str(STEP_SECONDS)], check=True)
        m = api("/_metrics")
        c, s = m["canary"], m["stable"]
        fails = analyse(m)

        print(f"{w:>4}% | {fmt_stats(c)} | {fmt_stats(s)} | ", end="")
        if fails:
            api("/_weight?w=0")
            print("ROLLBACK")
            print(f"  rollback triggered by: {'; '.join(fails)}")
            print(f"  => weight set to 0%: all users back on stable. Users exposed: ~{w}% for {STEP_SECONDS}s")
            sys.exit(1)
        print("PASS -> next step" if w < 100 else "PASS")

    print("  => canary PROMOTED to 100%: new version is now stable")


if __name__ == "__main__":
    main()
