import pytest
from fastapi.testclient import TestClient

from application.api.auth import require_api_key
from application.api.main import create_app
from application.api.routes import documents
from application.services.storage.local import LocalStorage


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DOCUMENT_API_KEY", "test-secret-key")

    app = create_app()

    app.dependency_overrides[documents.get_storage] = (
        lambda: LocalStorage(tmp_path)
    )

    app.dependency_overrides[require_api_key] = lambda: None

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def test_upload_valid_pdf(client, tmp_path):
    content = b"%PDF-1.4 synthetic invoice content"

    response = client.post(
        "/api/v1/documents",
        headers={"X-API-Key": "test-secret-key"},
        files={
            "file": (
                "invoice.pdf",
                content,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["filename"] == "invoice.pdf"
    assert data["content_type"] == "application/pdf"
    assert data["size_bytes"] == len(content)
    assert data["status"] == "uploaded"

    document_id = data["document_id"]
    stored_file = tmp_path / f"{document_id}.pdf"

    assert stored_file.exists()
    assert stored_file.read_bytes() == content


def test_upload_rejects_non_pdf_extension(client):
    response = client.post(
        "/api/v1/documents",
        headers={"X-API-Key": "test-secret-key"},
        files={
            "file": (
                "invoice.exe",
                b"test content",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 415


def test_upload_rejects_invalid_pdf_signature(client):
    response = client.post(
        "/api/v1/documents",
        headers={"X-API-Key": "test-secret-key"},
        files={
            "file": (
                "invoice.pdf",
                b"not a real PDF",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 415


def test_upload_rejects_empty_file(client):
    response = client.post(
        "/api/v1/documents",
        headers={"X-API-Key": "test-secret-key"},
        files={
            "file": (
                "invoice.pdf",
                b"",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400


def test_upload_rejects_file_over_size_limit(client):
    content = b"%PDF-1.4" + b"A" * (10 * 1024 * 1024)

    response = client.post(
        "/api/v1/documents",
        headers={"X-API-Key": "test-secret-key"},
        files={
            "file": (
                "large-invoice.pdf",
                content,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 413


def test_upload_rejects_missing_api_key(monkeypatch):
    monkeypatch.setenv("DOCUMENT_API_KEY", "test-secret-key")

    app = create_app()

    with TestClient(app) as test_client:
        response = test_client.post(
            "/api/v1/documents",
            files={
                "file": (
                    "invoice.pdf",
                    b"%PDF-1.4 test",
                    "application/pdf",
                )
            },
        )

    assert response.status_code == 401
