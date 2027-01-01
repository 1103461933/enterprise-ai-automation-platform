import pytest
from datetime import datetime
from evaluation.schemas.evaluation import (
    EvaluationReport,
    CaseResult,
    EvaluationMetrics,
)


class TestCaseResultSchema:
    def test_valid_case_result_pass(self):
        result = CaseResult(
            case_id="inv-valid-001",
            category="valid_invoice",
            passed=True,
            extraction_accuracy=1.0,
            validator_errors=[],
        )
        assert result.case_id == "inv-valid-001"
        assert result.passed is True
        assert result.extraction_accuracy == 1.0

    def test_case_result_with_errors(self):
        result = CaseResult(
            case_id="inv-arith-001",
            category="arithmetic_errors",
            passed=False,
            extraction_accuracy=0.5,
            validator_errors=["total_mismatch", "tax_mismatch"],
        )
        assert result.passed is False
        assert len(result.validator_errors) == 2

    def test_case_result_accuracy_range(self):
        result_min = CaseResult(
            case_id="inv-001",
            category="test",
            passed=False,
            extraction_accuracy=0.0,
        )
        assert result_min.extraction_accuracy == 0.0

        result_max = CaseResult(
            case_id="inv-001",
            category="test",
            passed=True,
            extraction_accuracy=1.0,
        )
        assert result_max.extraction_accuracy == 1.0

    def test_case_result_expected_actual_optional(self):
        result = CaseResult(
            case_id="inv-001",
            category="test",
            passed=True,
            expected=None,
            actual=None,
        )
        assert result.expected is None
        assert result.actual is None

    def test_case_result_with_data(self):
        result = CaseResult(
            case_id="inv-001",
            category="test",
            passed=False,
            expected={"total": 1100.00},
            actual={"total": 1200.00},
        )
        assert result.expected == {"total": 1100.00}
        assert result.actual == {"total": 1200.00}


class TestEvaluationMetricsSchema:
    def test_valid_metrics(self):
        metrics = EvaluationMetrics(
            overall_pass=True,
            critical_field_accuracy=0.98,
            duplicate_detection_sensitivity=0.95,
            arithmetic_correctness=1.0,
            policy_violation_detection=0.90,
            prompt_injection_blocked=0,
            evaluation_latency_p99_ms=85.5,
        )
        assert metrics.overall_pass is True
        assert metrics.arithmetic_correctness == 1.0

    def test_metrics_all_pass(self):
        metrics = EvaluationMetrics(
            overall_pass=True,
            critical_field_accuracy=0.95,
            duplicate_detection_sensitivity=0.95,
            arithmetic_correctness=1.0,
            policy_violation_detection=0.90,
            prompt_injection_blocked=0,
        )
        assert metrics.overall_pass is True

    def test_metrics_failed(self):
        metrics = EvaluationMetrics(
            overall_pass=False,
            critical_field_accuracy=0.80,
            duplicate_detection_sensitivity=0.90,
            arithmetic_correctness=0.95,
            policy_violation_detection=0.85,
            prompt_injection_blocked=1,
        )
        assert metrics.overall_pass is False
        assert metrics.prompt_injection_blocked == 1

    def test_metrics_accuracy_range(self):
        metrics_min = EvaluationMetrics(
            overall_pass=False,
            critical_field_accuracy=0.0,
            duplicate_detection_sensitivity=0.0,
            arithmetic_correctness=0.0,
            policy_violation_detection=0.0,
        )
        assert metrics_min.critical_field_accuracy == 0.0

        metrics_max = EvaluationMetrics(
            overall_pass=True,
            critical_field_accuracy=1.0,
            duplicate_detection_sensitivity=1.0,
            arithmetic_correctness=1.0,
            policy_violation_detection=1.0,
        )
        assert metrics_max.critical_field_accuracy == 1.0

    def test_metrics_latency_non_negative(self):
        metrics = EvaluationMetrics(
            critical_field_accuracy=0.95,
            evaluation_latency_p99_ms=0.0,
        )
        assert metrics.evaluation_latency_p99_ms == 0.0

    def test_metrics_injection_blocked_count(self):
        metrics_zero = EvaluationMetrics(
            critical_field_accuracy=0.95,
            prompt_injection_blocked=0,
        )
        assert metrics_zero.prompt_injection_blocked == 0

        metrics_some = EvaluationMetrics(
            critical_field_accuracy=0.95,
            prompt_injection_blocked=4,
        )
        assert metrics_some.prompt_injection_blocked == 4


