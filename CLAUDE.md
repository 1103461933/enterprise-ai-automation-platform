# CLAUDE.md — Enterprise AI Automation Platform

## Project status
Phase 0 (Discovery and Architecture). Do not assume application features or AWS resources exist.

## Mission
Build a secure, observable, evaluated, cost-conscious Agentic AI platform for enterprise invoice processing on AWS.

## Working rules
- Read relevant files before changing them.
- Work in small, reviewable increments.
- Follow the phase roadmap in `README.md`.
- Do not skip specifications or acceptance criteria.
- Do not claim tests, deployments, or evaluations passed unless executed and evidenced.
- Never run `terraform apply`, `terraform destroy`, or other billable AWS provisioning actions without explicit user authorization.
- Before cloud provisioning, verify AWS identity, region, model access, quotas, cost assumptions, and the Terraform plan.
- Never print, commit, or log credentials, tokens, secrets, or sensitive document contents.
- Never use real customer or patient data in test fixtures. Use synthetic data.
- Critical financial fields, authorization, idempotency, and policy constraints must be enforced by deterministic code, not LLM judgment alone.
- Sensitive business operations require human authorization.
- Keep agent tools narrowly scoped and validate every tool input and output.
- Add or update tests for every business-critical behavior.
- Document material architecture decisions in `docs/architecture-decisions.md`.

## Preferred engineering conventions
- Python 3.12.
- Type hints for public functions.
- Pydantic for external data validation.
- Structured JSON logging with correlation IDs.
- Explicit timeouts and bounded retries.
- Idempotency for state-changing operations.
- Least-privilege IAM.
- Environment-based configuration; `.env` is local-only and ignored by Git.
- Use Ruff and pytest when configured.

## Phase 0 instructions
First inspect the repository and available local tooling. Produce and review:
1. Business and system requirements.
2. Architecture diagrams.
3. Component responsibilities and data flows.
4. Security and threat model.
5. Evaluation strategy and release gates.
6. AWS prerequisites and service availability checks.
7. Cost assumptions and cost risks.
8. Implementation plan and acceptance criteria.

Do not create AWS infrastructure during Phase 0.

## Definition of done
A change is done only when its acceptance criteria are met, relevant tests are run, results are reported accurately, and documentation is updated.
