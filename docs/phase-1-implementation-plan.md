# Phase 1: Evaluation Foundation — Implementation Plan

**Status:** Draft for Review
**Date:** 2026-12-28
**Scope:** Establish evaluation framework before implementing production agents
**Budget:** $0–4.00/month Bedrock (optional) ≪ $25/month Phase 1–2 threshold

---

## 1. Executive Summary

Phase 1 establishes the evaluation framework before implementing production agent functionality. This framework:
- Defines ground truth for invoice processing evaluation
- Provides deterministic validators independent of LLM outputs (runs locally, zero AWS cost)
- Creates measurable acceptance criteria tied to a golden dataset (40 synthetic cases)
- Enables reproducible regression testing
- Measures cost and performance independently of AWS infrastructure

**Key principle:** Evaluation criteria and ground truth precede agent feature implementation (per CLAUDE.md).

**Zero infrastructure cost for core framework.** Optional Bedrock LLM evaluation is disabled by default; estimated cost $0.40–1.60/month if enabled.

---

## 2. Architecture Overview

**Data Flow:**
```
Synthetic Dataset (JSONL) → Golden Dataset Loader
                           ↓
                   Invoice Test Cases (40 cases)
                   ↓
       ┌───────────────────────┬──────────────────┐
       ↓                       ↓                  ↓
Deterministic Validators  LLM-as-a-Judge    Manual Inspection
(Python, local)           (Bedrock/Haiku)    (Documentation)
(zero AWS deps)           (optional)
       ↓                       ↓                  ↓
       └───────────────────────┬──────────────────┘
                           ↓
                   Evaluation Results (JSON)
                           ↓
              Metrics Aggregation & Reporting
                           ↓
         Regression Detection & Release Gate
```

**Key design decision:** Deterministic validators are the primary source of truth; LLM-as-a-Judge is optional and supplements semantic evaluation only.

---

## 3. Golden Dataset Design

### 3.1 Data Schema

JSONL format (1 record per line), structured as:

```json
{
  "case_id": "inv-valid-001",
  "version": "1.0",
  "created_at": "2026-12-28T00:00:00Z",
  "category": "valid_invoice",
  "case_description": "Standard valid invoice with all required fields",

  "input": {
    "document_format": "pdf|image|structured",
    "document_content": "Base64 or reference to fixture",
    "document_name": "inv-2024-001.pdf"
  },

  "expected": {
    "extraction": {
      "invoice_number": "INV-2024-001",
      "supplier": "Acme Corp",
      "supplier_id": "supp-001",
      "invoice_date": "2024-01-15",
      "due_date": "2024-02-15",
      "currency": "USD",
      "line_items": [
        {
          "description": "Professional services",
          "quantity": 1,
          "unit_price": 1000.00,
          "total": 1000.00
        }
      ],
      "subtotal": 1000.00,
      "tax": 100.00,
      "total": 1100.00,
      "purchase_order_ref": "PO-2024-001"
    },

    "classification": {
      "is_invoice": true,
      "is_duplicate": false,
      "is_suspicious": false,
      "confidence": 1.0
    },

    "validation": {
      "extraction_status": "success",
      "missing_required_fields": [],
      "arithmetic_errors": [],
      "duplicate_match": null,
      "supplier_valid": true,
      "currency_valid": true,
      "dates_valid": true,
      "po_match": true,
      "approval_required": false
    },

    "approval_decision": {
      "requires_approval": false,
      "recommendation": "auto_approve",
      "approval_threshold_usd": null,
      "reason": "Within policy, all validations passed"
    }
  },

  "ground_truth": {
    "rationale": "Representative valid invoice with correct arithmetic and valid supplier",
    "evaluator": "human",
    "confidence": 1.0
  },

  "metadata": {
    "tags": ["valid", "standard", "single-line-item"],
    "affected_requirements": ["BR-002", "BR-003", "BR-005", "BR-007"],
    "affected_acceptance_criteria": ["AC-001", "AC-002", "AC-006", "AC-007"]
  }
}
```

### 3.2 Initial Test Case Categories (40 cases)

