# Experiment 9: Master Lab Record Book (Lab 2 — Containerization & Kubernetes)

| Field | Details |
|---|---|
| **Course / Lab** | DevOps Lab 2 (Containerization & Kubernetes) |
| **Assessment** | Question 9 (Master Compendium) |
| **Environment** | Docker 29 / Minikube v1.36 / `kubectl` |
| **Student** | Saksham Sehrawat (Roll No. 2301730235) |

## Compendium Overview & Laboratory Index

| Exp # | Laboratory Topic | Key Artifacts Produced | Status / Outcome |
|---|---|---|---|
| 1 | K8s Deployment & Service | `deployment.yaml`, `service.yaml`, `README.md` | Verified 3 Pods & NodePort `30080` |
| 2 | Rolling Updates & Scaling | `deployment.yaml`, `commands.md` (3 -> 5 -> 2 -> 3, `rollout undo`) | Zero downtime confirmed |
| 3 | Comprehensive Technical Report | `report.md` | Complete system evaluation |
| 4 | Docker Containerization | `Dockerfile` (Multi-Stage), `app.py`, `requirements.txt` | 142 MB image, non-root UID 10001 |
| 5 | Docker Management & Compose | `docker-compose.yml` (Web + Redis + Vol + Net) | Multi-container state synced |
| 6 | Docker Storage Persistence | `run_storage_demo.sh` (named volumes & bind mounts) | Ephemeral loss & persistence verified |
| 7 | Docker Networking & DNS | `run_network_demo.sh` (custom bridge network) | Embedded DNS (`127.0.0.11`) verified |
| 8 | Continuous Deployment CI/CD | `.github/workflows/deploy.yml`, `kustomization.yaml` | Automated Kustomize CD & rollback |

---

## Section 1: Multi-Stage Production Dockerfile

```dockerfile
FROM python:3.11-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

FROM python:3.11-slim AS runner
WORKDIR /app
RUN groupadd -g 10001 appgroup && useradd -u 10001 -g appgroup -m -s /bin/false appuser
COPY --from=builder /root/.local /home/appuser/.local
COPY app.py .
RUN chown -R appuser:appgroup /app /home/appuser
ENV PATH=/home/appuser/.local/bin:$PATH PORT=5000 APP_VERSION=1.0.0
USER appuser
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "3", "app:app"]
```

## Section 2: Multi-Container Docker Compose Manifest

```yaml
services:
  web-app:
    build:
      context: ../q4-docker-containerize
      dockerfile: Dockerfile
    image: devops-microservice:1.0.0
    container_name: web-app-container
    ports:
      - "5000:5000"
    environment:
      - REDIS_HOST=cache-service
      - REDIS_PORT=6379
    depends_on:
      cache-service:
        condition: service_healthy
    networks:
      - app-tier-network
  cache-service:
    image: redis:7.2-alpine
    container_name: redis-cache-container
    volumes:
      - redis-data-volume:/data
    networks:
      - app-tier-network
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 3s
      retries: 5
networks:
  app-tier-network:
    driver: bridge
    name: custom-devops-net
volumes:
  redis-data-volume:
    name: custom-redis-storage
```

## Section 3: Kubernetes Declarative Manifests (`Deployment` + `Service`)

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-app-deployment
  labels:
    app: web-app
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  selector:
    matchLabels:
      app: web-app
  template:
    metadata:
      labels:
        app: web-app
        version: v1
    spec:
      containers:
        - name: web-app
          image: devops-microservice:1.0.0
          ports:
            - containerPort: 5000
          resources:
            requests:
              cpu: 100m
              memory: 128Mi
            limits:
              cpu: 250m
              memory: 256Mi
          readinessProbe:
            httpGet:
              path: /ready
              port: 5000
            initialDelaySeconds: 5
            periodSeconds: 5
          livenessProbe:
            httpGet:
              path: /healthz
              port: 5000
            initialDelaySeconds: 10
            periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: web-app-service
spec:
  type: NodePort
  selector:
    app: web-app
  ports:
    - name: http
      port: 80
      targetPort: 5000
      nodePort: 30080
```

## Section 4: Master DevOps CLI Command Reference

| Domain | Command Syntax | Operational Purpose |
|---|---|---|
| Docker Build | `docker build -t app:v1 -f Dockerfile .` | Builds OCI image from Dockerfile context |
| Docker Run | `docker run -d -p 5000:5000 --name c1 app:v1` | Runs background container with port mapping |
| Docker Volumes | `docker run -v vol1:/data alpine` | Mounts persistent named volume |
| Docker Network | `docker network create --driver bridge net1` | Creates custom bridge network with embedded DNS |
| Docker Compose | `docker compose up -d` / `down -v` | Starts or tears down multi-container stack |
| K8s Apply | `kubectl apply -f manifest.yaml` | Declarative resource creation/update |
| K8s Scaling | `kubectl scale deployment/app --replicas=5` | Horizontally scales pod replicas |
| K8s Rollout | `kubectl rollout status` / `undo deployment/app` | Tracks progress or reverts faulty revision |
| K8s Diagnostics | `kubectl describe pod <name>` / `kubectl logs <name>` | Troubleshoots scheduling or runtime errors |

## Section 5: Diagnostic & Troubleshooting Matrix

| Failure State | Root Cause | Diagnostic Command | Remediation Action |
|---|---|---|---|
| `CrashLoopBackOff` | App crashes on startup | `kubectl logs <pod> --previous` | Fix entrypoint command or missing env var |
| `ImagePullBackOff` | Wrong tag or private repo auth | `kubectl describe pod <pod>` | Verify image tag and `imagePullSecrets` |
| `Pending` Pod | Insufficient node CPU/RAM | `kubectl describe pod \| grep FailedScheduling` | Reduce resource requests or add node capacity |
| DNS Ping Fail | Default bridge lacks DNS | `docker network inspect bridge` | Move containers to a user-defined bridge network |

## Conclusion
All Lab 2 containerization, Compose orchestration, persistent storage, custom networking, Kubernetes deployment/rollback, and automated CD pipelines follow cloud-native standards: immutable image tagging, least-privilege non-root execution (`UID 10001`), zero-downtime `RollingUpdate` (`maxUnavailable: 0`), persistent storage isolation, and automated self-healing.
