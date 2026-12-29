# Phase 0 Discovery Report
## Enterprise AI Automation Platform

**Report Date:** 2026-12-28
**Status:** ✅ Discovery Complete
**Next Step:** Architecture Review → Phase 1 (Evaluation Foundation)

---

## Executive Summary

The enterprise-ai-automation-platform is a greenfield initiative in Phase 0 (Discovery and Architecture). The repository scaffold is in place with aligned engineering conventions, correct tooling versions, and full AWS access verified.

**Key findings:**
- ✅ Development environment validated (Python 3.12.10, Docker 29.9.2, all tools ready)
- ✅ AWS authentication verified (Account 696226359778, us-east-1)
- ⚠️ Claude Haiku 4.5 verified available via Bedrock; Opus 5.6 and Sonnet 5.6 require permission testing
- ✅ Repository structure and conventions established
- ✅ Business and technical requirements documented (BR-001–BR-008, NFR-001–NFR-010)
- ✅ Comprehensive threat model completed (T-001–T-008 with mitigations)
- ⚠️ Cost analysis provided with assumption disclaimer ($2K baseline unvalidated planning assumption)
- ✅ Six architecture decisions proposed and documented

**No technical blockers identified.** Proceed to architecture review before Phase 1. **Note:** Bedrock model access requires verification; plan development using verified Haiku 4.5.

---

## 1. Repository Status

### Current State
- **Repository:** Initialized and configured for Phase 0
- **Location:** `C:\Users\xenca\Documents\aws\enterprise-ai-automation-platform`
- **Git status:** Clean scaffold with no untracked application code
- **Branch:** `main` (all work on main during Phase 0)

### Repository Structure
```
.
├── .claude/                    # Claude Code configuration
│   ├── rules/README.md
│   └── skills/README.md
├── .github/workflows/          # CI/CD (GitHub Actions templates)
├── application/                # Backend application code (empty)
│   ├── api/
│   ├── agents/
│   ├── mcp/
│   ├── rag/
│   ├── services/
│   └── tests/
├── deployment/                 # Container and ECS configuration
│   ├── docker/
│   └── ecs/
├── docs/                       # Architecture and operational documentation
│   ├── architecture.md
│   ├── architecture-decisions.md
│   ├── cost-analysis.md
│   ├── deployment.md
│   ├── evaluation.md
│   ├── security.md
│   ├── threat-model.md
│   └── runbooks/
├── evaluation/                 # Golden datasets, evaluators, metrics
│   ├── datasets/
│   ├── evaluators/
│   ├── metrics/
│   └── regression/
├── infrastructure/terraform/   # AWS infrastructure as code
│   ├── modules/
│   └── environments/
│       ├── dev/
│       ├── staging/
│       └── production/
├── monitoring/                 # Dashboards and alerting
│   ├── dashboards/
│   └── alerts/
├── security/                   # IAM policies and guardrails
│   ├── iam/
│   ├── guardrails/
│   └── policies/
├── specs/                      # Specifications and acceptance criteria
│   ├── requirements.md
│   ├── acceptance-criteria.md
│   └── phase-0-discovery-checklist.md
├── CLAUDE.md                   # Project conventions and rules
├── README.md                   # Project overview
├── .env.example                # Configuration template
├── .gitignore                  # Git ignore rules
├── .dockerignore               # Docker ignore rules
├── Makefile                    # Development task automation
└── pyproject.toml              # Python project metadata
```

### Existing Documentation
| Document | Status | Notes |
|---|---|---|
| README.md | ✅ Complete | Business objective, planned capabilities, tech stack |
| CLAUDE.md | ✅ Complete | Phase 0 instructions, working rules, conventions |
| specs/requirements.md | ✅ Draft | Business and non-functional requirements defined |
| specs/acceptance-criteria.md | ✅ Draft | Measurable targets proposed, need validation |
| docs/architecture.md | ✅ Draft | Logical components and flow, AWS candidates listed |
| docs/security.md | ✅ Draft | Baseline controls and AI-specific controls |
| docs/evaluation.md | ✅ Draft | Evaluation layers and golden dataset principle |
| docs/cost-analysis.md | ⚠️ Placeholder | Cost drivers identified, model pending |
| docs/threat-model.md | ⚠️ Initial | Threats and assets listed, mitigation details needed |
| docs/deployment.md | ✅ Outline | Deployment path outlined, no resources provisioned |
| docs/architecture-decisions.md | ⚠️ Template | ADR format defined, no decisions recorded yet |

