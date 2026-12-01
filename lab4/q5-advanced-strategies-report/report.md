# Experiment 4.5: Advanced Deployment Strategies Report

**Blue-Green, Canary, GitOps, Secret Management and Disaster Recovery**

| Field | Value |
|---|---|
| **Student** | Saksham Sehrawat (Roll No. 2301730235) |
| **Course** | DevOps and Automation Lab (B.Tech CSE AI & ML) |
| **Institution** | K.R. Mangalam University, Gurugram |

## 1. Objective & Overview
This report compares five enterprise DevOps practices using measured results from live laboratory experiments:

| Approach | Core Idea | Category |
|---|---|---|
| **Blue-Green** | Two identical environments; switch all traffic from old (blue) to new (green) atomically | Release strategy |
| **Canary** | Shift a small, growing percentage of traffic to the new version; promote or roll back on metrics | Release strategy |
| **GitOps** | Git holds desired state; a pull agent continuously reconciles the live system to match | Delivery model |
| **Secret Management** | Credentials stay out of plain-text Git/code; encrypted or fetched from a vault at runtime | Security practice |
| **Disaster Recovery** | Automated backups, verified restores, and failover to satisfy defined RPO and RTO targets | Resilience practice |

## 2. Comparative Analysis

| Criterion | Blue-Green | Canary | GitOps |
|---|---|---|---|
| **Downtime** | Zero (100% availability measured) | Zero | Depends on underlying rollout controller |
| **User exposure to bad release** | 100% of users at once | Small slice (5%–10% initially) | Same as underlying strategy |
| **Rollback speed** | Instant (`15 ms` router switch) | Instant (shift weight to `0%`) | ~1 poll cycle via `git revert` |
| **Infrastructure cost** | High (`2x` environments) | Low (few extra instances) | Low (single agent) |
| **Complexity** | Low to medium | High (metrics, analysis, weighted routing) | Medium (repo structure, agent, secrets) |
| **Issue detection** | Pre-switch smoke tests only | Live user traffic SLO metrics | Configuration drift & syntax errors |
| **Best suited for** | Critical apps needing instant rollback | High-traffic services, risky changes | Kubernetes/multi-cluster fleets, auditability |

## 3. Summary of Measured Experimental Evidence

| Approach | Key Metric | Measured Result |
|---|---|---|
| **Blue-Green (Exp 4.3)** | Availability during release / rollback time | `100%` (`0` of `1,399` failed) / `15 ms` |
| **In-place (baseline)** | Availability during release | `58.33%` (`240` of `576` failed) |
| **Canary (`canary.py` & Exp 4.7)** | Exposure before faulty build halted | `5%` of traffic (`1` analysis window) |
| **GitOps (Exp 4.4)** | Drift correction / rollback via `git revert` | ~`1 s` / ~`1 s` |
| **Secret Management (`secret_tool.py` & Exp 4.6)** | Plain-text secrets reaching Git | `0` (scanner blocks leaks; ciphertext/vault only) |
| **Disaster Recovery (Exp 4.1)** | Restore RTO / Failover RTO / RPO | `0.056 s` / `1.00 s` / `1 h` (backup interval) |

## 4. Risk Analysis & Mitigations

| Approach | Key Risk | L | I | Mitigation |
|---|---|---|---|---|
| **Blue-Green** | Bug missed by smoke tests hits all users | M | H | Strong automated tests on green; keep blue warm; pair with canary |
| **Blue-Green** | Incompatible DB schema change breaks rollback | M | H | Expand-and-contract backward-compatible migrations |
| **Canary** | Bad thresholds promote faulty build | M | H | Compare canary vs live baseline with minimum sample thresholds |
| **GitOps** | Faulty commit auto-syncs across cluster | M | H | PR reviews, CI manifest validation, protected `main` branch |
| **Secret Mgmt** | Plain-text secret committed to Git history | M | H | Pre-commit & CI scanners (`secret_tool.py scan`); immediate rotation |
| **DR** | Backups exist but fail during restore | M | H | SHA-256 checksums + scheduled automated restore drills |

## 5. Recommendations & Conclusion
1. **Use GitOps** (`reconciler.py` / Argo CD) as the declarative delivery backbone with continuous drift self-healing.
2. **Match release strategy to risk:** Blue-Green for instant `15 ms` rollback simplicity; Canary for high-traffic services needing bounded blast radius.
3. **Eliminate plain-text secrets:** Combine pre-commit secret scanning with encrypted manifests (SOPS/Sealed Secrets via `secret_tool.py`) or a runtime vault (OpenBao/HashiCorp Vault).
4. **Verify DR continuously:** Automate checksummed offsite backups and practice both restore and failover drills against explicit RPO/RTO targets.
