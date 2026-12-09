---
type: Product Journey
title: "Obligation traced to its transaction hash"
slug: obligation-to-transaction-hash
status: proposed
source_commit: "planned by snapct-intake"
timestamp: 2026-12-09
---

# UJ-98: Obligation traced to its transaction hash
scope: product

**Entity:** Obligation · **Goal:** A reviewer traces one obligation to its rule, capability, contract function and transaction hash, and confirms the audit chain.
source: plan:02-master-prd/Master_PRD.md#34-user-journeys (UJ-4) · planner ID: UJ-4
lifecycle source: plan:02-master-prd/Master_PRD.md#34-user-journeys (UJ-4); ST-43, ST-44, ST-45, ST-10
verified: planned by snapct-intake · confirmed: needs-confirmation

## Swimlane

| Step | Persona | Feature | What happens | Status after | Handoff to |
|---|---|---|---|---|---|
| 1 | Deal User | m1-f13-german-law-obligations-derivation-no-rule-engine | Answers the profile; the system derives the obligations and stores the counts | obligation open | none |
| 2 | Deal User | m3-f02-obligations-resolution-overrides | Resolves or overrides the obligation (audited with the acting user, BR-365) | met or overridden (ST-43, ST-44) | api role |
| 3 | api role | m3-f12-hash-chained-audit-trail | Commits a pending audit row in the same commit as the state change | audit row pending | worker role |
| 4 | worker role | m3-f12-hash-chained-audit-trail | Appends the chained entry and anchors the latest hash at step completion | audit row chained (ST-10) | Reviewer (traces obligation to tx hash) |
| 5 | Reviewer (traces obligation to tx hash) | m3-f14-traceability-view | Calls the trace API for one obligation | trace returned: rule, capability, function, tx hash | none |
| 6 | Reviewer (traces obligation to tx hash) | m3-f12-hash-chained-audit-trail | Runs the verify job and exports audit rows by date range | chain verified | none |
| 7 | Reviewer (traces obligation to tx hash) | m3-f13-chain-orchestrator-reconciliation | Starts or reads reconciliation of instructions against chain events | matched, missing, unexpected counts recorded | none |
| 8 | Reviewer (traces obligation to tx hash) | m4-f03-uat-wave-2-atomic-settlement-t11-t14 | Records the T14 trace and reconciliation responses as UAT evidence | T14 evidence collected | none |

```mermaid
sequenceDiagram
  participant P0 as Deal User
  participant P1 as api role
  participant P2 as worker role
  participant P3 as Reviewer (traces obligation to tx hash)
  P0->>P0: 1. obligation open
  P0->>P1: 2. met or overridden (ST-43, ST-44)
  P1->>P2: 3. audit row pending
  P2->>P3: 4. audit row chained (ST-10)
  P3->>P3: 5. trace returned: rule, capability, function, tx hash
  P3->>P3: 6. chain verified
  P3->>P3: 7. matched, missing, unexpected counts recorded
  P3->>P3: 8. T14 evidence collected
```

## Alternate paths

- At step 5: the obligation is overridden → only its rule and override status return (BR-187).
- At step 5: the obligation is off-chain → function and tx hash read 'none (off-chain)' (BR-186).

## Error paths

- At step 6: a row is altered, deleted or re-ordered, or the latest hash differs from the anchored copy → the verify job fails and names the first bad row.
- At step 7: an instruction has no event, or an event has no instruction → an alert is raised (BR-319).

## Rules applied

Cited from the feature pages and prd/product-rules.md: BR-144, BR-185, BR-365, BR-267, BR-269, BR-319, BR-349.
