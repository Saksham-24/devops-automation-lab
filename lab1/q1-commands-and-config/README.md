# Lab 1 — Question 1: Comprehensive Record of Commands, Configurations & Observations

| Field | Details |
|---|---|
| **Course / Lab** | DevOps Lab 1 (Foundations & Continuous Integration) |
| **Assessment** | Question 1 |
| **Student** | Saksham Sehrawat (Roll No. 2301730235) |
| **Environment** | Ubuntu 22.04.4 LTS (WSL2) / Git 2.53.0 / Jenkins 2.450+ LTS / Docker 29 |

## Environment Specification

| Component | Software / Tool | Version / Specification |
|---|---|---|
| Operating System | Ubuntu Linux / WSL2 | 22.04.4 LTS (Kernel 5.15+) |
| Version Control | Git SCM / GitHub | Git 2.x / Remote `origin` |
| Automation Server | Jenkins LTS | 2.450+ (OpenJDK 17 LTS) |
| Container Engine | Docker CE | Docker 29.x |
| Application Stack | Python / Flask / Pytest | Python 3.11+ / Flask / Pytest |

## Phase 1: Linux Environment Preparation & Global Git Configuration

```bash
sudo apt update && sudo apt install -y git curl wget openjdk-17-jdk

git config --global user.name "Saksham Sehrawat"
git config --global user.email "saksham@example.com"
git config --global init.defaultBranch main
git config --list --show-origin
```

## Phase 2: Jenkins Installation & Daemon Configuration (Ubuntu Linux)

```bash
curl -fsSL https://pkg.jenkins.io/debian-stable/jenkins.io-2023.key | sudo tee \
  /usr/share/keyrings/jenkins-keyring.asc > /dev/null

echo "deb [signed-by=/usr/share/keyrings/jenkins-keyring.asc] https://pkg.jenkins.io/debian-stable binary/" | sudo tee \
  /etc/apt/sources.list.d/jenkins.list > /dev/null

sudo apt update && sudo apt install -y jenkins
sudo systemctl enable jenkins && sudo systemctl start jenkins
sudo systemctl status jenkins --no-pager

sudo cat /var/lib/jenkins/secrets/initialAdminPassword
```

## Phase 3: Repository Lifecycle, Feature Branching & Merging

```bash
git init -b main
git add .
git commit -m "feat: Initial commit of DevOps Lab 1 application and CI/CD pipeline"

git checkout -b feature/enhance-ui-metrics
git add app.py test_app.py
git commit -m "feat(metrics): add /metrics monitoring endpoint and test coverage"

git checkout main
git merge --no-ff feature/enhance-ui-metrics -m "merge: Merge branch 'feature/enhance-ui-metrics' into main"

git remote add origin https://github.com/Saksham-24/devops-automation-lab.git
git push -u origin main
```

### Commit Graph (`git log --graph --oneline --all --decorate`)

```text
*   93a862a (HEAD -> main) merge: Merge branch 'feature/enhance-ui-metrics' into main
|\
| * 1a63744 (feature/enhance-ui-metrics) feat(metrics): add /metrics monitoring endpoint and test coverage
|/
* fb5fb47 feat: Initial commit of DevOps Lab 1 application and CI/CD pipeline
```

## Key Engineering Observations
1. **GPG Keyring Modernization:** Placing signing keys under `/usr/share/keyrings/` isolates repository trust instead of using deprecated `apt-key`.
2. **Branch Topology Preservation:** Using `git merge --no-ff` retains explicit feature branch history for audits.
3. **Webhook Efficiency:** GitHub push webhooks trigger builds immediately without polling overhead.
4. **Idempotent Container Deployment:** Stopping and removing existing containers before recreating avoids TCP port conflicts on port `5000`.
5. **Runtime Health Verification:** Verifying `HTTP 200` and `"UP"` on `/health` confirms application readiness, not merely container process start.
