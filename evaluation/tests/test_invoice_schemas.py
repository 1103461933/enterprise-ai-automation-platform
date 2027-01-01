import pytest
from decimal import Decimal
from datetime import date
from pydantic import ValidationError
from evaluation.schemas.invoice import InvoiceExtraction, LineItem


class TestLineItemSchema:
    def test_valid_line_item(self):
        item = LineItem(
            description="Service",
            quantity=Decimal("1"),
            unit_price=Decimal("100.00"),
            total=Decimal("100.00"),
        )
        assert item.description == "Service"
        assert item.quantity == Decimal("1")
        assert item.unit_price == Decimal("100.00")
        assert item.total == Decimal("100.00")

    def test_line_item_converts_float_to_decimal(self):
        item = LineItem(
            description="Item",
            quantity=2,
            unit_price=50.00,
            total=100.00,
        )
        assert isinstance(item.quantity, Decimal)
        assert isinstance(item.unit_price, Decimal)
        assert isinstance(item.total, Decimal)

    def test_line_item_converts_int_to_decimal(self):
        item = LineItem(
            description="Item",
            quantity=1,
            unit_price=100,
            total=100,
        )
        assert isinstance(item.quantity, Decimal)
        assert isinstance(item.unit_price, Decimal)

    def test_line_item_total_validation(self):
        with pytest.raises(ValidationError):
            LineItem(
                description="Item",
                quantity=Decimal("2"),
                unit_price=Decimal("50.00"),
                total=Decimal("99.00"),
            )

    def test_line_item_description_required(self):
        with pytest.raises(ValidationError):
            LineItem(
                description="",
                quantity=Decimal("1"),
                unit_price=Decimal("100.00"),
                total=Decimal("100.00"),
            )

    def test_line_item_accepts_any_quantity(self):
        item = LineItem(
            description="Item",
            quantity=Decimal("1"),
            unit_price=Decimal("50.00"),
            total=Decimal("50.00"),
        )
        assert item.quantity == Decimal("1")
        assert item.total == Decimal("50.00")


