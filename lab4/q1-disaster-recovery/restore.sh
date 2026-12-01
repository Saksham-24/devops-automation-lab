#!/usr/bin/env bash
# Restore: pick latest offsite backup -> verify checksum -> decompress -> integrity check
set -euo pipefail

OFFSITE="offsite_backups"
START=$(python3 -c "import time; print(time.time())")
LATEST=$(ls -1t "$OFFSITE"/*.gz | head -n 1)

echo "[restore] latest backup: $LATEST"
(cd "$OFFSITE" && sha256sum -c "$(basename "$LATEST").sha256")

mkdir -p data
gunzip -c "$LATEST" > data/app.db

python3 - <<'PY'
import sqlite3

conn = sqlite3.connect("data/app.db")
print("[restore] integrity_check:", conn.execute("PRAGMA integrity_check").fetchone()[0])
print("[restore] rows restored:", conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0])
conn.close()
PY

RTO=$(python3 -c "import time; print(round(time.time() - $START, 3))")
echo "[restore] RTO (restore time): ${RTO} s"
