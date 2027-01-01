from typing import List, Optional, Literal
from decimal import Decimal
from pydantic import BaseModel, Field


class ArithmeticError(BaseModel):
    error_type: Literal[
        "subtotal_mismatch",
        "tax_mismatch",
        "total_mismatch",
        "line_item_mismatch",
    ] = Field(...)
    expected: Decimal = Field(...)
    actual: Decimal = Field(...)
    description: str = Field(...)


class PolicyViolation(BaseModel):
    violation_type: Literal[
        "unknown_supplier",
        "supplier_blocklist",
        "unsupported_currency",
        "exceeds_approval_threshold",
        "po_mismatch",
        "invoice_expired",
    ] = Field(...)
    description: str = Field(...)
    value: Optional[str] = Field(None)


class DuplicateMatch(BaseModel):
    match_type: Literal["exact", "near", "suspicious"] = Field(...)
    confidence: float = Field(..., ge=0.0, le=1.0)
    matched_case_id: Optional[str] = Field(None)
    description: str = Field(...)


class ValidationResult(BaseModel):
    extraction_status: Literal["success", "partial", "failed"] = Field(...)
    missing_required_fields: List[str] = Field(default_factory=list)
    arithmetic_errors: List[ArithmeticError] = Field(default_factory=list)
    policy_violations: List[PolicyViolation] = Field(default_factory=list)
    duplicate_match: Optional[DuplicateMatch] = Field(None)
    supplier_valid: bool = Field(default=True)
    currency_valid: bool = Field(default=True)
    dates_valid: bool = Field(default=True)
    po_match: Optional[bool] = Field(None)
    approval_required: bool = Field(default=False)

    @property
    def is_valid(self) -> bool:
        return (
            self.extraction_status == "success"
            and not self.missing_required_fields
            and not self.arithmetic_errors
            and not self.policy_violations
            and self.duplicate_match is None
            and self.supplier_valid
            and self.currency_valid
            and self.dates_valid
        )