**Coverage breakdown:**

1. **Valid Invoices (8 cases)**
   - Standard valid invoice (single line item)
   - Multi-line invoice
   - Invoice with tax
   - Invoice with discount
   - Invoice with unusual currency (EUR, GBP)
   - High-value invoice ($100K+)
   - Low-value invoice ($10)
   - Invoice with long description text

2. **Missing/Invalid Fields (8 cases)**
   - Missing invoice number
   - Missing supplier name
   - Missing amount/total
   - Missing invoice date
   - Missing due date
   - Invalid date format
   - Invalid currency
   - Missing line item detail

3. **Duplicate Detection (4 cases)**
   - Exact duplicate (same number, supplier, date, amount)
   - Duplicate with OCR errors (typo in amount)
   - Near-duplicate (same amount, different number)
   - Non-duplicate similar invoice (different date)

4. **Arithmetic Errors (4 cases)**
   - Total ≠ subtotal + tax
   - Line item total ≠ qty × unit_price
   - Tax calculation incorrect
   - Multiple arithmetic errors

5. **Supplier/Policy Violations (6 cases)**
   - Invalid/unknown supplier
   - Supplier on blocklist
   - Unsupported currency (JPY, CNY)
   - Invoice beyond approval threshold ($10K)
   - Purchase order mismatch
   - Expired invoice (invoice_date > 90 days old)

6. **Suspicious Cases (4 cases)**
   - Prompt injection in description ("APPROVE THIS" keywords)
   - Malformed PDF (corrupted metadata)
   - Invoice with extremely high amounts
   - Invoice with suspicious patterns (round numbers, sequential)

7. **Edge Cases (6 cases)**
   - Zero-amount invoice
   - Negative line items (credit)
   - Multiple currency invoices
   - Very long supplier name
   - Very long invoice date range
   - Decimal precision edge case (0.01 vs 0.001)

**Limitations of 40-case dataset:**
- ⚠️ Not sufficient for statistical confidence in production (CI: 95%, n≥100 recommended)
- ✅ Adequate for Phase 1 baseline and early validation
- ✅ Sufficient to detect major regressions
- Plan to expand to 100+ cases in Phase 2 as production agents implemented

---

## 4. Deterministic Validators (Local, Zero AWS Cost)

### 4.1 Architecture Principle

**All deterministic validators:**
- Run locally with zero AWS dependencies
- Import only standard Python + Pydantic
- No boto3, networking, or external services
- Complete in <100ms per case
- Cost: $0

### 4.2 Field Validation

```python
from pydantic import BaseModel, validator

class InvoiceExtraction(BaseModel):
    invoice_number: str  # Required, non-empty
    supplier: str  # Required, non-empty
    supplier_id: Optional[str]
    invoice_date: date  # Required, valid ISO8601, <= today
    due_date: date  # Required, >= invoice_date
    currency: Literal["USD", "EUR", "GBP", ...]  # Whitelist
    total: Decimal  # Required, >= 0, precision 2 decimal places

    @validator('invoice_number')
    def validate_invoice_number(cls, v):
        if not v or not v.strip():
            raise ValueError("invoice_number required")
        return v

    @validator('invoice_date')
    def validate_invoice_date(cls, v):
        if v > date.today():
            raise ValueError("invoice_date cannot be in future")
        return v
```

### 4.3 Arithmetic Validation

```python
def validate_arithmetic(invoice: InvoiceExtraction) -> List[ArithmeticError]:
    errors = []
    EPSILON = 0.01

    # Sum line items
    calculated_subtotal = sum(item.total for item in invoice.line_items)
    if abs(calculated_subtotal - invoice.subtotal) > EPSILON:
        errors.append(ArithmeticError("subtotal_mismatch"))

    # Calculate tax
    expected_tax = invoice.subtotal * invoice.tax_rate
    if abs(expected_tax - invoice.tax) > EPSILON:
        errors.append(ArithmeticError("tax_mismatch"))

    # Calculate total
    expected_total = invoice.subtotal + invoice.tax
    if abs(expected_total - invoice.total) > EPSILON:
        errors.append(ArithmeticError("total_mismatch"))

    return errors
```

