from datetime import date
from decimal import Decimal

import pytest

from application.services.invoice_extractor import InvoiceExtractionError
from application.services.invoice_processing import InvoiceProcessingService
from application.services.pdf_parser import (
    PDFParsingError,
    PDFParsingResult,
)


class FakePDFParser:
    def __init__(self, result=None, error=None):
        self.result = result
        self.error = error

    def parse(self, file_path):
        if self.error:
            raise self.error
        return self.result


class FakeInvoiceExtractor:
    def __init__(self, result=None, error=None):
        self.result = result
        self.error = error

    def extract(self, text):
        if self.error:
            raise self.error
        return self.result


def test_process_invoice_successfully():
    from evaluation.schemas.invoice import InvoiceExtraction, LineItem

    invoice = InvoiceExtraction(
        invoice_number="INV-2025-001",
        supplier="ACME Technologies",
        invoice_date=date(2025, 12, 15),
        due_date=date(2026, 1, 15),
        currency="USD",
        subtotal=Decimal("1500.00"),
        tax=Decimal("240.00"),
        total=Decimal("1740.00"),
        line_items=[
            LineItem(
                description="Cloud Infrastructure Services",
                quantity=Decimal("1"),
                unit_price=Decimal("1500.00"),
                total=Decimal("1500.00"),
            )
        ],
    )

    parser = FakePDFParser(
        result=PDFParsingResult(
            text="Synthetic invoice content",
            page_count=2,
        )
    )

    extractor = FakeInvoiceExtractor(result=invoice)

    service = InvoiceProcessingService(
        pdf_parser=parser,
        invoice_extractor=extractor,
    )

    result = service.process("synthetic-invoice.pdf")

    assert result.invoice.invoice_number == "INV-2025-001"
    assert result.invoice.supplier == "ACME Technologies"
    assert result.page_count == 2


def test_process_propagates_pdf_parser_error():
    parser = FakePDFParser(
        error=PDFParsingError("Unable to parse PDF document")
    )

    service = InvoiceProcessingService(
        pdf_parser=parser,
        invoice_extractor=FakeInvoiceExtractor(),
    )

    with pytest.raises(PDFParsingError):
        service.process("corrupted.pdf")


def test_process_propagates_extraction_error():
    parser = FakePDFParser(
        result=PDFParsingResult(
            text="Incomplete invoice",
            page_count=1,
        )
    )

    extractor = FakeInvoiceExtractor(
        error=InvoiceExtractionError("Required field not found")
    )

    service = InvoiceProcessingService(
        pdf_parser=parser,
        invoice_extractor=extractor,
    )

    with pytest.raises(InvoiceExtractionError):
        service.process("incomplete.pdf")
