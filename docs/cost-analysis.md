# AWS Cost Analysis

## Status

**Phase 0 cost model — Planning assumptions, not validated.** Detailed estimates pending confirmation of invoice volume, model selection, and infrastructure choices. **Do not use $2,000/month baseline for budget decisions without validation.**

## Important Disclaimers

- **Model Availability:** Cost analysis assumes Claude Opus 5.6 and Sonnet 5.6 are accessible. Claude Haiku 4.5 is verified available. Actual model access requires permission testing before development.
- **Workload Assumptions:** Baseline ($2K/month) assumes 100 invoices/day at 20K tokens/invoice—unvalidated planning assumption pending real usage patterns.
- **Infrastructure Timing:** No production infrastructure exists yet. Estimates are for planning only; actual costs will depend on Phase 1–7 architecture decisions.
- **Development vs. Production:** Cost model must be split into development (minimal cost) and production (scaled) scenarios.

## Phase 1: Evaluation Foundation — Zero Infrastructure Cost

**Goal:** Establish evaluation framework with deterministic validators running locally.

**Key principle:** Deterministic validators run locally with zero AWS dependencies. Bedrock LLM evaluation is optional and disabled by default.

### Phase 1 Core (Deterministic Evaluation)

| Component | Configuration | Est. Monthly | Rationale |
|---|---|---|---|
| **Deterministic validators** | Local Python + Pydantic | $0 | 40 synthetic test cases, no AWS services |
| **Golden dataset** | 40 JSONL fixtures | $0 | Synthetic data only, no storage required |
| **Unit tests** | pytest on laptop | $0 | >95% branch coverage, local execution |
| **Regression testing** | Baseline comparison | $0 | JSON file comparison, no external services |
| | | **Phase 1 Deterministic** | **$0** |

### Phase 1 Optional: LLM-as-a-Judge (Bedrock, Disabled by Default)

**Bedrock pricing:** $0.80 per 1M input tokens, $4.00 per 1M output tokens (Claude Haiku 4.5)

**Per-case cost (1 classification):**
- Input tokens: 300 × $0.0000008 = $0.00024
- Output tokens: 50 × $0.000004 = $0.0002
- **Per case: $0.00044 ≈ $0.0005**

**Per evaluation run (40 cases):**
- Total tokens: 14,000 (12,000 input + 2,000 output)
- Input cost: 12,000 × $0.0000008 = $0.0096
- Output cost: 2,000 × $0.000004 = $0.008
- **Per run: $0.0176 ≈ $0.02**

| Scenario | Runs/Week | Weekly Cost | Monthly Cost | Context |
|---|---|---|---|---|
| Deterministic only (default) | — | $0.00 | **$0.00** | No LLM evaluation |
| Light (1 manual test) | 1 | $0.02 | $0.08 | Occasional validation |
| Standard (CI daily + manual) | 5 | $0.10 | **$0.40** | Typical Phase 1 development |
| Moderate (heavy experimentation) | 10 | $0.20 | $0.80 | Multiple validator iterations |
| Intensive (many test variants) | 20 | $0.40 | $1.60 | Scaling up evaluation |
| Extreme (stress testing) | 50 | $1.00 | $4.00 | Unrealistic; only if heavily iterating |

**Phase 1 assumption:** Default $0.00 (deterministic only); typical optional LLM cost $0.40/month (5 runs/week); range $0.40–1.60/month if more frequent experimentation.

**Configuration:** `USE_LLM_EVALUATION=false` (default); disable Bedrock calls completely.

---

## Development Architecture — Minimum Cost (Phase 2+)

**Goal:** Lowest-cost development environment for backend application and document processing.

