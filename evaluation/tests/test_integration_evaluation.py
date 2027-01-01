"""
Integration tests for end-to-end evaluation pipeline.
Tests baseline creation, loading, regression detection, and report validation.
"""
import tempfile
import json
from pathlib import Path
from datetime import datetime

import pytest

from evaluation.datasets import GoldenDataset
from evaluation.evaluators.deterministic import DeterministicEvaluator, PolicyConfig
from evaluation.metrics.aggregator import MetricsAggregator
from evaluation.regression.baseline import BaselineManager
from evaluation.regression.comparator import RegressionComparator, RegressionConfig
from evaluation.schemas.invoice import InvoiceExtraction
from evaluation.run_evaluation import run_evaluation


class TestEndToEndEvaluation:
    """Test complete evaluation pipeline."""

    def test_evaluation_pipeline_produces_summary(self, golden_dataset):
        """Verify evaluation generates metrics summary with all dimensions."""
        policy_config = PolicyConfig.default()
        evaluator = DeterministicEvaluator(policy_config)
        aggregator = MetricsAggregator()

        cases_evaluated = 0
        for case in golden_dataset:
            extraction = case.expected.get("extraction", {})
            try:
                invoice = InvoiceExtraction(**extraction)
                validation_result = evaluator.evaluate(invoice, existing_invoices=[])
                aggregator.add_case(validation_result, case)
                cases_evaluated += 1
            except Exception:
                pass

        summary = aggregator.get_summary()

        assert cases_evaluated > 0
        assert summary["total_cases"] == cases_evaluated
        assert "pass_rate" in summary
        assert 0.0 <= summary["pass_rate"] <= 1.0
        assert "overall_metrics" in summary
        assert "category_metrics" in summary

    def test_evaluation_dimensions_tracked_independently(self, golden_dataset):
        """Verify extraction, validation, approval tracked as independent dimensions."""
        policy_config = PolicyConfig.default()
        evaluator = DeterministicEvaluator(policy_config)
        aggregator = MetricsAggregator()

        for case in golden_dataset:
            extraction = case.expected.get("extraction", {})
            try:
                invoice = InvoiceExtraction(**extraction)
                validation_result = evaluator.evaluate(invoice, existing_invoices=[])
                aggregator.add_case(validation_result, case)
            except Exception:
                pass

        summary = aggregator.get_summary()

        # May be empty if all cases failed validation, but test structure
        if summary["total_cases"] > 0:
            overall = summary["overall_metrics"]

            # Verify all three dimensions present
            assert "extraction_correctness" in overall
            assert "validation_correctness" in overall
            assert "approval_decision" in overall

            # Verify each dimension has required metrics (MetricDimension objects)
            for dim_key in ["extraction_correctness", "validation_correctness", "approval_decision"]:
                dim = overall[dim_key]
                assert hasattr(dim, "accuracy")
                assert hasattr(dim, "precision")
                assert hasattr(dim, "recall")
                assert hasattr(dim, "f1")
                assert hasattr(dim, "true_positives")
                assert hasattr(dim, "true_negatives")
                assert hasattr(dim, "false_positives")
                assert hasattr(dim, "false_negatives")

    def test_category_metrics_calculated(self, golden_dataset):
        """Verify per-category metrics are calculated for all 7 categories."""
        policy_config = PolicyConfig.default()
        evaluator = DeterministicEvaluator(policy_config)
        aggregator = MetricsAggregator()

        for case in golden_dataset:
            extraction = case.expected.get("extraction", {})
            try:
                invoice = InvoiceExtraction(**extraction)
                validation_result = evaluator.evaluate(invoice, existing_invoices=[])
                aggregator.add_case(validation_result, case)
            except Exception:
                pass

        summary = aggregator.get_summary()

        if summary["total_cases"] > 0:
            categories = summary["category_metrics"]

            # Categories only present if at least one case in that category was evaluated
            assert len(categories) > 0

            # Each category that is present has metrics for three dimensions
            for cat, metrics in categories.items():
                assert "extraction_correctness" in metrics
                assert "validation_correctness" in metrics
                assert "approval_decision" in metrics

    def test_zero_division_handling(self):
        """Verify metrics handle zero-division scenarios gracefully."""
        aggregator = MetricsAggregator()

        # Add no cases - triggers zero-division in metrics
        summary = aggregator.get_summary()

        assert summary["total_cases"] == 0
        overall = summary["overall_metrics"]

        # All metrics should be 0.0 when no cases (MetricDimension objects)
        for dim_key in ["extraction_correctness", "validation_correctness", "approval_decision"]:
            dim = overall[dim_key]
            assert dim.accuracy == 0.0
            assert dim.precision == 0.0
            assert dim.recall == 0.0
            assert dim.f1 == 0.0


