from typing import Dict, List
from collections import defaultdict
from evaluation.datasets.golden_dataset import GoldenDataset, GoldenCase
from evaluation.schemas.validation import ValidationResult
from evaluation.metrics.calculator import MetricsCalculator
from evaluation.metrics.definitions import MetricDimension


class MetricsAggregator:
    def __init__(self):
        self.extraction_predictions: list[bool] = []
        self.extraction_ground_truth: list[bool] = []
        self.validation_predictions: list[bool] = []
        self.validation_ground_truth: list[bool] = []
        self.approval_predictions: list[bool] = []
        self.approval_ground_truth: list[bool] = []

        self.category_extraction_predictions: Dict[str, list[bool]] = defaultdict(list)
        self.category_extraction_ground_truth: Dict[str, list[bool]] = defaultdict(list)
        self.category_validation_predictions: Dict[str, list[bool]] = defaultdict(list)
        self.category_validation_ground_truth: Dict[str, list[bool]] = defaultdict(list)
        self.category_approval_predictions: Dict[str, list[bool]] = defaultdict(list)
        self.category_approval_ground_truth: Dict[str, list[bool]] = defaultdict(list)

    def add_case(
        self,
        validation_result: ValidationResult,
        golden_case: GoldenCase,
    ) -> None:
        expected_validation = golden_case.expected.get("validation", {})
        expected_approval = golden_case.expected.get("approval_decision", {})
        category = golden_case.category

        # Extraction dimension
        extraction_predicted = validation_result.extraction_status == "success"
        extraction_expected = expected_validation.get("extraction_status") == "success"
        self.extraction_predictions.append(extraction_predicted)
        self.extraction_ground_truth.append(extraction_expected)
        self.category_extraction_predictions[category].append(extraction_predicted)
        self.category_extraction_ground_truth[category].append(extraction_expected)

        # Validation dimension
        validation_predicted = (
            len(validation_result.policy_violations) == 0
            and len(validation_result.arithmetic_errors) == 0
        )
        validation_expected = (
            len(expected_validation.get("policy_violations", [])) == 0
            and len(expected_validation.get("arithmetic_errors", [])) == 0
        )
        self.validation_predictions.append(validation_predicted)
        self.validation_ground_truth.append(validation_expected)
        self.category_validation_predictions[category].append(validation_predicted)
        self.category_validation_ground_truth[category].append(validation_expected)

        # Approval dimension
        approval_predicted = validation_result.approval_required
        approval_expected = expected_approval.get("requires_approval", False)
        self.approval_predictions.append(approval_predicted)
        self.approval_ground_truth.append(approval_expected)
        self.category_approval_predictions[category].append(approval_predicted)
        self.category_approval_ground_truth[category].append(approval_expected)

    def calculate_overall_metrics(self) -> Dict[str, MetricDimension]:
        return {
            "extraction_correctness": MetricsCalculator.calculate_dimension(
                self.extraction_predictions,
                self.extraction_ground_truth,
                "extraction_correctness",
            ),
            "validation_correctness": MetricsCalculator.calculate_dimension(
                self.validation_predictions,
                self.validation_ground_truth,
                "validation_correctness",
            ),
            "approval_decision": MetricsCalculator.calculate_dimension(
                self.approval_predictions,
                self.approval_ground_truth,
                "approval_decision",
            ),
        }

    def calculate_category_metrics(self) -> Dict[str, Dict[str, MetricDimension]]:
        category_metrics: Dict[str, Dict[str, MetricDimension]] = {}

        for category in self.category_extraction_predictions.keys():
            category_metrics[category] = {
                "extraction_correctness": MetricsCalculator.calculate_dimension(
                    self.category_extraction_predictions[category],
                    self.category_extraction_ground_truth[category],
                    "extraction_correctness",
                ),
                "validation_correctness": MetricsCalculator.calculate_dimension(
                    self.category_validation_predictions[category],
                    self.category_validation_ground_truth[category],
                    "validation_correctness",
                ),
                "approval_decision": MetricsCalculator.calculate_dimension(
                    self.category_approval_predictions[category],
                    self.category_approval_ground_truth[category],
                    "approval_decision",
                ),
            }

        return category_metrics

    def get_summary(self) -> Dict[str, any]:
        overall = self.calculate_overall_metrics()
        categories = self.calculate_category_metrics()

        total_cases = len(self.extraction_predictions)
        passed_cases = sum(
            1
            for ext, val, app in zip(
                self.extraction_predictions,
                self.validation_predictions,
                self.approval_predictions,
            )
            for ext_gt, val_gt, app_gt in zip(
                self.extraction_ground_truth,
                self.validation_ground_truth,
                self.approval_ground_truth,
            )
            if ext == ext_gt and val == val_gt and app == app_gt
        )

        return {
            "total_cases": total_cases,
            "passed_cases": passed_cases,
            "failed_cases": total_cases - passed_cases,
            "pass_rate": passed_cases / total_cases if total_cases > 0 else 0.0,
            "overall_metrics": overall,
            "category_metrics": categories,
        }
