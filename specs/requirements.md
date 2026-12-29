# System Requirements — Draft

## Business requirements

- BR-001: The system shall accept invoice documents through an authenticated interface.
- BR-002: The system shall extract invoice fields into a validated structured representation.
- BR-003: The system shall identify missing or inconsistent information.
- BR-004: The system shall compare invoice information with approved business policies.
- BR-005: The system shall identify duplicate invoices.
- BR-006: The system shall route cases requiring human review to an approval step.
- BR-007: The system shall execute sensitive business operations only after authorization.
- BR-008: The system shall retain an auditable record of workflow decisions and state changes.

## Non-functional requirements

- NFR-001: All external inputs and model outputs shall be schema-validated.
- NFR-002: State-changing operations shall be idempotent.
- NFR-003: The system shall support recovery from transient failures.
- NFR-004: Secrets shall not be stored in source control or routine logs.
- NFR-005: The system shall expose correlation IDs for workflow observability.
- NFR-006: Evaluation results shall be reproducible against versioned datasets.
- NFR-007: AWS infrastructure shall be managed through Terraform.
- NFR-008: CI/CD shall use short-lived AWS credentials through OIDC.
- NFR-009: Development and test environments shall use synthetic data.
- NFR-010: The architecture shall document cost drivers and teardown procedures.

## Open questions

- Which invoice formats are in scope for the first release?
- What is the source of truth for suppliers and purchase orders?
- Which actions require human approval, and what are the approval limits?
- What authentication mechanism is required for API clients?
- What data retention and residency constraints apply?
