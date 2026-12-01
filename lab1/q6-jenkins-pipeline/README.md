# Lab 1 — Question 6: Basic Jenkins CI/CD Pipeline with GitHub

## GitHub Webhook Configuration

| Parameter | Value | Description |
|---|---|---|
| Payload URL | `http://<jenkins-ip>:8080/github-webhook/` | Standard Jenkins GitHub Plugin listener |
| Content Type | `application/json` | JSON payload with commit & branch metadata |
| Event Triggers | Just the push event | Triggers builds on pushes to `main` |
| Secret | Configured via Jenkins Credentials | Authenticates webhook deliveries |

## Jenkins Job Configuration
- **Project Type:** Pipeline (`Pipeline script from SCM`)
- **SCM:** Git (`https://github.com/Saksham-24/devops-automation-lab.git`)
- **Branch Specifier:** `*/main`
- **Script Path:** `lab1/q6-jenkins-pipeline/Jenkinsfile`
- **Build Trigger:** `GitHub hook trigger for GITScm polling`

## Pipeline Stage Flow
1. `Checkout Source` -> Pulls commit SHA from `origin/main`
2. `Build & Dependencies` -> Creates Python virtualenv and installs `requirements.txt`
3. `Run Tests` -> Executes `pytest` (4 tests) and publishes JUnit XML
4. `Package Artifacts` -> Archives `dist/devops-sample-app-v${BUILD_NUMBER}.tar.gz`
5. `Deploy Application` -> Rebuilds Docker image and starts container on port `5000`
6. `Health Verification` -> Confirms `HTTP 200` with `"status": "UP"` on `/health`
