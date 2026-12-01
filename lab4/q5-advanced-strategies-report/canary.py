"""Canary release simulation: shift traffic in steps, analyse error-rate/latency of canary vs baseline,
auto-promote or auto-rollback."""

import random
import statistics

random.seed(42)

STEPS = [5, 25, 50, 100]  # % traffic
REQ = 2000                # requests per step
MAX_ERR = 1.0             # % SLO threshold
MAX_P95 = 250             # ms SLO threshold


def serve(version: str, bad: bool):
    if version == "stable":
        return random.random() < 0.002, random.gauss(120, 20)
    err_rate = 0.06 if bad else 0.002
    mean_lat = 180 if bad else 118
    return random.random() < err_rate, random.gauss(mean_lat, 25)


def rollout(label: str, bad: bool):
    print(f"\n=== Canary rollout: v2.0 ({label}) ===")
    for pct in STEPS:
        res = {"stable": [], "canary": []}
        for _ in range(REQ):
            ver = "canary" if random.random() * 100 < pct else "stable"
            res[ver].append(serve(ver, bad))

        c = res["canary"]
        err = 100 * sum(e for e, _ in c) / len(c)
        p95 = statistics.quantiles([lat for _, lat in c], n=20)[18]
        base = res["stable"]
        berr = f"{100 * sum(e for e, _ in base) / len(base):4.2f}%" if base else "  n/a"

        print(
            f"step {pct:>3}% traffic | canary reqs={len(c):>4} err={err:4.2f}% "
            f"p95={p95:5.0f}ms | stable err={berr}",
            end="",
        )
        if err > MAX_ERR or p95 > MAX_P95:
            print(
                f" -> SLO BREACH (err>{MAX_ERR}% or p95>{MAX_P95}ms) "
                "=> AUTO-ROLLBACK, 100% traffic back to v1.0"
            )
            print(f"users exposed to faulty version: ~{pct}% of traffic for one analysis window")
            return
        print(" -> healthy, continue")

    print("=> PROMOTED: v2.0 now serves 100% of traffic")


if __name__ == "__main__":
    rollout("healthy build", bad=False)
    rollout("faulty build: 6% errors, +60ms latency", bad=True)