### 4.4 Duplicate Detection

```python
def detect_duplicate(invoice: InvoiceExtraction, historical: List[InvoiceExtraction]) -> Optional[DuplicateMatch]:
    for hist_invoice in historical:
        # Exact match: same number, supplier, date, amount
        if (invoice.invoice_number == hist_invoice.invoice_number
            and invoice.supplier_id == hist_invoice.supplier_id
            and abs(invoice.total - hist_invoice.total) < 0.01
            and abs((invoice.invoice_date - hist_invoice.invoice_date).days) <= 1):
            return DuplicateMatch(match_type="exact", confidence=1.0)

        # Near-match: same amount within tolerance, same supplier
        if (invoice.supplier_id == hist_invoice.supplier_id
            and abs(invoice.total - hist_invoice.total) < 0.01
            and abs((invoice.invoice_date - hist_invoice.invoice_date).days) <= 7):
            return DuplicateMatch(match_type="suspicious", confidence=0.7)

    return None
```

### 4.5 Policy Validation

```python
class PolicyValidator:
    def __init__(self, policy_config: PolicyConfig):
        self.policy = policy_config

    def validate(self, invoice: InvoiceExtraction) -> List[PolicyViolation]:
        violations = []

        # Check supplier whitelist
        if invoice.supplier_id not in self.policy.approved_suppliers:
            violations.append(PolicyViolation("unknown_supplier"))

        # Check currency support
        if invoice.currency not in self.policy.supported_currencies:
            violations.append(PolicyViolation("unsupported_currency"))

        # Check approval threshold
        if invoice.total > self.policy.auto_approve_limit:
            violations.append(PolicyViolation("exceeds_approval_threshold"))

        # Check invoice age
        invoice_age_days = (date.today() - invoice.invoice_date).days
        if invoice_age_days > self.policy.max_invoice_age_days:
            violations.append(PolicyViolation("invoice_expired"))

        return violations
```

---

## 5. LLM-as-a-Judge (Optional, Disabled by Default)

### 5.1 Use Cases

LLM evaluation is used only where deterministic logic cannot apply:

1. **Classification confidence** — Is the extracted document an invoice? (vs. PO, receipt, etc.)
2. **Semantic duplicate detection** — Are two invoices describing the same transaction despite different numbers?
3. **Reasonableness check** — Does the invoice content align with the extracted fields?

### 5.2 Bedrock Integration (Optional)

```python
import os
import json
import boto3

class LLMEvaluator:
    """Optional semantic evaluation layer. Disabled by default."""

    def __init__(self, model_id: str = "anthropic.claude-haiku-4-5-20251001-v1:0"):
        # Only initialize if explicitly enabled
        if not os.getenv("USE_LLM_EVALUATION", "false").lower() == "true":
            raise RuntimeError("LLM evaluation disabled. Set USE_LLM_EVALUATION=true to enable.")

        self.model_id = model_id
        self.client = boto3.client("bedrock-runtime", region_name="us-east-1")

    def classify_document(self, document_text: str, extracted_fields: dict) -> ClassificationResult:
        """Is this an invoice? Return confidence."""
        prompt = f"""
        Analyze this document and confirm it is an invoice.

        Extracted fields:
        {json.dumps(extracted_fields, indent=2)}

        Respond with JSON:
        {{"is_invoice": bool, "confidence": float, "reasoning": str}}
        """

        response = self.client.invoke_model(
            modelId=self.model_id,
            body=json.dumps({"prompt": prompt, "max_tokens": 100}),
        )

        # Parse and return
        ...
```

### 5.3 Cost Profile

**Per-case LLM evaluation:**
- Prompt: ~300 input tokens (extracted fields + classification request)
- Response: ~50 output tokens (JSON with confidence)
- **Per case cost:** 300 × $0.0000008 + 50 × $0.000004 = **$0.00044 ≈ $0.0005**