class TestInvoiceExtractionSchema:
    def test_valid_invoice_creation(self):
        invoice = InvoiceExtraction(
            invoice_number="INV-001",
            supplier="Vendor A",
            supplier_id="supp-001",
            invoice_date=date(2024, 1, 15),
            due_date=date(2024, 2, 15),
            currency="USD",
            line_items=[
                LineItem(
                    description="Service",
                    quantity=Decimal("1"),
                    unit_price=Decimal("1000.00"),
                    total=Decimal("1000.00"),
                )
            ],
            subtotal=Decimal("1000.00"),
            tax=Decimal("100.00"),
            total=Decimal("1100.00"),
        )
        assert invoice.invoice_number == "INV-001"
        assert invoice.supplier == "Vendor A"
        assert invoice.total == Decimal("1100.00")

    def test_invoice_number_required(self):
        with pytest.raises(ValidationError):
            InvoiceExtraction(
                invoice_number="",
                supplier="Vendor",
                invoice_date=date(2024, 1, 15),
                due_date=date(2024, 2, 15),
                line_items=[
                    LineItem(
                        description="Service",
                        quantity=Decimal("1"),
                        unit_price=Decimal("100.00"),
                        total=Decimal("100.00"),
                    )
                ],
                subtotal=Decimal("100.00"),
                tax=Decimal("10.00"),
                total=Decimal("110.00"),
            )

    def test_invoice_date_cannot_be_future(self):
        with pytest.raises(ValidationError):
            InvoiceExtraction(
                invoice_number="INV-001",
                supplier="Vendor",
                invoice_date=date(2099, 1, 15),
                due_date=date(2099, 2, 15),
                line_items=[
                    LineItem(
                        description="Service",
                        quantity=Decimal("1"),
                        unit_price=Decimal("100.00"),
                        total=Decimal("100.00"),
                    )
                ],
                subtotal=Decimal("100.00"),
                tax=Decimal("10.00"),
                total=Decimal("110.00"),
            )

    def test_due_date_must_be_after_invoice_date(self):
        with pytest.raises(ValidationError):
            InvoiceExtraction(
                invoice_number="INV-001",
                supplier="Vendor",
                invoice_date=date(2024, 2, 15),
                due_date=date(2024, 1, 15),
                line_items=[
                    LineItem(
                        description="Service",
                        quantity=Decimal("1"),
                        unit_price=Decimal("100.00"),
                        total=Decimal("100.00"),
                    )
                ],
                subtotal=Decimal("100.00"),
                tax=Decimal("10.00"),
                total=Decimal("110.00"),
            )

    def test_currency_normalized_to_uppercase(self):
        invoice = InvoiceExtraction(
            invoice_number="INV-001",
            supplier="Vendor",
            invoice_date=date(2024, 1, 15),
            due_date=date(2024, 2, 15),
            currency="eur",
            line_items=[
                LineItem(
                    description="Service",
                    quantity=Decimal("1"),
                    unit_price=Decimal("100.00"),
                    total=Decimal("100.00"),
                )
            ],
            subtotal=Decimal("100.00"),
            tax=Decimal("10.00"),
            total=Decimal("110.00"),
        )
        assert invoice.currency == "EUR"

    def test_currency_invalid_format(self):
        with pytest.raises(ValidationError):
            InvoiceExtraction(
                invoice_number="INV-001",
                supplier="Vendor",
                invoice_date=date(2024, 1, 15),
                due_date=date(2024, 2, 15),
                currency="USDA",
                line_items=[
                    LineItem(
                        description="Service",
                        quantity=Decimal("1"),
                        unit_price=Decimal("100.00"),
                        total=Decimal("100.00"),
                    )
                ],
                subtotal=Decimal("100.00"),
                tax=Decimal("10.00"),
                total=Decimal("110.00"),
            )

    def test_total_validation(self):
        with pytest.raises(ValidationError):
            InvoiceExtraction(
                invoice_number="INV-001",
                supplier="Vendor",
                invoice_date=date(2024, 1, 15),
                due_date=date(2024, 2, 15),
                line_items=[
                    LineItem(
                        description="Service",
                        quantity=Decimal("1"),
                        unit_price=Decimal("1000.00"),
                        total=Decimal("1000.00"),
                    )
                ],
                subtotal=Decimal("1000.00"),
                tax=Decimal("100.00"),
                total=Decimal("1200.00"),
            )

    def test_subtotal_validation(self):
        with pytest.raises(ValidationError):
            InvoiceExtraction(
                invoice_number="INV-001",
                supplier="Vendor",
                invoice_date=date(2024, 1, 15),
                due_date=date(2024, 2, 15),
                line_items=[
                    LineItem(
                        description="Service",
                        quantity=Decimal("2"),
                        unit_price=Decimal("100.00"),
                        total=Decimal("200.00"),
                    )
                ],
                subtotal=Decimal("150.00"),
                tax=Decimal("15.00"),
                total=Decimal("165.00"),
            )

    def test_decimal_conversion_from_float(self):
        invoice = InvoiceExtraction(
            invoice_number="INV-001",
            supplier="Vendor",
            invoice_date=date(2024, 1, 15),
            due_date=date(2024, 2, 15),
            line_items=[
                LineItem(
                    description="Service",
                    quantity=1,
                    unit_price=100.00,
                    total=100.00,
                )
            ],
            subtotal=100.00,
            tax=10.00,
            total=110.00,
        )
        assert isinstance(invoice.subtotal, Decimal)
        assert isinstance(invoice.tax, Decimal)
        assert isinstance(invoice.total, Decimal)

    def test_line_items_minimum_one_required(self):
        with pytest.raises(ValidationError):
            InvoiceExtraction(
                invoice_number="INV-001",
                supplier="Vendor",
                invoice_date=date(2024, 1, 15),
                due_date=date(2024, 2, 15),
                line_items=[],
                subtotal=Decimal("0.00"),
                tax=Decimal("0.00"),
                total=Decimal("0.00"),
            )

    def test_supplier_id_optional(self):
        invoice = InvoiceExtraction(
            invoice_number="INV-001",
            supplier="Vendor",
            supplier_id=None,
            invoice_date=date(2024, 1, 15),
            due_date=date(2024, 2, 15),
            line_items=[
                LineItem(
                    description="Service",
                    quantity=Decimal("1"),
                    unit_price=Decimal("100.00"),
                    total=Decimal("100.00"),
                )
            ],
            subtotal=Decimal("100.00"),
            tax=Decimal("10.00"),
            total=Decimal("110.00"),
        )
        assert invoice.supplier_id is None

    def test_purchase_order_ref_optional(self):
        invoice = InvoiceExtraction(
            invoice_number="INV-001",
            supplier="Vendor",
            invoice_date=date(2024, 1, 15),
            due_date=date(2024, 2, 15),
            purchase_order_ref=None,
            line_items=[
                LineItem(
                    description="Service",
                    quantity=Decimal("1"),
                    unit_price=Decimal("100.00"),
                    total=Decimal("100.00"),
                )
            ],
            subtotal=Decimal("100.00"),
            tax=Decimal("10.00"),
            total=Decimal("110.00"),
        )
        assert invoice.purchase_order_ref is None

    def test_currency_defaults_to_usd(self):
        invoice = InvoiceExtraction(
            invoice_number="INV-001",
            supplier="Vendor",
            invoice_date=date(2024, 1, 15),
            due_date=date(2024, 2, 15),
            line_items=[
                LineItem(
                    description="Service",
                    quantity=Decimal("1"),
                    unit_price=Decimal("100.00"),
                    total=Decimal("100.00"),
                )
            ],
            subtotal=Decimal("100.00"),
            tax=Decimal("10.00"),
            total=Decimal("110.00"),
        )
        assert invoice.currency == "USD"

    def test_multi_line_invoice(self):
        invoice = InvoiceExtraction(
            invoice_number="INV-001",
            supplier="Vendor",
            invoice_date=date(2024, 1, 15),
            due_date=date(2024, 2, 15),
            line_items=[
                LineItem(
                    description="Item 1",
                    quantity=Decimal("1"),
                    unit_price=Decimal("100.00"),
                    total=Decimal("100.00"),
                ),
                LineItem(
                    description="Item 2",
                    quantity=Decimal("2"),
                    unit_price=Decimal("150.00"),
                    total=Decimal("300.00"),
                ),
            ],
            subtotal=Decimal("400.00"),
            tax=Decimal("40.00"),
            total=Decimal("440.00"),
        )
        assert len(invoice.line_items) == 2
        assert invoice.total == Decimal("440.00")

    def test_credit_note_allows_negative_amounts(self):
        invoice = InvoiceExtraction(
            document_type="credit_note",
            invoice_number="CN-001",
            supplier="Vendor",
            invoice_date=date(2024, 1, 15),
            due_date=date(2024, 2, 15),
            line_items=[
                LineItem(
                    description="Credit",
                    quantity=Decimal("-1"),
                    unit_price=Decimal("50.00"),
                    total=Decimal("-50.00"),
                )
            ],
            subtotal=Decimal("-50.00"),
            tax=Decimal("-5.00"),
            total=Decimal("-55.00"),
        )
        assert invoice.document_type == "credit_note"
        assert invoice.total == Decimal("-55.00")

    def test_invoice_rejects_negative_amounts(self):
        with pytest.raises(ValidationError):
            InvoiceExtraction(
                document_type="invoice",
                invoice_number="INV-001",
                supplier="Vendor",
                invoice_date=date(2024, 1, 15),
                due_date=date(2024, 2, 15),
                line_items=[
                    LineItem(
                        description="Service",
                        quantity=Decimal("1"),
                        unit_price=Decimal("50.00"),
                        total=Decimal("50.00"),
                    )
                ],
                subtotal=Decimal("50.00"),
                tax=Decimal("-5.00"),
                total=Decimal("45.00"),
            )

    def test_invoice_rejects_negative_line_item_total(self):
        with pytest.raises(ValidationError):
            InvoiceExtraction(
                document_type="invoice",
                invoice_number="INV-001",
                supplier="Vendor",
                invoice_date=date(2024, 1, 15),
                due_date=date(2024, 2, 15),
                line_items=[
                    LineItem(
                        description="Service",
                        quantity=Decimal("-1"),
                        unit_price=Decimal("50.00"),
                        total=Decimal("-50.00"),
                    )
                ],
                subtotal=Decimal("-50.00"),
                tax=Decimal("0.00"),
                total=Decimal("-50.00"),
            )


