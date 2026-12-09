---
type: NFR Set
title: "Smart Contract Orchestrator (SCO) — Non-Functional Requirements"
description: "Non-functional requirements, grouped by category"
resource: "plan:02-master-prd/Master_PRD.md"
tags: [nfr, prd]
timestamp: "2026-12-09"
snapct:
  status: proposed
  source_commit: "planned by snapct-intake"
  parent: ./index.md
---

# Non-Functional Requirements

Planner IDs are kept in the `Ref` column. They are references, not lake IDs.

## 1. Performance

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-1 | NFR-001 | product-wide (M2 to M4) | Termsheet to deployed suite in under 30 minutes of user time for a standard structure. | Confirmed (D-021) | `plan:06-quality/NFR.md#non-functional-requirements-register` |
| NFR-2 | NFR-002 | product-wide (M2); M2-F14 (measured on QA and recorded, not pass or fail) | Suite deployment confirmed within 2 minutes on Polygon Amoy. | Confirmed (D-021) | `plan:06-quality/NFR.md#non-functional-requirements-register`, `plan:02-master-prd/Master_PRD.md#M2-F14` |
| NFR-3 | NFR-003 | product-wide (M3); M3-F10 (a target to record, not a pass condition) | Settlement confirmed within 60 seconds of investor acceptance. | Confirmed (D-021) | `plan:06-quality/NFR.md#non-functional-requirements-register`, `plan:02-master-prd/Master_PRD.md#M3-F10-FR-453` |
| NFR-36 | - | M2-F01 | With a valid Okta session the identity check completes within 5 seconds (configurable by the product owner). | verified: planned by snapct-intake; confirmed: needs-confirmation | `plan:02-master-prd/Master_PRD.md#M2-F01-AC04` |
| NFR-37 | - | M2-F01 | The flow from Next to the Deal Calendar completes within 15 seconds (configurable by the product owner), with no screen stuck on a spinner. | verified: planned by snapct-intake; confirmed: needs-confirmation | `plan:02-master-prd/Master_PRD.md#M2-F01-AC05` |

## 2. Explainability

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-4 | NFR-004 | product-wide (M1 to M3) | 100% of obligations carry an explanation and a source rule. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 3. Scalability

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-5 | NFR-005 | product-wide (M2) | api role scales out (1..n tasks). Worker is a single task bounded by RPC rate limits. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 4. Security - keys

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-6 | NFR-006 | product-wide (M2) | No platform private key in app, config or DB. All platform signing in AWS KMS. Only the worker IAM role has kms:Sign. Keys are never exported. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 5. Security - transport/edge

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-7 | NFR-007 | product-wide (M1) | TLS everywhere. Only CloudFront is public, behind WAF. App and DB in private subnets. Worker reaches RPC through NAT. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 6. Authentication

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-8 | NFR-008 | product-wide (M1 to M2); M2-F01 | Okta (OIDC) with short-lived tokens. M1 uses demo credentials. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register`, `plan:02-master-prd/Master_PRD.md#M2-F01-security-permissions` |

## 7. Authorization

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-9 | NFR-009 | product-wide (M2); M2-F01 | Deny-by-default on every endpoint. Acting user recorded on every write and audit entry. Single user, no roles. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register`, `plan:02-master-prd/Master_PRD.md#M2-F01-security-permissions` |

## 8. Input validation

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-10 | NFR-010 | product-wide (M2 to M3); M2-F09 | Server-side validation on every API input. Allocation and evidence files limited by size and type, parsed safely, formula injection neutralised, wallet addresses validated. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register`, `plan:02-master-prd/Master_PRD.md#m2-f09--allocation-rows-validation--reconciliation` |
| NFR-38 | - | M2-F07, M2-F09 | Output encoding prevents script execution in Transfer Notes and allocation row values. Values are shown as plain text. Length is enforced on the server. An XSS negative test covers Transfer Notes. | verified: planned by snapct-intake; confirmed: needs-confirmation | `plan:02-master-prd/Master_PRD.md#M2-F07-security--permissions` and `plan:02-master-prd/Master_PRD.md#M2-F07-dod` |

## 9. Secrets

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-11 | NFR-011 | product-wide (M1) | Secrets in Secrets Manager (KMS-encrypted). None in repo, images, env files or CI logs. Secret scan blocks build. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 10. Data privacy

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-12 | NFR-012 | product-wide (M1) | Synthetic or masked data only. No personal or production data. Data-load script rejects non-synthetic fixtures. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 11. Environment safety

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-13 | NFR-013 | product-wide (M2) | Testnet only. Chain adapter refuses a mainnet chain id unless an explicit controlled flag is set. Chain id, RPC endpoint and contract addresses are configuration. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 12. Signing policy

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-14 | NFR-014 | product-wide (M2); M3-F15 (S-04 negative tests) | Every signing request matches a Queued ChainInstruction. Each key may call only its allowed contracts and functions. Anything else is refused and alerts. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register`, `plan:02-master-prd/Master_PRD.md#M3-F15 Security and permissions` |

