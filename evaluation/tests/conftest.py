import pytest
from pathlib import Path
from evaluation.datasets import GoldenDataset


@pytest.fixture
def fixtures_dir():
    return str(Path(__file__).parent.parent / "datasets" / "fixtures")


@pytest.fixture
def golden_dataset(fixtures_dir):
    return GoldenDataset.load(fixtures_dir)


@pytest.fixture
def valid_invoice_case(golden_dataset):
    cases = golden_dataset.get_cases_by_category("valid_invoice")
    return cases[0] if cases else None


@pytest.fixture
def missing_field_case(golden_dataset):
    cases = golden_dataset.get_cases_by_category("missing_invalid_fields")
    return cases[0] if cases else None


@pytest.fixture
def duplicate_case(golden_dataset):
    cases = golden_dataset.get_cases_by_category("duplicate_detection")
    return cases[0] if cases else None


@pytest.fixture
def arithmetic_case(golden_dataset):
    cases = golden_dataset.get_cases_by_category("arithmetic_errors")
    return cases[0] if cases else None


@pytest.fixture
def policy_case(golden_dataset):
    cases = golden_dataset.get_cases_by_category("supplier_policy_violations")
    return cases[0] if cases else None


@pytest.fixture
def suspicious_case(golden_dataset):
    cases = golden_dataset.get_cases_by_category("suspicious_cases")
    return cases[0] if cases else None


@pytest.fixture
def edge_case(golden_dataset):
    cases = golden_dataset.get_cases_by_category("edge_cases")
    return cases[0] if cases else None