class TestCreditNoteSchema:
    def test_valid_credit_note(self):
        invoice = InvoiceExtraction(
            document_type="credit_note",
            invoice_number="CN-001",
            supplier="Vendor",
            invoice_date=date(2024, 1, 15),
            due_date=date(2024, 2, 15),
            line_items=[
                LineItem(
                    description="Return",
                    quantity=Decimal("-1"),
                    unit_price=Decimal("100.00"),
                    total=Decimal("-100.00"),
                )
            ],
            subtotal=Decimal("-100.00"),
            tax=Decimal("-10.00"),
            total=Decimal("-110.00"),
        )
        assert invoice.document_type == "credit_note"
        assert invoice.total < 0

    def test_credit_note_with_multiple_negative_items(self):
        invoice = InvoiceExtraction(
            document_type="credit_note",
            invoice_number="CN-002",
            supplier="Vendor",
            invoice_date=date(2024, 1, 15),
            due_date=date(2024, 2, 15),
            line_items=[
                LineItem(
                    description="Return 1",
                    quantity=Decimal("-2"),
                    unit_price=Decimal("50.00"),
                    total=Decimal("-100.00"),
                ),
                LineItem(
                    description="Return 2",
                    quantity=Decimal("-1"),
                    unit_price=Decimal("150.00"),
                    total=Decimal("-150.00"),
                ),
            ],
            subtotal=Decimal("-250.00"),
            tax=Decimal("-25.00"),
            total=Decimal("-275.00"),
        )
        assert len(invoice.line_items) == 2
        assert invoice.total == Decimal("-275.00")

    def test_credit_note_arithmetic_validation(self):
        with pytest.raises(ValidationError):
            InvoiceExtraction(
                document_type="credit_note",
                invoice_number="CN-003",
                supplier="Vendor",
                invoice_date=date(2024, 1, 15),
                due_date=date(2024, 2, 15),
                line_items=[
                    LineItem(
                        description="Return",
                        quantity=Decimal("-1"),
                        unit_price=Decimal("100.00"),
                        total=Decimal("-100.00"),
                    )
                ],
                subtotal=Decimal("-99.00"),
                tax=Decimal("-10.00"),
                total=Decimal("-110.00"),
            )

    def test_credit_note_total_validation(self):
        with pytest.raises(ValidationError):
            InvoiceExtraction(
                document_type="credit_note",
                invoice_number="CN-004",
                supplier="Vendor",
                invoice_date=date(2024, 1, 15),
                due_date=date(2024, 2, 15),
                line_items=[
                    LineItem(
                        description="Return",
                        quantity=Decimal("-1"),
                        unit_price=Decimal("100.00"),
                        total=Decimal("-100.00"),
                    )
                ],
                subtotal=Decimal("-100.00"),
                tax=Decimal("-10.00"),
                total=Decimal("-105.00"),
            )

    def test_document_type_defaults_to_invoice(self):
        invoice = InvoiceExtraction(
            invoice_number="INV-001",
            supplier="Vendor",
            invoice_date=date(2024, 1, 15),
            due_date=date(2024, 2, 15),
            line_items=[
                LineItem(
                    description="Service",
                    quantity=Decimal("1"),
                    unit_price=Decimal("100.00"),
                    total=Decimal("100.00"),
                )
            ],
            subtotal=Decimal("100.00"),
            tax=Decimal("10.00"),
            total=Decimal("110.00"),
        )
        assert invoice.document_type == "invoice"


    def test_line_item_total_validation_without_quantity_in_info_data(self):
        with pytest.raises(ValidationError):
            LineItem(
                description="Item",
                unit_price=Decimal("50.00"),
                total=Decimal("50.00"),
            )

    def test_empty_currency_is_rejected(self):
        with pytest.raises(ValidationError):
            InvoiceExtraction(
                invoice_number="INV-EMPTY-CURRENCY",
                supplier="Vendor",
                invoice_date=date(2024, 1, 15),
                due_date=date(2024, 2, 15),
                currency="",
                line_items=[
                    LineItem(
                        description="Service",
                        quantity=Decimal("1"),
                        unit_price=Decimal("100.00"),
                        total=Decimal("100.00"),
                    )
                ],
                subtotal=Decimal("100.00"),
                tax=Decimal("10.00"),
                total=Decimal("110.00"),
            )

    def test_invoice_rejects_negative_line_item_total_directly(self):
        with pytest.raises(ValidationError):
            InvoiceExtraction(
                invoice_number="INV-NEGATIVE-TOTAL",
                supplier="Vendor",
                invoice_date=date(2024, 1, 15),
                due_date=date(2024, 2, 15),
                line_items=[
                    LineItem.model_construct(
                        description="Service",
                        quantity=Decimal("1"),
                        unit_price=Decimal("50.00"),
                        total=Decimal("-50.00"),
                    )
                ],
                subtotal=Decimal("-50.00"),
                tax=Decimal("0.00"),
                total=Decimal("-50.00"),
            )
