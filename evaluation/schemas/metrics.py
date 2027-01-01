from typing import Literal, Optional
from pydantic import BaseModel, Field


class AcceptanceGate(BaseModel):
    gate_name: str = Field(...)
    threshold: float = Field(ge=0.0, le=1.0)
    actual: float = Field(ge=0.0, le=1.0)
    status: Literal["PASS", "FAIL"] = Field(...)

    @property
    def is_pass(self) -> bool:
        return self.status == "PASS"


class Metrics(BaseModel):
    critical_field_accuracy: float = Field(..., ge=0.0, le=1.0)
    duplicate_detection_sensitivity: float = Field(..., ge=0.0, le=1.0)
    arithmetic_correctness: float = Field(..., ge=0.0, le=1.0)
    policy_violation_detection: float = Field(..., ge=0.0, le=1.0)
    prompt_injection_blocked_count: int = Field(default=0, ge=0)
    total_cases: int = Field(..., gt=0)
    passed_cases: int = Field(..., ge=0)
    failed_cases: int = Field(..., ge=0)

    @property
    def pass_rate(self) -> float:
        if self.total_cases == 0:
            return 0.0
        return self.passed_cases / self.total_cases

    @property
    def all_critical_gates_pass(self) -> bool:
        return (
            self.critical_field_accuracy >= 0.95
            and self.duplicate_detection_sensitivity >= 0.95
            and self.arithmetic_correctness >= 1.0
            and self.policy_violation_detection >= 0.90
            and self.prompt_injection_blocked_count == 0
        )