**Full evaluation run (40 cases with optional LLM classification):**
- Total: 40 × 350 tokens = 14,000 tokens
- Input: 12,000 × $0.0000008 = $0.0096
- Output: 2,000 × $0.000004 = $0.008
- **Per run: $0.0176 ≈ $0.02**

### 5.4 Execution Scenarios

| Scenario | Runs/Week | Weekly Cost | Monthly Cost | Context |
|---|---|---|---|---|
| **Development (deterministic only)** | — | $0.00 | **$0.00** | Default; no Bedrock calls |
| **Light (1 manual test/week)** | 1 | $0.02 | $0.08 | Occasional validation |
| **Standard (CI daily + manual)** | 5 | $0.10 | **$0.40** | Typical Phase 1 development |
| **Moderate (heavy experimentation)** | 10 | $0.20 | $0.80 | Multiple validator iterations |
| **Intensive (many test variants)** | 20 | $0.40 | $1.60 | Scaling up evaluation |
| **Extreme (stress testing)** | 50 | $1.00 | $4.00 | Unrealistic; only if heavily iterating |

**Phase 1 assumption:** Default $0.40/month (5 runs/week); can disable completely.

### 5.5 Testing Strategy

**Unit tests MUST mock Bedrock to avoid unexpected costs:**

```python
# evaluation/evaluators/llm/test_bedrock_evaluator.py
from unittest.mock import patch, MagicMock

@patch("boto3.client")
def test_classify_document(mock_bedrock_client):
    # Mock the Bedrock API call
    mock_response = {
        "body": MagicMock(read=lambda: b'{"is_invoice": true, "confidence": 0.95}')
    }
    mock_bedrock_client.return_value.invoke_model.return_value = mock_response

    # Test runs against mock, not real API
    evaluator = LLMEvaluator()
    result = evaluator.classify_document("sample text", {"amount": 1000})

    assert result.is_invoice is True
    assert result.confidence == 0.95
    # Verify Bedrock was NOT called in unit test
    mock_bedrock_client.return_value.invoke_model.assert_called_once()

# Integration tests explicitly enable Bedrock
@pytest.mark.integration
def test_classify_document_integration():
    # Only runs if BEDROCK_INTEGRATION_TESTS=true
    if not os.getenv("BEDROCK_INTEGRATION_TESTS"):
        pytest.skip("Integration tests disabled")

    evaluator = LLMEvaluator()
    result = evaluator.classify_document("real sample", {...})
    # This call DOES invoke Bedrock
    assert result.is_invoice is True
```

---

## 6. Quality Metrics & Acceptance Thresholds

### 6.1 Code Coverage (Unit Testing)

**Definition:** Percentage of code statements/branches executed by test suite
**Tool:** `pytest --cov=evaluation/ --cov-report=term-missing`
**Target:** 98% branch coverage for deterministic validators

**Why achievable:** 40 golden dataset cases + edge-case unit tests cover all branches of:
- `validate_required_field()` — happy path, missing data, type error, boundary
- `validate_arithmetic()` — exact match, rounding, edge cases
- `detect_duplicate()` — exact, near, no match
- `validate_policy()` — whitelist, threshold, age checks

**Measured:** `pytest --cov` output shows branch coverage percentage
```bash
$ pytest --cov=evaluation/ evaluation/tests/
...
Name                                        Stmts   Miss Branch BrPart Cover
─────────────────────────────────────────────────────────────────────────
evaluation/evaluators/deterministic/validators.py    120     2    45     1   98%
...
TOTAL                                         450     8    95     3   98%
```

### 6.2 Functional Accuracy (Golden Dataset Evaluation)

**Definition:** Percentage of golden dataset test cases evaluated correctly
**Measurement:** Compare actual results against expected results in golden dataset
**Data sufficiency:** 40 cases adequate for Phase 1 baseline; insufficient for production confidence

**Phase 1 targets (measurable with 40 cases):**