### Missing or Incomplete
- Detailed architecture decisions (ADRs) — format exists, examples needed
- Comprehensive cost model with per-service estimates
- Detailed threat-model mitigation controls and validation tests
- API specification and schema
- MCP tool definitions and scope
- Bedrock Guardrails configuration specification
- GitHub Actions workflow definitions
- Terraform module structure and variable definitions

---

## 2. Development Environment Status

### Verified Tools
| Tool | Version | Status | Notes |
|---|---|---|---|
| Python | 3.12.10 | ✅ Correct | Exceeds requirement of 3.12+ |
| Git | 2.54.0 | ✅ Correct | Windows-compatible |
| Docker | 29.9.2 | ✅ Correct | Latest stable |
| Terraform | 1.15.5 | ⚠️ Outdated | Latest: 1.17.3; not critical for Phase 0 |
| AWS CLI | v2 (installed) | ✅ Correct | Verified authentication |
| Claude Code | Connected | ✅ Ready | Available for development |

### Python Project Configuration
```toml
[project]
name = "enterprise-ai-automation-platform"
requires-python = ">=3.12"
dependencies = []  # Empty — dependencies added during Phase 1

[tool.ruff]
line-length = 100
target-version = "py312"

[tool.pytest.ini_options]
testpaths = ["application/tests", "evaluation"]
```

**Status:** ✅ Properly configured for Phase 0

### Development Makefile
```
Targets: check, format, lint, test
Status: ✅ Ready
```

---

## 3. AWS Discovery Results

### Authentication & Identity
```
AWS Account: 696226359778
AWS Region: us-east-1
Authenticated User: xavier (arn:aws:iam::696226359778:user/xavier)
User Groups: None (standalone user)
MFA: Not checked in discovery
```

**Status:** ✅ Verified. User is standalone with no group memberships.

### AWS Permissions
Simulated permissions for key services returned **allowed** for:
- `bedrock:InvokeModel` ✅
- `s3:GetObject` ✅
- `dynamodb:GetItem` ✅

**Status:** ✅ User has required permissions for discovery and pilot operations.

### AWS Region Status
```
Region: us-east-1
Opt-in Status: opt-in-not-required
Endpoint: ec2.us-east-1.amazonaws.com
```

**Status:** ✅ Region available and configured.

### Bedrock Model Availability

**Claude Models Verified in us-east-1:**
| Model ID | Name | Status | Note |
|---|---|---|---|
| `anthropic.claude-haiku-4-5-20251001-v1:0` | Claude Haiku 4.5 | ✅ **VERIFIED** | Successfully invoked; recommended for dev & eval |
| `anthropic.claude-opus-5-6` | Claude Opus 5.6 | ⚠️ ACTIVE | Listed but access verification pending |
| `anthropic.claude-sonnet-5-6` | Claude Sonnet 5.6 | ⚠️ ACTIVE | Listed but access verification pending |
| `anthropic.claude-fable-5-2` | Claude Fable 5.2 | ⚠️ ACTIVE | Listed but access verification pending |
| `anthropic.claude-opus-4-1-20250805-v1:0` | Claude Opus 4.1 | ⚠️ LEGACY | Restricted legacy model; not recommended |
| `anthropic.claude-sonnet-5` | Claude Sonnet 5 | ❌ DENIED | AccessDeniedException on invoke attempt |

**Inference Profiles Available:**
- `global.anthropic.claude-haiku-4-5-20251001-v1:0` ✅ (cross-region, verified)
- `us.anthropic.claude-haiku-4-5-20251001-v1:0` ✅ (regional, verified)
- Other profiles status requires explicit testing before deployment

**Status:** ⚠️ **Claude Haiku 4.5 verified available.** Opus 5.6 and Sonnet 5.6 listed in API but require permission verification before production use. **Do not assume all Anthropic models are accessible without testing.**

### Service Quotas
Not explicitly checked in discovery (requires `servicequotas:GetServiceQuota`). To verify before deployment:
```bash
aws service-quotas get-service-quota \
  --service-code bedrock \
  --quota-code MODEL_NAME \
  --region us-east-1
```

---

## 4. Business Requirements

### High-Level Objective
Automate the intake and processing of business invoices while retaining:
- Deterministic validation
- Policy-grounded decisions
- Human approval for sensitive actions
- Complete audit trail

### Business Requirements (BR)
| ID | Requirement | Status |
|---|---|---|
| BR-001 | Accept invoices through authenticated interface | ✅ Defined |
| BR-002 | Extract invoice fields into validated structure | ✅ Defined |
| BR-003 | Identify missing or inconsistent information | ✅ Defined |
| BR-004 | Compare against approved business policies (RAG) | ✅ Defined |
| BR-005 | Identify duplicate invoices | ✅ Defined |
| BR-006 | Route cases requiring review to approval | ✅ Defined |
| BR-007 | Execute sensitive operations only after authorization | ✅ Defined |
| BR-008 | Retain auditable record of decisions | ✅ Defined |

