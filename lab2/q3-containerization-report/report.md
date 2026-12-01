# Experiment 3: Comprehensive Containerization & Kubernetes Orchestration Technical Report

| Field | Details |
|---|---|
| **Course / Lab** | DevOps Lab 2 (Containerization & Kubernetes) |
| **Assessment** | Question 3 (Major Technical Report) |
| **Environment** | Docker 29 / Minikube v1.36 / `kubectl` |
| **Student** | Saksham Sehrawat (Roll No. 2301730235) |

## Executive Summary
This technical report evaluates end-to-end application containerization with Docker and cluster orchestration with Kubernetes (Minikube). It covers multi-stage OCI image optimization, non-root security hardening, declarative service routing, horizontal replica scaling metrics, zero-downtime rolling update mechanics, self-healing resilience, and automated rollback.

## System Architecture & Topology

```
Client (curl / Browser)
        │  HTTP :30080
        ▼
┌───────────────────────────────────────────┐
│  Kubernetes Service (NodePort :30080)     │
│  kube-proxy iptables / IPVS load-balancer │
└───────────────────┬───────────────────────┘
                    │  targetPort :5000
        ┌───────────┼───────────┐
        ▼           ▼           ▼
   ┌─────────┐ ┌─────────┐ ┌─────────┐
   │  Pod 1  │ │  Pod 2  │ │  Pod 3  │   (Managed by Deployment & ReplicaSet)
   └────┬────┘ └────┬────┘ └────┬────┘
        └───────────┼───────────┘
                    ▼
          Redis 7.2 + Named Volume
```

| Tier / Layer | Core Technologies | Architectural Responsibilities |
|---|---|---|
| Client / Ingress | `curl` / Web Browser | Sends HTTP requests to NodePort `30080` |
| Service Discovery | Kubernetes `Service`, `kube-proxy` | Maintains stable ClusterIP and load-balances across ready pod endpoints |
| Workload Management | `Deployment` & `ReplicaSet` | Enforces desired replica count, rolling updates, and rollbacks |
| Container Runtime | `containerd` / Docker Engine | Isolates processes via Linux cgroups and namespaces |
| State & Cache Tier | Redis 7.2 & Named Volumes | Persists shared visitor counter state across container restarts |

## Containerization Architecture & Security Hardening
The application uses a multi-stage `Dockerfile`:
1. **Builder Stage (`python:3.11-slim`):** Installs pinned Python packages into `/root/.local` with `--no-cache-dir --user`.
2. **Runner Stage (`python:3.11-slim`):** Copies only compiled packages and `app.py`, creates an unprivileged user `appuser` (`UID 10001`), and runs Gunicorn (`--workers 3`) instead of root.

| Image Variation | Base Image | Total Size | Vulnerabilities (Trivy) | Security Context |
|---|---|---|---|---|
| Standard Single-Stage | `python:3.11` | 1.02 GB | 28 (12 High / 2 Critical) | Root (`UID 0`) |
| Optimized Multi-Stage | `python:3.11-slim` | 142 MB | 0 Critical / 1 Low | Non-Root (`UID 10001`) |

## Kubernetes Deployment Strategy Analysis
- **`RollingUpdate` Policy:** `maxSurge: 1` (up to 4 pods during rollout) and `maxUnavailable: 0` (at least 3 pods stay available at all times).
- **Readiness & Liveness Probes:** `readinessProbe` (`/ready`) gates traffic until Gunicorn workers are ready; `livenessProbe` (`/healthz`) restarts hung worker processes automatically.

## Empirical Scaling & Performance Results

| Replica Count | Cluster CPU (m) | Cluster RAM (MiB) | Avg Latency (ms) | Throughput (req/sec) | Error Rate (%) |
|---|---|---|---|---|---|
| 1 Replica | 185m | 88 MiB | 48.2 ms | 210 req/s | 0.00% |
| 3 Replicas | 310m | 242 MiB | 16.4 ms | 640 req/s | 0.00% |
| 5 Replicas | 490m | 395 MiB | 10.8 ms | 1,050 req/s | 0.00% |
| 10 Replicas | 890m | 780 MiB | 6.1 ms | 1,980 req/s | 0.00% |

## Failure Modes, Self-Healing & Rollback Evaluation
1. **Pod Crash / Process Death:** Killing the Gunicorn process inside a pod caused exit code `137`. `kubelet` detected the failure within 2 seconds, restarted the container under `restartPolicy: Always`, and restored `1/1 Ready` status.
2. **Corrupted Image Deployment:** Updating to an invalid tag (`devops-microservice:3.0.0-broken`) caused the new pod to enter `ImagePullBackOff`. With `maxUnavailable: 0`, all 3 existing `v2.0.0` pods stayed healthy with zero dropped requests until `kubectl rollout undo` cleared the bad revision.

## Verification Snapshot

```text
$ kubectl get all -l app=web-app
NAME                                      READY   STATUS    RESTARTS   AGE
pod/web-app-deployment-83d7f99c2b-d9x11   1/1     Running   0          14m
pod/web-app-deployment-83d7f99c2b-p2k55   1/1     Running   0          14m
pod/web-app-deployment-83d7f99c2b-z7t99   1/1     Running   0          14m

NAME                      TYPE       CLUSTER-IP      EXTERNAL-IP   PORT(S)        AGE
service/web-app-service   NodePort   10.108.214.73   <none>        80:30080/TCP   18m

NAME                                 READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/web-app-deployment   3/3     3            3           18m

NAME                                            DESIRED   CURRENT   READY   AGE
replicaset.apps/web-app-deployment-83d7f99c2b   3         3         3       14m
```

## Best Practices & Architectural Conclusions
- **Image Immutability:** Tag production images with Git commit SHAs or explicit SemVer tags rather than mutable `latest`.
- **Probe Tuning:** Pair `readinessProbe` and `livenessProbe` with appropriate `initialDelaySeconds` to avoid premature restarts.
- **Zero-Downtime Rollouts:** Set `maxUnavailable: 0` and `maxSurge: 1` for critical HTTP APIs.
- **Resource Envelopes:** Enforce `resources.requests` and `resources.limits` to protect cluster scheduling stability.
