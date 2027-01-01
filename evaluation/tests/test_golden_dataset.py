import pytest
from evaluation.datasets import GoldenDataset


class TestGoldenDatasetLoading:
    def test_load_all_fixtures(self, golden_dataset):
        assert golden_dataset is not None
        assert len(golden_dataset) == 40

    def test_all_categories_present(self, golden_dataset):
        expected_categories = {
            "valid_invoice",
            "missing_invalid_fields",
            "duplicate_detection",
            "arithmetic_errors",
            "supplier_policy_violations",
            "suspicious_cases",
            "edge_cases",
        }
        actual_categories = set(golden_dataset.categories)
        assert actual_categories == expected_categories

    def test_category_counts(self, golden_dataset):
        counts = golden_dataset.category_counts
        assert counts["valid_invoice"] == 8
        assert counts["missing_invalid_fields"] == 8
        assert counts["duplicate_detection"] == 4
        assert counts["arithmetic_errors"] == 4
        assert counts["supplier_policy_violations"] == 6
        assert counts["suspicious_cases"] == 4
        assert counts["edge_cases"] == 6
        assert sum(counts.values()) == 40

    def test_get_cases_by_category(self, golden_dataset):
        valid_cases = golden_dataset.get_cases_by_category("valid_invoice")
        assert len(valid_cases) == 8
        for case in valid_cases:
            assert case.category == "valid_invoice"

    def test_get_case_by_id(self, golden_dataset):
        case = golden_dataset.get_case("inv-valid-001")
        assert case is not None
        assert case.case_id == "inv-valid-001"
        assert case.category == "valid_invoice"

    def test_get_nonexistent_case(self, golden_dataset):
        case = golden_dataset.get_case("inv-nonexistent-999")
        assert case is None

    def test_iterate_dataset(self, golden_dataset):
        count = 0
        for case in golden_dataset:
            assert case.case_id is not None
            assert case.category is not None
            count += 1
        assert count == 40

    def test_index_access(self, golden_dataset):
        first_case = golden_dataset[0]
        assert first_case is not None
        assert first_case.case_id is not None
        last_case = golden_dataset[39]
        assert last_case is not None


class TestCaseStructure:
    def test_valid_case_has_all_fields(self, valid_invoice_case):
        assert valid_invoice_case.case_id == "inv-valid-001"
        assert valid_invoice_case.version == "1.0"
        assert valid_invoice_case.created_at is not None
        assert valid_invoice_case.case_description is not None
        assert valid_invoice_case.input is not None
        assert valid_invoice_case.expected is not None
        assert valid_invoice_case.ground_truth is not None
        assert valid_invoice_case.metadata is not None

    def test_case_extraction_structure(self, valid_invoice_case):
        extraction = valid_invoice_case.expected["extraction"]
        assert "invoice_number" in extraction
        assert "supplier" in extraction
        assert "invoice_date" in extraction
        assert "due_date" in extraction
        assert "currency" in extraction
        assert "line_items" in extraction
        assert "subtotal" in extraction
        assert "tax" in extraction
        assert "total" in extraction

    def test_case_validation_structure(self, valid_invoice_case):
        validation = valid_invoice_case.expected["validation"]
        assert "extraction_status" in validation
        assert "missing_required_fields" in validation
        assert "arithmetic_errors" in validation
        assert "duplicate_match" in validation
        assert "supplier_valid" in validation
        assert "currency_valid" in validation
        assert "dates_valid" in validation

    def test_case_approval_decision_structure(self, valid_invoice_case):
        approval = valid_invoice_case.expected["approval_decision"]
        assert "requires_approval" in approval
        assert "recommendation" in approval
        assert "reason" in approval

    def test_case_metadata_structure(self, valid_invoice_case):
        metadata = valid_invoice_case.metadata
        assert "tags" in metadata
        assert "affected_requirements" in metadata
        assert "affected_acceptance_criteria" in metadata

    def test_ground_truth_has_evaluator(self, valid_invoice_case):
        ground_truth = valid_invoice_case.ground_truth
        assert "evaluator" in ground_truth
        assert "confidence" in ground_truth


