from dataclasses import dataclass
from pathlib import Path

from evaluation.schemas.invoice import InvoiceExtraction

from application.services.invoice_extractor import InvoiceExtractor
from application.services.pdf_parser import PDFParser


@dataclass(frozen=True)
class InvoiceProcessingResult:
    invoice: InvoiceExtraction
    page_count: int


class InvoiceProcessingService:
    """Coordinate PDF parsing and invoice data extraction."""

    def __init__(
        self,
        pdf_parser: PDFParser | None = None,
        invoice_extractor: InvoiceExtractor | None = None,
    ) -> None:
        self.pdf_parser = pdf_parser or PDFParser()
        self.invoice_extractor = invoice_extractor or InvoiceExtractor()

    def process(self, file_path: str | Path) -> InvoiceProcessingResult:
        pdf_result = self.pdf_parser.parse(file_path)

        invoice = self.invoice_extractor.extract(pdf_result.text)

        return InvoiceProcessingResult(
            invoice=invoice,
            page_count=pdf_result.page_count,
        )
