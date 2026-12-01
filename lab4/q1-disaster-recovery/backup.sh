#!/usr/bin/env bash
# Backup: consistent SQLite snapshot -> gzip -> SHA-256 checksum -> offsite copy, keep last 7
set -euo pipefail

SRC="data/app.db"
LOCAL="backups"
OFFSITE="offsite_backups"
TS=$(date +%Y%m%d_%H%M%S)

mkdir -p "$LOCAL" "$OFFSITE"

python3 - "$SRC" "$LOCAL/app_${TS}.db" <<'PY'
import sqlite3
import sys

src = sqlite3.connect(sys.argv[1])
dst = sqlite3.connect(sys.argv[2])
src.backup(dst)
dst.close()
src.close()
PY

gzip "$LOCAL/app_${TS}.db"
(cd "$LOCAL" && sha256sum "app_${TS}.db.gz" > "app_${TS}.db.gz.sha256")
cp "$LOCAL/app_${TS}.db.gz" "$LOCAL/app_${TS}.db.gz.sha256" "$OFFSITE/"

ls -1t "$LOCAL"/*.gz | tail -n +8 | xargs -r rm -f

SIZE=$(stat -c%s "$LOCAL/app_${TS}.db.gz")
echo "[backup] created $LOCAL/app_${TS}.db.gz (${SIZE} bytes), replicated to $OFFSITE/"
