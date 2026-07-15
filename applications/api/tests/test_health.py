from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_root_endpoint() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["service"] == "Enterprise AI Knowledge Platform"


def test_health_endpoint() -> None:
    response = client.get("/api/v1/health")
    body = response.json()

    assert response.status_code == 200
    assert body["status"] == "healthy"
    assert body["service"] == "Enterprise AI Knowledge Platform"
    assert body["version"] == "0.2.0"


def test_readiness_endpoint() -> None:
    response = client.get("/api/v1/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}