# Architecture — Initial Design

## Status

Draft. To be validated in Phase 0 before implementation or provisioning.

## Business workflow

1. An invoice is uploaded.
2. The document is stored and identified.
3. Document extraction produces a typed representation.
4. Deterministic validators check required fields, amounts, and formats.
5. RAG retrieves relevant policies and supplies attributable context.
6. The compliance workflow classifies the case.
7. Cases requiring approval are paused for a human decision.
8. Authorized operations are executed through narrowly scoped tools.
9. State transitions and decisions are audited.

## Logical components

- API / ingestion service: authenticated request entry point.
- Document Agent: extraction and classification assistance.
- RAG service: policy retrieval and source attribution.
- Compliance Agent: policy interpretation with deterministic validation.
- Operations Agent: requests permitted business actions.
- MCP server: typed, authorized tool interface.
- Workflow orchestrator: state, routing, retries, and approval pauses.
- Evaluation harness: golden datasets, metrics, and release gates.
- Observability: traces, logs, metrics, cost, and latency.

## Initial AWS candidates

S3, ECS Fargate, Lambda, SQS, DynamoDB, ECR, IAM, KMS, CloudWatch, Bedrock, and a Bedrock Knowledge Bases-compatible vector backend.

Final service selection, network topology, and cost model must be confirmed before Terraform implementation.

## Architecture diagram

```mermaid
flowchart TD
    U[User / Enterprise System] --> API[FastAPI]
    API --> Q[SQS]
    Q --> WF[Workflow Orchestrator]
    WF --> DA[Document Agent]
    DA --> S3[(Amazon S3)]
    WF --> RAG[RAG Retrieval]
    RAG --> KB[Bedrock Knowledge Base]
    WF --> CA[Compliance Agent]
    CA --> H[Human Approval]
    H --> OA[Operations Agent]
    OA --> MCP[MCP Server]
    MCP --> SYS[Business System Adapter]
    WF --> DB[(DynamoDB Workflow State)]
    WF --> OBS[Logs / Metrics / Traces]
    EVAL[Evaluation Harness] --> GATE[Release Quality Gate]
```

## Important design constraints

- LLM output is untrusted input until schema-validated.
- Authorization is enforced outside the model.
- Tool access is least-privilege and operation-specific.
- Sensitive actions require human approval.
- Retries must not duplicate state-changing operations.
- Documents and logs must not expose secrets or unnecessary PII.
