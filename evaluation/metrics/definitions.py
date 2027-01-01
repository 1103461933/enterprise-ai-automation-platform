from typing import Dict, Literal, Optional
from pydantic import BaseModel, Field


class MetricDimension(BaseModel):
    name: str = Field(...)
    positive_class: str = Field(...)
    negative_class: str = Field(...)
    prediction_source: str = Field(...)
    ground_truth_source: str = Field(...)
    true_positives: int = Field(default=0, ge=0)
    true_negatives: int = Field(default=0, ge=0)
    false_positives: int = Field(default=0, ge=0)
    false_negatives: int = Field(default=0, ge=0)
    accuracy: float = Field(default=0.0, ge=0.0, le=1.0)
    precision: float = Field(default=0.0, ge=0.0, le=1.0)
    recall: float = Field(default=0.0, ge=0.0, le=1.0)
    f1: float = Field(default=0.0, ge=0.0, le=1.0)
    status: Literal["COMPUTED", "DEFERRED", "INSUFFICIENT_DATA"] = Field(default="COMPUTED")
    reason: Optional[str] = Field(None)

    @property
    def total_cases(self) -> int:
        return self.true_positives + self.true_negatives + self.false_positives + self.false_negatives

    @property
    def positives(self) -> int:
        return self.true_positives + self.false_negatives

    @property
    def negatives(self) -> int:
        return self.true_negatives + self.false_positives


REGRESSION_THRESHOLDS: Dict[str, float] = {
    "extraction_correctness_accuracy": 0.05,
    "validation_correctness_accuracy": 0.05,
    "approval_decision_accuracy": 0.05,
    "arithmetic_correctness_precision": 0.05,
    "policy_violation_recall": 0.05,
    "duplicate_detection_sensitivity": 0.05,
}

METRIC_DEFINITIONS: Dict[str, Dict[str, str]] = {
    "extraction_correctness": {
        "positive_class": "extraction_status == success",
        "negative_class": "extraction_status in [partial, failed]",
        "prediction_source": "DeterministicEvaluator.evaluate() → ValidationResult.extraction_status",
        "ground_truth_source": "GoldenCase.expected.validation.extraction_status",
    },
    "validation_correctness": {
        "positive_class": "policy_violations.empty AND arithmetic_errors.empty",
        "negative_class": "policy_violations.present OR arithmetic_errors.present",
        "prediction_source": "ValidationResult.policy_violations, ValidationResult.arithmetic_errors",
        "ground_truth_source": "GoldenCase.expected.validation.*",
    },
    "approval_decision": {
        "positive_class": "approval_required == true",
        "negative_class": "approval_required == false",
        "prediction_source": "ValidationResult.approval_required",
        "ground_truth_source": "GoldenCase.expected.approval_decision.requires_approval",
    },
    "classification": {
        "positive_class": "is_invoice == true",
        "negative_class": "is_invoice == false",
        "prediction_source": "LLMEvaluator.classify() [Phase 1D - not implemented]",
        "ground_truth_source": "GoldenCase.expected.classification.is_invoice",
    },
}