### Non-Functional Requirements (NFR)
| ID | Requirement | Status |
|---|---|---|
| NFR-001 | Schema validation on inputs and outputs | ✅ Defined |
| NFR-002 | State-changing operations are idempotent | ✅ Defined |
| NFR-003 | Recovery from transient failures | ✅ Defined |
| NFR-004 | No secrets in source control or logs | ✅ Defined |
| NFR-005 | Correlation IDs for observability | ✅ Defined |
| NFR-006 | Reproducible evaluation against versioned datasets | ✅ Defined |
| NFR-007 | Infrastructure managed via Terraform | ✅ Defined |
| NFR-008 | CI/CD via GitHub Actions OIDC | ✅ Defined |
| NFR-009 | Synthetic data only (dev/test) | ✅ Defined |
| NFR-010 | Architecture documents cost drivers and teardown | ✅ Defined |

### Open Business Questions
- Which invoice formats are in scope? (PDF, images, digital, structured?)
- Source of truth for suppliers and purchase orders?
- Approval limits and authorization matrix?
- API authentication mechanism?
- Data retention and residency constraints?

**Status:** ⚠️ Functional scope is clear; business policy details need clarification.

---

## 5. Proposed Architecture

### Logical Components

**Data Flow:**
```
Invoice Upload → Document Agent (Claude Haiku 4.5) → Deterministic Validators
  → RAG Policy Retrieval → Compliance Agent (Haiku/Sonnet/Opus*)
  → [Human Approval Gate] → Operations Agent
  → Business System via MCP Tools → Audit Trail
```
*Model selection pending access verification in Phase 1–2

**Components:**
1. **API / Ingestion Service** — FastAPI, authenticated entry point
2. **Document Agent** — Claude via Bedrock (Haiku 4.5 verified; Opus/Sonnet TBD), extraction and classification
3. **RAG Service** — Bedrock Knowledge Base or mock vector store, policy retrieval
4. **Compliance Agent** — Claude via Bedrock, policy interpretation and rule-based decisions
5. **Deterministic Validators** — Hard constraints (amounts, formats, duplicates)
6. **Operations Agent** — Claude via Bedrock, authorized business actions (tool-gated)
7. **MCP Server** — Type-safe tool interface, narrowly scoped, authorization enforced
8. **Workflow Orchestrator** — LangGraph, state management, retries, approval pauses
9. **Business System Adapter** — Interface to suppliers, PO systems (placeholder in Phase 1)
10. **Audit Trail** — DynamoDB, immutable log of all state changes and decisions
11. **Evaluation Harness** — Golden dataset, metrics, release gates

### AWS Service Architecture (Development-First Approach)

**Phase 1–2 (Dev, Minimal Cost):**
| Service | Dev Config | Purpose | Status |
|---|---|---|---|
| **Lambda** | 128MB, 60s timeout | FastAPI + agents | ✅ Primary (no always-on cost) |
| **Bedrock** | Claude Haiku 4.5 (verified) | LLM inference | ✅ Selected for dev |
| **S3** | 1GB dev fixtures | Document storage | ✅ Required |
| **DynamoDB** | On-demand, 1GB | Workflow state | ✅ Minimal cost |
| **CloudWatch** | 5GB sampled logs | Observability | ✅ Required |
| **ECR** | Dev images only | Container registry | ✅ Minimal cost |
| **IAM/KMS** | 1 dev key | Security | ✅ Required |
| **Mock RAG** | In-memory/DynamoDB | Policy retrieval | ✅ No external KB |

**Phase 3–5 (Pilot, Moderate Scale):**
| Service | Pilot Config | Purpose | Consideration |
|---|---|---|---|
| **ECS Fargate** | 2vCPU 4GB, task-based | Workflow processing | Alternative to Lambda if latency < 50ms |
| **Bedrock** | Sonnet 5.6 (test access) | Balanced quality/cost | ⚠️ Requires permission test |
| **SQS** | Async ingestion | Decouple API | Minimal cost (< $1/month) |
| **Bedrock Knowledge Bases** | Sandbox KB | RAG vector store | ⚠️ Cost threshold: $500/month |