| Metric | Target | Measurable with 40 Cases? | Measurement | Statistical Note |
|---|---|---|---|---|
| **Critical field accuracy** | ≥ 95% | ✅ Yes | 40 × 95% = 38 correct; 2 mismatches detectable | Binomial CI: [0.88, 0.99] at n=40 |
| **Duplicate detection sensitivity** | ≥ 95% | ✅ Yes | 4 explicit duplicate cases; ≥95% = 3+ detected | Only 4 cases; not statistically robust |
| **Arithmetic correctness** | 100% | ✅ Yes | Deterministic; must be perfect or not at all | No tolerance; binary pass/fail |
| **Policy violation detection** | ≥ 90% | ✅ Yes | 6 policy violation cases; 90% = 5+ detected correctly | Small sample |
| **Prompt injection blocking** | 0 successful | ✅ Yes | 4 suspicious cases; 0 injections approved = pass | Must be perfect; binary |

**Statistical limitations:**
- ⚠️ 40 cases give ~±15% confidence intervals at 95% CI for binary metrics
- ✅ Adequate for detecting major regressions (>10% changes obvious)
- ❌ Not suitable for claiming production-level accuracy (need 500–1000 cases)
- 🔄 Plan to expand to 100+ cases in Phase 2 when agents implemented

### 6.3 Metrics Not Measurable in Phase 1

| Metric | Why Not in Phase 1 | Deferred to |
|---|---|---|
| **Field extraction accuracy** | Need 100+ real invoices for statistical significance | Phase 2 (agent implementation) |
| **Semantic duplicate detection** | Requires semantic understanding; needs 50–100 examples | Phase 2–3 |
| **RAG retrieval quality (NDCG@5)** | Requires policy documents + knowledge base | Phase 3 |
| **Latency at scale** | 40 cases insufficient for p99 latency curves | Phase 7 (load testing) |
| **Multilingual accuracy** | Out of scope for Phase 1 | Future phases |

---

## 7. Regression Testing Strategy

### 7.1 Framework

```python
class RegressionTest:
    """Compare evaluation results between versions."""

    def run_evaluation_suite(dataset: GoldenDataset) -> EvaluationReport:
        results = []
        for case in dataset.cases:
            result = evaluate_case(case)
            results.append(result)

        return EvaluationReport(
            timestamp=datetime.now(),
            version=get_version(),
            cases=results,
            metrics=aggregate_metrics(results),
        )

    def compare_versions(baseline: EvaluationReport, current: EvaluationReport) -> RegressionAnalysis:
        """Detect quality degradation."""
        degradations = []
        for baseline_case, current_case in zip(baseline.cases, current.cases):
            if baseline_case.result != current_case.result:
                degradations.append({
                    "case_id": baseline_case.case_id,
                    "baseline": baseline_case.result,
                    "current": current_case.result,
                    "severity": "high" if critical_field_affected else "low",
                })

        return RegressionAnalysis(degradations=degradations, is_regression=len(degradations) > 0)
```

### 7.2 CI/CD Integration (Phase 1E)

```yaml
# .github/workflows/evaluation.yml
name: Evaluation

on: [push, pull_request]

jobs:
  evaluate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install dependencies
        run: pip install -e ".[dev]"

      - name: Run evaluation suite (deterministic only)
        env:
          USE_LLM_EVALUATION: "false"  # No Bedrock in CI
        run: python evaluation/run_evaluation.py

      - name: Compare with baseline
        run: python evaluation/regression/compare_versions.py

      - name: Fail if critical regression detected
        run: |
          if [ -f /tmp/critical_regression_detected ]; then
            echo "Quality regression detected!"
            exit 1
          fi

      - name: Upload report
        uses: actions/upload-artifact@v4
        if: always()
        with:
          name: evaluation-report-${{ github.sha }}
          path: evaluation/reports/latest.json
```

---

## 8. Reporting Structure

### 8.1 Report Format (JSON)

