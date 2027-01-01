import pytest
from evaluation.metrics.calculator import MetricsCalculator
from evaluation.metrics.aggregator import MetricsAggregator
from evaluation.metrics.definitions import MetricDimension
from evaluation.datasets import GoldenDataset


class TestMetricsCalculator:
    def test_calculate_dimension_all_correct(self):
        predictions = [True, True, True, True]
        ground_truths = [True, True, True, True]
        dim = MetricsCalculator.calculate_dimension(predictions, ground_truths, "extraction_correctness")
        assert dim.accuracy == 1.0
        assert dim.precision == 1.0
        assert dim.recall == 1.0
        assert dim.f1 == 1.0

    def test_calculate_dimension_all_incorrect(self):
        predictions = [True, True, True, True]
        ground_truths = [False, False, False, False]
        dim = MetricsCalculator.calculate_dimension(predictions, ground_truths, "extraction_correctness")
        assert dim.accuracy == 0.0
        assert dim.precision == 0.0
        assert dim.recall == 0.0
        assert dim.f1 == 0.0

    def test_calculate_dimension_mixed(self):
        predictions = [True, True, False, False]
        ground_truths = [True, False, False, True]
        dim = MetricsCalculator.calculate_dimension(predictions, ground_truths, "extraction_correctness")
        assert dim.true_positives == 1
        assert dim.true_negatives == 1
        assert dim.false_positives == 1
        assert dim.false_negatives == 1
        assert dim.accuracy == 0.5

    def test_calculate_dimension_zero_division_precision(self):
        predictions = [False, False, False]
        ground_truths = [False, False, False]
        dim = MetricsCalculator.calculate_dimension(predictions, ground_truths, "extraction_correctness")
        assert dim.precision == 0.0
        assert dim.recall == 0.0
        assert dim.f1 == 0.0
        assert dim.accuracy == 1.0

    def test_calculate_dimension_zero_division_recall(self):
        predictions = [False, False, False]
        ground_truths = [False, False, True]
        dim = MetricsCalculator.calculate_dimension(predictions, ground_truths, "extraction_correctness")
        assert dim.recall == 0.0

    def test_calculate_dimension_empty_dataset(self):
        predictions = []
        ground_truths = []
        dim = MetricsCalculator.calculate_dimension(predictions, ground_truths, "extraction_correctness")
        assert dim.status == "INSUFFICIENT_DATA"

    def test_calculate_dimension_mismatched_lengths(self):
        predictions = [True, True, True]
        ground_truths = [True, True]
        with pytest.raises(ValueError):
            MetricsCalculator.calculate_dimension(predictions, ground_truths, "extraction_correctness")

    def test_compare_extraction_status_match(self):
        assert MetricsCalculator.compare_extraction_status("success", "success") is True

    def test_compare_extraction_status_mismatch(self):
        assert MetricsCalculator.compare_extraction_status("success", "partial") is False

    def test_compare_validation_no_violations(self):
        assert MetricsCalculator.compare_validation([], [], [], []) is True

    def test_compare_validation_with_violations(self):
        assert MetricsCalculator.compare_validation(
            ["violation1"],
            [],
            ["violation1"],
            []
        ) is True

    def test_compare_approval_match(self):
        assert MetricsCalculator.compare_approval(True, True) is True
        assert MetricsCalculator.compare_approval(False, False) is True

    def test_compare_approval_mismatch(self):
        assert MetricsCalculator.compare_approval(True, False) is False
        assert MetricsCalculator.compare_approval(False, True) is False


class TestMetricsAggregator:
    def test_aggregator_initialization(self):
        agg = MetricsAggregator()
        assert len(agg.extraction_predictions) == 0
        assert len(agg.extraction_ground_truth) == 0

    def test_aggregator_add_case_counts(self):
        agg = MetricsAggregator()
        from evaluation.schemas.validation import ValidationResult
        from evaluation.datasets.golden_dataset import GoldenCase

        result = ValidationResult(extraction_status="success", approval_required=False)
        case = GoldenCase(
            case_id="test-001",
            category="test_category",
            version="1.0",
            created_at="2026-12-29T00:00:00Z",
            case_description="Test",
            input={},
            expected={"validation": {"extraction_status": "success"}, "approval_decision": {"requires_approval": False}},
            ground_truth={},
            metadata={},
        )

        agg.add_case(result, case)
        assert len(agg.extraction_predictions) == 1
        assert len(agg.extraction_ground_truth) == 1

    def test_aggregator_overall_metrics_calculation(self):
        agg = MetricsAggregator()
        from evaluation.schemas.validation import ValidationResult
        from evaluation.datasets.golden_dataset import GoldenCase

        for i in range(10):
            result = ValidationResult(extraction_status="success", approval_required=False)
            case = GoldenCase(
                case_id=f"test-{i:03d}",
                category="test_category",
                version="1.0",
                created_at="2026-12-29T00:00:00Z",
                case_description="Test",
                input={},
                expected={"validation": {"extraction_status": "success"}, "approval_decision": {"requires_approval": False}},
                ground_truth={},
                metadata={},
            )
            agg.add_case(result, case)

        metrics = agg.calculate_overall_metrics()
        assert "extraction_correctness" in metrics
        assert metrics["extraction_correctness"].accuracy == 1.0

    def test_aggregator_category_metrics(self):
        agg = MetricsAggregator()
        from evaluation.schemas.validation import ValidationResult
        from evaluation.datasets.golden_dataset import GoldenCase

        for category in ["cat1", "cat2"]:
            result = ValidationResult(extraction_status="success", approval_required=False)
            case = GoldenCase(
                case_id=f"test-{category}",
                category=category,
                version="1.0",
                created_at="2026-12-29T00:00:00Z",
                case_description="Test",
                input={},
                expected={"validation": {"extraction_status": "success"}, "approval_decision": {"requires_approval": False}},
                ground_truth={},
                metadata={},
            )
            agg.add_case(result, case)

        category_metrics = agg.calculate_category_metrics()
        assert "cat1" in category_metrics
        assert "cat2" in category_metrics

    def test_aggregator_summary(self):
        agg = MetricsAggregator()
        from evaluation.schemas.validation import ValidationResult
        from evaluation.datasets.golden_dataset import GoldenCase

        result = ValidationResult(extraction_status="success", approval_required=False)
        case = GoldenCase(
            case_id="test-001",
            category="test",
            version="1.0",
            created_at="2026-12-29T00:00:00Z",
            case_description="Test",
            input={},
            expected={"validation": {"extraction_status": "success"}, "approval_decision": {"requires_approval": False}},
            ground_truth={},
            metadata={},
        )
        agg.add_case(result, case)

        summary = agg.get_summary()
        assert summary["total_cases"] == 1
        assert "overall_metrics" in summary
        assert "category_metrics" in summary


class TestEdgeCases:
    def test_zero_cases_handling(self):
        agg = MetricsAggregator()
        summary = agg.get_summary()
        assert summary["total_cases"] == 0
        assert summary["pass_rate"] == 0.0

    def test_all_tp_dimension(self):
        predictions = [True] * 10
        ground_truths = [True] * 10
        dim = MetricsCalculator.calculate_dimension(predictions, ground_truths, "extraction_correctness")
        assert dim.true_positives == 10
        assert dim.false_positives == 0
        assert dim.accuracy == 1.0

    def test_all_fn_dimension(self):
        predictions = [False] * 10
        ground_truths = [True] * 10
        dim = MetricsCalculator.calculate_dimension(predictions, ground_truths, "extraction_correctness")
        assert dim.false_negatives == 10
        assert dim.recall == 0.0
