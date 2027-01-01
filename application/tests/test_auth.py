from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from application.api.auth import require_api_key


app = FastAPI()


@app.get("/protected")
async def protected_route(_: None = Depends(require_api_key)):
    return {"status": "authorized"}


client = TestClient(app)


def test_authentication_rejects_missing_api_key(monkeypatch):
    monkeypatch.setenv("DOCUMENT_API_KEY", "test-secret-key")

    response = client.get("/protected")

    assert response.status_code == 401


def test_authentication_rejects_invalid_api_key(monkeypatch):
    monkeypatch.setenv("DOCUMENT_API_KEY", "test-secret-key")

    response = client.get(
        "/protected",
        headers={"X-API-Key": "wrong-key"},
    )

    assert response.status_code == 401


def test_authentication_accepts_valid_api_key(monkeypatch):
    monkeypatch.setenv("DOCUMENT_API_KEY", "test-secret-key")

    response = client.get(
        "/protected",
        headers={"X-API-Key": "test-secret-key"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "authorized"


def test_authentication_fails_closed_without_configuration(monkeypatch):
    monkeypatch.delenv("DOCUMENT_API_KEY", raising=False)

    response = client.get(
        "/protected",
        headers={"X-API-Key": "test-secret-key"},
    )

    assert response.status_code == 503
