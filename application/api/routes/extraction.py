from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from application.api.auth import require_api_key
from application.schemas.extraction import InvoiceProcessingResponse
from application.services.invoice_extractor import InvoiceExtractionError
from application.services.invoice_processing import InvoiceProcessingService
from application.services.pdf_parser import PDFParsingError
from application.services.storage.local import LocalStorage


router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Document Extraction"],
    dependencies=[Depends(require_api_key)],
)


def get_storage() -> LocalStorage:
    return LocalStorage()


def get_processing_service() -> InvoiceProcessingService:
    return InvoiceProcessingService()


@router.post(
    "/{document_id}/extract",
    response_model=InvoiceProcessingResponse,
)
def extract_invoice(
    document_id: UUID,
    storage: LocalStorage = Depends(get_storage),
    processing_service: InvoiceProcessingService = Depends(
        get_processing_service
    ),
) -> InvoiceProcessingResponse:

    try:
        file_path = storage.get_path(str(document_id), ".pdf")
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail="Invalid document identifier",
        ) from exc

    try:
        result = processing_service.process(file_path)

    except PDFParsingError as exc:
        raise HTTPException(
            status_code=422,
            detail="PDF could not be parsed",
        ) from exc

    except InvoiceExtractionError as exc:
        raise HTTPException(
            status_code=422,
            detail="Invoice information could not be extracted or validated",
        ) from exc

    return InvoiceProcessingResponse(
        document_id=str(document_id),
        page_count=result.page_count,
        status="processed",
        invoice=result.invoice,
    )