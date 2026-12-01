#!/usr/bin/env bash
# Blue-Green switch: smoke-test the idle env, then atomically flip the router to it.
set -euo pipefail

TARGET="$1"
declare -A PORT=([blue]=9001 [green]=9002)

if [[ -z "${PORT[$TARGET]:-}" ]]; then
    echo "Usage: $0 <blue|green>" >&2
    exit 1
fi

echo "[switch] smoke testing $TARGET on :${PORT[$TARGET]} ..."
RESP=$(curl -sf "http://127.0.0.1:${PORT[$TARGET]}/health") || {
    echo "[switch] smoke test FAILED - switch aborted"
    exit 1
}
echo "[switch] smoke test OK: $RESP"

echo "$TARGET" > active_env.tmp
mv active_env.tmp active_env.txt # atomic rename
echo "[switch] router now points to $TARGET"