| Service | Dev Configuration | Est. Monthly | Rationale |
|---|---|---|---|
| **Bedrock (Claude Haiku 4.5)** | 10M input + 2M output tokens | ~$10 | Verified available; cheapest option; sufficient for dev |
| **S3 (Document storage)** | 1GB stored, 100 PUTs, 1K GETs | <$1 | Minimal; dev fixtures only |
| **Lambda (Lightweight API)** | 1,000 requests/month, 128MB, 5s avg | <$1 | Serverless, no always-on cost |
| **DynamoDB (On-demand)** | 1GB stored, minimal throughput | ~$1 | Development volume only |
| **CloudWatch** | 5GB logs, 7-day retention | ~$3 | Minimal logging, short retention |
| **ECR** | 10GB images | ~$1 | Dev container images |
| **KMS** | 1 key, <100 requests/month | ~$1 | Development key only |
| **Bedrock Knowledge Bases** | Sandbox/disabled | $0 | Use mock vector store in dev |
| **NAT Gateway** | None (not required for dev) | $0 | Public APIs sufficient for dev |
| **Secrets Manager** | 1 secret, rarely rotated | ~$0.40 | Minimal secrets in dev |
| | | **Total Dev (Phase 2+):** | **~$17–20/month** | — |

**Development Deployment:**
```
Client → AWS Lambda (FastAPI)
  → S3 (invoices)
  → Bedrock (Claude Haiku 4.5)
  → DynamoDB (workflow state)
  → CloudWatch (logs)
```

## Baseline Scenario — Planned Development Scale (Phase 7+)

**Assumption:** 100 invoices/day, 3,000/month (unvalidated)

| Service | Usage | Unit Cost | Est. Monthly | Notes |
|---|---|---|---|---|
| **Bedrock (Claude Opus 5.6)** | 60M input + 20M output tokens | $3/$15 per 1M | $390 | **Requires permission testing** |
| **S3 (Document storage)** | 100GB stored, 3K PUTs, 10K GETs | $0.023/GB, $0.000005/req | $5 | Lifecycle policies |
| **ECS Fargate** | 1× 2vCPU, 4GB, 24/7 | $0.0304/vCPU/hr | $650 | Alternative: Lambda (lower cost) |
| **SQS** | 3,000 messages/month | $0.40 per million | <$1 | Async ingestion |
| **DynamoDB** | 10GB stored, on-demand | $1.25/GB + per-request | $50 | Auto-scaling |
| **ECR** | 100GB images | $0.10/GB | $10 | Prod images |
| **CloudWatch** | 50GB logs, 30-day retention | $0.50/GB ingestion | $25 | Sampling enabled (1% kept) |
| **KMS** | 1 key, 10K requests | $1/key + $0.03/10K | $1.30 | Encryption at rest |
| **Bedrock Knowledge Bases** | Sandbox/small vector store | Pricing TBD | $50–200 | **Cost threshold alert at $500/month** |
| **NAT Gateway** | Only if private required | $45 + data transfer | — | Avoid unless compliance mandates |
| | | **Subtotal (without KB)** | **~$1,131** | **Minimum viable** |
| | | **Total (with KB estimate)** | **~$1,180–1,350** | **Planning assumption only** |

## Peak Scenario — Stress Load (50x Baseline, 150K workflows/month)

**⚠️ Unvalidated assumption for capacity planning only.**

| Service | Scaled Usage | Est. Monthly | Notes |
|---|---|---|---|
| **Bedrock (Opus)** | 3B input + 1B output tokens | $18,500 | Major driver; evaluate model tiering |
| **ECS Fargate / Lambda** | 50 concurrent tasks or ProvisionedConcurrency | $3,000–10,000 | Trade-off: Fargate vs. Lambda evaluation |
| **DynamoDB** | 500GB stored, higher throughput | $500–2,000 | On-demand; monitor for provisioned alternative |
| **CloudWatch** | 2TB logs | $1,000 | Critical: implement aggressive sampling |
| **S3 & Other** | Proportional | $500 | — |
| | | **Total Peak Estimate** | **$22,000–28,500** | **Planning assumption only** |

## Cost Optimization Strategies

### Model Selection (Phase-Based Strategy)

