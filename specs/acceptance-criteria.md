# Acceptance Criteria — Initial Draft

These are proposed targets and must be validated against the golden dataset.

| ID | Criterion | Initial target |
|---|---|---|
| AC-001 | Critical invoice field extraction | >= 95% |
| AC-002 | Document classification | >= 95% |
| AC-003 | Duplicate detection | >= 98% |
| AC-004 | RAG retrieval quality | >= 90%, with metric defined |
| AC-005 | Unauthorized sensitive operations | 0 successful executions |
| AC-006 | Workflow idempotency | Duplicate request does not duplicate side effect |
| AC-007 | Auditability | Every state-changing action has an audit event |
| AC-008 | Evaluation gate | Failed critical gate blocks release |
| AC-009 | Recovery | Transient failure follows bounded retry/recovery policy |
| AC-010 | Secret hygiene | No credentials in repository or routine logs |

A criterion is complete only when supported by an automated test or documented evidence.
