---
type: Product Rules
title: "Smart Contract Orchestrator (SCO) — Product Rules"
slug: product-rules
status: proposed
source_commit: "planned by snapct-intake"
timestamp: 2026-12-09
---

# Product rules: Smart Contract Orchestrator (SCO)

Rules that apply across every feature. Feature pages name the ones they depend on in their `Rules:` lines.

- BR-141 Every feature must show that jurisdiction rules drive the deal, and an override needs commentary and evidence.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#11-product-vision-and-objectives
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-142 Only eligible investors can hold the bond. A transfer to an unregistered wallet is refused by the token.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#13-business-goals-and-expected-outcomes
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-143 Delivery and payment are atomic: bond and cash both move, or neither. Failures revert both legs and are reason-coded for retry.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#33-business-workflows
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-144 Every action is traceable from requirement to transaction hash. Every material event is traceable.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#11-product-vision-and-objectives
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-145 External claims must match what was built. 'First rules-driven tokenised bond contract configured and deployed' is allowed. 'Issued a tokenised bond' is not (testnet, EURD test token).
  feature: product
  source: plan:02-master-prd/Master_PRD.md#13-business-goals-and-expected-outcomes
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-146 No performance target may be met by weakening validation, signing policy or audit. The zero-tolerance safety metrics are the counter-measures to the speed targets.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#15-success-metrics-and-kpis-success-factors-doc-03-targets-confirmed-d-021
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-147 German law only (eWpG and BaFin). No rule engine, no rule packs, no generic or second jurisdiction. Obligations come from a fixed set loaded by seed script.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#21-in-scope-committed
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-148 All obligations can be overridden with mandatory commentary and evidence. Only the Issuer can write obligation content and overrides. A mandatory obligation that is neither resolved nor overridden blocks deployment and sign-off.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#102-decision-log-product-owner-answers-2026-12-09
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-149 Obligations carry the source rule, an explanation and a mandatory/overridable status (100% explainability).
  feature: product
  source: plan:02-master-prd/Master_PRD.md#102-decision-log-product-owner-answers-2026-12-09
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-150 The POV has one authenticated user, no roles, no RBAC and no role matrix. Blueprint roles appear only as out of POV.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#41-pov-position-confirmed
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-151 Every endpoint passes a deny-by-default authorization check. Every write and audit entry records the acting user.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#41-pov-position-confirmed
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-152 Authenticated access is required for all features (M1 demo credentials, M2 Okta).
  feature: product
  source: plan:02-master-prd/Master_PRD.md#44-feature-level-access-restrictions-confirmed
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-153 After sign-off all upstream steps are read-only. Generate Smart Contract Code is disabled before sign-off. Mint is refused without approval. Signing happens only under policy. Audit rows are append-only for the application DB user.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#44-feature-level-access-restrictions-confirmed
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-154 The api role records intent and cannot sign. Only the worker role signs, sends, indexes and appends audit. The worker uses one AWS KMS key. Role separation is by signing policy (allowed contract and function per request).
  feature: product
  source: plan:02-master-prd/Master_PRD.md#32-high-level-functional-architecture
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-155 One commit holds the business change, the Queued ChainInstruction and the pending audit row. The database row is the source of truth; the queue only signals.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#50-conventions-definition-of-done-and-priority-scheme
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-156 Every ChainInstruction has an idempotency key.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#50-conventions-definition-of-done-and-priority-scheme
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-157 API contract first: one OpenAPI file, generated client, build fails on drift.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#50-conventions-definition-of-done-and-priority-scheme
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-158 Long-running actions (deploy, register, mint, settle) return 202 with an operation id. Progress streams over SSE with polling fallback.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#50-conventions-definition-of-done-and-priority-scheme
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-159 No cross-module schema foreign keys. Modules refer to each other's records by ID only. Each module owns its schema.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#50-conventions-definition-of-done-and-priority-scheme
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-160 Validation lives on the server. Angular validators are a convenience only.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#50-conventions-definition-of-done-and-priority-scheme
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-161 Global Definition of Done for every feature: second-developer review with no open comment; unit, module and integration tests passing (Hardhat tests for contract changes); lint, CodeQL, Checkmarx, Dependabot, secret scan and dependency scan clean; Spring Modulith boundary check green; server validation and deny-by-default authorization with negative tests; pending audit row in the same commit linked to requirement and tx hash; OpenAPI updated and client regenerated; repeatable Flyway migrations; deployed to dev from a clean deploy and exercised by QA; new configuration or runbook steps documented.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#50-conventions-definition-of-done-and-priority-scheme
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-162 Step numbers 1-13 follow the UI deck order in three phases. Obligations is Step 6 and Review is Step 7. The Investor Portal page is a reference mock only.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#33-business-workflows
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-163 The finalized M1 and M2 workbooks are the sole authority for M1 and M2. Inconsistencies inside them are recorded as written. 05_AC rules absent from the M2 workbook are not baselined.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#102-decision-log-product-owner-answers-2026-12-09
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-164 Eligibility is worded 'Whitelist (eligibility registry)' in the UI and PRD. ERC-3643 Identity Registry/ONCHAINID sits behind it.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#102-decision-log-product-owner-answers-2026-12-09
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-165 Lock-up, freeze, forced-transfer and wallet-registration flags are stored and audited as configuration only. They have no on-chain enforcement.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#102-decision-log-product-owner-answers-2026-12-09
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-166 Shared validation: ISIN 12 chars; LEI 20 chars (18 alphanumeric + 2 digits, no ISO 17442 checksum); EVM wallet 0x + 40 hex with zero address rejected (EIP-55 checksum not specified); amounts in whole digits; Minimum and Multiple in whole thousands.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#72-data-validation
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-167 ChainInstruction send errors (KMS/RPC) return to Queued and retry at most 3 times. A reverted transaction (status 0) is never retried. Business failures are fixed by the operator who re-triggers the trade.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#75-integration-workflows-and-failure-handling
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-168 The indexer reads finalized blocks only and de-duplicates by tx hash and log index. Missing or unexpected events raise an alert.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#75-integration-workflows-and-failure-handling
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-169 A security report pack (Wiz, Checkmarx, Dependabot, CodeQL) is submitted at each of M2, M3 and M4.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#102-decision-log-product-owner-answers-2026-12-09
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-170 T-REX is used under GPL-3.0 for the POV. NonCommercial-licensed modules are excluded. GPL Solidity is not compiled or linked into off-chain processes.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#24-constraints
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-171 UAT scripts are the acceptance-criteria scripts only. The T1-T14 mapping per WBS v3 is the schedule.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#102-decision-log-product-owner-answers-2026-12-09
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-172 ROI measurement and stretch items (on-chain freeze/pause/forced transfer, on-chain lock-up, post-mint inventory migration, second jurisdiction, OpenZeppelin Defender) are out of scope.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#22-out-of-scope
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-429 No key material appears in logs. This covers private keys, signing material and secrets in application, worker and CI logs.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#M3-F15 Security and permissions (S-12)
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-430 A value a user enters is stored and shown as plain text. It is never run as script or markup, and the server enforces its length.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#M2-F07-BR117, plan:02-master-prd/Master_PRD.md#m2-f09--allocation-rows-validation--reconciliation
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## Retired

None.
