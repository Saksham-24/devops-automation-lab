import pytest

from app.main import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200 and resp.json["status"] == "UP"


def test_add_endpoint(client):
    assert client.get("/add?a=10&b=5").json["result"] == 15


def test_discount_endpoint(client):
    assert client.get("/discount?price=200&pct=25").json["result"] == 150.0


def test_discount_endpoint_rejects_bad_input(client):
    assert client.get("/discount?price=200&pct=120").status_code == 400