| Phase | Model | Use Case | Estimated Cost Impact |
|---|---|---|---|
| 1–2 (Dev) | Claude Haiku 4.5 (verified) | Development, evaluation, testing | Baseline: ~$10–20/month |
| 3–5 (Pilot) | Claude Sonnet 5.6 (test access) | Balanced quality/cost extraction, classification | Pilot: ~$500–1,000/month |
| 6–9 (Prod) | Claude Opus 5.6 (test access) | Production quality; best extraction accuracy | Production: ~$2,000–5,000/month |

**Critical:** Test actual access to Opus 5.6 and Sonnet 5.6 before committing to cost model.

### Prompt Caching (40–50% token savings)
- Policy documents and templates are static and cacheable
- Cache system prompts and enterprise policies using Bedrock API cache control
- **Estimated savings:** 40–50% of input tokens for RAG-heavy workflows
- **Implementation:** Phase 2–3, requires Bedrock API update

### Batch Processing
- Use Lambda or batch-triggered workflows for non-urgent invoices
- Batch 10–50 invoices per async job
- **Estimated savings:** 15–20% reduction in overhead costs

### DynamoDB Optimization
- Start with on-demand pricing (auto-scales)
- Monitor; switch to provisioned capacity if sustained > 100 req/sec
- Provisioned alternative: ~$400–600/month vs. on-demand scaling
- TTL policy: auto-expire workflow state after 90 days

### Bedrock Knowledge Bases Cost Threshold
- **Alert at $400/month; re-evaluate if > $500/month**
- Alternatives if cost exceeds threshold:
  - **Aurora pgvector:** ~$300–400/month managed PostgreSQL
  - **DynamoDB Vector Search (embedded):** ~$50–100/month DIY approach
  - **Titan Embeddings + DynamoDB:** ~$100–200/month managed embeddings

### CloudWatch Cost Control
- Sampling: Retain 1% of logs, discard 99%
- Retention: 7 days (dev), 30 days (staging), 90 days (production)
- **Potential savings:** 70–90% of CloudWatch costs with sampling

### Infrastructure Scaling Strategy
- **Phase 1–2 (Dev):** Lambda + on-demand DynamoDB only (~$20/month)
- **Phase 3–5 (Pilot):** Add ECS Fargate with auto-scaling (~$500–800/month)
- **Phase 6–9 (Production):** Full stack, possibly provisioned DynamoDB (~$1,500–3,000/month)

## AWS Pricing Sources & Assumptions

| Service | Source | Development | Baseline (Unvalidated) |
|---|---|---|---|
| Bedrock (Haiku 4.5) | AWS pricing page | $0.80/$4 per 1M tokens | Verified available |
| Bedrock (Opus 5.6) | AWS pricing page | $3/$15 per 1M tokens | **Requires permission test** |
| S3 | Standard tier | <$1/month dev | $5/month planned |
| Lambda | On-demand | <$1/month dev | <$1/month planned |
| ECS Fargate | $0.0304/vCPU/hour | $0 (dev uses Lambda) | $650/month planned |
| DynamoDB | On-demand pricing | ~$1/month dev | $50/month planned |
| CloudWatch | $0.50/GB ingestion | $3/month sampled dev | $25/month planned (sampled) |
| KMS | $1/key + $0.03/10K req | ~$1/month | ~$1.30/month |

**⚠️ Important:** AWS pricing changes quarterly. Verify current rates in AWS pricing console. Planned baseline ($1,180–1,350) is an unvalidated assumption pending real usage data.

## Cost Budgets & Alerts — APPROVED PHASE-BASED CONTROLS

### Important Distinction: Alerts vs. Spending Restrictions

⚠️ **Alert thresholds** = monitoring only (email notifications via AWS Budgets)
❌ **Critical thresholds** = manual investigation required (not automatic spending block)

**AWS Budgets is advisory**, not a hard spending limit. Manual intervention required at critical threshold.

### Phase-Based Budget Targets (APPROVED)

