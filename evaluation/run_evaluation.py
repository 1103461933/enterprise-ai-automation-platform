import time
from datetime import datetime
from evaluation.datasets import GoldenDataset
from evaluation.evaluators.deterministic import DeterministicEvaluator, PolicyConfig
from evaluation.metrics.aggregator import MetricsAggregator
from evaluation.regression.baseline import BaselineManager
from evaluation.regression.comparator import RegressionComparator, RegressionConfig
from evaluation.schemas.evaluation import EvaluationReport, EvaluationMetrics


def _convert_metrics_to_dict(metrics):
    """Convert MetricDimension objects to serializable dicts recursively."""
    if hasattr(metrics, "model_dump"):
        return metrics.model_dump()
    if not isinstance(metrics, dict):
        return metrics
    result = {}
    for key, value in metrics.items():
        if isinstance(value, dict):
            result[key] = _convert_metrics_to_dict(value)
        elif hasattr(value, "model_dump"):
            result[key] = value.model_dump()
        elif hasattr(value, "__dict__"):
            result[key] = value.__dict__
        else:
            result[key] = value
    return result


def run_evaluation(
    dataset_path: str = "evaluation/datasets/fixtures",
    baseline_path: str = "evaluation/regression",
    create_baseline: bool = False,
    baseline_name: str = "baseline.json",
) -> tuple:
    """
    Run full evaluation on golden dataset.

    Returns: (evaluation_report, regression_report)
    """
    start_time = time.time()

    # 1. Load dataset
    dataset = GoldenDataset.load(dataset_path)
    policy_config = PolicyConfig.default()
    evaluator = DeterministicEvaluator(policy_config)
    aggregator = MetricsAggregator()

    # 2. Run evaluator on each case
    for case in dataset:
        extraction = case.expected.get("extraction", {})
        try:
            from evaluation.schemas.invoice import InvoiceExtraction

            invoice = InvoiceExtraction(**extraction)
            validation_result = evaluator.evaluate(invoice, existing_invoices=[])
            aggregator.add_case(validation_result, case)
        except Exception as e:
            print(f"Error evaluating case {case.case_id}: {e}")

    # 3. Calculate metrics
    summary = aggregator.get_summary()
    duration_seconds = time.time() - start_time

    # 4. Create evaluation report
    overall_metrics_dict = summary["overall_metrics"]

    # Extract accuracy from MetricDimension objects
    extraction_accuracy = 0.0
    if "extraction_correctness" in overall_metrics_dict:
        dim = overall_metrics_dict["extraction_correctness"]
        extraction_accuracy = dim.accuracy if hasattr(dim, "accuracy") else dim.get("accuracy", 0.0)

    validation_accuracy = 0.0
    if "validation_correctness" in overall_metrics_dict:
        dim = overall_metrics_dict["validation_correctness"]
        validation_accuracy = dim.accuracy if hasattr(dim, "accuracy") else dim.get("accuracy", 0.0)

    metrics = EvaluationMetrics(
        overall_pass=summary["pass_rate"] >= 0.95,
        critical_field_accuracy=extraction_accuracy,
        duplicate_detection_sensitivity=0.0,
        arithmetic_correctness=validation_accuracy,
        policy_violation_detection=0.0,
        evaluation_latency_p99_ms=duration_seconds * 1000,
    )

    report = EvaluationReport(
        duration_seconds=duration_seconds,
        metrics=metrics,
        test_cases=[],
        failed_cases=[],
    )

    # 5. Handle baselines and regression
    baseline_mgr = BaselineManager(baseline_path)
    regression_report = None

    if create_baseline:
        baseline_mgr.save_baseline(
            metrics=summary,
            baseline_name=baseline_name,
            evaluator_version="0.1.0",
            limitations=[
                "Classification correctness: LLM-as-Judge deferred to Phase 1D",
                "Field extraction accuracy: Agent implementation deferred to Phase 2",
                "Duplicate detection: 4-case sample; expand to 100+ cases in Phase 2",
            ],
        )
        print(f"Baseline saved to {baseline_path}/{baseline_name}")
    elif baseline_mgr.baseline_exists(baseline_name):
        baseline_data = baseline_mgr.load_baseline(baseline_name)
        baseline_metrics = baseline_data.get("metrics", {})

        # Convert summary metrics to comparable format
        summary_metrics = _convert_metrics_to_dict(summary)

        comparator = RegressionComparator(RegressionConfig())
        regression_report = comparator.compare(baseline_metrics, summary_metrics)

    return report, regression_report, summary


if __name__ == "__main__":
    report, regression_report, summary = run_evaluation(create_baseline=True)
    print(f"Evaluation complete: {summary['total_cases']} cases, {summary['pass_rate']:.1%} pass rate")
    if regression_report:
        print(regression_report.get("overall_status", "UNKNOWN"))
