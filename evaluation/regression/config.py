from typing import Dict, Optional
from dataclasses import dataclass, field


@dataclass
class RegressionConfig:
    thresholds: Dict[str, float] = field(default_factory=lambda: {
        "extraction_correctness_accuracy": 0.05,
        "validation_correctness_accuracy": 0.05,
        "approval_decision_accuracy": 0.05,
        "arithmetic_correctness_precision": 0.05,
        "policy_violation_recall": 0.05,
        "duplicate_detection_sensitivity": 0.05,
    })

    def get_threshold(self, metric_name: str) -> float:
        return self.thresholds.get(metric_name, 0.05)

    def set_threshold(self, metric_name: str, threshold: float) -> None:
        if not 0.0 <= threshold <= 1.0:
            raise ValueError(f"Threshold must be between 0.0 and 1.0, got {threshold}")
        self.thresholds[metric_name] = threshold