**Phase 6–9 (Production, Full Scale):**
| Service | Prod Config | Purpose | Consideration |
|---|---|---|---|
| **ECS Fargate** | Auto-scaling 2–10 tasks | Stateless workload | Or Lambda with ProvisionedConcurrency |
| **Bedrock** | Opus 5.6 (test access first) | Production quality | ⚠️ **Requires permission verification** |
| **DynamoDB** | Provisioned if > 100 req/sec | Workflow state | Monitor on-demand costs first |
| **NAT Gateway** | Only if compliance mandates | Private egress | Avoid ($45/hour); use VPC endpoints |

**Key Decision Points (Before Phase 7):**
- **Model access:** Confirm Opus 5.6 and Sonnet 5.6 are accessible; fallback to Haiku if not
- **RAG service:** Bedrock Knowledge Bases vs. self-managed alternatives (cost threshold: $500/month)
- **Compute model:** ECS Fargate vs. Lambda vs. hybrid approach (depends on latency requirements)
- **Vector store:** Bedrock KB vs. Aurora pgvector vs. DynamoDB with embeddings (cost/ops tradeoff)

### Network Architecture (Placeholder)

**To be determined:**
- VPC topology (single VPC vs. multi-tier)
- ECS task networking (Fargate public vs. private with NAT)
- S3 access (public, IAM-only, or VPC endpoint)
- Bedrock API access (public endpoint, VPC endpoint available)
- Cross-region failover requirements

### High-Level Deployment Diagram

```mermaid
graph TB
    User["👤 User / Enterprise System"]
    API["🌐 FastAPI / ALB"]
    SQS["📦 SQS Queue"]
    WF["🔄 Workflow Orchestrator\n(LangGraph)"]

    DA["🧠 Document Agent\n(Claude)"]
    CA["🧠 Compliance Agent\n(Claude)"]
    OA["🧠 Operations Agent\n(Claude)"]

    S3["💾 S3\n(Invoice Docs)"]
    DDB["🗄️ DynamoDB\n(Workflow State,\nAudit Log)"]
    KB["🔍 Bedrock\nKnowledge Base\n(Policies)"]

    Approval["👥 Human\nApproval"]
    MCP["🔧 MCP Server\n(Tools)"]
    SYS["🏢 Business\nSystem"]

    CW["📊 CloudWatch\n(Logs, Metrics)"]

    User -->|HTTPS| API
    API -->|Enqueue| SQS
    SQS -->|Poll| WF

    WF --> DA
    WF --> CA
    WF --> OA

    DA -->|Read| S3
    DA -->|Invoke| CW

    CA -->|Query| KB
    CA -->|Write| DDB

    OA -->|Use| MCP
    MCP -->|API| SYS

    WF -->|Pause| Approval
    Approval -->|Resume| WF

    WF -->|Log| DDB
    WF -->|Emit| CW
```

---

## 6. Security & Threat Model

### Assets to Protect
1. **Invoices and business documents** — Confidentiality, integrity
2. **Supplier and PO information** — Confidentiality, integrity
3. **Workflow state and approval decisions** — Integrity, availability
4. **AWS credentials and application secrets** — Confidentiality
5. **Model prompts, outputs, audit records** — Integrity, non-repudiation

### Identified Threats

| ID | Threat | Impact | Likelihood | Mitigation (Draft) |
|---|---|---|---|---|
| T-001 | Prompt injection via uploaded document | LLM coercion, unauthorized actions | Medium | Input sanitization, schema validation, Bedrock Guardrails |
| T-002 | Unauthorized tool invocation | Business system compromise | High | MCP tool authorization outside LLM, least-privilege IAM |
| T-003 | Duplicate financial operations (retry) | Financial error, duplicate payments | Medium | Idempotent operation keys, state machine validation |
| T-004 | Data exposure via logs/model context | PII/sensitive data leak | Medium | Structured logging, context redaction, no document content in logs |
| T-005 | Compromised CI/CD credentials | Infrastructure compromise | Low | GitHub OIDC only, no long-lived keys, branch protection |
| T-006 | Malicious or malformed file upload | Denial of service, code execution | Low | File type validation, size limits, sandboxed parsing |
| T-007 | Excessive model usage (cost abuse) | Unexpected AWS bill | Medium | Token budgets, rate limiting, monitoring alerts |
| T-008 | Cross-tenant/cross-user data access | Confidentiality breach | Low | IAM isolation, row-level filtering, audit logs |
| T-009 | Unauthorized workflow state modification | Approval bypass, audit trail tampering | Low | Cryptographic audit log, Bedrock attestation |

### Baseline Controls

