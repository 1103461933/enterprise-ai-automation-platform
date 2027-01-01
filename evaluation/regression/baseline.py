import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, Optional


class _MetricEncoder(json.JSONEncoder):
    def default(self, obj):
        if hasattr(obj, "model_dump"):
            return obj.model_dump()
        elif hasattr(obj, "__dict__"):
            return obj.__dict__
        return super().default(obj)


class BaselineManager:
    def __init__(self, baseline_dir: str = "evaluation/regression"):
        self.baseline_dir = Path(baseline_dir)
        self.baseline_dir.mkdir(parents=True, exist_ok=True)

    def save_baseline(
        self,
        metrics: Dict[str, Any],
        baseline_name: str = "baseline.json",
        version: str = "1.0",
        dataset_version: str = "golden_dataset_phase_1a",
        evaluator_version: str = "0.1.0",
        commit_hash: Optional[str] = None,
        limitations: list = None,
    ) -> Path:
        baseline_data = {
            "baseline_version": version,
            "dataset_version": dataset_version,
            "evaluator_version": evaluator_version,
            "evaluation_timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "commit_hash": commit_hash,
            "metrics": metrics,
            "limitations": limitations or [],
        }

        baseline_path = self.baseline_dir / baseline_name
        with open(baseline_path, "w") as f:
            json.dump(baseline_data, f, indent=2, cls=_MetricEncoder)

        return baseline_path

    def load_baseline(self, baseline_name: str = "baseline.json") -> Dict[str, Any]:
        baseline_path = self.baseline_dir / baseline_name
        if not baseline_path.exists():
            raise FileNotFoundError(f"Baseline not found: {baseline_path}")

        with open(baseline_path, "r") as f:
            return json.load(f)

    def baseline_exists(self, baseline_name: str = "baseline.json") -> bool:
        return (self.baseline_dir / baseline_name).exists()