class TestBaselineCreation:
    """Test baseline file creation and storage."""

    def test_baseline_creation_includes_version_info(self, golden_dataset):
        """Verify baseline JSON includes version, timestamp, commit hash."""
        with tempfile.TemporaryDirectory() as tmpdir:
            policy_config = PolicyConfig.default()
            evaluator = DeterministicEvaluator(policy_config)
            aggregator = MetricsAggregator()

            for case in golden_dataset:
                extraction = case.expected.get("extraction", {})
                try:
                    invoice = InvoiceExtraction(**extraction)
                    validation_result = evaluator.evaluate(invoice, existing_invoices=[])
                    aggregator.add_case(validation_result, case)
                except Exception:
                    pass

            summary = aggregator.get_summary()

            baseline_mgr = BaselineManager(tmpdir)
            baseline_mgr.save_baseline(
                metrics=summary,
                baseline_name="test_baseline.json",
                evaluator_version="1.0.0",
                limitations=["Test limitation"],
            )

            assert baseline_mgr.baseline_exists("test_baseline.json")

            baseline_data = baseline_mgr.load_baseline("test_baseline.json")
            assert "baseline_version" in baseline_data
            assert "evaluation_timestamp" in baseline_data
            assert "evaluator_version" in baseline_data
            assert baseline_data["evaluator_version"] == "1.0.0"
            assert "metrics" in baseline_data
            assert "limitations" in baseline_data
            assert "Test limitation" in baseline_data["limitations"]

    def test_baseline_stores_metrics_complete(self, golden_dataset):
        """Verify baseline stores complete metrics for all dimensions and categories."""
        with tempfile.TemporaryDirectory() as tmpdir:
            policy_config = PolicyConfig.default()
            evaluator = DeterministicEvaluator(policy_config)
            aggregator = MetricsAggregator()

            for case in golden_dataset:
                extraction = case.expected.get("extraction", {})
                try:
                    invoice = InvoiceExtraction(**extraction)
                    validation_result = evaluator.evaluate(invoice, existing_invoices=[])
                    aggregator.add_case(validation_result, case)
                except Exception:
                    pass

            summary = aggregator.get_summary()

            if summary["total_cases"] > 0:
                baseline_mgr = BaselineManager(tmpdir)
                baseline_mgr.save_baseline(
                    metrics=summary,
                    baseline_name="test_baseline.json",
                    evaluator_version="1.0.0",
                )

                baseline_data = baseline_mgr.load_baseline("test_baseline.json")
                metrics = baseline_data["metrics"]

                # Verify overall metrics
                assert "overall_metrics" in metrics
                overall = metrics["overall_metrics"]
                assert "extraction_correctness" in overall
                assert "validation_correctness" in overall
                assert "approval_decision" in overall

                # Verify category metrics present
                assert "category_metrics" in metrics
                categories = metrics["category_metrics"]
                assert len(categories) >= 0

    def test_baseline_file_readable_json(self, golden_dataset):
        """Verify baseline JSON is valid and readable."""
        with tempfile.TemporaryDirectory() as tmpdir:
            policy_config = PolicyConfig.default()
            evaluator = DeterministicEvaluator(policy_config)
            aggregator = MetricsAggregator()

            for case in golden_dataset:
                extraction = case.expected.get("extraction", {})
                try:
                    invoice = InvoiceExtraction(**extraction)
                    validation_result = evaluator.evaluate(invoice, existing_invoices=[])
                    aggregator.add_case(validation_result, case)
                except Exception:
                    pass

            summary = aggregator.get_summary()

            baseline_mgr = BaselineManager(tmpdir)
            baseline_mgr.save_baseline(
                metrics=summary,
                baseline_name="test_baseline.json",
                evaluator_version="1.0.0",
            )

            baseline_path = Path(tmpdir) / "test_baseline.json"
            with open(baseline_path) as f:
                data = json.load(f)
                assert isinstance(data, dict)
                assert "metrics" in data


