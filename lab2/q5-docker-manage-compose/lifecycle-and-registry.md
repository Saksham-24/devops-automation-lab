# Experiment 5: Container/Image Lifecycle Management & Multi-Container Docker Compose

## Objective
Demonstrate full Docker container and image lifecycle management (list, stop, start, restart, remove, semantic tagging, and registry push) alongside multi-container orchestration via Docker Compose (`web-app` + `cache-service` Redis 7.2).

## 1. Container Lifecycle Operations

```bash
# List running containers
docker ps --format "table {{.ID}}\t{{.Image}}\t{{.Status}}\t{{.Names}}"

# Graceful stop (SIGTERM -> 10s grace -> SIGKILL), start, restart, and removal
docker stop devops-app-container
docker start devops-app-container
docker restart devops-app-container
docker rm -f devops-app-container
```

## 2. Image Tagging & Registry Push

```bash
# Tag local image with registry repository & semantic version
docker tag devops-microservice:1.0.0 devopsstudent/devops-microservice:1.0.0
docker tag devops-microservice:1.0.0 devopsstudent/devops-microservice:latest

# Inspect tagged images
docker images devopsstudent/devops-microservice

# Push to Docker Hub (requires prior `docker login`)
docker push devopsstudent/devops-microservice:1.0.0
```

## 3. Multi-Container Stack with Docker Compose

```bash
# Start Flask web-app + Redis cache-service in detached mode
docker compose -f docker-compose.yml up -d --build

# Check container health and port bindings
docker compose -f docker-compose.yml ps

# Verify shared Redis counter across consecutive requests
curl -s http://localhost:5000/
curl -s http://localhost:5000/

# Tear down containers and remove volumes
docker compose -f docker-compose.yml down -v
```

## Key Observations
- **Health-Gated Startup:** `depends_on` with `condition: service_healthy` ensures `web-app-container` waits until `redis-cache-container` responds `PONG` to `redis-cli ping`.
- **Automatic Service Discovery:** `web-app` reaches Redis via the Compose service hostname `cache-service` over the `custom-devops-net` bridge network.
- **Persistent State:** Redis data persists in the named volume `custom-redis-storage` (`redis-data-volume`).
