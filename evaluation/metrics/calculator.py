from typing import Dict, Optional, Tuple
from evaluation.datasets.golden_dataset import GoldenCase
from evaluation.schemas.validation import ValidationResult
from evaluation.metrics.definitions import MetricDimension, METRIC_DEFINITIONS


class MetricsCalculator:
    @staticmethod
    def calculate_dimension(
        predictions: list[bool],
        ground_truths: list[bool],
        dimension_name: str,
    ) -> MetricDimension:
        if len(predictions) != len(ground_truths):
            raise ValueError("Predictions and ground truths must have same length")

        if len(predictions) == 0:
            dimension = MetricDimension(
                name=dimension_name,
                **METRIC_DEFINITIONS.get(dimension_name, {}),
                status="INSUFFICIENT_DATA",
                reason="No cases available",
            )
            return dimension

        tp = sum(1 for p, g in zip(predictions, ground_truths) if p and g)
        tn = sum(1 for p, g in zip(predictions, ground_truths) if not p and not g)
        fp = sum(1 for p, g in zip(predictions, ground_truths) if p and not g)
        fn = sum(1 for p, g in zip(predictions, ground_truths) if not p and g)

        total = len(predictions)
        accuracy = (tp + tn) / total if total > 0 else 0.0
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0

        dimension = MetricDimension(
            name=dimension_name,
            true_positives=tp,
            true_negatives=tn,
            false_positives=fp,
            false_negatives=fn,
            accuracy=round(accuracy, 4),
            precision=round(precision, 4),
            recall=round(recall, 4),
            f1=round(f1, 4),
            **METRIC_DEFINITIONS.get(dimension_name, {}),
        )
        return dimension

    @staticmethod
    def compare_extraction_status(
        predicted_status: str,
        expected_status: str,
    ) -> bool:
        return predicted_status == expected_status

    @staticmethod
    def compare_validation(
        predicted_violations: list,
        predicted_errors: list,
        expected_violations: list,
        expected_errors: list,
    ) -> bool:
        has_issues_predicted = len(predicted_violations) > 0 or len(predicted_errors) > 0
        has_issues_expected = len(expected_violations) > 0 or len(expected_errors) > 0
        return has_issues_predicted == has_issues_expected

    @staticmethod
    def compare_approval(
        predicted_approval: bool,
        expected_approval: bool,
    ) -> bool:
        return predicted_approval == expected_approval

    @staticmethod
    def evaluate_case(
        validation_result: ValidationResult,
        golden_case: GoldenCase,
    ) -> Dict[str, Tuple[bool, str]]:
        expected_validation = golden_case.expected.get("validation", {})
        expected_approval = golden_case.expected.get("approval_decision", {})

        extraction_match = MetricsCalculator.compare_extraction_status(
            validation_result.extraction_status,
            expected_validation.get("extraction_status", "success"),
        )

        validation_match = MetricsCalculator.compare_validation(
            validation_result.policy_violations,
            validation_result.arithmetic_errors,
            expected_validation.get("policy_violations", []),
            expected_validation.get("arithmetic_errors", []),
        )

        approval_match = MetricsCalculator.compare_approval(
            validation_result.approval_required,
            expected_approval.get("requires_approval", False),
        )

        return {
            "extraction_correctness": (extraction_match, validation_result.extraction_status),
            "validation_correctness": (validation_match, str(len(validation_result.policy_violations)) + " violations, " + str(len(validation_result.arithmetic_errors)) + " errors"),
            "approval_decision": (approval_match, str(validation_result.approval_required)),
        }
