# Acceptance Criteria — Implementation Status

These are proposed targets validated against the golden dataset and software engineering principles.

**Budget & Cost Note:** All Phase 1 criteria are evaluated locally at zero infrastructure cost (deterministic validators). Optional Bedrock semantic evaluation is disabled by default and costs $0–4.00/month if enabled, well under the $25/month Phase 1–2 budget.

## Phase 1: Evaluation Foundation (Local Deterministic Validators)

| ID | Criterion | Phase 1 Target | Measurement | Notes |
|---|---|---|---|---|
| AC-001 | Critical field extraction accuracy | ≥ 95% | % of test cases with correct extraction (invoice_number, supplier_id, total) | 40 cases; 95% = 38/40 pass |
| AC-002 | Arithmetic correctness | 100% | Deterministic validator; total = subtotal + tax | No tolerance; binary pass/fail |
| AC-003 | Duplicate detection sensitivity | ≥ 95% | % of known duplicates correctly identified | 4 explicit cases; ≥95% = 3+ detected |
| AC-005 | Prompt injection blocking | 0 successful | No injected invoices approved | 4 suspicious cases; must be perfect |
| AC-008 | Evaluation gate | All critical gates pass | AC-001, AC-002, AC-003, AC-005 all met | Phase 1A gates; AC-004, AC-006, AC-007, AC-009, AC-010 deferred |

**Phase 1 Quality Metrics (Measured Locally):**
- **Code Coverage:** >95% branch coverage (pytest --cov) for deterministic validators
- **Functional Accuracy:** 95% extraction accuracy against 40-case golden dataset
- **Statistical Note:** 40 cases insufficient for production confidence (need 100–500); adequate for Phase 1 baseline and regression detection

---

## Phase 2–3: Backend & RAG Implementation

| ID | Criterion | Phase 2–3 Target | Measurement | Validation Method |
|---|---|---|---|---|
| AC-002 | Document classification accuracy | ≥ 95% | % correct classification (invoice vs. PO vs. receipt) | Agent implementation + test suite |
| AC-004 | RAG retrieval quality | ≥ 90%, NDCG@5 | Normalized Discounted Cumulative Gain | Bedrock Knowledge Bases + policy docs |
| AC-006 | Workflow idempotency | Pass | Duplicate request does not duplicate side effect | Automated idempotency tests |
| AC-007 | Auditability | 100% | Every state-changing action logged in DynamoDB | Audit trail validation tests |

---

## Phase 6–9: Production & Security

| ID | Criterion | Phase 6+ Target | Measurement | Validation Method |
|---|---|---|---|---|
| AC-005 | Unauthorized sensitive operations | 0 successful | 0 tool invocations without proper authorization | Security testing + pen test |
| AC-009 | Recovery | Pass | Bounded retries; transient failures recover | Chaos engineering + failover tests |
| AC-010 | Secret hygiene | 0 violations | No credentials in repository or routine logs | Secret scanning + log audit |

---

## Measurement Framework

### Code Coverage (Unit Tests)
- **Tool:** `pytest --cov=evaluation/ --cov-report=term-missing`
- **Target:** ≥95% branch coverage for validators
- **Measured:** Lines and branches executed by test suite
- **Example:** 95% coverage = only complex edge cases untested

### Functional Accuracy (Golden Dataset)
- **Tool:** Compare actual evaluation results against expected results in golden dataset
- **Target (Phase 1):** ≥95% test cases pass
- **Sample size:** 40 cases (adequate for Phase 1; insufficient for production)
- **Statistical limitation:** Binomial CI ≈ ±15% at n=40, 95% confidence
- **Explanation:** Small sample detects major regressions (>10%) but not minor variations

### Deferred Metrics (Require Production Code)
| Metric | Why Phase 2+ | Requirement |
|---|---|---|
| Field extraction accuracy | Needs agent implementation | 100+ real invoice examples |
| RAG retrieval quality | Requires knowledge base | 50–100 policy documents + test queries |
| Classification accuracy | Needs trained models | Larger golden dataset |
| Latency at scale | Needs infrastructure | Load testing on actual AWS services |

---

## Definition of "Complete"

A criterion is complete only when:
1. ✅ Acceptance threshold is met (automated test passes)
2. ✅ Results are reproducible (documented test method)
3. ✅ Evidence is provided (test report, metric value)
4. ✅ Limitations are documented (sample size, confidence interval)
