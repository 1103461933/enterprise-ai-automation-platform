# Architecture Decision Records

Record material decisions using this format:

## ADR-000 — Decision title

- **Status:** Proposed / Accepted / Superseded
- **Date:** YYYY-MM-DD
- **Context:** What problem or constraint exists?
- **Decision:** What was selected?
- **Alternatives:** What else was considered?
- **Consequences:** Security, reliability, cost, and operational implications.
- **Validation:** How will the decision be tested?

---

## ADR-001 — Use Bedrock Inference Profiles for Multi-Region Failover

- **Status:** Proposed
- **Date:** 2026-12-28
- **Context:** High-availability invoice processing requires resilience to region outages. Bedrock inference profiles enable cross-region failover without application code changes.
- **Decision:** Use cross-region inference profiles (`global.anthropic.claude-opus-5-6`) for critical workflows; fallback to regional (`us.anthropic.claude-opus-5-6`) for non-critical batch jobs.
- **Alternatives:** Single-region with manual failover, multi-region Lambda with region-specific routing
- **Consequences:** ✅ Automated failover, ❌ Potential latency increase from cross-region, ❌ Minimal additional cost
- **Validation:** Test failover during Phase 7; measure latency impact

---

## ADR-002 — Deterministic Validators in Python, Not LLM

- **Status:** Proposed
- **Date:** 2026-12-28
- **Context:** Critical financial operations (amount validation, duplicate detection) must be 100% reliable, not probabilistic.
- **Decision:** Implement hard constraints in Python (Pydantic, business logic). Use LLM only for classification and extraction, with deterministic validators as a gate.
- **Alternatives:** Trust LLM for all validation, hybrid (LLM primary, code fallback)
- **Consequences:** ✅ Guaranteed correctness, ✅ Auditability, ❌ Maintenance of two validation layers
- **Validation:** Unit tests for all deterministic validators before Phase 2

---

## ADR-003 — DynamoDB On-Demand Pricing for Workflow State

- **Status:** Proposed
- **Date:** 2026-12-28
- **Context:** Invoice volume is variable and unpredictable. Provisioned DynamoDB would waste money during low-traffic periods.
- **Decision:** Use DynamoDB on-demand pricing. Monitor costs; consider provisioned capacity if patterns stabilize.
- **Alternatives:** Provisioned capacity, RDS PostgreSQL, Aurora
- **Consequences:** ✅ No reserved capacity cost, ✅ Auto-scaling, ❌ Higher per-request cost at extreme scale
- **Validation:** Monitor billing during Phase 2–3; switch to provisioned if average > 100 req/sec

---

## ADR-004 — SQS + Workflow Orchestrator Instead of Lambda Step Functions

- **Status:** Proposed
- **Date:** 2026-12-28
- **Context:** Step Functions are serverless but have per-transition costs and reduced flexibility. LangGraph offers more control over agent coordination.
- **Decision:** Use SQS for async ingestion + LangGraph for in-process orchestration (deployed on ECS Fargate or Lambda).
- **Alternatives:** AWS Step Functions, Temporal, Airflow
- **Consequences:** ✅ Full control over retry/backoff logic, ✅ Lower cost, ❌ Self-managed state durability
- **Validation:** Implement state persistence in Phase 1; test recovery from failure

---

## ADR-005 — Bedrock Knowledge Bases for RAG vs. Self-Managed Vector DB

- **Status:** Proposed
- **Date:** 2026-12-28
- **Context:** RAG requires vector embeddings and semantic search. Bedrock Knowledge Bases are managed but costly; self-managed (OpenSearch, Milvus, pgvector) offer cost control but operational overhead.
- **Decision:** Start with Bedrock Knowledge Bases for rapid iteration (Phase 3). If cost > $500/month, evaluate self-managed alternatives.
- **Alternatives:** OpenSearch Serverless, Aurora pgvector, Milvus, Weaviate
- **Consequences:** ✅ Fully managed, ✅ No vector DB ops, ❌ Potential cost at scale
- **Validation:** Monitor cost during Phase 3; re-evaluate in Phase 7 for production

---

## ADR-006 — Model Context Protocol (MCP) for Business System Integration

- **Status:** Proposed
- **Date:** 2026-12-28
- **Context:** Invoices must trigger actions in business systems (PO database, accounting system). MCP provides type-safe tool integration with schema validation.
- **Decision:** Use Model Context Protocol (MCP) for all business system tools. Implement MCP server with separate authorization per tool.
- **Alternatives:** Direct API calls from agent, custom tool framework, webhooks
- **Consequences:** ✅ Type-safe and auditable, ✅ Portable across models, ❌ MCP adoption curve
- **Validation:** Implement mock MCP server in Phase 5; integrate with real system in Phase 6
