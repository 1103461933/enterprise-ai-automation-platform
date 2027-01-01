import re
from datetime import date
from decimal import Decimal, InvalidOperation

from evaluation.schemas.invoice import InvoiceExtraction, LineItem


class InvoiceExtractionError(Exception):
    """Raised when invoice information cannot be extracted."""


class InvoiceExtractor:
    """Extract structured invoice information from normalized PDF text."""

    @staticmethod
    def _extract_field(text: str, field: str) -> str:
        match = re.search(
            rf"(?im)^{re.escape(field)}\s*:\s*(.+?)\s*$",
            text,
        )

        if not match:
            raise InvoiceExtractionError(
                f"Required field not found: {field}"
            )

        return match.group(1).strip()

    @staticmethod
    def _extract_decimal(value: str, field: str) -> Decimal:
        try:
            return Decimal(value.replace(",", "").strip())
        except InvalidOperation as exc:
            raise InvoiceExtractionError(
                f"Invalid decimal value for {field}"
            ) from exc

    def extract(self, text: str) -> InvoiceExtraction:
        if not text.strip():
            raise InvoiceExtractionError("Invoice text is empty")

        try:
            invoice_number = self._extract_field(text, "Invoice Number")
            supplier = self._extract_field(text, "Supplier")
            invoice_date = date.fromisoformat(
                self._extract_field(text, "Invoice Date")
            )
            due_date = date.fromisoformat(
                self._extract_field(text, "Due Date")
            )
            currency = self._extract_field(text, "Currency")

            subtotal = self._extract_decimal(
                self._extract_field(text, "Subtotal"), "subtotal"
            )
            tax = self._extract_decimal(
                self._extract_field(text, "Tax"), "tax"
            )
            total = self._extract_decimal(
                self._extract_field(text, "Total"), "total"
            )

            description = self._extract_field(text, "Item Description")
            quantity = self._extract_decimal(
                self._extract_field(text, "Quantity"), "quantity"
            )
            unit_price = self._extract_decimal(
                self._extract_field(text, "Unit Price"), "unit_price"
            )
            line_total = self._extract_decimal(
                self._extract_field(text, "Line Total"), "line_total"
            )

            return InvoiceExtraction(
                invoice_number=invoice_number,
                supplier=supplier,
                invoice_date=invoice_date,
                due_date=due_date,
                currency=currency,
                subtotal=subtotal,
                tax=tax,
                total=total,
                line_items=[
                    LineItem(
                        description=description,
                        quantity=quantity,
                        unit_price=unit_price,
                        total=line_total,
                    )
                ],
            )

        except InvoiceExtractionError:
            raise
        except (ValueError, InvalidOperation) as exc:
            raise InvoiceExtractionError(
                "Invoice data failed validation"
            ) from exc