## 13. Browser hardening

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-15 | NFR-015 | product-wide (M2); M2-F01 | Strict CSP, no inline script, no tokens in local storage, secure HttpOnly cookies where used. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register`, `plan:02-master-prd/Master_PRD.md#M2-F01-security-permissions` |

## 14. Logging

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-16 | NFR-016 | product-wide (M2); M3-F15 (S-12) | No secrets, tokens or key material in logs. Correlation id from browser through api into each ChainInstruction. Structured JSON logs. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register`, `plan:02-master-prd/Master_PRD.md#M3-F15 Security and permissions` |

## 15. Supply chain and static analysis

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-17 | NFR-017 | product-wide (M1 to M2); M3-F05 (M3 report pack, D-035) | Pinned dependencies, SBOM, Dependabot (Java, Angular, contracts), vulnerability scan fails build above agreed severity, CodeQL (Java, TypeScript), Slither with no unresolved high findings. Checkmarx, Wiz, Dependabot and CodeQL reports per milestone from M2. | Confirmed (D-031, D-035); severity threshold per Checkmarx policy | `plan:06-quality/NFR.md#non-functional-requirements-register`, `plan:02-master-prd/Master_PRD.md#M3-F05` |
| NFR-40 | - | M3-F05 | Manual audit of the contract code with no high vulnerability. Slither is not run in CI. The audit record is the S-14 evidence. | verified: planned by snapct-intake; confirmed: needs-confirmation | `plan:02-master-prd/Master_PRD.md#M3-F05` |

## 16. Transaction safety

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-18 | NFR-018 | product-wide (M2) | Single sender per key (PostgreSQL advisory lock), nonce management, idempotency key, finalized blocks before Confirmed, retry max 3 for send errors, reverts never auto-retried. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 17. Untrusted RPC

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-19 | NFR-019 | product-wide (M3) | Verify receipts and logs against expected contract and event signature. De-duplicate by tx hash and log index. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 18. Rate limiting

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-20 | NFR-020 | product-wide (M2) | Rate limiting and request size limits on public endpoints (WAF and app). | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 19. Labelling

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-21 | NFR-021 | product-wide (M2 to M3) | Pilot tokens labelled testnet. Mock cash labelled mock in UI and contract metadata. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 20. Availability and reliability

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-22 | NFR-022 | product-wide (M2); M3-F15 (runbooks before M3 exit) | Single region. Single worker accepted as bottleneck with restart and replay runbooks (advisory-lock hand-over, resume from PostgreSQL cursor, re-drive instructions, SNS+SQS replay). No availability SLA stated. | Confirmed (mechanisms); SLA TBD - deferred by owner (D-037) | `plan:06-quality/NFR.md#non-functional-requirements-register`, `plan:02-master-prd/Master_PRD.md#M3-F15 Definition of Done` |

## 21. Audit logging

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-23 | NFR-023 | product-wide (M3); M3-F12 (tamper test, 90-day anchor retention) | Append-only hash-chained audit log. Only the worker appends. DB user cannot UPDATE or DELETE. Latest hash anchored to S3 Object Lock (governance mode, 90-day retention). Verify job fails on tampering. | Confirmed (D-021) | `plan:06-quality/NFR.md#non-functional-requirements-register`, `plan:02-master-prd/Master_PRD.md#M3-F12` |
| NFR-39 | - | M2-F07 | Configuration is audited by the step-completion record only. No extra audit record is written on save. | verified: planned by snapct-intake; confirmed: needs-confirmation | `plan:02-master-prd/Master_PRD.md#M2-F07-security--permissions` |

