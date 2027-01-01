import tempfile
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from application.api.auth import require_api_key
from application.schemas.document import DocumentUploadResponse
from application.services.storage.local import LocalStorage

router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Documents"],
    dependencies=[Depends(require_api_key)],
)

MAX_FILE_SIZE = 10 * 1024 * 1024
CHUNK_SIZE = 1024 * 1024


def get_storage() -> LocalStorage:
    return LocalStorage()


@router.post(
    "",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    file: UploadFile = File(...),
    storage: LocalStorage = Depends(get_storage),
) -> DocumentUploadResponse:

    filename = Path(file.filename or "").name

    if not filename or Path(filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=415,
            detail="Only PDF files are supported",
        )

    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=415,
            detail="Content-Type must be application/pdf",
        )

    document_id = str(uuid4())
    size_bytes = 0

    try:
        with tempfile.SpooledTemporaryFile(max_size=MAX_FILE_SIZE) as temporary:
            while True:
                chunk = await file.read(CHUNK_SIZE)

                if not chunk:
                    break

                size_bytes += len(chunk)

                if size_bytes > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="File exceeds the 10 MB size limit",
                    )

                temporary.write(chunk)

            if size_bytes == 0:
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded file is empty",
                )

            temporary.seek(0)

            if temporary.read(5) != b"%PDF-":
                raise HTTPException(
                    status_code=415,
                    detail="Invalid PDF file signature",
                )

            temporary.seek(0)

            try:
                storage.save(document_id, temporary, ".pdf")
            except OSError as exc:
                raise HTTPException(
                    status_code=500,
                    detail="Document storage failed",
                ) from exc

    finally:
        await file.close()

    return DocumentUploadResponse(
        document_id=document_id,
        filename=filename,
        content_type="application/pdf",
        size_bytes=size_bytes,
        status="uploaded",
        created_at=datetime.now(timezone.utc),
    )