class TestDatasetCategories:
    def test_valid_invoices_all_valid(self, golden_dataset):
        cases = golden_dataset.get_cases_by_category("valid_invoice")
        for case in cases:
            validation = case.expected["validation"]
            assert validation["extraction_status"] == "success"

    def test_missing_fields_have_missing_data(self, golden_dataset):
        cases = golden_dataset.get_cases_by_category("missing_invalid_fields")
        for case in cases:
            validation = case.expected["validation"]
            assert len(validation["missing_required_fields"]) > 0 or not validation["currency_valid"] or not validation["dates_valid"]

    def test_arithmetic_cases_have_errors(self, golden_dataset):
        cases = golden_dataset.get_cases_by_category("arithmetic_errors")
        for case in cases:
            validation = case.expected["validation"]
            assert len(validation["arithmetic_errors"]) > 0

    def test_policy_cases_have_violations(self, golden_dataset):
        cases = golden_dataset.get_cases_by_category("supplier_policy_violations")
        for case in cases:
            validation = case.expected["validation"]
            assert len(validation["missing_required_fields"]) == 0 or not validation["supplier_valid"]

    def test_suspicious_cases_flagged(self, golden_dataset):
        cases = golden_dataset.get_cases_by_category("suspicious_cases")
        for case in cases:
            classification = case.expected["classification"]
            assert classification["is_suspicious"] is True

    def test_duplicate_cases_marked(self, golden_dataset):
        cases = golden_dataset.get_cases_by_category("duplicate_detection")
        duplicates = [c for c in cases if c.expected["classification"]["is_duplicate"]]
        near_duplicates = [c for c in cases if c.expected["validation"]["duplicate_match"] is not None]
        assert len(duplicates) >= 3
        assert len(near_duplicates) >= 2


class TestLineItems:
    def test_valid_case_has_line_items(self, valid_invoice_case):
        line_items = valid_invoice_case.expected["extraction"]["line_items"]
        assert len(line_items) > 0
        for item in line_items:
            assert "description" in item
            assert "quantity" in item
            assert "unit_price" in item
            assert "total" in item

    def test_line_item_totals_match_calculation(self, valid_invoice_case):
        line_items = valid_invoice_case.expected["extraction"]["line_items"]
        for item in line_items:
            expected_total = item["quantity"] * item["unit_price"]
            assert abs(float(item["total"]) - float(expected_total)) < 0.01

    def test_subtotal_matches_line_items(self, valid_invoice_case):
        extraction = valid_invoice_case.expected["extraction"]
        line_items = extraction["line_items"]
        calculated_subtotal = sum(item["total"] for item in line_items)
        assert abs(float(extraction["subtotal"]) - float(calculated_subtotal)) < 0.01

    def test_total_matches_subtotal_plus_tax(self, valid_invoice_case):
        extraction = valid_invoice_case.expected["extraction"]
        expected_total = float(extraction["subtotal"]) + float(extraction["tax"])
        assert abs(float(extraction["total"]) - expected_total) < 0.01


class TestRequiredFields:
    def test_all_cases_have_invoice_number(self, golden_dataset):
        for case in golden_dataset:
            extraction = case.expected["extraction"]
            assert extraction["invoice_number"] is not None or case.category == "missing_invalid_fields"

    def test_all_cases_have_supplier(self, golden_dataset):
        for case in golden_dataset:
            extraction = case.expected["extraction"]
            assert extraction["supplier"] is not None or case.category == "missing_invalid_fields"

    def test_all_cases_have_dates(self, golden_dataset):
        for case in golden_dataset:
            extraction = case.expected["extraction"]
            assert extraction["invoice_date"] is not None or case.category == "missing_invalid_fields"
            assert extraction["due_date"] is not None or case.category == "missing_invalid_fields"

    def test_all_cases_have_amounts(self, golden_dataset):
        for case in golden_dataset:
            extraction = case.expected["extraction"]
            assert extraction["total"] is not None or case.category == "missing_invalid_fields"