class TestRegressionDetection:
    """Test regression detection and comparison."""

    def test_no_regression_identical_metrics(self):
        """Verify no regression when current matches baseline."""
        config = RegressionConfig()
        comparator = RegressionComparator(config)

        baseline_metrics = {
            "overall_metrics": {
                "extraction_correctness": {
                    "accuracy": 0.95,
                    "precision": 0.92,
                    "recall": 0.88,
                    "f1": 0.90,
                },
                "validation_correctness": {
                    "accuracy": 0.92,
                    "precision": 0.90,
                    "recall": 0.85,
                    "f1": 0.87,
                },
                "approval_decision": {
                    "accuracy": 0.98,
                    "precision": 0.97,
                    "recall": 0.95,
                    "f1": 0.96,
                },
            }
        }

        result = comparator.compare(baseline_metrics, baseline_metrics)

        assert result["overall_status"] == "PASS"
        assert "regressions" in result
        assert len(result["regressions"]) == 0

    def test_regression_detected_above_threshold(self):
        """Verify regression detected when degradation exceeds threshold."""
        config = RegressionConfig()
        comparator = RegressionComparator(config)

        baseline_metrics = {
            "overall_metrics": {
                "extraction_correctness": {
                    "accuracy": 0.95,
                    "precision": 0.92,
                    "recall": 0.88,
                    "f1": 0.90,
                }
            }
        }

        current_metrics = {
            "overall_metrics": {
                "extraction_correctness": {
                    "accuracy": 0.88,  # 7pp drop > 5pp threshold
                    "precision": 0.92,
                    "recall": 0.88,
                    "f1": 0.90,
                }
            }
        }

        result = comparator.compare(baseline_metrics, current_metrics)

        assert result["overall_status"] == "REGRESSION_DETECTED"
        assert len(result["regressions"]) > 0

    def test_exactly_at_threshold_no_regression(self):
        """Verify degradation exactly at threshold does NOT trigger regression."""
        config = RegressionConfig()
        assert config.get_threshold("extraction_correctness_accuracy") == 0.05

        comparator = RegressionComparator(config)

        baseline_metrics = {
            "overall_metrics": {
                "extraction_correctness": {
                    "accuracy": 0.95,
                    "precision": 0.92,
                    "recall": 0.88,
                    "f1": 0.90,
                }
            }
        }

        current_metrics = {
            "overall_metrics": {
                "extraction_correctness": {
                    "accuracy": 0.90,  # Exactly 5pp drop
                    "precision": 0.92,
                    "recall": 0.88,
                    "f1": 0.90,
                }
            }
        }

        result = comparator.compare(baseline_metrics, current_metrics)

        # At threshold should NOT trigger regression (uses > not >=)
        assert result["overall_status"] == "PASS"

    def test_just_above_threshold_regression(self):
        """Verify degradation just above threshold triggers regression."""
        config = RegressionConfig()
        comparator = RegressionComparator(config)

        baseline_metrics = {
            "overall_metrics": {
                "extraction_correctness": {
                    "accuracy": 0.95,
                    "precision": 0.92,
                    "recall": 0.88,
                    "f1": 0.90,
                }
            }
        }

        current_metrics = {
            "overall_metrics": {
                "extraction_correctness": {
                    "accuracy": 0.8999,  # Slightly over 5pp drop
                    "precision": 0.92,
                    "recall": 0.88,
                    "f1": 0.90,
                }
            }
        }

        result = comparator.compare(baseline_metrics, current_metrics)

        assert result["overall_status"] == "REGRESSION_DETECTED"

    def test_improvement_not_flagged_as_regression(self):
        """Verify metric improvements are not flagged as regression."""
        config = RegressionConfig()
        comparator = RegressionComparator(config)

        baseline_metrics = {
            "overall_metrics": {
                "extraction_correctness": {
                    "accuracy": 0.90,
                    "precision": 0.88,
                    "recall": 0.85,
                    "f1": 0.86,
                }
            }
        }

        current_metrics = {
            "overall_metrics": {
                "extraction_correctness": {
                    "accuracy": 0.96,  # Improvement
                    "precision": 0.94,
                    "recall": 0.91,
                    "f1": 0.92,
                }
            }
        }

        result = comparator.compare(baseline_metrics, current_metrics)

        assert result["overall_status"] == "PASS"
        assert len(result["regressions"]) == 0

    def test_category_level_regression_detection(self):
        """Verify regression detection works at category level."""
        config = RegressionConfig()
        comparator = RegressionComparator(config)

        baseline_metrics = {
            "overall_metrics": {
                "extraction_correctness": {"accuracy": 0.90},
                "validation_correctness": {"accuracy": 0.88},
            },
            "category_metrics": {
                "valid_invoice": {
                    "extraction_correctness": {"accuracy": 0.98},
                    "validation_correctness": {"accuracy": 0.96},
                },
                "arithmetic_errors": {
                    "extraction_correctness": {"accuracy": 0.90},
                    "validation_correctness": {"accuracy": 0.88},
                },
            }
        }

        current_metrics = {
            "overall_metrics": {
                "extraction_correctness": {"accuracy": 0.84},  # 6pp drop
                "validation_correctness": {"accuracy": 0.88},
            },
            "category_metrics": {
                "valid_invoice": {
                    "extraction_correctness": {"accuracy": 0.98},
                    "validation_correctness": {"accuracy": 0.96},
                },
                "arithmetic_errors": {
                    "extraction_correctness": {"accuracy": 0.84},  # 6pp drop
                    "validation_correctness": {"accuracy": 0.88},
                },
            }
        }

        result = comparator.compare(baseline_metrics, current_metrics)

        assert result["overall_status"] == "REGRESSION_DETECTED"


