"""GitOps agent (pull-based, like Argo CD / Flux).
Every INTERVAL seconds: git pull -> read desired state (YAML) -> observe actual state -> converge."""

import os
import subprocess
import sys
import time

import yaml

REPO = sys.argv[1]
CLONE = "agent-clone"
INTERVAL = 2
LOG = "gitops.log"
POD = os.path.abspath("pod.py")


def log(msg: str):
    line = f"{time.strftime('%H:%M:%S')} [reconciler] {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")


def git(*args: str) -> str:
    return subprocess.run(
        ["git", "-C", CLONE, *args],
        capture_output=True,
        text=True,
    ).stdout.strip()


def actual() -> dict:
    out = subprocess.run(
        ["pgrep", "-af", "pod.py "],
        capture_output=True,
        text=True,
    ).stdout.splitlines()
    pods = {}
    for line in out:
        pid, *cmd = line.split()
        port, app_name, ver = cmd[-3:]
        pods[int(port)] = (int(pid), app_name, ver)
    return pods


def main():
    if not os.path.isdir(CLONE):
        subprocess.run(["git", "clone", "-q", REPO, CLONE], check=True)

    last = None
    while True:
        git("pull", "-q", "--ff-only")
        sha = git("rev-parse", "--short", "HEAD")
        msg = git("log", "-1", "--pretty=%s")
        if sha != last:
            log(f'synced to commit {sha} "{msg}"')
            last = sha

        with open(f"{CLONE}/apps/web/deployment.yaml", "r", encoding="utf-8") as fh:
            spec = yaml.safe_load(fh)["spec"]

        want = {
            spec["basePort"] + i: (spec["app"], spec["version"])
            for i in range(spec["replicas"])
        }
        have = actual()
        changed = False

        # Remove extra / outdated pods
        for port, (pid, app_name, ver) in have.items():
            if port not in want or want[port] != (app_name, ver):
                subprocess.run(["kill", str(pid)], check=False)
                changed = True
                log(f"  DRIFT/OUTDATED pod :{port} ({app_name} {ver}) -> terminated")

        time.sleep(0.2)
        have = actual()

        # Create missing pods
        for port, (app_name, ver) in want.items():
            if port not in have:
                subprocess.Popen(
                    ["python3", POD, str(port), app_name, ver],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                changed = True
                log(f"  MISSING pod :{port} -> started {app_name} {ver}")

        if changed:
            time.sleep(0.5)
            log(
                f"  status: Synced/Healthy - {len(actual())}/{spec['replicas']} "
                f"pods running {spec['version']}"
            )

        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
