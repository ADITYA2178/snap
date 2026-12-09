---
type: System Constraint Set
title: "Smart Contract Orchestrator (SCO) — System Constraints"
description: "Limits that apply to the product"
resource: "plan:02-master-prd/Master_PRD.md"
tags: [constraints, prd]
timestamp: "2026-12-09"
snapct:
  status: proposed
  source_commit: "planned by snapct-intake"
  parent: ./index.md
---

# System Constraints

| # | Constraint | Source | Confidence |
|---|---|---|---|
| 1 | Engagement window 19-Oct-2026 to 22-Jan-2027 (WBS v3 rebaseline). Milestones M0 30-Oct, M1 27-Nov, M2 11-Dec, M3 01-Jan (review 04-Jan), M4 22-Jan. | `plan:02-master-prd/Master_PRD.md#24-constraints` | needs-confirmation |
| 2 | Access to the S&P tenant (AWS accounts, Okta clientID, Splunk endpoints) is on the critical path. | `plan:02-master-prd/Master_PRD.md#24-constraints` | needs-confirmation |
| 3 | No GPL Solidity compiled or linked into off-chain processes. NonCommercial-licensed T-REX compliance modules are excluded. | `plan:02-master-prd/Master_PRD.md#24-constraints` | needs-confirmation |
| 4 | Holiday windows (25-Dec, 01-Jan) have no S&P sessions. | `plan:02-master-prd/Master_PRD.md#24-constraints` | needs-confirmation |
| 5 | Both tokens in DvP must be on the same chain. | `plan:02-master-prd/Master_PRD.md#24-constraints` | needs-confirmation |
| 6 | Testnet only (Polygon Amoy). The chain adapter refuses a mainnet chain id unless an explicit controlled flag is set. Chain id, RPC endpoint and contract addresses are configuration. | `plan:06-quality/NFR.md#non-functional-requirements-register` | needs-confirmation |
| 7 | Synthetic or masked data only. EURD is a test token, not real cash. | `plan:02-master-prd/Master_PRD.md#23-assumptions` | needs-confirmation |
| 8 | Hosting and tooling: ECS (Fargate), Java 21, IHS Markit Artifactory, Checkmarx, Terraform IaC, internal ALB, Angular 22 on S3/CloudFront, RDS PostgreSQL (schema per module), one Spring Boot (Spring Modulith) image run in api and worker roles. | `plan:02-master-prd/Master_PRD.md#32-high-level-functional-architecture` | needs-confirmation |
| 9 | Single worker task (exactly one) bounded by RPC rate limits. Single region. | `plan:02-master-prd/Master_PRD.md#32-high-level-functional-architecture` | needs-confirmation |
| 10 | Out of scope: third-party security audit, penetration test, performance engineering, production deployment, second region, registrar integration, investor UI, secondary market, cross-chain settlement, corporate actions, omnibus custodian wallets. | `plan:02-master-prd/Master_PRD.md#22-out-of-scope` | needs-confirmation |
| 11 | Five contract capabilities only (Whitelist transfer, Registrar approval, Mint authority, Transfer lock, Freeze wallet). Mapping rejects any other value. | `plan:02-master-prd/Master_PRD.md#appendix-a-glossary` | needs-confirmation |
| 12 | One wallet per investor. Single POV user. | `plan:02-master-prd/Master_PRD.md#23-assumptions` | needs-confirmation |