class TestAcceptanceCriteria:
    def test_all_valid_cases_should_auto_approve(self, golden_dataset):
        cases = golden_dataset.get_cases_by_category("valid_invoice")
        for case in cases:
            approval = case.expected["approval_decision"]
            if approval["requires_approval"]:
                assert case.expected["extraction"]["total"] > 10000

    def test_suspicious_cases_flagged_for_review(self, golden_dataset):
        cases = golden_dataset.get_cases_by_category("suspicious_cases")
        for case in cases:
            approval = case.expected["approval_decision"]
            assert approval["requires_approval"] is True

    def test_missing_field_cases_require_approval(self, golden_dataset):
        cases = golden_dataset.get_cases_by_category("missing_invalid_fields")
        for case in cases:
            approval = case.expected["approval_decision"]
            assert approval["requires_approval"] is True

    def test_arithmetic_error_cases_require_approval(self, golden_dataset):
        cases = golden_dataset.get_cases_by_category("arithmetic_errors")
        for case in cases:
            approval = case.expected["approval_decision"]
            assert approval["requires_approval"] is True

    def test_case_id_uniqueness(self, golden_dataset):
        case_ids = [case.case_id for case in golden_dataset]
        assert len(case_ids) == len(set(case_ids))

    def test_case_ids_follow_naming_convention(self, golden_dataset):
        for case in golden_dataset:
            assert case.case_id.startswith("inv-")
            assert "-" in case.case_id


class TestEdgeCases:
    def test_edge_cases_cover_boundary_conditions(self, golden_dataset):
        edge_cases = golden_dataset.get_cases_by_category("edge_cases")
        case_ids = [c.case_id for c in edge_cases]
        descriptions = [c.case_description for c in edge_cases]

        assert any("zero" in desc.lower() for desc in descriptions)
        assert any("negative" in desc.lower() for desc in descriptions)
        assert any("long" in desc.lower() for desc in descriptions)
        assert any("decimal" in desc.lower() for desc in descriptions)

    def test_zero_amount_invoice_valid(self, golden_dataset):
        case = golden_dataset.get_case("inv-edge-001")
        assert case is not None
        extraction = case.expected["extraction"]
        assert float(extraction["total"]) == 0.0

    def test_negative_line_item_valid(self, golden_dataset):
        case = golden_dataset.get_case("inv-edge-002")
        assert case is not None
        line_items = case.expected["extraction"]["line_items"]
        negative_items = [item for item in line_items if item["quantity"] < 0]
        assert len(negative_items) > 0

def test_load_invalid_json_raises_value_error(tmp_path):
    from evaluation.datasets.golden_dataset import GoldenDataset

    fixture = tmp_path / "invalid.jsonl"
    fixture.write_text('{"case_id": invalid json}\n', encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid JSON"):
        GoldenDataset.load(str(tmp_path))


def test_load_invalid_case_raises_value_error(tmp_path):
    from evaluation.datasets.golden_dataset import GoldenDataset

    fixture = tmp_path / "invalid_case.jsonl"
    fixture.write_text('{"case_id": "test-001"}\n', encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid case"):
        GoldenDataset.load(str(tmp_path))


def test_load_nonexistent_directory_raises_file_not_found(tmp_path):
    from evaluation.datasets.golden_dataset import GoldenDataset

    missing_path = tmp_path / "nonexistent"

    with pytest.raises(FileNotFoundError, match="Fixtures directory not found"):
        GoldenDataset.load(str(missing_path))


def test_load_skips_blank_lines(tmp_path):
    from evaluation.datasets.golden_dataset import GoldenDataset

    fixture = tmp_path / "blank_lines.jsonl"
    fixture.write_text('\n   \n', encoding="utf-8")

    dataset = GoldenDataset.load(str(tmp_path))

    assert len(dataset) == 0

