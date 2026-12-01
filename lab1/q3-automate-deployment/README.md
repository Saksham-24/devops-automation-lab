# Lab 1 — Question 3: Automating Application Deployment with Jenkins

## Objective
Configure build triggers, idempotent container deployment (`deploy.sh`), and Jenkins `post` actions so only tested builds are deployed and verified automatically.

## Jenkins Build Triggers

| Trigger Mechanism | Jenkinsfile Syntax | Best Use Case |
|---|---|---|
| GitHub Push Webhook | `githubPush()` | Instant event-driven builds on push |
| SCM Polling | `pollSCM('H/5 * * * *')` | Fallback polling every 5 minutes inside firewalled networks |
| Scheduled Builds | `cron('H 2 * * *')` | Nightly regression builds |

## Deployment Script
See [`deploy.sh`](./deploy.sh), which stops and removes any stale `devops-sample-app` container, builds `devops-sample-app:latest`, launches the container on port `5000`, and polls `http://localhost:5000/health` until `"UP"` is returned.

## Jenkins Post-Build Actions

```groovy
post {
    always {
        junit allowEmptyResults: true, testResults: 'test-results.xml'
        cleanWs deleteDirs: true, notFailBuild: true
    }
    success {
        archiveArtifacts artifacts: 'dist/*.tar.gz', fingerprint: true
        echo "Build #${BUILD_NUMBER} deployed and verified!"
    }
    failure {
        echo "CRITICAL: Deployment failed."
    }
}
```
