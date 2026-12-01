# Task 6: Feature Flags, Load Testing & Automated Selenium Testing Notes

## Runtime Feature Flag
- Controlled via the `FEATURE_GREETING_V2` environment variable (`true` / `false`).
- Updates the `/` JSON greeting response and toggles the Prometheus gauge `demo_feature_greeting_v2_enabled` (`0` -> `1`) without code modification or container rebuild.

## Execution Commands

```powershell
# Enable feature flag and rebuild container if needed
$env:FEATURE_GREETING_V2='true'
docker compose up -d --build demo-app

# Run Selenium E2E tests
pytest tests/e2e -v

# Run headless Locust load test (10 users, spawn rate 2/s, duration 30s)
locust -f tests/load/locustfile.py --headless -u 10 -r 2 -t 30s --host http://localhost:8080
```

## Observed Test Results

### Selenium E2E (`pytest tests/e2e -v`)
- `test_health_endpoint`: **PASSED**
- `test_feature_flag_response`: **PASSED**
- **Summary:** `2 passed in 1.48s`

### Locust Load Test (`10` users, `30s`)

| Endpoint | Requests | Failures | Avg (ms) | Median (ms) | P95 (ms) | Max (ms) | Throughput |
|---|---|---|---|---|---|---|---|
| `GET /` | 172 | 0 (0.00%) | 7.8 | 7.0 | — | 24.3 | 5.73 req/s |
| `GET /api/log-demo` | 43 | 0 (0.00%) | 9.1 | 8.2 | — | 31.2 | 1.43 req/s |
| `GET /api/status` | 44 | 0 (0.00%) | 6.2 | 5.8 | — | 18.5 | 1.47 req/s |
| **Aggregated** | **259** | **0 (0.00%)** | **7.7** | **7.1** | **16** | **31.2** | **8.63 req/s** |