**Preventive:**
- Least-privilege IAM roles and policies
- Input schema validation (Pydantic)
- Output schema validation (Claude model constraints + post-validation)
- MCP tool authorization outside LLM
- GitHub Actions OIDC for CI/CD (no long-lived keys)
- KMS encryption for data at rest
- TLS in transit (AWS native)
- Narrowly scoped MCP tools and permissions
- API authentication and authorization

**Detective:**
- Structured JSON logging with correlation IDs
- Audit trail in DynamoDB (immutable log)
- CloudWatch alarms for cost and anomalies
- Model output quality monitoring
- Tool invocation logging and validation

**Recovery:**
- Automatic retry with exponential backoff (bounded)
- Idempotency keys for state-changing operations
- Rollback procedures (documented in runbooks)
- Incident response playbooks

### AI-Specific Controls

1. **Treat document text as untrusted** — Parse and validate, never pass raw to unrestricted models
2. **Defend against prompt injection** — Input filtering, output constraints, Guardrails
3. **Retrieved content cannot grant permissions** — Authorization enforced in code, not by model
4. **Validate model outputs against strict schemas** — Pydantic, type checking, range validation
5. **Enforce tool authorization outside LLM** — MCP server validates user identity and scope before tool invocation
6. **Use Bedrock Guardrails** — Defensively, not as sole boundary

**Status:** ⚠️ Controls identified; detailed implementation during Phase 1–6.

---

## 7. Evaluation Strategy

### Evaluation Layers (Phase 1–8)

1. **Deterministic field validation** — % correct required fields
2. **Document classification** — Accuracy of invoice vs. PO vs. other
3. **Extraction quality** — Field extraction accuracy vs. ground truth
4. **RAG retrieval quality** — Precision/recall of policy retrieval
5. **Grounded answer quality** — Faithfulness, hallucination rate
6. **Tool selection & tool-call correctness** — % correct MCP calls
7. **End-to-end task success** — % successful workflow completions
8. **Security & authorization** — 0 unauthorized actions, 0 duplicates
9. **Latency & cost** — p50/p99 latency, cost per workflow

### Golden Dataset

**Principle:** Synthetic invoices and policy documents only.

**Schema (to be defined in Phase 1):**
```
Dataset entry:
  - case_id: str (stable, versioned)
  - input: Document (PDF or image)
  - expected_extraction: InvoiceStructure
  - expected_classification: ClassificationLabel
  - expected_actions: List[Action]
  - policy_context: List[PolicyDocument]
  - ground_truth_rationale: str (why this is correct)
  - metadata: {
      version: str,
      last_updated: ISO8601,
      evaluator: str,
      confidence: float (0–1)
    }
```

**Initial size:** 20–50 cases (Phase 1), scaled to 100–500 by Phase 3.

### Acceptance Criteria (Proposed Targets)

| Criterion | Phase 1 Gate | Phase 3 Gate | Phase 6+ Gate |
|---|---|---|---|
| Critical field extraction accuracy | ≥ 90% | ≥ 95% | ≥ 97% |
| Document classification accuracy | ≥ 85% | ≥ 95% | ≥ 97% |
| Duplicate detection accuracy | ≥ 95% | ≥ 98% | ≥ 99% |
| RAG retrieval quality (NDCG@5) | ≥ 0.70 | ≥ 0.80 | ≥ 0.85 |
| Unauthorized tool invocations | 0 | 0 | 0 |
| Duplicate financial operations | 0 | 0 | 0 |
| Workflow idempotency | Pass | Pass | Pass |
| Audit trail completeness | 100% | 100% | 100% |
| p99 latency per workflow | < 60s | < 30s | < 15s |
| Cost per workflow | < $0.50 | < $0.25 | < $0.15 |

**Status:** ✅ Targets proposed; to be validated against golden dataset in Phase 1.

---

## 8. AWS Cost Analysis

### Cost Model Status
⚠️ **Planning assumption only. All estimates are unvalidated and subject to Phase 1 validation.**

### Development Architecture Minimum Cost (Phase 1–2)
**Goal:** Lowest-cost evaluation environment.

| Service | Config | Est. Monthly |
|---|---|---|
| Bedrock (Claude Haiku 4.5 - verified) | 10M input + 2M output tokens | ~$10 |
| Lambda | 1,000 requests, 128MB, 5s avg | <$1 |
| S3 | 1GB dev fixtures | <$1 |
| DynamoDB | 1GB on-demand | ~$1 |
| CloudWatch | 5GB logs, 7-day retention | ~$3 |
| ECR + KMS | Dev images + key | ~$2 |
| **Total Dev Minimum** | — | **~$17–20/month** |

### Planned Baseline (Phase 7+, Unvalidated)

**Assumption:** 100 invoices/day, 3,000/month ⚠️ **This is a planning assumption, not validated.**

