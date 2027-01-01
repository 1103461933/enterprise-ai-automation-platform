import pytest
from evaluation.schemas.validation import (
    ValidationResult,
    ArithmeticError,
    PolicyViolation,
    DuplicateMatch,
)


class TestArithmeticErrorSchema:
    def test_valid_arithmetic_error(self):
        error = ArithmeticError(
            error_type="total_mismatch",
            expected=1100.00,
            actual=1200.00,
            description="Total does not match subtotal + tax",
        )
        assert error.error_type == "total_mismatch"
        assert error.expected == 1100.00

    def test_all_error_types_valid(self):
        error_types = [
            "subtotal_mismatch",
            "tax_mismatch",
            "total_mismatch",
            "line_item_mismatch",
        ]
        for error_type in error_types:
            error = ArithmeticError(
                error_type=error_type,
                expected=100.00,
                actual=99.00,
                description="Test error",
            )
            assert error.error_type == error_type


class TestPolicyViolationSchema:
    def test_valid_policy_violation(self):
        violation = PolicyViolation(
            violation_type="unknown_supplier",
            description="Supplier not in approved list",
        )
        assert violation.violation_type == "unknown_supplier"

    def test_all_violation_types_valid(self):
        violation_types = [
            "unknown_supplier",
            "supplier_blocklist",
            "unsupported_currency",
            "exceeds_approval_threshold",
            "po_mismatch",
            "invoice_expired",
        ]
        for violation_type in violation_types:
            violation = PolicyViolation(
                violation_type=violation_type,
                description="Test violation",
            )
            assert violation.violation_type == violation_type

    def test_violation_value_optional(self):
        violation = PolicyViolation(
            violation_type="unsupported_currency",
            description="Currency not supported",
            value=None,
        )
        assert violation.value is None

    def test_violation_value_stored(self):
        violation = PolicyViolation(
            violation_type="unsupported_currency",
            description="Currency JPY not supported",
            value="JPY",
        )
        assert violation.value == "JPY"


class TestDuplicateMatchSchema:
    def test_exact_duplicate(self):
        match = DuplicateMatch(
            match_type="exact",
            confidence=1.0,
            matched_case_id="inv-001",
            description="Exact duplicate detected",
        )
        assert match.match_type == "exact"
        assert match.confidence == 1.0

    def test_near_duplicate(self):
        match = DuplicateMatch(
            match_type="near",
            confidence=0.75,
            matched_case_id="inv-002",
            description="Near duplicate detected",
        )
        assert match.match_type == "near"
        assert match.confidence == 0.75

    def test_suspicious_duplicate(self):
        match = DuplicateMatch(
            match_type="suspicious",
            confidence=0.6,
            matched_case_id=None,
            description="Suspicious pattern detected",
        )
        assert match.match_type == "suspicious"
        assert match.matched_case_id is None

    def test_confidence_range(self):
        match_low = DuplicateMatch(
            match_type="near",
            confidence=0.0,
            description="Test",
        )
        assert match_low.confidence == 0.0

        match_high = DuplicateMatch(
            match_type="exact",
            confidence=1.0,
            description="Test",
        )
        assert match_high.confidence == 1.0

    def test_matched_case_id_optional(self):
        match = DuplicateMatch(
            match_type="exact",
            confidence=1.0,
            description="Exact duplicate",
        )
        assert match.matched_case_id is None


