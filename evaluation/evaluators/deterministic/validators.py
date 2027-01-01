from datetime import date
from decimal import Decimal
from typing import List, Optional, Tuple
from evaluation.schemas.invoice import InvoiceExtraction
from evaluation.schemas.validation import (
    ValidationResult,
    ArithmeticError,
    PolicyViolation,
    DuplicateMatch,
)
from evaluation.evaluators.deterministic.policy_config import PolicyConfig


class FieldValidator:
    def validate(self, invoice: InvoiceExtraction) -> Tuple[bool, List[str]]:
        missing_fields = []

        if not invoice.invoice_number or not invoice.invoice_number.strip():
            missing_fields.append("invoice_number")

        if not invoice.supplier or not invoice.supplier.strip():
            missing_fields.append("supplier")

        if invoice.invoice_date is None:
            missing_fields.append("invoice_date")

        if invoice.due_date is None:
            missing_fields.append("due_date")

        if not invoice.currency or len(invoice.currency) != 3:
            missing_fields.append("currency")

        if not invoice.line_items or len(invoice.line_items) == 0:
            missing_fields.append("line_items")

        if invoice.subtotal is None:
            missing_fields.append("subtotal")

        if invoice.tax is None:
            missing_fields.append("tax")

        if invoice.total is None:
            missing_fields.append("total")

        return len(missing_fields) == 0, missing_fields


class ArithmeticValidator:
    EPSILON = Decimal("0.01")

    def validate(self, invoice: InvoiceExtraction) -> List[ArithmeticError]:
        errors = []

        if not invoice.line_items:
            return errors

        calculated_subtotal = sum(item.total for item in invoice.line_items)
        if abs(invoice.subtotal - calculated_subtotal) > self.EPSILON:
            errors.append(
                ArithmeticError(
                    error_type="subtotal_mismatch",
                    expected=calculated_subtotal,
                    actual=invoice.subtotal,
                    description=f"Subtotal ({invoice.subtotal}) does not match sum of line items ({calculated_subtotal})",
                )
            )

        expected_total = invoice.subtotal + invoice.tax
        if abs(invoice.total - expected_total) > self.EPSILON:
            errors.append(
                ArithmeticError(
                    error_type="total_mismatch",
                    expected=expected_total,
                    actual=invoice.total,
                    description=f"Total ({invoice.total}) does not match subtotal ({invoice.subtotal}) + tax ({invoice.tax})",
                )
            )

        return errors


class SupplierValidator:
    def __init__(self, policy_config: PolicyConfig):
        self.policy = policy_config

    def validate(self, invoice: InvoiceExtraction) -> Tuple[bool, List[PolicyViolation]]:
        violations = []

        if invoice.supplier_id is None:
            return True, violations

        if invoice.supplier_id in self.policy.blocklisted_suppliers:
            violations.append(
                PolicyViolation(
                    violation_type="supplier_blocklist",
                    description=f"Supplier {invoice.supplier_id} is on blocklist",
                    value=invoice.supplier_id,
                )
            )
            return False, violations

        if invoice.supplier_id not in self.policy.approved_suppliers:
            violations.append(
                PolicyViolation(
                    violation_type="unknown_supplier",
                    description=f"Supplier {invoice.supplier_id} not in approved list",
                    value=invoice.supplier_id,
                )
            )
            return False, violations

        return True, violations


