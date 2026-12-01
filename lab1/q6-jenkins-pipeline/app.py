"""DevOps Lab 1 sample Flask application with /, /health, and /metrics endpoints."""

import os
from flask import Flask, jsonify

app = Flask(__name__)
REQUEST_COUNTER = 0


@app.get("/")
def index():
    global REQUEST_COUNTER
    REQUEST_COUNTER += 1
    return jsonify(
        {
            "app": "devops-sample-app",
            "version": os.getenv("APP_VERSION", "1.0.0"),
            "status": "running",
        }
    ), 200


@app.get("/health")
def health():
    return jsonify({"status": "UP"}), 200


@app.get("/metrics")
def metrics():
    return jsonify({"requests_total": REQUEST_COUNTER}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
