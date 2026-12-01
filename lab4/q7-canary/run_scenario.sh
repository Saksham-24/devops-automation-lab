#!/usr/bin/env bash
# Usage: ./run_scenario.sh "<label>" <canary_error_rate> <canary_extra_latency_ms>
set -u

LABEL="${1:-canary test}"
CANARY_ERR="${2:-0.003}"
CANARY_LAT="${3:-0}"

pkill -f "app.py 91" >/dev/null 2>&1 || true
pkill -f "router.py" >/dev/null 2>&1 || true
sleep 0.5

python3 app.py 9101 v1.0 0.003 0 &
python3 app.py 9102 v2.0 "$CANARY_ERR" "$CANARY_LAT" &
python3 router.py &
sleep 1

echo "=== Scenario: ${LABEL} (canary v2.0: error_rate=${CANARY_ERR}, extra_latency=${CANARY_LAT}ms) ==="
python3 canary_controller.py
RC=$?
echo "(controller exit code ${RC})"

pkill -f "app.py 91" >/dev/null 2>&1 || true
pkill -f "router.py" >/dev/null 2>&1 || true
exit "$RC"
