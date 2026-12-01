import os
import socket
from flask import Flask, jsonify

app = Flask(__name__)

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
APP_ENV = os.getenv("APP_ENV", "production")
HOSTNAME = socket.gethostname()
REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))


def get_visitor_count():
    if not REDIS_HOST:
        return None
    try:
        import redis

        client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, socket_timeout=1)
        return int(client.incr("visitor_count"))
    except Exception:
        return None


@app.route("/")
def index():
    payload = {
        "status": "success",
        "message": "DevOps Containerized Microservice",
        "environment": APP_ENV,
        "version": APP_VERSION,
        "hostname": HOSTNAME,
    }
    count = get_visitor_count()
    if count is not None:
        payload["visitor_count"] = count
    return jsonify(payload), 200


@app.route("/ready")
def ready():
    return jsonify({"status": "ready", "version": APP_VERSION}), 200


@app.route("/healthz")
def health():
    return jsonify({"status": "healthy", "version": APP_VERSION}), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