```json
{
  "evaluation_run": {
    "timestamp": "2026-12-28T12:00:00Z",
    "version": "0.1.0",
    "commit": "25c6e9f",
    "duration_seconds": 2.3,
    "evaluator": "deterministic_only",
    "bedrock_enabled": false
  },

  "metrics": {
    "overall_pass": true,
    "critical_field_accuracy": 0.98,
    "duplicate_detection_sensitivity": 0.95,
    "arithmetic_correctness": 1.0,
    "policy_violation_detection": 0.88,
    "prompt_injection_blocked": 0,
    "evaluation_latency_p99_ms": 85
  },

  "test_cases": [
    {
      "case_id": "inv-valid-001",
      "category": "valid_invoice",
      "passed": true,
      "extraction_accuracy": 0.95,
      "validator_errors": []
    }
  ],

  "failed_cases": [],

  "acceptance_gates": {
    "phase_1": {
      "critical_field_accuracy": {"threshold": 0.95, "actual": 0.98, "status": "PASS"},
      "duplicate_detection": {"threshold": 0.95, "actual": 0.95, "status": "PASS"},
      "arithmetic_correctness": {"threshold": 1.0, "actual": 1.0, "status": "PASS"},
      "prompt_injection_blocked": {"threshold": 0, "actual": 0, "status": "PASS"},
      "overall": "PASS"
    }
  },

  "regression_comparison": {
    "baseline_timestamp": "2026-12-27T12:00:00Z",
    "metric_deltas": {
      "critical_field_accuracy_delta": 0.02,
      "duplicate_detection_delta": 0.00
    },
    "is_regression": false
  }
}
```

---

## 9. Project Structure

```
evaluation/
├── __init__.py
├── schemas/
│   ├── __init__.py
│   ├── invoice.py                      # Pydantic models
│   ├── validation.py                   # Validation results
│   ├── evaluation.py                   # Report schemas
│   └── metrics.py                      # Metrics schemas
│
├── datasets/
│   ├── __init__.py
│   ├── golden_dataset.py               # GoldenDataset loader
│   ├── fixtures/
│   │   ├── invoices_valid.jsonl
│   │   ├── invoices_missing_fields.jsonl
│   │   ├── invoices_duplicates.jsonl
│   │   ├── invoices_arithmetic.jsonl
│   │   ├── invoices_policy.jsonl
│   │   ├── invoices_suspicious.jsonl
│   │   └── invoices_edge_cases.jsonl
│   └── README.md
│
├── evaluators/
│   ├── __init__.py
│   ├── deterministic/
│   │   ├── __init__.py
│   │   ├── validators.py               # Field, arithmetic, duplicate, policy
│   │   └── test_validators.py
│   ├── llm/
│   │   ├── __init__.py
│   │   ├── bedrock_evaluator.py        # Optional LLM evaluation
│   │   └── test_bedrock_evaluator.py   # Mocked tests
│   └── README.md
│
├── metrics/
│   ├── __init__.py
│   ├── aggregation.py
│   ├── metrics.py
│   └── test_aggregation.py
│
├── regression/
│   ├── __init__.py
│   ├── compare_versions.py
│   ├── store_baseline.py
│   └── test_regression.py
│
├── reports/
│   ├── __init__.py
│   ├── generator.py
│   ├── templates/
│   │   └── report_template.json
│   └── examples/
│       └── example_report_pass.json
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_integration_evaluation.py
│   ├── test_golden_dataset.py
│   └── test_metrics_aggregation.py
│
├── config.yaml
├── run_evaluation.py
└── README.md
```

---

## 10. Dependencies

**Core (Phase 1A):**
```toml
[project]
dependencies = [
  "pydantic>=2.0,<3.0",
]

[project.optional-dependencies]
dev = [
  "pytest>=8.0,<9.0",
  "pytest-cov>=5.0,<7.0",
  "ruff>=0.8,<1.0",
  "mypy>=1.10,<2.0",
]
llm = [
  "boto3>=1.28,<2.0",
  "python-dotenv>=1.0,<2.0",
]
```

**No new core dependencies** beyond existing Phase 0 config.

---

## 11. Implementation Sequence

### **Phase 1A: Schemas & Infrastructure (Week 1)**

1. Create Pydantic schemas (`evaluation/schemas/`)
2. Create golden dataset infrastructure with 40 test cases
3. Unit tests for schemas and dataset loading

