"""Encrypted-secrets-in-Git (SOPS / Sealed Secrets style) + pre-commit secret scanner."""

import os
import re
import sys

import yaml
from cryptography.fernet import Fernet


def main():
    cmd = sys.argv[1]

    if cmd == "keygen":
        # Key lives ONLY in CI secret store / KMS, never in Git
        with open("master.key", "wb") as fh:
            fh.write(Fernet.generate_key())
        print("[keygen] master.key created (stored outside repo, e.g. GitHub Actions secret / KMS)")

    elif cmd == "seal":
        # Encrypt plaintext values -> safe to commit
        with open("master.key", "rb") as kf:
            fernet = Fernet(kf.read())
        with open(sys.argv[2], "r", encoding="utf-8") as sf:
            data = yaml.safe_load(sf)
        sealed = {k: "ENC[" + fernet.encrypt(str(v).encode()).decode() + "]" for k, v in data.items()}
        with open(sys.argv[3], "w", encoding="utf-8") as df:
            yaml.safe_dump(sealed, df, width=1000)
        print(f"[seal] {sys.argv[2]} -> {sys.argv[3]} ({len(sealed)} values encrypted)")

    elif cmd == "unseal":
        # Done at deploy time, injected as env vars
        fernet = Fernet(os.environ["MASTER_KEY"].encode())
        with open(sys.argv[2], "r", encoding="utf-8") as sf:
            data = yaml.safe_load(sf)
        for k, v in data.items():
            val = fernet.decrypt(v[4:-1].encode()).decode()
            print(f"[unseal] {k} = {val[:3]}{'*' * (len(val) - 3)} (injected as env var, masked in logs)")

    elif cmd == "scan":
        # Pre-commit hook (like gitleaks / git-secrets)
        pats = {
            "AWS access key": r"AKIA[0-9A-Z]{16}",
            "Private key": r"-----BEGIN [A-Z ]*PRIVATE KEY",
            "Hard-coded password": r"(?i)(password|passwd|pwd)\s*[:=]\s*['\"]?[^\s'\"]{6,}",
            "Generic API token": r"(?i)(api[_-]?key|token)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{16,}",
        }
        found = 0
        for path in sys.argv[2:]:
            with open(path, "r", encoding="utf-8") as fh:
                for lineno, line in enumerate(fh, 1):
                    if "ENC[" in line or "os.environ" in line or "getenv" in line:
                        continue
                    for name, pattern in pats.items():
                        if re.search(pattern, line):
                            found += 1
                            print(f"[scan] LEAK {path}:{lineno} {name}")
        print("[scan] commit BLOCKED" if found else "[scan] no secrets found - commit allowed")
        sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
