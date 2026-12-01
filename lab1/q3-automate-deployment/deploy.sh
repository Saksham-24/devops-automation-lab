#!/usr/bin/env bash
# Lab 1 Question 3: Idempotent Docker build, replacement, and HTTP health verification
set -euo pipefail

APP_NAME="devops-sample-app"

# 1. Stop and purge stale container if present
docker ps -q -f "name=^${APP_NAME}$" | xargs -r docker stop
docker ps -aq -f "name=^${APP_NAME}$" | xargs -r docker rm

# 2. Build production image and launch isolated container
docker build -t "${APP_NAME}:latest" .
docker run -d --name "${APP_NAME}" --restart unless-stopped -p 5000:5000 "${APP_NAME}:latest"

# 3. Verify health status via HTTP retry loop
for _ in $(seq 1 15); do
    if curl -sf http://localhost:5000/health | grep -q '"UP"'; then
        echo "Deployment verified successfully!"
        exit 0
    fi
    sleep 2
done

echo "Deployment health check timed out!" >&2
exit 1
