# Lab 1 — Question 2: Comprehensive CI/CD Pipeline Workflow Report

| Field | Details |
|---|---|
| **Course / Lab** | DevOps Lab 1 (Foundations & Continuous Integration) |
| **Assessment** | Question 2 (Workflow Report) |
| **Student** | Saksham Sehrawat (Roll No. 2301730235) |

## Executive Summary
The CI/CD pipeline establishes a deterministic, zero-touch release cycle: every push to `main` triggers a GitHub webhook to Jenkins, which checks out the exact commit SHA, sets up an isolated Python virtual environment, runs automated unit tests, packages a release tarball, deploys the containerized Flask microservice on port `5000`, and verifies runtime health via `/health`.

## Pipeline Architecture Schematic

```text
1. SCM: GitHub Remote (push to main)
        │  HTTP POST Webhook (commit SHA payload)
        ▼
2. CI/CD SERVER: Jenkins LTS (Pipeline Controller)
   ├─ Stage 1: Checkout      -> git checkout scm
   ├─ Stage 2: Build & Env   -> python3 -m venv && pip install -r requirements.txt
   ├─ Stage 3: Run Tests     -> pytest -v --junitxml=test-results.xml (4 unit tests)
   ├─ Stage 4: Package       -> tar -czf dist/devops-sample-app-v${BUILD_NUMBER}.tar.gz
   ├─ Stage 5: Deploy        -> ./deploy.sh (Docker build & run on :5000)
   ├─ Stage 6: Healthcheck   -> curl -sf http://localhost:5000/health | grep '"UP"'
   └─ Post-Build Actions     -> JUnit test report, archiveArtifacts, cleanWs
        │
        ▼
3. RUNTIME CONTAINER: Docker Engine (Port 5000:5000)
   Live Endpoints: /  |  /health  |  /metrics
```

## Pipeline Stages & Quality Gates

| Stage | Core Responsibility | Executed Action | Quality Gate |
|---|---|---|---|
| **1. Checkout** | Fetch target branch from remote | `checkout scm` | Valid commit SHA |
| **2. Build & Env** | Isolate Python dependencies | `python3 -m venv && pip install` | Zero dependency errors |
| **3. Run Tests** | Execute automated unit tests | `pytest --junitxml=test-results.xml` | 100% test pass rate (`4/4`) |
| **4. Package** | Archive release tarball | `tar -czf dist/devops-sample-app-v${BUILD_NUMBER}.tar.gz` | Valid archive created |
| **5. Deploy** | Rebuild and run container | `./deploy.sh` | Docker exit code `0` |
| **6. Healthcheck** | Live runtime HTTP smoke test | `curl -sf http://localhost:5000/health` | `HTTP 200` (`"status": "UP"`) |

## Execution Metrics

| Execution Metric | Measured Value | Target / Benchmark | Result |
|---|---|---|---|
| Total Pipeline Duration | `19.0 seconds` | `< 5.0 minutes` | Optimal |
| Unit Test Pass Rate | `4 / 4 Passed (100%)` | `100%` pass gate | Passed |
| Artifact Generation | `devops-sample-app.tar.gz` | Fingerprinted build bundle | Verified |
| Container Health Status | `HTTP 200 ("UP")` | Responsive `/health` | Healthy |

## Key Engineering Observations
- **Fast Feedback Loop:** Test regressions fail the pipeline within seconds before packaging or deployment runs.
- **Artifact Traceability:** Build-numbered tarballs tie deployed artifacts directly to Jenkins build metadata and Git commit SHAs.
- **Workspace Hygiene:** `cleanWs` in the `always` post block keeps Jenkins worker disk utilization bounded.