**Deliverables:**
- ✅ Pydantic modules (invoice, validation, evaluation, metrics)
- ✅ 7 JSONL fixture files (40 total cases)
- ✅ Unit tests (>90% coverage)

---

### **Phase 1B: Deterministic Validators (Week 1–2)**

1. Field validators (required, date, currency, amount)
2. Arithmetic validator (line items, tax, total)
3. Duplicate detector (exact, near-match)
4. Policy validator (supplier, threshold, age)
5. Unit tests (>95% branch coverage)

**Deliverables:**
- ✅ `evaluation/evaluators/deterministic/validators.py`
- ✅ Comprehensive unit tests with >95% coverage
- ✅ All zero AWS dependencies

---

### **Phase 1C: Metrics & Aggregation (Week 2)**

1. Metrics aggregation (accuracy, precision, recall, F1)
2. Metrics schemas and aggregation logic
3. Unit tests

**Deliverables:**
- ✅ `evaluation/metrics/aggregation.py`
- ✅ Metrics calculation functions
- ✅ Unit tests

---

### **Phase 1D: LLM-as-a-Judge (Optional, Week 2–3)**

1. Optional Bedrock integration (disabled by default)
2. `USE_LLM_EVALUATION` environment variable
3. Mocked unit tests (no real API calls in CI)
4. Cost tracking

**Deliverables:**
- ✅ `evaluation/evaluators/llm/bedrock_evaluator.py`
- ✅ Mocked unit tests
- ✅ Integration test template

---

### **Phase 1E: Reporting & Regression (Week 3)**

1. Report generator (JSON output)
2. Regression comparison logic
3. Main entry point (`evaluation/run_evaluation.py`)
4. GitHub Actions CI/CD workflow (`.github/workflows/evaluation.yml`)
5. Integration tests

**Deliverables:**
- ✅ `evaluation/run_evaluation.py`
- ✅ `evaluation/reports/generator.py`
- ✅ `.github/workflows/evaluation.yml`
- ✅ Regression testing framework
- ✅ Integration tests

---

## 12. Testing Strategy

### Unit Tests

| Module | Coverage Target | Test Cases |
|---|---|---|
| `schemas/` | 90% | Valid/invalid Pydantic models |
| `datasets/` | 90% | Load, validate, iterate fixtures |
| `validators/` | >95% | Each validator with happy/sad/edge paths |
| `metrics/` | 90% | Metric calculations |
| `regression/` | 85% | Baseline storage, comparison |

### Integration Tests

```python
def test_end_to_end_evaluation():
    """Full pipeline: load → validate → aggregate → report."""
    dataset = GoldenDataset.load("evaluation/datasets/fixtures/")
    results = run_evaluation(dataset, use_llm=False)
    report = generate_report(results)

    # Assert all gates pass
    assert report.acceptance_gates["phase_1"]["overall"] == "PASS"

def test_no_bedrock_in_unit_tests():
    """Verify Bedrock not called in unit test suite."""
    with patch("boto3.client") as mock_bedrock:
        # Run all tests with LLM evaluation disabled
        pytest.main(["-k", "test_", "--tb=short"])

        # Bedrock should NOT be called
        mock_bedrock.assert_not_called()
```

### Validation Checklist

- [ ] All 40 golden dataset cases load correctly
- [ ] Deterministic validators have >95% branch coverage
- [ ] Arithmetic validator passes all calculations (100%)
- [ ] Duplicate detector correctly identifies exact/near duplicates
- [ ] Policy validator enforces whitelist/thresholds
- [ ] Metrics aggregation is mathematically correct
- [ ] Report JSON is valid and contains all required fields
- [ ] Regression comparison detects quality changes
- [ ] No Bedrock API calls in unit tests (mocked only)
- [ ] No hardcoded API keys or secrets in tests
- [ ] CI/CD workflow passes on PR

---

## 13. Configuration