## 22. Monitoring

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-24 | NFR-024 | product-wide (M2) | Alarms for failed or stuck transaction, reconciliation mismatch, failed audit verify, off-policy signing request, SQS backlog or consumer lag, indexer lag vs finalized head, API error rate and latency. CloudTrail alarms on KMS, IAM and Secrets Manager changes. Chain-health metrics. | Confirmed (Splunk forwarding method TBC) | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 23. Maintainability

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-25 | NFR-025 | product-wide (M1 onward) | Spring Modulith boundary verification in build. OpenAPI contract-first with client drift check. Repeatable Flyway migrations. Configuration via environment variables and Secrets Manager only. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 24. Accessibility

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-26 | NFR-026 | product-wide | No accessibility requirement stated in sources. | TBD - deferred by owner (D-037) | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 25. Backup and recovery

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-27 | NFR-027 | product-wide (M2) | Daily RDS snapshot. Demo state reproducible from seed script (reset runbook). RDS PITR and Multi-AZ for UAT proposed, subject to cost. | Confirmed / Proposed (NFR.md); Confirmed (D-021) in PRD section 6 | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 26. Quality - reconciliation and atomicity

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-28 | NFR-028 | product-wide (M3 to M4) | 100% of ChainInstructions reconciled to an event. Zero partial settlements, ineligible transfers, mints above cap, unapproved mints, off-policy signatures, duplicates, key exposures and unauthorised actions. | Proposed (NFR.md); Confirmed (D-021) in PRD section 6 | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 27. Quality - test stability

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-29 | NFR-029 | product-wide (M4) | Nightly Playwright end-to-end stability above 90% in the final two sprints. Zero open high Slither or CodeQL findings at security gates. | Confirmed (D-021) | `plan:06-quality/NFR.md#non-functional-requirements-register` |
| NFR-41 | - | M3-F15 | Integration tests run against a local Hardhat node (S-16). | verified: planned by snapct-intake; confirmed: needs-confirmation | `plan:02-master-prd/Master_PRD.md#M3-F15 Security and permissions` |

## 28. Licence compliance

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-30 | NFR-030 | product-wide (M2 to M4) | SPDX scan and release gate. No NonCommercial-licensed files. SBOM for contract layer. GPL code not compiled or linked into off-chain processes. | Confirmed (D-022) | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 29. Interaction model

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-31 | NFR-031 | product-wide (M2 to M3) | Long-running actions (deploy, register, mint, settle) return 202 with an operation id. Progress over SSE with polling fallback. | Confirmed | `plan:06-quality/NFR.md#non-functional-requirements-register` |

## 30. Security gate

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-32 | NFR-EXT-1 | M2 InfoSec gate | M2 InfoSec review entry: S-01..S-14 and S-16 passing and deploy flow working. Evidence: Wiz, Checkmarx, Dependabot and CodeQL reports, Slither report, architecture and data-flow description, client review report. | Confirmed | `plan:06-quality/NFR.md#security-gates-from-scope-42-timing-per-wbs-v3-security-report-pack-at-every-milestone-from-m2--d-035` |
| NFR-33 | NFR-EXT-2 | M3 mint path | Mint review before the mint path is accepted: S-04 and S-15 passing. Evidence: signing-policy test results, mint tx hash, B&D approval record. | Confirmed | `plan:06-quality/NFR.md#security-gates-from-scope-42-timing-per-wbs-v3-security-report-pack-at-every-milestone-from-m2--d-035` |
| NFR-34 | NFR-EXT-3 | M4 | Final InfoSec re-check: all controls passing, M2 findings closed. Evidence: updated scanner reports and closure log. | Confirmed | `plan:06-quality/NFR.md#security-gates-from-scope-42-timing-per-wbs-v3-security-report-pack-at-every-milestone-from-m2--d-035` |

## 31. Test exit criteria

| ID | Ref | Feature | NFR | Status | Source |
|---|---|---|---|---|---|
| NFR-35 | NFR-EXT-4 | M4 exit | All mapped tests pass in the target environment from a clean deploy. No open critical or high defect. Medium defects have a named fix date. Evidence pack complete. | Confirmed | `plan:06-quality/Testing_Strategy.md#7-exit-criteria-per-milestone-scope-55-wbs-v3` |

## Not answered by the documents

> **⚠ NEEDS HUMAN INPUT — Availability SLA (deferred by owner, D-037)**
> The planning documents give no value. A person must answer.

> **⚠ NEEDS HUMAN INPUT — Accessibility standard (deferred by owner, D-037)**
> The planning documents give no value. A person must answer.

> **⚠ NEEDS HUMAN INPUT — Supported browsers (deferred by owner, D-037)**
> The planning documents give no value. A person must answer.

> **⚠ NEEDS HUMAN INPUT — Data retention beyond the 90-day audit anchor (deferred by owner, D-037)**
> The planning documents give no value. A person must answer.

> **⚠ NEEDS HUMAN INPUT — Splunk forwarding method (marked TBC in NFR-024)**
> The planning documents give no value. A person must answer.

> **⚠ NEEDS HUMAN INPUT — Recovery time and recovery point objectives (only daily snapshot and seed-script reset are stated)**
> The planning documents give no value. A person must answer.

> **⚠ NEEDS HUMAN INPUT — Throughput and capacity figures (only a load smoke test is named; no number)**
> The planning documents give no value. A person must answer.

> **⚠ NEEDS HUMAN INPUT — Vulnerability severity threshold (refers to Checkmarx policy; no value in the documents)**
> The planning documents give no value. A person must answer.

> **⚠ NEEDS HUMAN INPUT — Multi-AZ and PITR for UAT (proposed, subject to cost; no decision)**
> The planning documents give no value. A person must answer.
