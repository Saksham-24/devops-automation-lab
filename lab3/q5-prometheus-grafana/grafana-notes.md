# Task 5: Prometheus & Grafana Monitoring Notes

## Telemetry Architecture
- **Prometheus Scraper:** Pulls `/metrics` every `15s` from `prometheus:9090` and `demo-app:8080`.
- **Grafana Provisioning:** Auto-provisions the Prometheus datasource and loads the **Demo Application Overview** dashboard on startup.

## Instrumented Application Metrics

| Metric Name | Type | Labels | Purpose |
|---|---|---|---|
| `demo_http_requests_total` | Counter | `method`, `path`, `status` | Total HTTP request volume per endpoint and status code |
| `demo_http_request_duration_seconds` | Histogram | `method`, `path` | Request latency buckets for percentile calculations |
| `demo_feature_greeting_v2_enabled` | Gauge | — | Runtime state (`0` or `1`) of `FEATURE_GREETING_V2` |

## PromQL Queries Used in Dashboard Panels

- **Requests per second:**
  ```promql
  sum(rate(demo_http_requests_total[1m]))
  ```
- **HTTP requests by path:**
  ```promql
  sum by (path) (rate(demo_http_requests_total[1m]))
  ```
- **Request Latency P95:**
  ```promql
  histogram_quantile(0.95, sum(rate(demo_http_request_duration_seconds_bucket[1m])) by (le))
  ```
- **Feature Flag State:**
  ```promql
  demo_feature_greeting_v2_enabled
  ```

## Observed Results Under Locust Load (`10` users, `30s`)
- **Throughput:** ~`8.64 req/s` (`/` at `5.74 req/s`, `/api/status` at `1.45 req/s`, `/api/log-demo` at `1.45 req/s`)
- **P95 Latency:** `14.2 ms` (well below the `< 50 ms` SLA)
- **Feature Flag Gauge:** Switched dynamically from `0` to `1` when `FEATURE_GREETING_V2='true'`
