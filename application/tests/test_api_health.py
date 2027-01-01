from fastapi.testclient import TestClient

from application.api.main import create_app


client = TestClient(create_app())


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_readiness_endpoint():
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json()["status"] == "ready"


def test_correlation_id_is_generated():
    response = client.get("/ready")

    assert response.headers.get("X-Correlation-ID")
    assert response.json()["correlation_id"] == response.headers["X-Correlation-ID"]


def test_correlation_id_is_propagated():
    correlation_id = "test-correlation-123"

    response = client.get(
        "/ready",
        headers={"X-Correlation-ID": correlation_id},
    )

    assert response.status_code == 200
    assert response.headers["X-Correlation-ID"] == correlation_id


def test_invalid_correlation_id_is_replaced():
    response = client.get(
        "/ready",
        headers={"X-Correlation-ID": "x" * 129},
    )

    assert response.status_code == 200
    assert len(response.headers["X-Correlation-ID"]) == 36
