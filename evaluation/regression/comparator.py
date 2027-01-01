from typing import Dict, Any, List, Tuple, Optional
from evaluation.regression.config import RegressionConfig


class RegressionComparator:
    def __init__(self, config: Optional[RegressionConfig] = None):
        self.config = config or RegressionConfig()

    def compare(
        self,
        baseline_metrics: Dict[str, Any],
        current_metrics: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Compare current metrics against baseline."""
        regressions = []
        improvements = []

        # Extract top-level metrics for comparison
        baseline_overall = baseline_metrics.get("overall_metrics", {})
        current_overall = current_metrics.get("overall_metrics", {})

        for dimension_name in ["extraction_correctness", "validation_correctness", "approval_decision"]:
            baseline_dim = baseline_overall.get(dimension_name, {})
            current_dim = current_overall.get(dimension_name, {})

            baseline_accuracy = baseline_dim.get("accuracy", 0.0)
            current_accuracy = current_dim.get("accuracy", 0.0)

            degradation = baseline_accuracy - current_accuracy
            threshold = self.config.get_threshold(f"{dimension_name}_accuracy")

            if degradation > threshold:
                regressions.append({
                    "metric": f"{dimension_name}_accuracy",
                    "baseline": round(baseline_accuracy, 4),
                    "current": round(current_accuracy, 4),
                    "degradation": round(degradation, 4),
                    "threshold": threshold,
                    "severity": "high" if degradation > threshold * 2 else "medium",
                })
            elif degradation < -abs(threshold):
                improvements.append({
                    "metric": f"{dimension_name}_accuracy",
                    "baseline": round(baseline_accuracy, 4),
                    "current": round(current_accuracy, 4),
                    "improvement": round(-degradation, 4),
                })

        # Category-level regressions
        baseline_categories = baseline_metrics.get("category_metrics", {})
        current_categories = current_metrics.get("category_metrics", {})

        category_regressions = self._compare_categories(
            baseline_categories,
            current_categories,
        )

        return {
            "is_regression": len(regressions) > 0,
            "regressions": regressions,
            "improvements": improvements,
            "category_regressions": category_regressions,
            "overall_status": "REGRESSION_DETECTED" if len(regressions) > 0 else "PASS",
        }

    def _compare_categories(
        self,
        baseline_categories: Dict[str, Any],
        current_categories: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """Compare metrics across categories."""
        category_regressions = []

        for category in baseline_categories.keys():
            if category not in current_categories:
                continue

            baseline_cat = baseline_categories[category]
            current_cat = current_categories[category]

            for dimension_name in ["extraction_correctness", "validation_correctness", "approval_decision"]:
                baseline_dim = baseline_cat.get(dimension_name, {})
                current_dim = current_cat.get(dimension_name, {})

                baseline_accuracy = baseline_dim.get("accuracy", 0.0)
                current_accuracy = current_dim.get("accuracy", 0.0)

                degradation = baseline_accuracy - current_accuracy
                threshold = self.config.get_threshold(f"{dimension_name}_accuracy")

                if degradation > threshold:
                    category_regressions.append({
                        "category": category,
                        "metric": f"{dimension_name}_accuracy",
                        "baseline": round(baseline_accuracy, 4),
                        "current": round(current_accuracy, 4),
                        "degradation": round(degradation, 4),
                    })

        return category_regressions

    def detect_degradation(
        self,
        baseline_value: float,
        current_value: float,
        metric_name: str,
    ) -> Tuple[bool, float]:
        """Detect if metric has degraded beyond threshold."""
        degradation = baseline_value - current_value
        threshold = self.config.get_threshold(metric_name)
        is_degraded = degradation > threshold
        return is_degraded, degradation

    def generate_report(
        self,
        comparison_result: Dict[str, Any],
    ) -> str:
        """Generate human-readable regression report."""
        lines = []
        lines.append("=" * 60)
        lines.append("REGRESSION ANALYSIS REPORT")
        lines.append("=" * 60)

        status = comparison_result.get("overall_status", "UNKNOWN")
        lines.append(f"\nOverall Status: {status}\n")

        regressions = comparison_result.get("regressions", [])
        if regressions:
            lines.append("REGRESSIONS DETECTED:\n")
            for reg in regressions:
                lines.append(f"  • {reg['metric']}")
                lines.append(f"    Baseline: {reg['baseline']:.4f}")
                lines.append(f"    Current:  {reg['current']:.4f}")
                lines.append(f"    Degradation: {reg['degradation']:.4f} (threshold: {reg['threshold']:.4f})")
                lines.append(f"    Severity: {reg['severity']}\n")
        else:
            lines.append("No regressions detected.\n")

        improvements = comparison_result.get("improvements", [])
        if improvements:
            lines.append("IMPROVEMENTS:\n")
            for imp in improvements:
                lines.append(f"  • {imp['metric']}")
                lines.append(f"    Baseline: {imp['baseline']:.4f}")
                lines.append(f"    Current:  {imp['current']:.4f}")
                lines.append(f"    Improvement: {imp['improvement']:.4f}\n")

        category_regressions = comparison_result.get("category_regressions", [])
        if category_regressions:
            lines.append("CATEGORY-LEVEL REGRESSIONS:\n")
            for creg in category_regressions:
                lines.append(f"  • {creg['category']}: {creg['metric']}")
                lines.append(f"    Baseline: {creg['baseline']:.4f}")
                lines.append(f"    Current:  {creg['current']:.4f}\n")

        lines.append("=" * 60)
        return "\n".join(lines)
