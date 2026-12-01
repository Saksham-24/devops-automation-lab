#!/usr/bin/env bash
# Experiment 7: Docker Networking — Default Bridge Limitations vs Custom Bridge DNS
set -euo pipefail

cleanup() {
    docker rm -f c1-server c2-client backend-server frontend-client >/dev/null 2>&1 || true
    docker network rm lab-custom-net >/dev/null 2>&1 || true
}
trap cleanup EXIT

echo "=== Experiment 7.1: Default Bridge (IP works, DNS fails) ==="
docker run -d --name c1-server alpine:latest sleep 3600 >/dev/null
docker run -d --name c2-client alpine:latest sleep 3600 >/dev/null
C1_IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' c1-server)
echo "Server IP on default bridge: ${C1_IP}"
docker exec c2-client ping -c 2 "${C1_IP}"
echo "Attempting ping by container name (expected failure on default bridge):"
docker exec c2-client ping -c 1 c1-server 2>&1 || true
docker rm -f c1-server c2-client >/dev/null

echo
echo "=== Experiment 7.2: Create Custom Bridge Network ==="
docker network create --driver bridge --subnet 172.20.0.0/16 lab-custom-net >/dev/null
docker network inspect lab-custom-net \
    --format "Subnet: {{range .IPAM.Config}}{{.Subnet}}{{end}} | Gateway: {{range .IPAM.Config}}{{.Gateway}}{{end}}"

docker run -d --name backend-server --network lab-custom-net alpine:latest sh -c \
    "while true; do printf 'HTTP/1.1 200 OK\r\nContent-Length: 25\r\n\r\nHello from Backend Server' | nc -l -p 8080; done" >/dev/null
docker run -d --name frontend-client --network lab-custom-net alpine:latest sleep 3600 >/dev/null
sleep 1

BACKEND_IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' backend-server)
echo "=== Experiment 7.3: Communication via Raw IP (${BACKEND_IP}) ==="
docker exec frontend-client wget -qO- "http://${BACKEND_IP}:8080"
echo

echo "=== Experiment 7.4: Communication via Embedded DNS (backend-server) ==="
docker exec frontend-client nslookup backend-server || true
docker exec frontend-client wget -qO- "http://backend-server:8080"
echo