| Phase | Budget | Alert Threshold | Critical Threshold | Spending at Alert | Spending at Critical |
|---|---|---|---|---|---|
| **1–2** | $25/month | 100% | 200% | $25 | $50 |
| **3–6** | $100/month | 100% | 200% | $100 | $200 |
| **7+** | $200/month | 100% | 250% | $200 | $500 |

**Threshold Logic:**
- Alert at 100% = spend reaches budget limit (time to review)
- Critical at 200–250% = spend significantly exceeds budget (halt work, investigate)

### Budget Alert Configuration — DOCUMENTATION EXAMPLE ONLY

⚠️ **The following AWS CLI commands are configuration examples for Phase 7.**
⚠️ **Do NOT execute these commands during Phase 1–6.**
⚠️ **No AWS resources will be created or modified by this documentation.**

**Prerequisite: Create SNS Topic (Phase 7, one-time setup)**

```bash
# DOCUMENTATION EXAMPLE — Do not execute
aws sns create-topic \
  --name enterprise-ai-platform-cost-alerts \
  --region us-east-1

# Output: arn:aws:sns:us-east-1:696226359778:enterprise-ai-platform-cost-alerts
# Save this ARN for the next step
```

**Subscribe Email to SNS Topic (Phase 7, one-time setup)**

```bash
# DOCUMENTATION EXAMPLE — Do not execute
# Replace TOPIC_ARN with the value from above
TOPIC_ARN="arn:aws:sns:us-east-1:696226359778:enterprise-ai-platform-cost-alerts"

aws sns subscribe \
  --topic-arn $TOPIC_ARN \
  --protocol email \
  --notification-endpoint xencarnacion91@gmail.com

# IMPORTANT: AWS sends confirmation email to xencarnacion91@gmail.com
# Must click confirmation link in email for notifications to work
# Confirmation link expires after 3 days
```

**Create Phase 1–2 Budget with Alert & Critical Thresholds**

```bash
# DOCUMENTATION EXAMPLE — Do not execute
# Phase 1–2: $25 budget, alert at 100% ($25), critical at 200% ($50)

aws budgets create-budget \
  --account-id 696226359778 \
  --budget '{
    "BudgetName": "enterprise-ai-automation-platform-phase-1-2",
    "BudgetLimit": {"Amount": "25", "Unit": "USD"},
    "TimeUnit": "MONTHLY",
    "BudgetType": "COST"
  }' \
  --notifications-with-subscribers '[
    {
      "Notification": {
        "ComparisonOperator": "GREATER_THAN_OR_EQUAL_TO",
        "NotificationType": "ACTUAL",
        "Threshold": 100,
        "ThresholdType": "PERCENTAGE"
      },
      "Subscribers": [{
        "SubscriptionType": "EMAIL",
        "Address": "xencarnacion91@gmail.com"
      }]
    },
    {
      "Notification": {
        "ComparisonOperator": "GREATER_THAN_OR_EQUAL_TO",
        "NotificationType": "ACTUAL",
        "Threshold": 200,
        "ThresholdType": "PERCENTAGE"
      },
      "Subscribers": [{
        "SubscriptionType": "EMAIL",
        "Address": "xencarnacion91@gmail.com"
      }]
    }
  ]'
```

**Create Phase 3–6 Budget with Alert & Critical Thresholds**

```bash
# DOCUMENTATION EXAMPLE — Do not execute
# Phase 3–6: $100 budget, alert at 100% ($100), critical at 200% ($200)

aws budgets create-budget \
  --account-id 696226359778 \
  --budget '{
    "BudgetName": "enterprise-ai-automation-platform-phase-3-6",
    "BudgetLimit": {"Amount": "100", "Unit": "USD"},
    "TimeUnit": "MONTHLY",
    "BudgetType": "COST"
  }' \
  --notifications-with-subscribers '[
    {
      "Notification": {
        "ComparisonOperator": "GREATER_THAN_OR_EQUAL_TO",
        "NotificationType": "ACTUAL",
        "Threshold": 100,
        "ThresholdType": "PERCENTAGE"
      },
      "Subscribers": [{
        "SubscriptionType": "EMAIL",
        "Address": "xencarnacion91@gmail.com"
      }]
    },
    {
      "Notification": {
        "ComparisonOperator": "GREATER_THAN_OR_EQUAL_TO",
        "NotificationType": "ACTUAL",
        "Threshold": 200,
        "ThresholdType": "PERCENTAGE"
      },
      "Subscribers": [{
        "SubscriptionType": "EMAIL",
        "Address": "xencarnacion91@gmail.com"
      }]
    }
  ]'
```

