# Deployment Guide

## Current status

No AWS infrastructure or application deployment exists yet.

## Planned deployment path

1. Validate AWS identity and region.
2. Confirm Bedrock model access and quotas.
3. Review cost estimate.
4. Run Terraform formatting, validation, security checks, and plan.
5. Obtain explicit approval before applying infrastructure.
6. Build and scan container images.
7. Deploy through GitHub Actions using OIDC.
8. Run smoke tests and evaluation gates.
9. Verify dashboards and alerts.

Never run `terraform apply` or `terraform destroy` without explicit authorization.