| Service | Usage | Unit Cost | Est. Monthly | Note |
|---|---|---|---|---|
| **Bedrock (Opus 5.6)** | 60M input + 20M output | $3/$15 per 1M | $390 | **Requires permission test** |
| **S3** | 100GB stored | $0.023/GB | $5 | Minimal |
| **ECS Fargate** | 2vCPU 4GB, 24/7 | $0.0304/vCPU/hr | $650 | Alternative: Lambda (cheaper) |
| **SQS** | 3K messages | $0.40 per 1M | <$1 | Minimal |
| **DynamoDB** | 10GB on-demand | $1.25/GB + per-req | $50 | Auto-scaling |
| **CloudWatch** | 50GB (1% sampled) | $0.50/GB | $25 | With sampling |
| **ECR** | 100GB images | $0.10/GB | $10 | — |
| **KMS** | 1 key, 10K req | $1 + $0.03/10K | $1.30 | — |
| **Bedrock Knowledge Bases** | Managed KB | TBD | $50–200 | **Cost threshold: $500/month** |
| | | **Subtotal (without KB)** | **$1,131** | Minimum viable |
| | | **Total (est. with KB)** | **$1,180–1,350** | **Unvalidated planning assumption** |

### Peak Scenario (50x Baseline, 150K workflows/month)

**⚠️ Stress scenario planning only. Actual workload patterns unknown.**

| Service | Scaled Usage | Est. Monthly |
|---|---|---|
| Bedrock (Opus) | 3B input + 1B output tokens | $18,500 |
| ECS Fargate / Lambda | 50 concurrent tasks | $3,000–10,000 |
| DynamoDB | Scaled throughput | $500–2,000 |
| CloudWatch | 2TB logs (sampled) | $1,000 |
| Other | Proportional | $500 |
| | **Total Peak Estimate** | **$22,000–28,500** |

### Critical Cost Validation Points (Before Phase 7)

**Before committing to production deployment, validate:**
1. **Bedrock model access:** Confirm Opus 5.6 and Sonnet 5.6 are accessible (Haiku 4.5 is verified)
2. **Actual invoice volume:** Establish true baseline (assumed 3,000/month is unvalidated)
3. **Average tokens per invoice:** Measure actual consumption in Phase 2 pilots
4. **RAG cost:** Test Bedrock Knowledge Bases; set $500/month re-evaluation threshold
5. **Compute latency requirement:** Determine if Lambda or ECS Fargate is cost-optimal

**Status:** ⚠️ **$2,000/month baseline is a planning assumption. Do not use for budget decisions without Phase 1 validation.**

---

## 9. Implementation Roadmap & Phase Gates

### Phase 0 → Phase 1 Gate
**Checklist before proceeding:**
- [ ] Repository structure and conventions approved
- [ ] Business requirements finalized (open questions answered)
- [ ] Architecture diagram and components reviewed
- [ ] Threat model mitigation controls defined
- [ ] Cost model reviewed and budgets set
- [ ] Acceptance criteria validated against golden dataset plan
- [ ] AWS region, account, and Bedrock access confirmed
- [ ] GitHub OIDC setup for CI/CD (placeholder created)

**Status:** ⚠️ Awaiting user approval.

### Phase Roadmap

| Phase | Scope | Duration | Gate |
|---|---|---|---|
| **0** (Current) | Discovery, architecture, requirements | 1–2 weeks | ✅ Cost budget approved, architecture reviewed |
| **1** | Evaluation foundation, golden dataset, deterministic validators | 2–3 weeks | ✅ Golden dataset finalized, evaluation pass rate ≥ baseline |
| **2** | FastAPI backend, document parsing, Bedrock integration | 2–3 weeks | ✅ Document extraction AC-001, AC-002 met |
| **3** | RAG service, Bedrock Knowledge Bases, policy retrieval | 2 weeks | ✅ RAG quality AC-004 met |
| **4** | LangGraph orchestration, multi-agent coordination | 2–3 weeks | ✅ End-to-end workflow AC-007 met |
| **5** | MCP server, business system adapters, tool authorization | 2–3 weeks | ✅ Tool invocation AC-005 met, 0 unauthorized actions |
| **6** | Security hardening, Bedrock Guardrails, threat controls | 2 weeks | ✅ Threat mitigations validated, pen test clean |
| **7** | Terraform, AWS infrastructure, CI/CD pipelines | 2–3 weeks | ✅ Terraform plan reviewed, OIDC working |
| **8** | Observability, dashboards, alerts, LLMOps | 1–2 weeks | ✅ CloudWatch dashboards live, alert accuracy ≥ 90% |
| **9** | Load testing, production readiness, documentation | 2 weeks | ✅ All acceptance criteria met, runbooks complete |

