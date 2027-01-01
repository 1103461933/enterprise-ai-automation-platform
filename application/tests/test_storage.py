from io import BytesIO

import pytest

from application.services.storage.local import LocalStorage


def test_save_pdf(tmp_path):
    storage = LocalStorage(tmp_path)
    document_id = "12345678-1234-1234-1234-123456789012"
    content = b"%PDF-1.4 synthetic invoice"

    path = storage.save(document_id, BytesIO(content), ".pdf")

    assert path.exists()
    assert path.read_bytes() == content
    assert path.parent == tmp_path.resolve()


def test_delete_document(tmp_path):
    storage = LocalStorage(tmp_path)
    document_id = "12345678-1234-1234-1234-123456789012"

    path = storage.save(document_id, BytesIO(b"%PDF-test"), ".pdf")
    storage.delete(document_id, ".pdf")

    assert not path.exists()


def test_reject_invalid_document_id(tmp_path):
    storage = LocalStorage(tmp_path)

    with pytest.raises(ValueError, match="Invalid document ID"):
        storage.save("../malicious", BytesIO(b"test"), ".pdf")


def test_reject_unsupported_extension(tmp_path):
    storage = LocalStorage(tmp_path)

    with pytest.raises(ValueError, match="Unsupported file extension"):
        storage.save(
            "12345678-1234-1234-1234-123456789012",
            BytesIO(b"test"),
            ".exe",
        )


def test_prevent_overwriting_existing_document(tmp_path):
    storage = LocalStorage(tmp_path)
    document_id = "12345678-1234-1234-1234-123456789012"

    storage.save(document_id, BytesIO(b"original"), ".pdf")

    with pytest.raises(FileExistsError):
        storage.save(document_id, BytesIO(b"replacement"), ".pdf")

    path = tmp_path / f"{document_id}.pdf"
    assert path.read_bytes() == b"original"
