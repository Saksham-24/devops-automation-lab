#!/usr/bin/env bash
# Experiment 6: Docker Storage — Ephemeral Container Layers, Named Volumes & Bind Mounts
set -euo pipefail

cleanup() {
    docker rm -f temp-worker temp-worker-2 vol-producer bind-demo >/dev/null 2>&1 || true
}
trap cleanup EXIT

echo "=== Experiment 6.1: Data Loss in Ephemeral Container Layer ==="
docker run -d --name temp-worker alpine:latest sleep 3600 >/dev/null
docker exec temp-worker sh -c "echo 'SESSION_TOKEN_99812_DATA' > /tmp/state.txt"
echo "Read from temp-worker: $(docker exec temp-worker cat /tmp/state.txt)"
docker rm -f temp-worker >/dev/null

docker run -d --name temp-worker-2 alpine:latest sleep 3600 >/dev/null
echo "Read from new container temp-worker-2 (expected missing):"
docker exec temp-worker-2 cat /tmp/state.txt 2>&1 || true
docker rm -f temp-worker-2 >/dev/null

echo
echo "=== Experiment 6.2: Permanent Persistence with Docker Named Volume ==="
docker volume create app-persistent-vol >/dev/null
docker volume inspect app-persistent-vol --format "Mountpoint: {{.Mountpoint}}"
docker run --rm --name vol-producer -v app-persistent-vol:/storage alpine:latest \
    sh -c "echo 'PERSISTED_DATABASE_RECORD_V1' > /storage/db.dat"
echo "Consumer container reading from app-persistent-vol:"
docker run --rm -v app-persistent-vol:/storage alpine:latest cat /storage/db.dat

echo
echo "=== Experiment 6.3: Bidirectional Sync with Docker Bind Mount ==="
mkdir -p ./host_data
echo 'HOST_API_KEY=EXAMPLE-987-XYZ' > ./host_data/config.env
docker run -d --name bind-demo -v "$(pwd)/host_data:/app/config" alpine:latest sleep 3600 >/dev/null
echo "Inside container:"
docker exec bind-demo cat /app/config/config.env
docker exec bind-demo sh -c "echo 'CONTAINER_APPENDED_TIMESTAMP=2026-11-04' >> /app/config/config.env"
docker rm -f bind-demo >/dev/null
echo "On host after container deletion:"
cat ./host_data/config.env
