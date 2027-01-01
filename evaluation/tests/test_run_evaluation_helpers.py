from evaluation.run_evaluation import _convert_metrics_to_dict


class ModelObject:
    def model_dump(self):
        return {"accuracy": 0.98, "precision": 0.95}


class CustomObject:
    def __init__(self):
        self.accuracy = 0.97
        self.precision = 0.94


def test_convert_model_dump_object():
    result = _convert_metrics_to_dict(ModelObject())

    assert result == {"accuracy": 0.98, "precision": 0.95}


def test_convert_non_dict_without_model_dump():
    result = _convert_metrics_to_dict("not-a-dictionary")

    assert result == "not-a-dictionary"


def test_convert_nested_dictionary():
    data = {
        "overall_metrics": {
            "extraction": {
                "accuracy": 0.98
            }
        }
    }

    result = _convert_metrics_to_dict(data)

    assert result == data


def test_convert_object_with_dict():
    data = {
        "extraction": CustomObject()
    }

    result = _convert_metrics_to_dict(data)

    assert result["extraction"] == {
        "accuracy": 0.97,
        "precision": 0.94
    }


def test_convert_primitive_values():
    data = {
        "total_cases": 40,
        "pass_rate": 0.95,
        "enabled": True,
        "items": [1, 2, 3]
    }

    result = _convert_metrics_to_dict(data)

    assert result == data


import evaluation.run_evaluation as evaluation_module


class FakeCase:
    case_id = "test-001"
    expected = {"extraction": {}}


class FakeDimension:
    accuracy = 0.98


class FakeEvaluator:
    def __init__(self, config):
        pass

    def evaluate(self, invoice, existing_invoices):
        return {"passed": True}


class FakeAggregator:
    def __init__(self):
        pass

    def add_case(self, result, case):
        pass

    def get_summary(self):
        return {
            "total_cases": 1,
            "pass_rate": 1.0,
            "overall_metrics": {
                "extraction_correctness": FakeDimension(),
                "validation_correctness": {"accuracy": 0.95},
            },
            "category_metrics": {},
        }


class FakeInvoice:
    def __init__(self, **kwargs):
        pass


class FakeBaselineManager:
    def __init__(self, path):
        pass

    def baseline_exists(self, name):
        return False

    def save_baseline(self, **kwargs):
        pass


def configure_evaluation_mocks(monkeypatch):
    monkeypatch.setattr(
        evaluation_module.GoldenDataset,
        "load",
        lambda path: [FakeCase()],
    )
    monkeypatch.setattr(
        evaluation_module,
        "DeterministicEvaluator",
        FakeEvaluator,
    )
    monkeypatch.setattr(
        evaluation_module,
        "MetricsAggregator",
        FakeAggregator,
    )
    monkeypatch.setattr(
        evaluation_module,
        "BaselineManager",
        FakeBaselineManager,
    )
    monkeypatch.setattr(
        "evaluation.schemas.invoice.InvoiceExtraction",
        FakeInvoice,
    )


def test_run_evaluation_without_baseline(monkeypatch):
    configure_evaluation_mocks(monkeypatch)

    report, regression, summary = evaluation_module.run_evaluation(
        create_baseline=False
    )

    assert report is not None
    assert regression is None
    assert summary["total_cases"] == 1


def test_run_evaluation_creates_baseline(monkeypatch):
    configure_evaluation_mocks(monkeypatch)

    report, regression, summary = evaluation_module.run_evaluation(
        create_baseline=True,
        baseline_name="test.json",
    )

    assert report is not None
    assert regression is None
    assert summary["pass_rate"] == 1.0


def test_run_evaluation_handles_invoice_exception(monkeypatch):
    configure_evaluation_mocks(monkeypatch)

    class InvalidInvoice:
        def __init__(self, **kwargs):
            raise ValueError("Invalid invoice")

    monkeypatch.setattr(
        "evaluation.schemas.invoice.InvoiceExtraction",
        InvalidInvoice,
    )

    report, regression, summary = evaluation_module.run_evaluation()

    assert report is not None
    assert summary["total_cases"] == 1

def test_run_evaluation_handles_missing_metric_dimensions(monkeypatch):
    configure_evaluation_mocks(monkeypatch)

    class EmptyMetricsAggregator(FakeAggregator):
        def get_summary(self):
            return {
                "total_cases": 1,
                "pass_rate": 1.0,
                "overall_metrics": {},
                "category_metrics": {},
            }

    monkeypatch.setattr(
        evaluation_module,
        "MetricsAggregator",
        EmptyMetricsAggregator,
    )

    report, regression, summary = evaluation_module.run_evaluation()

    assert report.metrics.critical_field_accuracy == 0.0
    assert report.metrics.arithmetic_correctness == 0.0
    assert regression is None
    assert summary["overall_metrics"] == {}


def test_run_evaluation_main_block(monkeypatch, capsys):
    import runpy
    import sys

    configure_evaluation_mocks(monkeypatch)

    module_name = "evaluation.run_evaluation"
    cached_module = sys.modules.pop(module_name, None)

    try:
        runpy.run_module(module_name, run_name="__main__")
    finally:
        if cached_module is not None:
            sys.modules[module_name] = cached_module

    captured = capsys.readouterr()

    assert "Evaluation complete: 0 cases, 0.0% pass rate" in captured.out



