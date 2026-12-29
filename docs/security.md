# Security Design

## Baseline controls

- Least-privilege IAM roles.
- GitHub Actions OIDC instead of long-lived AWS keys.
- KMS encryption for supported data stores.
- TLS in transit.
- Secrets Manager for runtime secrets.
- API authentication and authorization.
- Input and output schema validation.
- Narrowly scoped MCP tools.
- Human approval for sensitive actions.
- Audit records for state changes.
- No sensitive document contents in routine logs.

## AI-specific controls

- Treat document text as untrusted.
- Defend against prompt injection.
- Do not allow retrieved content to grant permissions.
- Validate model outputs against strict schemas.
- Enforce tool authorization outside the LLM.
- Use Bedrock Guardrails where appropriate, without treating them as the only security boundary.

Detailed controls will be finalized with the threat model.