**Create Phase 7+ Budget with Alert & Critical Thresholds**

```bash
# DOCUMENTATION EXAMPLE — Do not execute
# Phase 7+: $200 budget, alert at 100% ($200), critical at 250% ($500)

aws budgets create-budget \
  --account-id 696226359778 \
  --budget '{
    "BudgetName": "enterprise-ai-automation-platform-prod",
    "BudgetLimit": {"Amount": "200", "Unit": "USD"},
    "TimeUnit": "MONTHLY",
    "BudgetType": "COST"
  }' \
  --notifications-with-subscribers '[
    {
      "Notification": {
        "ComparisonOperator": "GREATER_THAN_OR_EQUAL_TO",
        "NotificationType": "ACTUAL",
        "Threshold": 100,
        "ThresholdType": "PERCENTAGE"
      },
      "Subscribers": [{
        "SubscriptionType": "EMAIL",
        "Address": "xencarnacion91@gmail.com"
      }]
    },
    {
      "Notification": {
        "ComparisonOperator": "GREATER_THAN_OR_EQUAL_TO",
        "NotificationType": "ACTUAL",
        "Threshold": 250,
        "ThresholdType": "PERCENTAGE"
      },
      "Subscribers": [{
        "SubscriptionType": "EMAIL",
        "Address": "xencarnacion91@gmail.com"
      }]
    }
  ]'
```

### Email Notification Requirements

**SNS Email Confirmation:**
- After running SNS subscribe command, AWS sends confirmation email to xencarnacion91@gmail.com
- **Must click confirmation link** in email for notifications to activate
- Confirmation link expires after 3 days (re-subscribe if needed)

**Budget Notification Behavior:**
- Email sent when actual spending reaches alert threshold (100% = budget limit)
- Second email sent when actual spending reaches the phase-specific critical threshold:
  - Phases 1–2: 200% ($50)
  - Phases 3–6: 200% ($200)
  - Phase 7+: 250% ($500)
- Emails sent once per day maximum (even if threshold crossed multiple times)
- No automatic spending block (manual investigation required at critical threshold)

## Required Before Deployment

- ✅ Confirm AWS region (us-east-1) and account (696226359778)
- ⚠️ **Test Bedrock model access** (Opus 5.6, Sonnet 5.6) before Phase 2
- ⚠️ **Validate cost assumptions** against actual invoice volume in Phase 1
- [ ] Define development cost budget and alerts (recommend $50/month threshold)
- [ ] Define production cost budget and alerts (pending Phase 1 baseline)
- [ ] Document teardown steps for each service
- [ ] Establish cost monitoring cadence (weekly review recommended)

## Teardown & Cost Recovery

**When deprovisioning (end of project or cost control):**

1. Delete SQS queues: ~immediate
2. Delete DynamoDB table: ~immediate (set TTL first)
3. Delete S3 buckets: Verify empty, then delete
4. Scale ECS service to 0 tasks: ~15 minutes
5. Delete ALB/NLB: ~15 minutes
6. Delete NAT Gateway (if deployed): ~5 minutes ($45 recovery)
7. Delete Bedrock Knowledge Base: ~10 minutes
8. Deregister ECR images: ~5 minutes
9. Delete KMS key: Schedule deletion 7–30 days (recovers key cost)

**Estimated monthly savings after teardown:** $1,180–1,350 (or $22–28K at peak)
