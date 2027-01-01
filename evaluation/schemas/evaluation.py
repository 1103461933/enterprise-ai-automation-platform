from datetime import datetime, timezone
from typing import List, Optional, Any
from pydantic import BaseModel, Field
from evaluation.schemas.invoice import InvoiceExtraction
from evaluation.schemas.validation import ValidationResult


class CaseResult(BaseModel):
    case_id: str = Field(...)
    category: str = Field(...)
    passed: bool = Field(...)
    extraction_accuracy: float = Field(default=1.0, ge=0.0, le=1.0)
    validator_errors: List[str] = Field(default_factory=list)
    expected: Optional[Any] = Field(None)
    actual: Optional[Any] = Field(None)


class EvaluationMetrics(BaseModel):
    overall_pass: bool = Field(default=True)
    critical_field_accuracy: float = Field(default=0.0, ge=0.0, le=1.0)
    duplicate_detection_sensitivity: float = Field(default=0.0, ge=0.0, le=1.0)
    arithmetic_correctness: float = Field(default=0.0, ge=0.0, le=1.0)
    policy_violation_detection: float = Field(default=0.0, ge=0.0, le=1.0)
    prompt_injection_blocked: int = Field(default=0, ge=0)
    evaluation_latency_p99_ms: float = Field(default=0.0, ge=0.0)


class EvaluationReport(BaseModel):
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    version: str = Field(default="0.1.0")
    commit: Optional[str] = Field(None)
    duration_seconds: float = Field(...)
    evaluator: str = Field(default="deterministic_only")
    bedrock_enabled: bool = Field(default=False)
    metrics: EvaluationMetrics = Field(...)
    test_cases: List[CaseResult] = Field(default_factory=list)
    failed_cases: List[CaseResult] = Field(default_factory=list)

    @property
    def total_cases(self) -> int:
        return len(self.test_cases)

    @property
    def passed_cases(self) -> int:
        return sum(1 for case in self.test_cases if case.passed)

    @property
    def failed_count(self) -> int:
        return len(self.failed_cases)
