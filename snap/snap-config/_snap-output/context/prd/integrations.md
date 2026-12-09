---
type: Integration Point Set
title: "Smart Contract Orchestrator (SCO) — Integration Points"
description: "External systems the product depends on"
resource: "plan:02-master-prd/Master_PRD.md"
tags: [integrations, prd]
timestamp: "2026-12-09"
snapct:
  status: proposed
  source_commit: "planned by snapct-intake"
  parent: ./index.md
---

# Integration Points

## External services

| Service | Kind | Note | Source | Confidence |
|---|---|---|---|---|
| Okta (OIDC) | authentication | M2; demo credentials in M1; tenant, clientID and redirect set at build (D-014) | `plan:02-master-prd/Master_PRD.md#73-external-integrations` | needs-confirmation |
| Polygon Amoy via third-party RPC provider | blockchain / chain access | provider and funding route open; RPC treated as untrusted | `plan:02-master-prd/Master_PRD.md#73-external-integrations` | needs-confirmation |
| AWS KMS | signing keys (secp256k1) | one key in POV (D-016) | `plan:02-master-prd/Master_PRD.md#73-external-integrations` | needs-confirmation |
| AWS Secrets Manager, S3 Object Lock, RDS PostgreSQL, ECS/ECR, CloudFront, WAF, Route 53, ALB | cloud platform |  | `plan:02-master-prd/Master_PRD.md#73-external-integrations` | needs-confirmation |
| IHS Markit Artifactory | image registry |  | `plan:02-master-prd/Master_PRD.md#73-external-integrations` | needs-confirmation |
| SNS + SQS | queue (api to worker signal) | M3; Kafka/MSK dropped (D-015) | `plan:02-master-prd/Master_PRD.md#73-external-integrations` | needs-confirmation |
| CloudWatch, CloudTrail, Splunk (OTel) | logs, metrics, alarms | Splunk endpoints from S&P; forwarding method TBC | `plan:02-master-prd/Master_PRD.md#73-external-integrations` | needs-confirmation |
| Wiz, Checkmarx, Dependabot, CodeQL, Slither | security scanners |  | `plan:06-quality/NFR.md#non-functional-requirements-register` | needs-confirmation |
| GitHub Actions | CI/CD | in place (D-041) | `plan:02-master-prd/Master_PRD.md#73-external-integrations` | needs-confirmation |
| T-REX factory, DVD Transfer Manager, SCO claim issuer, EURD test token | smart contracts | GPL-3.0 for POV (D-022) | `plan:02-master-prd/Master_PRD.md#73-external-integrations` | needs-confirmation |
| Investor EOA wallet (for example MetaMask; scripted EOA in POV) | wallet | no investor UI (D-020) | `plan:02-master-prd/Master_PRD.md#73-external-integrations` | needs-confirmation |
| Playwright, Hardhat node, Testcontainers | test tooling |  | `plan:06-quality/Testing_Strategy.md#2-test-levels` | needs-confirmation |
| Notification channel: investor notification is an email-like message recorded in a log; operator alert is a visible message | notification channel |  | `plan:02-master-prd/Master_PRD.md#m3-f11-settlement-failure-handling-and-retry` | needs-confirmation |
