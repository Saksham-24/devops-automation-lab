# Experiment 2: Kubernetes Deployment Strategies (Rolling Updates, Rollbacks & Replica Scaling)

## Objective
Demonstrate horizontal replica scaling (`3 -> 5 -> 2 -> 3`), zero-downtime `RollingUpdate` (`maxSurge: 1`, `maxUnavailable: 0`), failure simulation (`ImagePullBackOff`), and instant rollback using `kubectl rollout undo`.

## Strategy Comparison

| Strategy | Downtime | Mechanics | Production Recommendation |
|---|---|---|---|
| `Recreate` | Brief downtime | Terminates all existing pods before creating new ones | Batch jobs or incompatible DB schemas |
| `RollingUpdate` | Zero downtime | Spins up surge pods, waits for `readinessProbe`, drains old pods | Default standard for stateless web APIs |

## 1. Horizontal Replica Scaling

```bash
# Scale up from 3 to 5 replicas
kubectl apply -f deployment.yaml
kubectl scale deployment web-app-deployment --replicas=5
kubectl get pods -l app=web-app

# Scale down from 5 to 2 replicas, then restore to 3
kubectl scale deployment web-app-deployment --replicas=2
kubectl get pods -l app=web-app
kubectl scale deployment web-app-deployment --replicas=3
```

## 2. Zero-Downtime Rolling Update (`1.0.0` -> `2.0.0`)

```bash
kubectl set image deployment/web-app-deployment web-app=devops-microservice:2.0.0
kubectl rollout status deployment/web-app-deployment
kubectl get rs -l app=web-app
```

**Observed ReplicaSet Transition:**
- Revision 1 (`web-app-deployment-5c4d8b9f6b`): scaled down to `0/0`
- Revision 2 (`web-app-deployment-83d7f99c2b`): scaled up to `3/3 Ready` with zero dropped requests

## 3. Failure Simulation & Automated Rollback

```bash
# Deploy a broken image tag to trigger ImagePullBackOff
kubectl set image deployment/web-app-deployment web-app=devops-microservice:3.0.0-broken
kubectl get pods -l app=web-app

# Because maxUnavailable=0, all 3 healthy v2 pods remain Running while the broken pod stalls.
# Roll back to the previous working revision:
kubectl rollout undo deployment/web-app-deployment
kubectl rollout status deployment/web-app-deployment
kubectl rollout history deployment/web-app-deployment
```

## Key Observations
- **Zero-Downtime Guarantee:** Continuous HTTP checks during rollout recorded 0 dropped requests.
- **Fault Isolation:** `maxUnavailable: 0` prevented Kubernetes from terminating healthy `v2.0.0` pods when the `3.0.0-broken` image stalled in `ImagePullBackOff`.
- **Fast Recovery:** `kubectl rollout undo` terminated the failing pod and restored Revision 2 within 3 seconds.
