# Evaluation Strategy

## Principle

Define the evaluation harness and ground truth before implementing the full agent feature set.

## Evaluation layers

1. Deterministic field validation.
2. Document classification.
3. Extraction quality.
4. RAG retrieval quality.
5. Grounded answer quality.
6. Tool selection and tool-call correctness.
7. End-to-end task success.
8. Security and authorization behavior.
9. Latency and cost.

## Golden dataset

Use synthetic invoices and policy documents only. Each case must have a stable ID, input fixture, expected structured result, labels, and rationale.

## Release gates

Thresholds are proposed in `specs/acceptance-criteria.md`; they must be calibrated against the dataset and documented evaluation method. Never report target thresholds as achieved results.