class TestValidationResultSchema:
    def test_valid_validation_result(self):
        result = ValidationResult(
            extraction_status="success",
            missing_required_fields=[],
            arithmetic_errors=[],
            duplicate_match=None,
            supplier_valid=True,
            currency_valid=True,
            dates_valid=True,
            approval_required=False,
        )
        assert result.extraction_status == "success"
        assert result.is_valid is True

    def test_validation_with_missing_fields(self):
        result = ValidationResult(
            extraction_status="partial",
            missing_required_fields=["invoice_number", "supplier"],
            arithmetic_errors=[],
            duplicate_match=None,
            supplier_valid=False,
            currency_valid=True,
            dates_valid=True,
            approval_required=True,
        )
        assert result.extraction_status == "partial"
        assert len(result.missing_required_fields) == 2
        assert result.is_valid is False

    def test_validation_with_arithmetic_errors(self):
        error = ArithmeticError(
            error_type="total_mismatch",
            expected=1100.00,
            actual=1200.00,
            description="Total mismatch",
        )
        result = ValidationResult(
            extraction_status="partial",
            missing_required_fields=[],
            arithmetic_errors=[error],
            duplicate_match=None,
            supplier_valid=True,
            currency_valid=True,
            dates_valid=True,
            approval_required=True,
        )
        assert len(result.arithmetic_errors) == 1
        assert result.is_valid is False

    def test_validation_with_policy_violations(self):
        violation = PolicyViolation(
            violation_type="unknown_supplier",
            description="Supplier not found",
        )
        result = ValidationResult(
            extraction_status="success",
            missing_required_fields=[],
            arithmetic_errors=[],
            policy_violations=[violation],
            duplicate_match=None,
            supplier_valid=False,
            currency_valid=True,
            dates_valid=True,
            approval_required=True,
        )
        assert len(result.policy_violations) == 1
        assert result.is_valid is False

    def test_validation_with_duplicate_match(self):
        match = DuplicateMatch(
            match_type="exact",
            confidence=1.0,
            matched_case_id="inv-001",
            description="Exact duplicate",
        )
        result = ValidationResult(
            extraction_status="success",
            missing_required_fields=[],
            arithmetic_errors=[],
            duplicate_match=match,
            supplier_valid=True,
            currency_valid=True,
            dates_valid=True,
            approval_required=True,
        )
        assert result.duplicate_match is not None
        assert result.is_valid is False

    def test_validation_extraction_status_values(self):
        for status in ["success", "partial", "failed"]:
            result = ValidationResult(
                extraction_status=status,
                missing_required_fields=[],
                arithmetic_errors=[],
                approval_required=False,
            )
            assert result.extraction_status == status

    def test_validation_supplier_valid_flag(self):
        result_valid = ValidationResult(
            extraction_status="success",
            supplier_valid=True,
            approval_required=False,
        )
        assert result_valid.supplier_valid is True

        result_invalid = ValidationResult(
            extraction_status="success",
            supplier_valid=False,
            approval_required=True,
        )
        assert result_invalid.supplier_valid is False
        assert result_invalid.is_valid is False

    def test_validation_currency_valid_flag(self):
        result = ValidationResult(
            extraction_status="success",
            currency_valid=False,
            approval_required=True,
        )
        assert result.currency_valid is False
        assert result.is_valid is False

    def test_validation_dates_valid_flag(self):
        result = ValidationResult(
            extraction_status="success",
            dates_valid=False,
            approval_required=True,
        )
        assert result.dates_valid is False
        assert result.is_valid is False

    def test_validation_po_match_optional(self):
        result = ValidationResult(
            extraction_status="success",
            po_match=None,
            approval_required=False,
        )
        assert result.po_match is None

    def test_validation_failed_status(self):
        result = ValidationResult(
            extraction_status="failed",
            missing_required_fields=["invoice_number", "supplier", "total"],
            approval_required=True,
        )
        assert result.extraction_status == "failed"
        assert result.is_valid is False

    def test_multiple_issues_in_validation(self):
        error = ArithmeticError(
            error_type="total_mismatch",
            expected=1100.00,
            actual=1200.00,
            description="Total mismatch",
        )
        violation = PolicyViolation(
            violation_type="unsupported_currency",
            description="Currency not supported",
            value="JPY",
        )
        result = ValidationResult(
            extraction_status="partial",
            missing_required_fields=["supplier_id"],
            arithmetic_errors=[error],
            policy_violations=[violation],
            supplier_valid=False,
            currency_valid=False,
            dates_valid=True,
            approval_required=True,
        )
        assert len(result.missing_required_fields) == 1
        assert len(result.arithmetic_errors) == 1
        assert len(result.policy_violations) == 1
        assert result.is_valid is False