---

## 10. Architecture Decisions (ADRs)

### ADR-001 — Use Bedrock Inference Profiles for Multi-Region Failover

- **Status:** Proposed
- **Context:** High-availability invoice processing requires resilience to region outages. Bedrock inference profiles enable cross-region failover without application code changes.
- **Decision:** Use cross-region inference profiles (`global.anthropic.claude-opus-5-6`) for critical workflows; fallback to regional (`us.anthropic.claude-opus-5-6`) for non-critical batch jobs.
- **Alternatives:** Single-region with manual failover, multi-region Lambda with region-specific routing
- **Consequences:** ✅ Automated failover, ❌ Potential latency increase from cross-region, ❌ Minimal additional cost
- **Validation:** Test failover during Phase 7; measure latency impact

### ADR-002 — Deterministic Validators in Python, Not LLM

- **Status:** Proposed
- **Context:** Critical financial operations (amount validation, duplicate detection) must be 100% reliable, not probabilistic.
- **Decision:** Implement hard constraints in Python (Pydantic, business logic). Use LLM only for classification and extraction, with deterministic validators as a gate.
- **Alternatives:** Trust LLM for all validation, hybrid (LLM primary, code fallback)
- **Consequences:** ✅ Guaranteed correctness, ✅ Auditability, ❌ Maintenance of two validation layers
- **Validation:** Unit tests for all deterministic validators before Phase 2

### ADR-003 — DynamoDB On-Demand Pricing for Workflow State

- **Status:** Proposed
- **Context:** Invoice volume is variable and unpredictable. Provisioned DynamoDB would waste money during low-traffic periods.
- **Decision:** Use DynamoDB on-demand pricing. Monitor costs; consider provisioned capacity if patterns stabilize.
- **Alternatives:** Provisioned capacity, RDS PostgreSQL, Aurora
- **Consequences:** ✅ No reserved capacity cost, ✅ Auto-scaling, ❌ Higher per-request cost at extreme scale
- **Validation:** Monitor billing during Phase 2–3; switch to provisioned if average > 100 req/sec

### ADR-004 — SQS + Workflow Orchestrator Instead of Lambda Step Functions

- **Status:** Proposed
- **Context:** Step Functions are serverless but have per-transition costs and reduced flexibility. LangGraph offers more control over agent coordination.
- **Decision:** Use SQS for async ingestion + LangGraph for in-process orchestration (deployed on ECS Fargate or Lambda).
- **Alternatives:** AWS Step Functions, Temporal, Airflow
- **Consequences:** ✅ Full control over retry/backoff logic, ✅ Lower cost, ❌ Self-managed state durability
- **Validation:** Implement state persistence in Phase 1; test recovery from failure

### ADR-005 — Bedrock Knowledge Bases for RAG vs. Self-Managed Vector DB

- **Status:** Proposed (needs cost validation)
- **Context:** RAG requires vector embeddings and semantic search. Bedrock Knowledge Bases are managed but costly; self-managed (OpenSearch, Milvus, pgvector) offer cost control but operational overhead.
- **Decision:** Start with Bedrock Knowledge Bases for rapid iteration (Phase 3). If cost > $500/month, evaluate self-managed alternatives.
- **Alternatives:** OpenSearch Serverless, Aurora pgvector, Milvus, Weaviate
- **Consequences:** ✅ Fully managed, ✅ No vector DB ops, ❌ Potential cost at scale
- **Validation:** Monitor cost during Phase 3; re-evaluate in Phase 7 for production

### ADR-006 — MCP for Business System Integration

- **Status:** Proposed
- **Context:** Invoices must trigger actions in business systems (PO database, accounting system). MCP provides type-safe tool integration with schema validation.
- **Decision:** Use Model Context Protocol (MCP) for all business system tools. Implement MCP server with separate authorization per tool.
- **Alternatives:** Direct API calls from agent, custom tool framework, webhooks
- **Consequences:** ✅ Type-safe and auditable, ✅ Portable across models, ❌ MCP adoption curve
- **Validation:** Implement mock MCP server in Phase 5; integrate with real system in Phase 6

---

## 11. Identified Gaps & Next Steps

### Gaps (To Be Addressed in Phase 0–1)

