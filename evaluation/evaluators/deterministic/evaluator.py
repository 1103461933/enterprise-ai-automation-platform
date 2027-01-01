from typing import List
from evaluation.schemas.invoice import InvoiceExtraction
from evaluation.schemas.validation import ValidationResult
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


class DeterministicEvaluator:
    def __init__(self, policy_config: PolicyConfig = None):
        self.policy = policy_config or PolicyConfig.default()
        self.field_validator = FieldValidator()
        self.arithmetic_validator = ArithmeticValidator()
        self.supplier_validator = SupplierValidator(self.policy)
        self.duplicate_validator = DuplicateValidator()
        self.policy_validator = PolicyValidator(self.policy)
        self.po_validator = PurchaseOrderMatchingValidator(self.policy)
        self.approval_builder = ApprovalDecisionBuilder(self.policy)

    def evaluate(
        self,
        invoice: InvoiceExtraction,
        existing_invoices: List[InvoiceExtraction] = None,
    ) -> ValidationResult:
        existing_invoices = existing_invoices or []

        is_valid, missing_fields = self.field_validator.validate(invoice)

        arithmetic_errors = []
        if is_valid:
            arithmetic_errors = self.arithmetic_validator.validate(invoice)

        supplier_valid, supplier_violations = self.supplier_validator.validate(invoice)

        duplicate_match = self.duplicate_validator.validate(invoice, existing_invoices)

        policy_violations = self.policy_validator.validate(invoice)

        po_match, po_violation = self.po_validator.validate(invoice)
        if po_violation:
            policy_violations.append(po_violation)

        extraction_status = "success" if is_valid else ("partial" if missing_fields else "failed")

        currency_valid = not any(
            v.violation_type == "unsupported_currency" for v in policy_violations
        )
        dates_valid = is_valid and "invoice_date" not in missing_fields and "due_date" not in missing_fields

        result = ValidationResult(
            extraction_status=extraction_status,
            missing_required_fields=missing_fields,
            arithmetic_errors=arithmetic_errors,
            policy_violations=supplier_violations + policy_violations,
            duplicate_match=duplicate_match,
            supplier_valid=supplier_valid,
            currency_valid=currency_valid,
            dates_valid=dates_valid,
            po_match=po_match,
            approval_required=False,
        )

        requires_approval, recommendation, reason = self.approval_builder.build(invoice, result)
        result.approval_required = requires_approval

        return result
