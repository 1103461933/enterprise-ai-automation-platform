import pytest
from evaluation.schemas.validation import PolicyViolation
from datetime import date, timedelta
from decimal import Decimal
from evaluation.schemas.invoice import InvoiceExtraction, LineItem
from evaluation.evaluators.deterministic.policy_config import PolicyConfig
from evaluation.evaluators.deterministic.validators import (
    FieldValidator,
    ArithmeticValidator,
    SupplierValidator,
    DuplicateValidator,
    PolicyValidator,
    PurchaseOrderMatchingValidator,
    ApprovalDecisionBuilder,
)
from evaluation.evaluators.deterministic.evaluator import DeterministicEvaluator


@pytest.fixture
def policy_config():
    return PolicyConfig.default()


@pytest.fixture
def valid_invoice():
    today = date.today()
    return InvoiceExtraction(
        invoice_number="INV-001",
        supplier="Acme Corp",
        supplier_id="supp-001",
        invoice_date=today - timedelta(days=10),
        due_date=today + timedelta(days=20),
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
        purchase_order_ref="PO-2024-001",
    )


@pytest.fixture
def valid_credit_note():
    today = date.today()
    return InvoiceExtraction(
        document_type="credit_note",
        invoice_number="CN-001",
        supplier="Acme Corp",
        supplier_id="supp-001",
        invoice_date=today - timedelta(days=10),
        due_date=today + timedelta(days=20),
        currency="USD",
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


class TestFieldValidator:
    def test_valid_fields_pass(self, valid_invoice):
        validator = FieldValidator()
        is_valid, missing = validator.validate(valid_invoice)
        assert is_valid is True
        assert len(missing) == 0

    def test_missing_invoice_number(self, valid_invoice):
        valid_invoice.invoice_number = ""
        validator = FieldValidator()
        is_valid, missing = validator.validate(valid_invoice)
        assert is_valid is False
        assert "invoice_number" in missing

    def test_missing_supplier(self, valid_invoice):
        valid_invoice.supplier = ""
        validator = FieldValidator()
        is_valid, missing = validator.validate(valid_invoice)
        assert is_valid is False
        assert "supplier" in missing

    def test_missing_invoice_date(self, valid_invoice):
        valid_invoice.invoice_date = None
        validator = FieldValidator()
        is_valid, missing = validator.validate(valid_invoice)
        assert is_valid is False
        assert "invoice_date" in missing

    def test_missing_due_date(self, valid_invoice):
        valid_invoice.due_date = None
        validator = FieldValidator()
        is_valid, missing = validator.validate(valid_invoice)
        assert is_valid is False
        assert "due_date" in missing

    def test_invalid_currency(self, valid_invoice):
        valid_invoice.currency = "USDA"
        validator = FieldValidator()
        is_valid, missing = validator.validate(valid_invoice)
        assert is_valid is False
        assert "currency" in missing

    def test_missing_line_items(self, valid_invoice):
        valid_invoice.line_items = []
        validator = FieldValidator()
        is_valid, missing = validator.validate(valid_invoice)
        assert is_valid is False
        assert "line_items" in missing

    def test_missing_subtotal(self, valid_invoice):
        valid_invoice.subtotal = None
        validator = FieldValidator()
        is_valid, missing = validator.validate(valid_invoice)
        assert is_valid is False
        assert "subtotal" in missing

    def test_missing_tax(self, valid_invoice):
        valid_invoice.tax = None
        validator = FieldValidator()
        is_valid, missing = validator.validate(valid_invoice)
        assert is_valid is False
        assert "tax" in missing

    def test_missing_total(self, valid_invoice):
        valid_invoice.total = None
        validator = FieldValidator()
        is_valid, missing = validator.validate(valid_invoice)
        assert is_valid is False
        assert "total" in missing

    def test_whitespace_only_invoice_number(self, valid_invoice):
        valid_invoice.invoice_number = "   "
        validator = FieldValidator()
        is_valid, missing = validator.validate(valid_invoice)
        assert is_valid is False
        assert "invoice_number" in missing


class TestArithmeticValidator:
    def test_valid_arithmetic_passes(self, valid_invoice):
        validator = ArithmeticValidator()
        errors = validator.validate(valid_invoice)
        assert len(errors) == 0

    def test_line_item_total_mismatch(self, valid_invoice):
        valid_invoice.line_items[0].total = Decimal("999.00")
        valid_invoice.subtotal = Decimal("999.00")
        valid_invoice.total = Decimal("1098.90")
        validator = ArithmeticValidator()
        errors = validator.validate(valid_invoice)
        assert len(errors) > 0
        assert any(e.error_type == "total_mismatch" for e in errors)

    def test_subtotal_mismatch(self, valid_invoice):
        valid_invoice.subtotal = Decimal("900.00")
        valid_invoice.total = Decimal("1000.00")
        validator = ArithmeticValidator()
        errors = validator.validate(valid_invoice)
        assert len(errors) > 0
        assert any(e.error_type in ["subtotal_mismatch", "total_mismatch"] for e in errors)

    def test_total_mismatch(self, valid_invoice):
        valid_invoice.total = Decimal("1050.00")
        validator = ArithmeticValidator()
        errors = validator.validate(valid_invoice)
        assert len(errors) > 0
        assert any(e.error_type == "total_mismatch" for e in errors)

    def test_multiple_line_items_arithmetic(self):
        today = date.today()
        invoice = InvoiceExtraction(
            invoice_number="INV-002",
            supplier="Acme Corp",
            supplier_id="supp-001",
            invoice_date=today - timedelta(days=10),
            due_date=today + timedelta(days=20),
            currency="USD",
            line_items=[
                LineItem(
                    description="Item 1",
                    quantity=Decimal("2"),
                    unit_price=Decimal("100.00"),
                    total=Decimal("200.00"),
                ),
                LineItem(
                    description="Item 2",
                    quantity=Decimal("3"),
                    unit_price=Decimal("150.00"),
                    total=Decimal("450.00"),
                ),
            ],
            subtotal=Decimal("650.00"),
            tax=Decimal("65.00"),
            total=Decimal("715.00"),
        )
        validator = ArithmeticValidator()
        errors = validator.validate(invoice)
        assert len(errors) == 0

    def test_credit_note_negative_amounts(self, valid_credit_note):
        validator = ArithmeticValidator()
        errors = validator.validate(valid_credit_note)
        assert len(errors) == 0

    def test_rounding_tolerance(self):
        today = date.today()
        invoice = InvoiceExtraction(
            invoice_number="INV-003",
            supplier="Acme Corp",
            supplier_id="supp-001",
            invoice_date=today - timedelta(days=10),
            due_date=today + timedelta(days=20),
            currency="USD",
            line_items=[
                LineItem(
                    description="Item",
                    quantity=Decimal("3"),
                    unit_price=Decimal("33.33"),
                    total=Decimal("99.99"),
                )
            ],
            subtotal=Decimal("99.99"),
            tax=Decimal("10.00"),
            total=Decimal("109.99"),
        )
        validator = ArithmeticValidator()
        errors = validator.validate(invoice)
        assert len(errors) == 0

    def test_empty_line_items(self, valid_invoice):
        valid_invoice.line_items = []
        validator = ArithmeticValidator()
        errors = validator.validate(valid_invoice)
        assert len(errors) == 0


class TestSupplierValidator:
    def test_known_supplier_valid(self, valid_invoice, policy_config):
        validator = SupplierValidator(policy_config)
        is_valid, violations = validator.validate(valid_invoice)
        assert is_valid is True
        assert len(violations) == 0

    def test_unknown_supplier(self, valid_invoice, policy_config):
        valid_invoice.supplier_id = "supp-unknown"
        validator = SupplierValidator(policy_config)
        is_valid, violations = validator.validate(valid_invoice)
        assert is_valid is False
        assert len(violations) > 0
        assert violations[0].violation_type == "unknown_supplier"

    def test_blocklisted_supplier(self, valid_invoice, policy_config):
        valid_invoice.supplier_id = "supp-blocked-001"
        validator = SupplierValidator(policy_config)
        is_valid, violations = validator.validate(valid_invoice)
        assert is_valid is False
        assert len(violations) > 0
        assert violations[0].violation_type == "supplier_blocklist"

    def test_supplier_id_none_allowed(self, valid_invoice, policy_config):
        valid_invoice.supplier_id = None
        validator = SupplierValidator(policy_config)
        is_valid, violations = validator.validate(valid_invoice)
        assert is_valid is True
        assert len(violations) == 0


class TestDuplicateValidator:
    def test_exact_duplicate_detected(self, valid_invoice):
        today = date.today()
        existing = InvoiceExtraction(
            invoice_number="INV-001",
            supplier="Acme Corp",
            supplier_id="supp-001",
            invoice_date=today - timedelta(days=10),
            due_date=today + timedelta(days=20),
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
        validator = DuplicateValidator()
        match = validator.validate(valid_invoice, [existing])
        assert match is not None
        assert match.match_type == "exact"
        assert match.confidence == 1.0

    def test_near_duplicate_detected(self, valid_invoice):
        today = date.today()
        existing = InvoiceExtraction(
            invoice_number="INV-002",
            supplier="Acme Corp",
            supplier_id="supp-001",
            invoice_date=today - timedelta(days=5),
            due_date=today + timedelta(days=25),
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
        validator = DuplicateValidator()
        match = validator.validate(valid_invoice, [existing])
        assert match is not None
        assert match.match_type == "near"
        assert match.confidence == 0.7

    def test_non_duplicate_passes(self, valid_invoice):
        today = date.today()
        existing = InvoiceExtraction(
            invoice_number="INV-999",
            supplier="OtherVendor",
            supplier_id="supp-999",
            invoice_date=today - timedelta(days=10),
            due_date=today + timedelta(days=20),
            currency="USD",
            line_items=[
                LineItem(
                    description="Service",
                    quantity=Decimal("1"),
                    unit_price=Decimal("5000.00"),
                    total=Decimal("5000.00"),
                )
            ],
            subtotal=Decimal("5000.00"),
            tax=Decimal("500.00"),
            total=Decimal("5500.00"),
        )
        validator = DuplicateValidator()
        match = validator.validate(valid_invoice, [existing])
        assert match is None

    def test_exact_date_boundary_one_day(self, valid_invoice):
        today = date.today()
        existing = InvoiceExtraction(
            invoice_number="INV-001",
            supplier="Acme Corp",
            supplier_id="supp-001",
            invoice_date=today - timedelta(days=9),
            due_date=today + timedelta(days=21),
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
        validator = DuplicateValidator()
        match = validator.validate(valid_invoice, [existing])
        assert match is not None
        assert match.match_type == "exact"

    def test_near_date_boundary_seven_days(self, valid_invoice):
        today = date.today()
        existing = InvoiceExtraction(
            invoice_number="INV-002",
            supplier="Acme Corp",
            supplier_id="supp-001",
            invoice_date=today - timedelta(days=3),
            due_date=today + timedelta(days=27),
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
        validator = DuplicateValidator()
        match = validator.validate(valid_invoice, [existing])
        assert match is not None
        assert match.match_type == "near"

    def test_no_match_eight_days_apart(self, valid_invoice):
        today = date.today()
        existing = InvoiceExtraction(
            invoice_number="INV-002",
            supplier="Acme Corp",
            supplier_id="supp-001",
            invoice_date=today - timedelta(days=2),
            due_date=today + timedelta(days=28),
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
        validator = DuplicateValidator()
        match = validator.validate(valid_invoice, [existing])
        assert match is None

    def test_empty_existing_invoices(self, valid_invoice):
        validator = DuplicateValidator()
        match = validator.validate(valid_invoice, [])
        assert match is None


class TestPolicyValidator:
    def test_supported_currency_passes(self, valid_invoice, policy_config):
        validator = PolicyValidator(policy_config)
        violations = validator.validate(valid_invoice)
        assert len(violations) == 0

    def test_unsupported_currency_flagged(self, valid_invoice, policy_config):
        valid_invoice.currency = "JPY"
        validator = PolicyValidator(policy_config)
        violations = validator.validate(valid_invoice)
        assert len(violations) > 0
        assert any(v.violation_type == "unsupported_currency" for v in violations)

    def test_recent_invoice_passes(self, valid_invoice, policy_config):
        valid_invoice.invoice_date = date.today() - timedelta(days=10)
        validator = PolicyValidator(policy_config)
        violations = validator.validate(valid_invoice)
        assert len(violations) == 0

    def test_expired_invoice_flagged(self, valid_invoice, policy_config):
        valid_invoice.invoice_date = date.today() - timedelta(days=91)
        validator = PolicyValidator(policy_config)
        violations = validator.validate(valid_invoice)
        assert len(violations) > 0
        assert any(v.violation_type == "invoice_expired" for v in violations)

    def test_exactly_90_days_old_passes(self, valid_invoice, policy_config):
        valid_invoice.invoice_date = date.today() - timedelta(days=90)
        validator = PolicyValidator(policy_config)
        violations = validator.validate(valid_invoice)
        assert len(violations) == 0

    def test_exactly_91_days_old_flagged(self, valid_invoice, policy_config):
        valid_invoice.invoice_date = date.today() - timedelta(days=91)
        validator = PolicyValidator(policy_config)
        violations = validator.validate(valid_invoice)
        assert len(violations) > 0
        assert any(v.violation_type == "invoice_expired" for v in violations)


class TestPurchaseOrderMatchingValidator:
    def test_valid_po_reference(self, valid_invoice, policy_config):
        validator = PurchaseOrderMatchingValidator(policy_config)
        po_match, violation = validator.validate(valid_invoice)
        assert po_match is not None
        assert violation is None

    def test_missing_po_reference_allowed(self, valid_invoice, policy_config):
        valid_invoice.purchase_order_ref = None
        validator = PurchaseOrderMatchingValidator(policy_config)
        po_match, violation = validator.validate(valid_invoice)
        assert po_match is None
        assert violation is None

    def test_empty_po_reference_flagged(self, valid_invoice, policy_config):
        valid_invoice.purchase_order_ref = ""
        validator = PurchaseOrderMatchingValidator(policy_config)
        po_match, violation = validator.validate(valid_invoice)
        assert po_match is False
        assert violation is not None
        assert violation.violation_type == "po_mismatch"

    def test_po_matching_disabled(self, valid_invoice):
        policy = PolicyConfig.default()
        policy.po_matching_enabled = False
        validator = PurchaseOrderMatchingValidator(policy)
        po_match, violation = validator.validate(valid_invoice)
        assert po_match is None
        assert violation is None


class TestApprovalDecisionBuilder:
    def test_valid_invoice_auto_approve(self, valid_invoice, policy_config):
        evaluator = DeterministicEvaluator(policy_config)
        result = evaluator.evaluate(valid_invoice)
        assert result.approval_required is False

    def test_high_value_requires_approval(self, valid_invoice, policy_config):
        valid_invoice.total = Decimal("15000.00")
        evaluator = DeterministicEvaluator(policy_config)
        result = evaluator.evaluate(valid_invoice)
        assert result.approval_required is True

    def test_duplicate_requires_approval(self, valid_invoice, policy_config):
        today = date.today()
        existing = InvoiceExtraction(
            invoice_number="INV-001",
            supplier="Acme Corp",
            supplier_id="supp-001",
            invoice_date=today - timedelta(days=10),
            due_date=today + timedelta(days=20),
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
        evaluator = DeterministicEvaluator(policy_config)
        result = evaluator.evaluate(valid_invoice, [existing])
        assert result.approval_required is True
        assert result.duplicate_match is not None

    def test_unsupported_currency_requires_approval(self, valid_invoice, policy_config):
        valid_invoice.currency = "JPY"
        evaluator = DeterministicEvaluator(policy_config)
        result = evaluator.evaluate(valid_invoice)
        assert result.approval_required is True

    def test_expired_invoice_requires_approval(self, valid_invoice, policy_config):
        valid_invoice.invoice_date = date.today() - timedelta(days=91)
        evaluator = DeterministicEvaluator(policy_config)
        result = evaluator.evaluate(valid_invoice)
        assert result.approval_required is True

    def test_credit_note_threshold_uses_absolute_value(self, valid_credit_note, policy_config):
        valid_credit_note.total = Decimal("-15000.00")
        valid_credit_note.subtotal = Decimal("-15000.00")
        valid_credit_note.tax = Decimal("0.00")
        valid_credit_note.line_items[0].total = Decimal("-15000.00")
        valid_credit_note.line_items[0].unit_price = Decimal("-15000.00")
        evaluator = DeterministicEvaluator(policy_config)
        result = evaluator.evaluate(valid_credit_note)
        assert result.approval_required is True


class TestDeterministicEvaluatorIntegration:
    def test_end_to_end_valid_invoice(self, valid_invoice, policy_config):
        evaluator = DeterministicEvaluator(policy_config)
        result = evaluator.evaluate(valid_invoice)
        assert result.extraction_status == "success"
        assert len(result.missing_required_fields) == 0
        assert len(result.arithmetic_errors) == 0
        assert result.approval_required is False

    def test_end_to_end_missing_fields(self, policy_config):
        today = date.today()
        invoice = InvoiceExtraction(
            invoice_number="INV-TEST",
            supplier="TestSupplier",
            supplier_id="supp-unknown",
            invoice_date=today - timedelta(days=10),
            due_date=today + timedelta(days=20),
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
        evaluator = DeterministicEvaluator(policy_config)
        result = evaluator.evaluate(invoice)
        assert result.extraction_status == "success"
        assert result.supplier_valid is False
        assert result.approval_required is True

    def test_end_to_end_arithmetic_error(self, valid_invoice, policy_config):
        valid_invoice.total = Decimal("1050.00")
        evaluator = DeterministicEvaluator(policy_config)
        result = evaluator.evaluate(valid_invoice)
        assert len(result.arithmetic_errors) > 0
        assert result.approval_required is True

    def test_end_to_end_policy_violation(self, valid_invoice, policy_config):
        valid_invoice.currency = "JPY"
        evaluator = DeterministicEvaluator(policy_config)
        result = evaluator.evaluate(valid_invoice)
        assert len(result.policy_violations) > 0
        assert result.approval_required is True

    def test_end_to_end_duplicate_detection(self, valid_invoice, policy_config):
        existing = [valid_invoice]
        evaluator = DeterministicEvaluator(policy_config)
        result = evaluator.evaluate(valid_invoice, existing)
        assert result.duplicate_match is not None
        assert result.approval_required is True

    def test_end_to_end_blocklisted_supplier(self, valid_invoice, policy_config):
        valid_invoice.supplier_id = "supp-blocked-001"
        evaluator = DeterministicEvaluator(policy_config)
        result = evaluator.evaluate(valid_invoice)
        assert result.supplier_valid is False
        assert result.approval_required is True

    def test_end_to_end_all_violations(self, policy_config):
        today = date.today()
        invoice = InvoiceExtraction(
            invoice_number="INV-001",
            supplier="Unknown",
            supplier_id="supp-unknown",
            invoice_date=today - timedelta(days=91),
            due_date=today,
            currency="JPY",
            line_items=[
                LineItem(
                    description="Item",
                    quantity=Decimal("1"),
                    unit_price=Decimal("20000.00"),
                    total=Decimal("20000.00"),
                )
            ],
            subtotal=Decimal("20000.00"),
            tax=Decimal("2000.00"),
            total=Decimal("22000.00"),
        )
        evaluator = DeterministicEvaluator(policy_config)
        result = evaluator.evaluate(invoice)
        assert result.approval_required is True
        assert len(result.policy_violations) > 0
        assert result.supplier_valid is False

    def test_evaluator_skips_arithmetic_when_invoice_invalid(
        self, valid_invoice, policy_config
    ):
        valid_invoice.invoice_number = ""

        evaluator = DeterministicEvaluator(policy_config)
        result = evaluator.evaluate(valid_invoice)

        assert result.extraction_status == "partial"
        assert "invoice_number" in result.missing_required_fields
        assert result.arithmetic_errors == []

    def test_evaluator_without_po_violation(
        self, valid_invoice, policy_config
    ):
        evaluator = DeterministicEvaluator(policy_config)

        evaluator.po_validator.validate = lambda invoice: (None, None)

        result = evaluator.evaluate(valid_invoice)

        assert result.po_match is None
        assert result.policy_violations == []


    def test_evaluator_with_po_violation(self, valid_invoice, policy_config):
        evaluator = DeterministicEvaluator(policy_config)

        class POValidatorWithViolation:
            def validate(self, invoice):
                return None, PolicyViolation(
                    violation_type="po_mismatch",
                    description="Purchase order mismatch"
                )

        evaluator.po_validator = POValidatorWithViolation()

        result = evaluator.evaluate(valid_invoice)

        assert any(
            violation.violation_type == "po_mismatch"
            for violation in result.policy_violations
        )




    def test_currency_invalid_requires_review(self, valid_invoice, policy_config):
        from evaluation.schemas.validation import ValidationResult

        result = ValidationResult(
            extraction_status="success",
            currency_valid=False,
        )

        builder = ApprovalDecisionBuilder(policy_config)
        decision = builder.build(valid_invoice, result)

        assert decision == (
            True,
            "flag_for_review",
            "Review required",
        )
