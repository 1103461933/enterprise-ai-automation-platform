import pytest
import json
import tempfile
from pathlib import Path
from evaluation.regression.baseline import BaselineManager
from evaluation.regression.comparator import RegressionComparator
from evaluation.regression.config import RegressionConfig


class TestRegressionConfig:
    def test_default_thresholds(self):
        config = RegressionConfig()
        assert config.get_threshold("extraction_correctness_accuracy") == 0.05

    def test_set_valid_threshold(self):
        config = RegressionConfig()
        config.set_threshold("extraction_correctness_accuracy", 0.10)
        assert config.get_threshold("extraction_correctness_accuracy") == 0.10

    def test_set_invalid_threshold_too_high(self):
        config = RegressionConfig()
        with pytest.raises(ValueError):
            config.set_threshold("extraction_correctness_accuracy", 1.5)

    def test_set_invalid_threshold_negative(self):
        config = RegressionConfig()
        with pytest.raises(ValueError):
            config.set_threshold("extraction_correctness_accuracy", -0.1)


class TestBaselineManager:
    def test_save_and_load_baseline(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = BaselineManager(tmpdir)

            test_metrics = {
                "overall_metrics": {
                    "extraction_correctness": {"accuracy": 0.98},
                },
                "category_metrics": {},
            }

            mgr.save_baseline(test_metrics, "test_baseline.json")
            loaded = mgr.load_baseline("test_baseline.json")

            assert loaded["metrics"]["overall_metrics"]["extraction_correctness"]["accuracy"] == 0.98

    def test_baseline_exists_true(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = BaselineManager(tmpdir)
            test_metrics = {"overall_metrics": {}}
            mgr.save_baseline(test_metrics, "test_baseline.json")
            assert mgr.baseline_exists("test_baseline.json") is True

    def test_baseline_exists_false(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = BaselineManager(tmpdir)
            assert mgr.baseline_exists("nonexistent.json") is False

    def test_load_nonexistent_baseline(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = BaselineManager(tmpdir)
            with pytest.raises(FileNotFoundError):
                mgr.load_baseline("nonexistent.json")

    def test_baseline_contains_version_info(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            mgr = BaselineManager(tmpdir)
            test_metrics = {"overall_metrics": {}}
            mgr.save_baseline(
                test_metrics,
                "test_baseline.json",
                version="2.0",
                dataset_version="custom_dataset",
            )
            loaded = mgr.load_baseline("test_baseline.json")
            assert loaded["baseline_version"] == "2.0"
            assert loaded["dataset_version"] == "custom_dataset"


class TestRegressionComparator:
    def test_no_regression_exact_match(self):
        config = RegressionConfig()
        comparator = RegressionComparator(config)

        baseline = {
            "overall_metrics": {
                "extraction_correctness": {"accuracy": 0.95},
                "validation_correctness": {"accuracy": 0.95},
                "approval_decision": {"accuracy": 0.95},
            },
            "category_metrics": {},
        }

        current = {
            "overall_metrics": {
                "extraction_correctness": {"accuracy": 0.95},
                "validation_correctness": {"accuracy": 0.95},
                "approval_decision": {"accuracy": 0.95},
            },
            "category_metrics": {},
        }

        result = comparator.compare(baseline, current)
        assert result["is_regression"] is False

    def test_regression_detected_above_threshold(self):
        config = RegressionConfig()
        comparator = RegressionComparator(config)

        baseline = {
            "overall_metrics": {
                "extraction_correctness": {"accuracy": 0.95},
                "validation_correctness": {"accuracy": 0.95},
                "approval_decision": {"accuracy": 0.95},
            },
            "category_metrics": {},
        }

        current = {
            "overall_metrics": {
                "extraction_correctness": {"accuracy": 0.89},
                "validation_correctness": {"accuracy": 0.95},
                "approval_decision": {"accuracy": 0.95},
            },
            "category_metrics": {},
        }

        result = comparator.compare(baseline, current)
        assert result["is_regression"] is True
        assert len(result["regressions"]) > 0

    def test_improvement_detected(self):
        config = RegressionConfig()
        comparator = RegressionComparator(config)

        baseline = {
            "overall_metrics": {
                "extraction_correctness": {"accuracy": 0.90},
                "validation_correctness": {"accuracy": 0.90},
                "approval_decision": {"accuracy": 0.90},
            },
            "category_metrics": {},
        }

        current = {
            "overall_metrics": {
                "extraction_correctness": {"accuracy": 0.98},
                "validation_correctness": {"accuracy": 0.90},
                "approval_decision": {"accuracy": 0.90},
            },
            "category_metrics": {},
        }

        result = comparator.compare(baseline, current)
        assert result["is_regression"] is False
        assert len(result["improvements"]) > 0

    def test_detect_degradation_above_threshold(self):
        config = RegressionConfig()
        comparator = RegressionComparator(config)

        is_degraded, degradation = comparator.detect_degradation(
            baseline_value=0.95,
            current_value=0.89,
            metric_name="extraction_correctness_accuracy"
        )

        assert is_degraded is True
        assert abs(degradation - 0.06) < 1e-9

    def test_detect_degradation_below_threshold(self):
        config = RegressionConfig()
        comparator = RegressionComparator(config)

        is_degraded, degradation = comparator.detect_degradation(
            baseline_value=0.95,
            current_value=0.91,
            metric_name="extraction_correctness_accuracy"
        )

        assert is_degraded is False
        assert abs(degradation - 0.04) < 1e-9

    def test_generate_report_format(self):
        comparator = RegressionComparator()

        comparison_result = {
            "overall_status": "PASS",
            "is_regression": False,
            "regressions": [],
            "improvements": [{"metric": "test", "baseline": 0.90, "current": 0.95, "improvement": 0.05}],
            "category_regressions": [],
        }

        report = comparator.generate_report(comparison_result)
        assert "Overall Status: PASS" in report
        assert "IMPROVEMENTS:" in report

    def test_generate_report_with_regressions(self):
        comparator = RegressionComparator()

        comparison_result = {
            "overall_status": "REGRESSION_DETECTED",
            "is_regression": True,
            "regressions": [
                {"metric": "test", "baseline": 0.95, "current": 0.89, "degradation": 0.06, "threshold": 0.05, "severity": "high"}
            ],
            "improvements": [],
            "category_regressions": [],
        }

        report = comparator.generate_report(comparison_result)
        assert "REGRESSION_DETECTED" in report
        assert "REGRESSIONS DETECTED:" in report


class TestThresholdBoundaries:
    def test_exactly_at_threshold_no_regression(self):
        config = RegressionConfig()
        comparator = RegressionComparator(config)

        baseline = {
            "overall_metrics": {
                "extraction_correctness": {"accuracy": 0.95},
                "validation_correctness": {"accuracy": 0.95},
                "approval_decision": {"accuracy": 0.95},
            },
            "category_metrics": {},
        }

        current = {
            "overall_metrics": {
                "extraction_correctness": {"accuracy": 0.90},
                "validation_correctness": {"accuracy": 0.95},
                "approval_decision": {"accuracy": 0.95},
            },
            "category_metrics": {},
        }

        result = comparator.compare(baseline, current)
        # Degradation is 0.05, threshold is 0.05; at threshold does not trigger regression (> not >=)
        assert result["is_regression"] is False

    def test_just_above_threshold_regression(self):
        config = RegressionConfig()
        comparator = RegressionComparator(config)

        baseline = {
            "overall_metrics": {
                "extraction_correctness": {"accuracy": 0.95},
                "validation_correctness": {"accuracy": 0.95},
                "approval_decision": {"accuracy": 0.95},
            },
            "category_metrics": {},
        }

        current = {
            "overall_metrics": {
                "extraction_correctness": {"accuracy": 0.8999},
                "validation_correctness": {"accuracy": 0.95},
                "approval_decision": {"accuracy": 0.95},
            },
            "category_metrics": {},
        }

        result = comparator.compare(baseline, current)
        assert result["is_regression"] is True


class TestMetricEncoder:
    def test_encode_object_with_model_dump(self):
        class ModelObject:
            def model_dump(self):
                return {"accuracy": 0.98}

        encoded = json.dumps(ModelObject(), cls=__import__(
            "evaluation.regression.baseline",
            fromlist=["_MetricEncoder"]
        )._MetricEncoder)

        assert json.loads(encoded) == {"accuracy": 0.98}

    def test_encode_object_with_dict(self):
        class CustomObject:
            def __init__(self):
                self.accuracy = 0.95

        encoder = __import__(
            "evaluation.regression.baseline",
            fromlist=["_MetricEncoder"]
        )._MetricEncoder

        encoded = json.dumps(CustomObject(), cls=encoder)

        assert json.loads(encoded) == {"accuracy": 0.95}

    def test_encode_unsupported_object(self):
        encoder = __import__(
            "evaluation.regression.baseline",
            fromlist=["_MetricEncoder"]
        )._MetricEncoder

        with pytest.raises(TypeError):
            json.dumps(object(), cls=encoder)


class TestCategoryRegressionCoverage:
    def test_compare_skips_missing_current_category(self):
        comparator = RegressionComparator()

        baseline = {
            "category_metrics": {
                "valid_invoice": {
                    "extraction_correctness": {"accuracy": 0.95}
                }
            }
        }
        current = {"category_metrics": {}}

        result = comparator._compare_categories(
            baseline["category_metrics"],
            current["category_metrics"],
        )

        assert result == []

    def test_compare_detects_category_regression(self):
        comparator = RegressionComparator()

        baseline = {
            "valid_invoice": {
                "extraction_correctness": {"accuracy": 0.95}
            }
        }
        current = {
            "valid_invoice": {
                "extraction_correctness": {"accuracy": 0.80}
            }
        }

        result = comparator._compare_categories(baseline, current)

        assert len(result) == 1
        assert result[0]["category"] == "valid_invoice"
        assert result[0]["metric"] == "extraction_correctness_accuracy"
        assert result[0]["degradation"] == 0.15

    def test_generate_report_with_category_regressions(self):
        comparator = RegressionComparator()

        comparison_result = {
            "overall_status": "PASS",
            "regressions": [],
            "improvements": [],
            "category_regressions": [
                {
                    "category": "valid_invoice",
                    "metric": "extraction_correctness_accuracy",
                    "baseline": 0.95,
                    "current": 0.80,
                    "degradation": 0.15,
                }
            ],
        }

        report = comparator.generate_report(comparison_result)

        assert "CATEGORY-LEVEL REGRESSIONS:" in report
        assert "valid_invoice" in report
        assert "extraction_correctness_accuracy" in report
        assert "0.9500" in report
        assert "0.8000" in report
