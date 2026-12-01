# Experiment 1: Deploy Application to Kubernetes (Minikube) Cluster & Verify Pods

## Objective
Configure and orchestrate a containerized Python Flask microservice on a local Kubernetes cluster (Minikube v1.36) using a declarative `Deployment` (3 replicas with readiness and liveness probes) and a `NodePort` `Service` (port `30080`), then verify pods, events, endpoints, and external traffic routing.

## Architecture Overview

| Component | Kubernetes Resource | Technical Functionality |
|---|---|---|
| Control Plane | `kube-apiserver`, `etcd` | Validates manifests, persists cluster state in `etcd`, and schedules pods |
| Workload Controller | `apps/v1` `Deployment` | Ensures 3 pod replicas stay active and manages rolling updates |
| Network Service | `v1` `Service` (`NodePort`) | Exposes port `30080` and load-balances traffic to pod `targetPort: 5000` |
| Pod Replicas | `v1` `Pod` (3 instances) | Runs the containerized Flask WSGI app with `/ready` and `/healthz` probes |

## Files
- [`deployment.yaml`](./deployment.yaml) — `web-app-deployment` with 3 replicas, resource requests/limits, and HTTP readiness/liveness probes.
- [`service.yaml`](./service.yaml) — `web-app-service` (`NodePort` `30080` -> `targetPort: 5000`).

## Execution & Verification Commands

```bash
# 1. Start Minikube cluster and check node readiness
minikube start --driver=docker --cpus=2 --memory=4096
kubectl get nodes -o wide

# 2. Load or build the local image into Minikube (if using local Docker image)
eval $(minikube docker-env)
docker build -t devops-microservice:1.0.0 ../../q4-docker-containerize

# 3. Apply Deployment and Service manifests
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml

# 4. Verify pods, detailed events, service, and endpoints
kubectl get pods -o wide -l app=web-app
kubectl describe pod -l app=web-app | grep -E '(State|Ready|Events|Containers)' -A 5
kubectl get svc web-app-service -o wide
kubectl get endpoints web-app-service

# 5. Test application endpoint via Minikube IP & NodePort
curl -s "http://$(minikube ip):30080/"
```

## Key Observations
- **Desired State Reconciliation:** The Deployment controller converged the cluster to 3 healthy `Running` pods (`10.244.0.5`, `10.244.0.6`, `10.244.0.7`).
- **Probe Protection:** `readinessProbe` (`/ready`) prevented ingress routing until the WSGI workers finished startup (5s initial delay).
- **Load Balancing:** `kube-proxy` distributed requests across all 3 pod endpoints listed under `web-app-service`.
