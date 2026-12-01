# Lab 1 — Question 5: Version Control Setup, Branching & GitHub Integration

## Step-by-Step Git Workflow

### 1. Initialize Repository & Initial Commit
```bash
git init -b main
git add .
git commit -m "feat: Initial commit of DevOps Lab 1 application and CI/CD pipeline"
```

### 2. Feature Branching & Development
```bash
git checkout -b feature/enhance-ui-metrics
# Added /metrics monitoring endpoint and unit tests
git add app.py test_app.py
git commit -m "feat(metrics): add /metrics monitoring endpoint and test coverage"
```

### 3. Non-Fast-Forward Merge into `main`
```bash
git checkout main
git merge --no-ff feature/enhance-ui-metrics -m "merge: Merge branch 'feature/enhance-ui-metrics' into main"
```

### 4. Push to Remote GitHub Repository
```bash
git remote add origin https://github.com/Saksham-24/devops-automation-lab.git
git push -u origin main
git push -u origin feature/enhance-ui-metrics
```

## Verified Commit Topology Graph

```text
*   93a862a (HEAD -> main) merge: Merge branch 'feature/enhance-ui-metrics' into main
|\
| * 1a63744 (feature/enhance-ui-metrics) feat(metrics): add /metrics monitoring endpoint and test coverage
|/
* fb5fb47 feat: Initial commit of DevOps Lab 1 application and CI/CD pipeline
```

## Key Takeaways
- **`--no-ff` Merges:** Preserves explicit feature branch history for code review traceability.
- **Conventional Commits:** Separating `feat`, `feat(metrics)`, and `merge` commits makes change auditing straightforward.