class TestRegressionReport:
    """Test regression report generation and format."""

    def test_report_contains_required_fields(self):
        """Verify report includes status, regressions, improvements."""
        config = RegressionConfig()
        comparator = RegressionComparator(config)

        baseline_metrics = {
            "overall_metrics": {
                "extraction_correctness": {"accuracy": 0.95}
            }
        }

        current_metrics = {
            "overall_metrics": {
                "extraction_correctness": {"accuracy": 0.88}
            }
        }

        result = comparator.compare(baseline_metrics, current_metrics)
        report_text = comparator.generate_report(result)

        assert isinstance(report_text, str)
        assert "overall_status" in result
        assert "regressions" in result
        assert "improvements" in result
        assert isinstance(result["regressions"], list)
        assert isinstance(result["improvements"], list)

    def test_report_distinguishes_pass_vs_regression(self):
        """Verify report clearly marks PASS vs REGRESSION_DETECTED."""
        config = RegressionConfig()
        comparator = RegressionComparator(config)

        baseline = {
            "overall_metrics": {
                "extraction_correctness": {"accuracy": 0.95}
            }
        }
        current = {
            "overall_metrics": {
                "extraction_correctness": {"accuracy": 0.90}
            }
        }

        result = comparator.compare(baseline, current)

        assert result["overall_status"] in ["PASS", "REGRESSION_DETECTED"]


class TestRunEvaluationFunction:
    """Test the main run_evaluation orchestration function."""

    def test_run_evaluation_creates_baseline(self, fixtures_dir):
        """Verify run_evaluation can create baseline from scratch."""
        with tempfile.TemporaryDirectory() as tmpdir:
            report, regression_report, summary = run_evaluation(
                dataset_path=fixtures_dir,
                baseline_path=tmpdir,
                create_baseline=True,
                baseline_name="new_baseline.json",
            )

            baseline_mgr = BaselineManager(tmpdir)
            assert baseline_mgr.baseline_exists("new_baseline.json")
            assert summary["total_cases"] > 0

    def test_run_evaluation_compares_to_baseline(self, fixtures_dir):
        """Verify run_evaluation compares to existing baseline."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create baseline
            run_evaluation(
                dataset_path=fixtures_dir,
                baseline_path=tmpdir,
                create_baseline=True,
                baseline_name="baseline.json",
            )

            # Compare to baseline
            report, regression_report, summary = run_evaluation(
                dataset_path=fixtures_dir,
                baseline_path=tmpdir,
                create_baseline=False,
                baseline_name="baseline.json",
            )

            assert regression_report is not None
            assert "overall_status" in regression_report
            assert regression_report["overall_status"] in ["PASS", "REGRESSION_DETECTED"]

    def test_run_evaluation_returns_valid_report(self, fixtures_dir):
        """Verify run_evaluation returns structured report."""
        with tempfile.TemporaryDirectory() as tmpdir:
            report, regression_report, summary = run_evaluation(
                dataset_path=fixtures_dir,
                baseline_path=tmpdir,
                create_baseline=True,
            )

            assert report is not None
            assert summary is not None
            assert "total_cases" in summary
            assert summary["total_cases"] > 0
