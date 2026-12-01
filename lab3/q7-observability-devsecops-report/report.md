# Lab 3: Monitoring, Logging & DevSecOps Report

**Automated Infrastructure, Observability Stack, DevSecOps Pipeline & Quality Assurance**

| Field | Value |
|---|---|
| **Student** | Saksham Sehrawat (Roll No. 2301730235) |
| **Course Activity** | Lab 3: Monitoring, Logging & DevSecOps |
| **Application** | Flask microservice with structured JSON logging and Prometheus metrics |
| **Infrastructure** | Docker Compose, Ansible automation, Terraform Docker provider |
| **Observability Stack** | Prometheus, Grafana, Elasticsearch, Logstash, Kibana, Filebeat |
| **Security & QA Controls** | Dynamic feature flags, Locust load testing, Selenium E2E, `pip-audit`, Semgrep, Trivy |

---

## 1. Infrastructure and Application Automation (Ansible)
Ansible automates host preparation (`ca-certificates`, `curl`, `git`, `docker.io`), enables the `docker` service, checks out the repository into `/opt/lab3-monitoring-devsecops`, and triggers a handler (`Start observability stack`) to bring up Docker Compose.

```bash
ansible-playbook -i ansible/inventory.ini ansible/site.yml --syntax-check
ansible-playbook -i ansible/inventory.ini ansible/site.yml --check
ansible-playbook -i ansible/inventory.ini ansible/site.yml
```
- **Observed Play Recap (`--check`):** `lab-target : ok=5 changed=2 unreachable=0 failed=0`

## 2. Scalable Infrastructure Provisioning (Terraform)
Terraform uses the `kreuzwerker/docker` provider (`~> 3.0`) to create an isolated bridge network (`lab3-tf-network`), build `lab3-demo-app:terraform`, and launch `var.replicas` (`1`–`5`) containers with sequential port mapping starting at `base_host_port` (`8180`, `8181`, ...).

```bash
terraform -chdir=terraform init
terraform -chdir=terraform plan -var="replicas=2"
terraform -chdir=terraform apply -var="replicas=2" -auto-approve
```
- **Plan Output:** `Plan: 4 to add, 0 to change, 0 to destroy.` (`http://localhost:8180`, `http://localhost:8181`).

## 3. Centralized Logging (ELK Stack)
The Flask app emits single-line JSON logs (`timestamp`, `level`, `service`, `event`, `message`) to `stdout`. Filebeat harvests Docker container logs and forwards them to Logstash on port `5044`. Logstash parses JSON into `app_event`, tags `pipeline: "lab3-centralized-logging"`, and indexes into Elasticsearch (`lab3-logs-YYYY.MM.dd`) for visualization in Kibana Discover (`lab3-logs-*`).

## 4. DevSecOps CI/CD Security Pipeline

| Security Control | Tooling | Policy & Observed Result |
|---|---|---|
| Dependency Scanning | `pip-audit -r requirements.txt` | 0 known CVEs across `Flask==3.0.3`, `prometheus-client==0.20.0`, `gunicorn==22.0.0` |
| Static Analysis (SAST) | `semgrep --config p/security-audit` | 42 rules across 4 files; 0 blocking findings |
| Filesystem / Container Scan | `trivy fs --severity HIGH,CRITICAL --exit-code 1 .` | 0 HIGH / 0 CRITICAL vulnerabilities |
| Least-Privilege Runtime | Non-root `appuser` (`UID 10001`) | Prevents root privilege escalation inside containers |

## 5. Monitoring and Visualization (Prometheus & Grafana)
Prometheus scrapes `/metrics` every `15s`. Grafana auto-provisions the Prometheus datasource and the **Demo Application Overview** dashboard tracking:
- `demo_http_requests_total` -> `8.64 req/s` under load
- `demo_http_request_duration_seconds` -> `14.2 ms` P95 latency (`< 50 ms` SLA)
- `demo_feature_greeting_v2_enabled` -> `1` when `FEATURE_GREETING_V2='true'`

## 6. Feature Flags, E2E & Load Testing
- **Selenium E2E (`pytest tests/e2e -v`):** `2 passed in 1.48s` (`test_health_endpoint`, `test_feature_flag_response`).
- **Locust Load Test (`10` users, `2/s` spawn rate, `30s`):** `259` total requests, `8.63 req/s`, `0.00%` failure rate, `7.1 ms` median, `16 ms` P95, `31 ms` max latency.

## 7. Conclusion
Combining declarative IaC (Ansible/Terraform), unified telemetry (Prometheus/Grafana + ELK), shift-left DevSecOps gates (`pip-audit`/Semgrep/Trivy), and automated Selenium + Locust validation delivers reproducible, observable, and secure microservice operations.
