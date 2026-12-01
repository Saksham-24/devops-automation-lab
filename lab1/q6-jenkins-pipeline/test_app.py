import pytest

from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()


def test_index(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.json["status"] == "running"


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json["status"] == "UP"


def test_metrics_increments(client):
    before = client.get("/metrics").json["requests_total"]
    client.get("/")
    after = client.get("/metrics").json["requests_total"]
    assert after == before + 1


def test_unknown_route_returns_404(client):
    assert client.get("/nonexistent").status_code == 404
