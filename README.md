# Enterprise AI Automation Platform

Production-oriented Agentic AI platform for enterprise invoice processing and purchase-order workflows, built on AWS and Anthropic Claude through Amazon Bedrock.

> **Project status:** Phase 0 — Discovery and Architecture. This repository is an initial scaffold. Application code and AWS infrastructure have not yet been implemented or deployed.

## Business objective

Automate the intake and processing of business invoices while retaining deterministic validation, policy-grounded decisions, human approval for sensitive actions, and a complete audit trail.

## Planned capabilities

- Document ingestion and structured extraction.
- RAG over enterprise policies and procedures.
- Multi-agent orchestration with LangGraph.
- MCP tools for controlled business-system access.
- Human-in-the-loop approval.
- Evaluation harness with a versioned golden dataset.
- LLMOps / AgentOps: tracing, quality, latency, and cost monitoring.
- AWS deployment using Terraform, containers, and GitHub Actions OIDC.

## Planned technology

| Area | Technology |
|---|---|
| Language | Python 3.12 |
| API | FastAPI, Pydantic |
| Models | Anthropic Claude via Amazon Bedrock |
| Orchestration | LangGraph |
| Tool protocol | MCP |
| RAG | Amazon Bedrock Knowledge Bases; vector backend selected during design |
| AWS | S3, ECS Fargate, Lambda, SQS, DynamoDB, ECR, IAM, KMS, CloudWatch |
| IaC | Terraform |
| CI/CD | GitHub Actions with OIDC |
| Testing | pytest, deterministic validators, evaluation suite |
| Local development | Docker Compose |

## Repository layout

```text
.
├── application/
│   ├── api/
│   ├── agents/
│   ├── mcp/
│   ├── rag/
│   ├── services/
│   └── tests/
├── evaluation/
│   ├── datasets/
│   ├── evaluators/
│   ├── metrics/
│   └── regression/
├── infrastructure/terraform/
│   ├── modules/
│   └── environments/
├── deployment/
│   ├── docker/
│   └── ecs/
├── security/
│   ├── iam/
│   ├── guardrails/
│   └── policies/
├── monitoring/
│   ├── dashboards/
│   └── alerts/
├── specs/
├── docs/
│   └── runbooks/
├── .claude/
│   ├── rules/
│   └── skills/
└── .github/workflows/
```

## Prerequisites

- Git.
- Python 3.12 or newer.
- Docker and Docker Compose.
- Terraform (version constraint will be finalized in Phase 0).
- AWS CLI v2.
- An AWS account and permission to inspect account identity and service availability.
- Claude Code (optional for development assistance).

Do not add AWS credentials to this repository. Use an AWS profile locally and GitHub OIDC for CI/CD.

## Local setup

```bash
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

Dependencies and runnable application commands will be added in the implementation phases.

## Engineering principles

1. Evaluation criteria and ground truth precede agent feature implementation.
2. Deterministic code validates critical financial fields and authorization.
3. Agents never receive unrestricted database or business-system access.
4. Sensitive operations require explicit authorization.
5. All state-changing operations must be auditable and idempotent.
6. No AWS resources are created without a reviewed Terraform plan and explicit approval.
7. No secrets, real customer documents, or personal data belong in Git.

## Implementation roadmap

| Phase | Scope | Status |
|---|---|---|
| 0 | Discovery, architecture, requirements, cost model | In progress |
| 1 | Evaluation foundation | Not started |
| 2 | Backend and document processing | Not started |
| 3 | RAG | Not started |
| 4 | Multi-agent orchestration | Not started |
| 5 | MCP and A2A | Not started |
| 6 | Security | Not started |
| 7 | AWS deployment with Terraform | Not started |
| 8 | LLMOps and AgentOps | Not started |
| 9 | CI/CD and production readiness | Not started |

## Documentation

- [Architecture](docs/architecture.md)
- [Architecture decisions](docs/architecture-decisions.md)
- [Requirements](specs/requirements.md)
- [Acceptance criteria](specs/acceptance-criteria.md)
- [Cost model](docs/cost-analysis.md)
- [Security](docs/security.md)
- [Threat model](docs/threat-model.md)
- [Evaluation strategy](docs/evaluation.md)
- [Deployment](docs/deployment.md)

## License

To be selected before public distribution.