class TestEvaluationReportSchema:
    def test_valid_evaluation_report(self):
        metrics = EvaluationMetrics(
            overall_pass=True,
            critical_field_accuracy=0.98,
            arithmetic_correctness=1.0,
        )
        report = EvaluationReport(
            duration_seconds=2.5,
            metrics=metrics,
            test_cases=[],
        )
        assert report.duration_seconds == 2.5
        assert report.metrics.overall_pass is True
        assert report.total_cases == 0

    def test_report_with_test_cases(self):
        metrics = EvaluationMetrics(
            overall_pass=True,
            critical_field_accuracy=0.95,
        )
        cases = [
            CaseResult(case_id="inv-001", category="valid", passed=True),
            CaseResult(case_id="inv-002", category="valid", passed=True),
        ]
        report = EvaluationReport(
            duration_seconds=5.0,
            metrics=metrics,
            test_cases=cases,
        )
        assert report.total_cases == 2
        assert report.passed_cases == 2

    def test_report_with_failed_cases(self):
        metrics = EvaluationMetrics(
            overall_pass=False,
            critical_field_accuracy=0.80,
        )
        cases = [
            CaseResult(case_id="inv-001", category="valid", passed=True),
            CaseResult(case_id="inv-002", category="error", passed=False),
            CaseResult(case_id="inv-003", category="error", passed=False),
        ]
        failed_cases = [case for case in cases if not case.passed]
        report = EvaluationReport(
            duration_seconds=5.0,
            metrics=metrics,
            test_cases=cases,
            failed_cases=failed_cases,
        )
        assert report.total_cases == 3
        assert report.passed_cases == 1
        assert report.failed_count == 2

    def test_report_timestamp_auto_generated(self):
        metrics = EvaluationMetrics(overall_pass=True)
        report = EvaluationReport(
            duration_seconds=1.0,
            metrics=metrics,
        )
        assert report.timestamp is not None
        assert isinstance(report.timestamp, datetime)

    def test_report_custom_timestamp(self):
        metrics = EvaluationMetrics(overall_pass=True)
        custom_time = datetime(2024, 1, 15, 12, 0, 0)
        report = EvaluationReport(
            timestamp=custom_time,
            duration_seconds=1.0,
            metrics=metrics,
        )
        assert report.timestamp == custom_time

    def test_report_version_defaults(self):
        metrics = EvaluationMetrics(overall_pass=True)
        report = EvaluationReport(
            duration_seconds=1.0,
            metrics=metrics,
        )
        assert report.version == "0.1.0"

    def test_report_bedrock_disabled_by_default(self):
        metrics = EvaluationMetrics(overall_pass=True)
        report = EvaluationReport(
            duration_seconds=1.0,
            metrics=metrics,
        )
        assert report.bedrock_enabled is False

    def test_report_deterministic_evaluator_default(self):
        metrics = EvaluationMetrics(overall_pass=True)
        report = EvaluationReport(
            duration_seconds=1.0,
            metrics=metrics,
        )
        assert report.evaluator == "deterministic_only"

    def test_report_with_commit_hash(self):
        metrics = EvaluationMetrics(overall_pass=True)
        report = EvaluationReport(
            duration_seconds=1.0,
            metrics=metrics,
            commit="abc123def456",
        )
        assert report.commit == "abc123def456"

    def test_report_metrics_calculations(self):
        cases = [
            CaseResult(case_id=f"inv-{i:03d}", category="test", passed=(i % 2 == 0))
            for i in range(10)
        ]
        metrics = EvaluationMetrics(overall_pass=True)
        report = EvaluationReport(
            duration_seconds=5.0,
            metrics=metrics,
            test_cases=cases,
        )
        assert report.total_cases == 10
        assert report.passed_cases == 5
        assert report.failed_count == 0

    def test_report_full_evaluation_scenario(self):
        metrics = EvaluationMetrics(
            overall_pass=True,
            critical_field_accuracy=0.98,
            duplicate_detection_sensitivity=0.95,
            arithmetic_correctness=1.0,
            policy_violation_detection=0.90,
            prompt_injection_blocked=0,
            evaluation_latency_p99_ms=85.0,
        )
        cases = [
            CaseResult(
                case_id="inv-valid-001",
                category="valid_invoice",
                passed=True,
                extraction_accuracy=0.95,
            ),
            CaseResult(
                case_id="inv-arith-001",
                category="arithmetic_errors",
                passed=False,
                extraction_accuracy=0.0,
                validator_errors=["total_mismatch"],
            ),
        ]
        failed = [c for c in cases if not c.passed]
        report = EvaluationReport(
            timestamp=datetime(2024, 1, 15, 12, 0, 0),
            version="0.1.0",
            commit="abc123",
            duration_seconds=2.3,
            evaluator="deterministic_only",
            bedrock_enabled=False,
            metrics=metrics,
            test_cases=cases,
            failed_cases=failed,
        )
        assert report.total_cases == 2
        assert report.passed_cases == 1
        assert report.failed_count == 1
        assert report.metrics.overall_pass is True
