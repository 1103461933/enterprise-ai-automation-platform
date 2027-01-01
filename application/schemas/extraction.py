from pydantic import BaseModel, ConfigDict, Field

from evaluation.schemas.invoice import InvoiceExtraction


class InvoiceProcessingResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    document_id: str
    page_count: int = Field(gt=0)
    status: str
    invoice: InvoiceExtraction