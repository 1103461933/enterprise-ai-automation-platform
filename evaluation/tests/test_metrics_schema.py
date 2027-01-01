import pytest

from evaluation.schemas.metrics import AcceptanceGate, Metrics


class TestAcceptanceGate:
    def test_pass_gate(self):
        gate = AcceptanceGate(
            gate_name="critical_field_accuracy",
            threshold=0.95,
            actual=0.98,
            status="PASS",
        )
        assert gate.is_pass is True

    def test_fail_gate(self):
        gate = AcceptanceGate(
            gate_name="critical_field_accuracy",
            threshold=0.95,
            actual=0.80,
            status="FAIL",
        )
        assert gate.is_pass is False


class TestMetrics:
    @pytest.fixture
    def valid_metrics(self):
        return Metrics(
            critical_field_accuracy=0.98,
            duplicate_detection_sensitivity=0.97,
            arithmetic_correctness=1.0,
            policy_violation_detection=0.95,
            prompt_injection_blocked_count=0,
            total_cases=100,
            passed_cases=95,
            failed_cases=5,
        )

    def test_pass_rate(self, valid_metrics):
        assert valid_metrics.pass_rate == 0.95

    def test_all_critical_gates_pass(self, valid_metrics):
        assert valid_metrics.all_critical_gates_pass is True

    @pytest.mark.parametrize(
        "field,value",
        [
            ("critical_field_accuracy", 0.90),
            ("duplicate_detection_sensitivity", 0.90),
            ("arithmetic_correctness", 0.99),
            ("policy_violation_detection", 0.89),
            ("prompt_injection_blocked_count", 1),
        ],
    )
    def test_critical_gate_failure(self, valid_metrics, field, value):
        metrics = valid_metrics.model_copy(update={field: value})
        assert metrics.all_critical_gates_pass is False


    def test_pass_rate_with_zero_cases(self):
        metrics = Metrics.model_construct(
            critical_field_accuracy=0.0,
            duplicate_detection_sensitivity=0.0,
            arithmetic_correctness=0.0,
            policy_violation_detection=0.0,
            prompt_injection_blocked_count=0,
            total_cases=0,
            passed_cases=0,
            failed_cases=0,
        )
        assert metrics.pass_rate == 0.0
