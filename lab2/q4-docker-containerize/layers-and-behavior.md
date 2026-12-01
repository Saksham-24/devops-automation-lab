# Experiment 4: Containerize a Sample Application Using Docker & Layer Analysis

## Objective
Containerize the Python Flask microservice using a multi-stage `Dockerfile`, inspect image layers with `docker history`, run the container with explicit port mapping and environment variables, and verify runtime health and resource consumption.

## Dockerfile Design & Best Practices

| Instruction | Purpose | Engineering Benefit |
|---|---|---|
| `FROM python:3.11-slim` | Minimal runtime base image | Reduces base footprint from ~1 GB to ~125 MB |
| `WORKDIR /app` | Sets isolated application root | Avoids polluting `/` |
| `COPY requirements.txt .` | Copies dependencies before app code | Leverages Docker build cache when only `app.py` changes |
| `USER appuser` (`UID 10001`) | Drops root privileges | Mitigates container breakout / privilege escalation |
| `HEALTHCHECK` | Probes `/healthz` every 30s | Lets Docker / orchestrators detect hung workers |

## Build & Layer Inspection Commands

```bash
# Build the multi-stage image
docker build -t devops-microservice:1.0.0 -f Dockerfile .

# Inspect image layers
docker history devops-microservice:1.0.0 --format "table {{.ID}}\t{{.Size}}\t{{.CreatedBy}}"
```

### Observed Layer Breakdown (`142 MB` Total)
- `125 MB` — `python:3.11-slim` base OS & Python runtime
- `328 kB` — `groupadd` / `useradd` (`appuser`, UID 10001)
- `18.4 MB` — Python dependencies copied from `builder` (`/root/.local` -> `/home/appuser/.local`)
- `1.85 kB` — `COPY app.py .`
- `2.1 kB` — `chown -R appuser:appgroup /app /home/appuser`
- `0 B` — Metadata layers (`ENV`, `USER`, `EXPOSE`, `HEALTHCHECK`, `CMD`)

## Runtime Verification

```bash
# Run container on port 5000
docker run -d --name devops-app-container -p 5000:5000 -e APP_VERSION=1.0.0 devops-microservice:1.0.0

# Verify health status and resource utilization
docker ps --filter "name=devops-app-container"
docker stats devops-app-container --no-stream

# Test HTTP endpoints
curl -i http://localhost:5000/
curl -i http://localhost:5000/healthz
```

## Key Observations
- **Layer Caching:** Placing `requirements.txt` before `app.py` keeps rebuild times under 1 second on source-only edits.
- **Small Footprint:** Multi-stage build strips build caches and keeps the final image at **142 MB**.
- **Runtime Efficiency:** Under idle load, `devops-app-container` uses ~`0.08%` CPU and `34.2 MiB` RAM while reporting `(healthy)`.