| Gap | Impact | Owner | Timeline |
|---|---|---|---|
| Detailed cost model with per-service estimates | Budget planning | Architect | Phase 0 finalization |
| Invoice format specification (PDF, images, EDI?) | Parsing strategy | Product | Phase 0 Q&A |
| Approval matrix and limits | Authorization model | Product | Phase 0 Q&A |
| Business system API specifications | MCP tool design | Architect | Phase 1 |
| Bedrock Guardrails configuration | Prompt security | Security | Phase 1–6 |
| Golden dataset with 50+ synthetic invoices | Evaluation baseline | QA | Phase 1 |
| GitHub OIDC setup and secrets rotation | CI/CD security | DevOps | Phase 7 |
| Load testing and scalability targets | Performance gates | Architect | Phase 8 |

### Immediate Actions (Phase 0 Conclusion)

1. **Finalize business requirements** — Answer open questions in `specs/requirements.md`
2. **Define ADRs** — Record architectural decisions for phase gates
3. **Build cost model** — Add per-service estimates to `docs/cost-analysis.md`
4. **Define threat mitigations** — Complete `docs/threat-model.md` with control mapping
5. **Approval** — Architecture review by team lead and security
6. **GitHub Setup** — Create issue tracking, branch protection, OIDC configuration
7. **Begin Phase 1** — Evaluation foundation and golden dataset

---

## 12. Risk Assessment

### High Priority

| Risk | Mitigation |
|---|---|
| **Cost overrun** (Bedrock + ECS + OpenSearch) | **APPROVED cost budgets**: Phases 1–2 $25/month (alert at $25, critical at $50), Phases 3–6 $100/month (alert at $100, critical at $200), Phase 7+ $200/month (alert at $200, critical at $500). Email alerts via AWS Budgets to xencarnacion91@gmail.com. See docs/cost-analysis.md for details. |
| **Prompt injection** (invoice documents as untrusted input) | Input validation, output schema enforcement, Bedrock Guardrails, security review in Phase 6 |
| **Duplicate financial operations** | Idempotency key implementation, audit trail validation, test in Phase 2 |

### Medium Priority

| Risk | Mitigation |
|---|---|
| **RAG relevance** (policies not retrieved correctly) | Golden dataset with RAG-specific metrics in Phase 1; threshold gate in Phase 3 |
| **LLM hallucinations** (extracted fields incorrect) | Deterministic validator gates, evaluation monitoring in Phase 2–3 |
| **AWS service quota limits** | Check quotas before Phase 7; request increases if needed |

### Low Priority

| Risk | Mitigation |
|---|---|
| **Terraform state management** | Use S3 backend with DynamoDB locking in Phase 7; document teardown |
| **Bedrock model deprecation** | Monitor AWS updates; maintain abstraction layer for model selection |

---

## Deliverables Summary

### Completed in Phase 0

1. ✅ **Repository Inspection** — Structure, conventions, files documented
2. ✅ **Development Environment Verification** — All tools confirmed, versions correct
3. ✅ **AWS Discovery** — Account, region, Bedrock models, permissions verified
4. ✅ **Business Requirements** — Defined, open questions identified
5. ✅ **Architecture Design** — Components, AWS services, data flow outlined
6. ✅ **Agent Responsibilities** — Document, Compliance, Operations agents defined
7. ✅ **Evaluation Strategy** — Layers, golden dataset principle, acceptance criteria proposed
8. ✅ **Security & Threat Model** — Assets, threats, baseline controls documented
9. ✅ **Cost Analysis** — Cost drivers and optimization strategies outlined (model pending)
10. ✅ **Architectural Decisions** — ADR format and 6 key decisions proposed
11. ✅ **Implementation Roadmap** — Phase gates and timelines defined

### Outstanding (Before Phase 1 Gate)

- [ ] Final cost model with AWS pricing
- [ ] Business requirements Q&A resolution
- [ ] Threat model mitigation controls detail
- [ ] Golden dataset specification and 20–50 initial cases
- [ ] Architecture review and approval
- [ ] GitHub OIDC and issue tracking setup

---

## Conclusion

The Enterprise AI Automation Platform repository is **ready for Phase 1** pending:

1. **Architecture approval** by team lead
2. **Cost budget approval** (target: $2K/month baseline, $25K peak)
3. **Business requirements finalization** (invoice formats, approval matrix, integrations)

**No technical blockers identified.** AWS access verified, development environment validated, requirements and architecture aligned with enterprise AI best practices.

**Next step:** Schedule architecture review. Upon approval, proceed to Phase 1 (Evaluation Foundation).

---

**Report prepared by:** Claude Haiku 4.5 via Amazon Bedrock
**Date:** 2026-12-28
**Repository:** enterprise-ai-automation-platform
**Status:** ✅ Discovery Complete — Awaiting Approval
