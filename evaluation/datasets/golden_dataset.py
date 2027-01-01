import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class GoldenCase(BaseModel):
    case_id: str = Field(...)
    version: str = Field(default="1.0")
    created_at: str = Field(...)
    category: str = Field(...)
    case_description: str = Field(...)
    input: Dict[str, Any] = Field(...)
    expected: Dict[str, Any] = Field(...)
    ground_truth: Dict[str, Any] = Field(...)
    metadata: Dict[str, Any] = Field(...)


class GoldenDataset:
    def __init__(self, cases: List[GoldenCase]):
        self.cases = cases
        self._by_category = self._index_by_category()

    @staticmethod
    def load(fixtures_dir: str) -> "GoldenDataset":
        fixtures_path = Path(fixtures_dir)
        if not fixtures_path.exists():
            raise FileNotFoundError(f"Fixtures directory not found: {fixtures_dir}")

        cases = []
        for jsonl_file in sorted(fixtures_path.glob("*.jsonl")):
            with open(jsonl_file, "r") as f:
                for line_num, line in enumerate(f, 1):
                    if not line.strip():
                        continue
                    try:
                        data = json.loads(line)
                        case = GoldenCase(**data)
                        cases.append(case)
                    except json.JSONDecodeError as e:
                        raise ValueError(
                            f"Invalid JSON in {jsonl_file}:{line_num}: {str(e)}"
                        )
                    except ValueError as e:
                        raise ValueError(
                            f"Invalid case in {jsonl_file}:{line_num}: {str(e)}"
                        )

        return GoldenDataset(cases)

    def _index_by_category(self) -> Dict[str, List[GoldenCase]]:
        index = {}
        for case in self.cases:
            if case.category not in index:
                index[case.category] = []
            index[case.category].append(case)
        return index

    def get_cases_by_category(self, category: str) -> List[GoldenCase]:
        return self._by_category.get(category, [])

    def get_case(self, case_id: str) -> Optional[GoldenCase]:
        for case in self.cases:
            if case.case_id == case_id:
                return case
        return None

    def __len__(self) -> int:
        return len(self.cases)

    def __iter__(self):
        return iter(self.cases)

    def __getitem__(self, index: int) -> GoldenCase:
        return self.cases[index]

    @property
    def categories(self) -> List[str]:
        return sorted(self._by_category.keys())

    @property
    def category_counts(self) -> Dict[str, int]:
        return {cat: len(cases) for cat, cases in self._by_category.items()}
