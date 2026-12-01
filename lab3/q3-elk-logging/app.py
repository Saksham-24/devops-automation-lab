"""Flask microservice with structured JSON logging, runtime feature flag, and Prometheus metrics."""

import json
import logging
import os
import sys
import time
from datetime import datetime, timezone

from flask import Flask, Response, g, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest

SERVICE_NAME = os.getenv("SERVICE_NAME", "demo-app")


class JsonFormatter(logging.Formatter):
    """Formats log records as single-line JSON for Filebeat/Logstash ingestion."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "level": record.levelname,
            "service": SERVICE_NAME,
            "event": getattr(record, "event", "application_log"),
            "message": record.getMessage(),
        }
        return json.dumps(payload)


handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
logger = logging.getLogger(SERVICE_NAME)
logger.setLevel(logging.INFO)
logger.handlers = [handler]
logger.propagate = False

REQUEST_COUNT = Counter(
    "demo_http_requests_total",
    "Total HTTP requests processed by the demo application",
    ["method", "path", "status"],
)
REQUEST_LATENCY = Histogram(
    "demo_http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
)
FEATURE_GREETING_V2_GAUGE = Gauge(
    "demo_feature_greeting_v2_enabled",
    "1 if FEATURE_GREETING_V2 is enabled, else 0",
)


def is_greeting_v2_enabled() -> bool:
    return os.getenv("FEATURE_GREETING_V2", "false").strip().lower() in {"1", "true", "yes", "on"}


app = Flask(__name__)


@app.before_request
def start_timer():
    g.start_time = time.perf_counter()
    FEATURE_GREETING_V2_GAUGE.set(1 if is_greeting_v2_enabled() else 0)


@app.after_request
def record_metrics(response):
    if hasattr(g, "start_time") and request.path != "/metrics":
        duration = time.perf_counter() - g.start_time
        REQUEST_COUNT.labels(request.method, request.path, str(response.status_code)).inc()
        REQUEST_LATENCY.labels(request.method, request.path).observe(duration)
    return response


@app.route("/")
def home():
    v2 = is_greeting_v2_enabled()
    greeting = (
        "Welcome to Demo App v2 (Feature Flag Enabled)"
        if v2
        else "Welcome to Demo App v1"
    )
    logger.info("homepage served", extra={"event": "homepage"})
    return jsonify(
        {
            "service": SERVICE_NAME,
            "greeting": greeting,
            "feature_greeting_v2": v2,
            "status": "ok",
        }
    ), 200


@app.route("/health")
def health():
    return jsonify({"status": "UP", "service": SERVICE_NAME}), 200


@app.route("/api/status")
def api_status():
    v2 = is_greeting_v2_enabled()
    logger.info("status endpoint queried", extra={"event": "status_check"})
    return jsonify(
        {
            "service": SERVICE_NAME,
            "status": "healthy",
            "feature_greeting_v2": v2,
        }
    ), 200


@app.route("/api/log-demo")
def log_demo():
    logger.info("demonstration log event created", extra={"event": "lab_log_demo"})
    return jsonify({"logged": True, "event": "lab_log_demo"}), 200


@app.route("/metrics")
def metrics():
    FEATURE_GREETING_V2_GAUGE.set(1 if is_greeting_v2_enabled() else 0)
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    app.run(host="0.0.0.0", port=port)
