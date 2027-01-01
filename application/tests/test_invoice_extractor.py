from decimal import Decimal

import pytest

from application.services.invoice_extractor import (
    InvoiceExtractionError,
    InvoiceExtractor,
)


VALID_INVOICE = """
Invoice Number: INV-2025-001
Supplier: ACME Technologies
Invoice Date: 2025-12-15
Due Date: 2026-01-15
Currency: USD
Subtotal: 1500.00
Tax: 240.00
Total: 1740.00
Item Description: Cloud Infrastructure Services
Quantity: 1
Unit Price: 1500.00
Line Total: 1500.00
"""


def test_extract_valid_invoice():
    result = InvoiceExtractor().extract(VALID_INVOICE)

    assert result.invoice_number == "INV-2025-001"
    assert result.supplier == "ACME Technologies"
    assert result.currency == "USD"
    assert result.subtotal == Decimal("1500.00")
    assert result.tax == Decimal("240.00")
    assert result.total == Decimal("1740.00")
    assert len(result.line_items) == 1
    assert result.line_items[0].description == "Cloud Infrastructure Services"


def test_reject_empty_invoice_text():
    with pytest.raises(InvoiceExtractionError, match="empty"):
        InvoiceExtractor().extract("   ")


def test_reject_missing_required_field():
    text = VALID_INVOICE.replace(
        "Invoice Number: INV-2025-001",
        "",
    )

    with pytest.raises(
        InvoiceExtractionError,
        match="Invoice Number",
    ):
        InvoiceExtractor().extract(text)


def test_reject_invalid_decimal():
    text = VALID_INVOICE.replace(
        "Subtotal: 1500.00",
        "Subtotal: invalid",
    )

    with pytest.raises(
        InvoiceExtractionError,
        match="Invalid decimal value",
    ):
        InvoiceExtractor().extract(text)


def test_reject_inconsistent_line_total():
    text = VALID_INVOICE.replace(
        "Line Total: 1500.00",
        "Line Total: 2000.00",
    )

    with pytest.raises(
        InvoiceExtractionError,
        match="failed validation",
    ):
        InvoiceExtractor().extract(text)
