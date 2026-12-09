---
id: SPEC-m3-f12-chain-orchestrator-reconciliation
companions:
  - ../../context/features/m3-f13-chain-orchestrator-reconciliation.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m3-f13-chain-orchestrator-reconciliation
refs: [M3-F13-SF01, M3-F13-SF02, M3-F13-SF03]
covers: [FR-465, FR-466, FR-467, FR-468]
acceptance: [M3-F13-AC01, M3-F13-AC02]
planner_rules: []
epic: FIBB-99255
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99255
order: 42
depends_on_specs:
  - spec-m3-f11-hash-chained-audit-trail
  - spec-m3-f10-settlement-failure-handling-and-retry
rules_touched: [BR-168, BR-317, BR-318, BR-319, BR-320, BR-321, BR-322, BR-323, BR-324, VAL-82, VAL-83]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M3-F13 Chain and orchestrator reconciliation

## Why

Guarantee that every instruction the platform issues matches exactly one confirmed chain event, so no on-chain action is unexplained. The platform does not trust its RPC provider: it reads finalized blocks, checks each log, and compares the chain with its own records for deployment, registry, mint and settlement. M3 is derived from non-workbook sources (D-019, S-17), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The platform reads only final chain data and never loses its place.
  - **success:** The indexer reads finalized blocks only and keeps a cursor in PostgreSQL, so after a restart it resumes from the cursor without gaps or repeats (FR-465).

- **CAP-2**
  - **intent:** A log is believed only when it can be proven.
  - **success:** The RPC provider is treated as untrusted. Each log is checked against the expected contract and event signature, and de-duplicated by transaction hash and log index. A forged log is rejected (FR-466, AC01).

- **CAP-3**
  - **intent:** Every instruction has one event, and every event has an instruction.
  - **success:** Every ChainInstruction matches exactly one event, and the matching covers deployment, registry, mint and settlement events. A retried instruction is still one instruction with at most one event, and a dropped transaction that never reached the chain counts as nothing sent (FR-467, FR-468).

- **CAP-4**
  - **intent:** A gap in either direction is noticed.
  - **success:** A missing event and an unexpected event on the deal's own contracts each raise an alert as a log entry and an email to the Deal User. A successful outsider transfer on the deal's contracts is flagged as unexpected (FR-467).

- **CAP-5**
  - **intent:** A finished deal can be shown to reconcile completely.
  - **success:** Reconciliation runs on demand per deal and automatically when the last settlement is Settled. A completed deal shows 100% of instructions matched, and each run writes its result (matched, missing and unexpected counts) to the audit chain of M3-F12 (FR-468, AC02).

## Constraints

- The RPC provider is never trusted (S-17). Only finalized blocks count.
- Reconciliation results and mismatches are written to the M3-F12 audit chain. The worker and the instruction pipeline are M3-F15. The idempotency key of M3-F11 links each instruction to at most one event.
- There is no reconciliation screen. The on-demand run is an API or a command, authenticated and deny-by-default under the one-Deal-User rule (D-003); its form is set in the build.
- Mismatch alerts have no external pager.

## Non-goals

- A reconciliation screen or the traceability view (M3-F14), the worker and instruction pipeline (M3-F15).
- Automatic correction of a mismatch, and events on contracts that do not belong to the deal.

## Success signal

- AC01 and AC02 pass on dev and QA: a tester injects logs with a wrong contract address, a wrong event signature, a duplicate transaction hash and log index, and a non-finalized block, and sees all four rejected; completes a deal and sees 100% of instructions matched; sees a missing event and an unexpected event alert; and finds the run results in the audit chain. No baseline or target measure beyond the 100% match is stated.

## Assumptions

- The 100% match is computed per deal, over the deal's own instructions and contracts.
- A dropped transaction that never reached the chain is not an unmatched instruction.

## Open Questions

- Business impact and success measure for reconciliation: TBD, deferred by the owner (D-037).