class DuplicateValidator:
    def validate(
        self,
        invoice: InvoiceExtraction,
        existing_invoices: List[InvoiceExtraction],
    ) -> Optional[DuplicateMatch]:
        for existing in existing_invoices:
            exact_match = (
                invoice.invoice_number == existing.invoice_number
                and invoice.supplier_id == existing.supplier_id
                and abs(invoice.total - existing.total) < Decimal("0.01")
                and abs((invoice.invoice_date - existing.invoice_date).days) <= 1
            )
            if exact_match:
                return DuplicateMatch(
                    match_type="exact",
                    confidence=1.0,
                    matched_case_id=getattr(existing, "_case_id", None),
                    description=f"Exact duplicate: {invoice.invoice_number} from {invoice.supplier_id}",
                )

            near_match = (
                invoice.supplier_id == existing.supplier_id
                and abs(invoice.total - existing.total) < Decimal("0.01")
                and abs((invoice.invoice_date - existing.invoice_date).days) <= 7
                and invoice.invoice_number != existing.invoice_number
            )
            if near_match:
                return DuplicateMatch(
                    match_type="near",
                    confidence=0.7,
                    matched_case_id=getattr(existing, "_case_id", None),
                    description=f"Near duplicate: same supplier/amount within 7 days",
                )

        return None


class PolicyValidator:
    def __init__(self, policy_config: PolicyConfig):
        self.policy = policy_config

    def validate(self, invoice: InvoiceExtraction) -> List[PolicyViolation]:
        violations = []

        if invoice.currency not in self.policy.supported_currencies:
            violations.append(
                PolicyViolation(
                    violation_type="unsupported_currency",
                    description=f"Currency {invoice.currency} not in supported list",
                    value=invoice.currency,
                )
            )

        days_old = (date.today() - invoice.invoice_date).days
        if days_old > self.policy.max_invoice_age_days:
            violations.append(
                PolicyViolation(
                    violation_type="invoice_expired",
                    description=f"Invoice is {days_old} days old; exceeds {self.policy.max_invoice_age_days}-day window",
                    value=str(days_old),
                )
            )

        return violations


class PurchaseOrderMatchingValidator:
    def __init__(self, policy_config: PolicyConfig):
        self.policy = policy_config

    def validate(self, invoice: InvoiceExtraction) -> Tuple[Optional[bool], Optional[PolicyViolation]]:
        if not self.policy.po_matching_enabled:
            return None, None

        if invoice.purchase_order_ref is None:
            return None, None

        if not invoice.purchase_order_ref or not invoice.purchase_order_ref.strip():
            return False, PolicyViolation(
                violation_type="po_mismatch",
                description="Purchase order reference provided but empty",
            )

        return True, None  # Valid PO reference


class ApprovalDecisionBuilder:
    def __init__(self, policy_config: PolicyConfig):
        self.policy = policy_config

    def build(
        self,
        invoice: InvoiceExtraction,
        validation_result: ValidationResult,
    ) -> Tuple[bool, str, str]:
        amount = abs(invoice.total)

        requires_approval = (
            amount > self.policy.auto_approve_limit
            or len(validation_result.arithmetic_errors) > 0
            or len(validation_result.policy_violations) > 0
            or validation_result.duplicate_match is not None
            or not validation_result.supplier_valid
            or not validation_result.currency_valid
            or not validation_result.dates_valid
            or validation_result.extraction_status in ["partial", "failed"]
        )

        if not requires_approval:
            return False, "auto_approve", "Within policy, all validations passed"

        if validation_result.duplicate_match is not None:
            return True, "reject_duplicate", "Duplicate invoice detected"

        if not validation_result.supplier_valid:
            if any(v.violation_type == "supplier_blocklist" for v in validation_result.policy_violations):
                return True, "reject", "Supplier is on blocklist"
            return True, "flag_for_review", "Supplier validation failed"

        if amount > self.policy.auto_approve_limit:
            return True, "requires_executive_approval", f"Amount ${amount} exceeds approval threshold"

        if len(validation_result.policy_violations) > 0:
            return True, "flag_for_review", "Policy violations detected"

        if len(validation_result.arithmetic_errors) > 0:
            return True, "flag_for_review", "Arithmetic errors detected"

        if validation_result.extraction_status in ["partial", "failed"]:
            return True, "flag_for_review", "Extraction incomplete or failed"

        return True, "flag_for_review", "Review required"