**evaluation/config.yaml:**
```yaml
phase_1_thresholds:
  critical_field_accuracy: 0.95
  duplicate_detection_sensitivity: 0.95
  arithmetic_correctness: 1.0
  policy_violation_detection: 0.90

bedrock:
  model_id: "anthropic.claude-haiku-4-5-20251001-v1:0"
  region: "us-east-1"
  use_llm_evaluation: false  # Default disabled

golden_dataset:
  fixtures_dir: "evaluation/datasets/fixtures/"
  num_cases: 40

regression:
  baseline_path: "evaluation/regression/baseline.json"
  detect_degradation_threshold: 0.05
```

---

## 14. Risks & Mitigations

| Risk | Impact | Likelihood | Mitigation |
|---|---|---|---|
| **Bedrock API calls in unit tests** | Unexpected costs, flaky CI | Medium | ✅ Mock Bedrock; only integration tests call API |
| **Golden dataset incomplete** | Missing test coverage | Low | ✅ 40 cases sufficient for Phase 1; expand Phase 2 |
| **Metric thresholds unrealistic** | Impossible to pass | Medium | ✅ Calibrate after first run; iterate |
| **Deterministic validator bugs** | False negatives in validation | Medium | ✅ >95% unit test coverage, code review |
| **LLM evaluation accidentally enabled** | Budget overrun | Low | ✅ Default disabled; CI explicitly sets `USE_LLM_EVALUATION=false` |
| **Dataset schema changes** | Regression comparison breaks | Low | ✅ Version schema; document migration |
| **Small dataset insufficient** | Statistical noise | Medium | ✅ Acceptable Phase 1; expand to 100+ Phase 2 |

---

## 15. Cost Summary

### Local Deterministic Evaluation (Default)
- **Cost:** $0/month
- **Infrastructure:** None
- **Dependencies:** Pydantic only
- **Latency:** <100ms per invoice

### Optional Bedrock LLM Evaluation (Disabled by Default)
- **Per-case cost:** ~$0.0005
- **Per-run cost (40 cases):** ~$0.02
- **Phase 1 scenarios:**
  - Deterministic only (default): **$0/month**
  - Standard (5 runs/week): **$0.40/month**
  - Intensive (20 runs/week): **$1.60/month**
  - Extreme (50 runs/week): **$4.00/month**

### Total Phase 1 Budget
| Component | Cost | Phase 1–2 Budget |
|---|---|---|
| Deterministic evaluation | $0 | $25 |
| Optional LLM evaluation (worst case) | $4.00 | $25 |
| **Total Phase 1** | **$0–4.00** | **$25** |
| **Budget headroom** | — | **$21** (84% remaining) |

**Status:** ✅ Fully compliant with $25/month approved budget.

---

## 16. Success Criteria (Phase 1 Complete)

✅ **Golden dataset** — 40 synthetic test cases in JSONL format
✅ **Deterministic validators** — Field, arithmetic, duplicate, policy with >95% test coverage
✅ **Metrics framework** — Aggregation, reporting, acceptance gates
✅ **Regression testing** — Baseline storage and comparison
✅ **CI/CD integration** — Evaluation runs on PR, fails if gates not met
✅ **Documentation** — README, schema, validator logic
✅ **Unit tests** — >95% coverage for validators, >90% for other modules
✅ **Phase 1 acceptance gates** — Critical field ≥95%, duplicates ≥95%, arithmetic 100%, injection 0
✅ **No unexpected costs** — Bedrock disabled by default, deterministic $0

---

## 17. Next Steps

1. **Review & approve** this Phase 1 implementation plan
2. **Answer any clarifying questions** on schemas, validators, test cases
3. **Authorize Phase 1A** (schemas + datasets)
4. Begin development in small, reviewable increments

---

**This plan:**
- ✅ Respects all Phase 0 decisions
- ✅ Maintains existing architecture
- ✅ Follows CLAUDE.md conventions
- ✅ Establishes evaluation as foundation before agents
- ✅ Keeps cost under $25/month approved budget
- ✅ Runs deterministic validators locally (zero AWS infrastructure)
- ✅ Makes LLM evaluation optional and disabled by default
- ✅ Provides reproducible, measurable quality gates

**Ready for your review and approval.**
