from fastapi.testclient import TestClient

from alphaforge.api.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_endpoint() -> None:
    response = client.get("/ready")

    assert response.status_code == 200
    assert "database_connected" in response.json()


def test_metrics_endpoint() -> None:
    response = client.get("/metrics")

    assert response.status_code == 200
    body = response.json()
    assert "uptime_seconds" in body
    assert "registered_factors" in body
    assert "available_endpoints" in body
