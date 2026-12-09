---
type: Feature
title: "Hash-chained audit trail"
slug: m3-f12-hash-chained-audit-trail
status: proposed
source_commit: none
timestamp: 2026-12-09
owner: needs-confirmation
ref: M3-F12
release: M3
origin: snapct-intake
---

# Hash-chained audit trail

## 1. Purpose and scope

Gives an append-only, tamper-evident record of every material event. The api writes a pending audit row with each state change. The worker turns it into a hash-chained entry, anchors the latest hash to S3 Object Lock, and an on-demand verify job checks the chain. It enhances M1-F11, where session and deal audit becomes tamper-evident (see Q-40).

**In scope**
- Pending audit rows written by the api in the same commit (M3-F12-SF01).
- Hash-chained append by the worker, from a genesis entry (M3-F12-SF02).
- Anchoring of the latest hash to S3 Object Lock, governance mode (M3-F12-SF03).
- Verify job, run through an API or command (M3-F12-SF04).
- One export API that takes a start date and an end date.

**Out of scope**
- An audit screen or a verify button. There is no front end for this feature.
- Chaining of earlier M1 rows. They are left as they are.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Acts as the reviewer (M3-F12-US01): runs the verify job and the export API. Has no screen. |
| api role | Writes the pending audit row in the business commit. Cannot append to the chain. |
| worker role | Appends hash-chained entries and anchors the latest hash. |

## 3. Feature journeys

#### UJ-40: A state change is recorded and chained
scope: feature
feature: m3-f12-hash-chained-audit-trail

**Actor:** the system (api role, worker role) · **Goal:** Every state change becomes a tamper-evident audit entry.

1. The api commits a state change.
2. The same commit holds a pending audit row.
3. The worker appends a chained entry that holds the previous entry's SHA-256.
4. At the completion of a step (1 to 13), the worker anchors the latest hash to S3 Object Lock.

**Alternate paths**
- At step 3: the chain has no entries → the worker starts it from a genesis entry.

**Error paths**
- At step 2: the pending audit row cannot be written → the state change is not committed (same transaction).

```mermaid
flowchart LR
  A[State change] --> B[Pending audit row, same commit] --> C[Worker appends chained entry] --> D[Anchor at step completion]
```

#### UJ-41: A reviewer verifies the audit chain
scope: feature
feature: m3-f12-hash-chained-audit-trail

**Actor:** Deal User (reviewer) · **Goal:** Trust the audit record.

1. The reviewer runs the verify job through an API or command.
2. The job checks the chain and compares the latest hash with the anchored copy.
3. The job reports success.
4. The reviewer exports audit rows for a start date and an end date through the export API.

**Alternate paths**
- At step 4: the reviewer skips the export and uses only the verify result.

**Error paths**
- At step 3: a row is altered, deleted or re-ordered → the job fails and names the first bad row.
- At step 2: the latest hash differs from the anchored copy → the job fails.

```mermaid
flowchart LR
  A[Run verify job] --> B[Check chain and anchor] --> C{Intact?}
  C -->|yes| D[Success]
  C -->|no| E[Fail, name first bad row]
```

## 4. Functional requirements

#### FR-580: Pending audit row with each state change
The api writes a pending audit row in the same database transaction as every state change. Realizes UJ-40. Planner refs: FR-460, M3-F12-SF01.

**Consequences (testable):**
- After any committed state change, a pending audit row for it exists (M3-F12-AC02).
- A state change that fails to commit leaves no pending audit row.

Rules: BR-155

#### FR-581: Audit rows are append-only for the application
The application DB user has UPDATE and DELETE revoked on audit rows. Realizes UJ-40. Planner refs: FR-462, M3-F12-SF01.

**Consequences (testable):**
- An UPDATE on an audit row by the application DB user is refused.
- A DELETE on an audit row by the application DB user is refused.

Rules: BR-153

#### FR-582: Worker appends hash-chained entries
Only the worker appends audit entries. Each entry includes the previous entry's SHA-256, the FR link and the tx hash where relevant. The chain starts from a genesis entry. Realizes UJ-40. Planner refs: FR-461, M3-F12-SF02.

**Consequences (testable):**
- The api role cannot append a chained entry.
- Each entry after the genesis entry holds the SHA-256 of the entry before it.
- Earlier M1 rows are not chained.
- A pending audit row later has a chained entry (M3-F12-AC02).

Rules: BR-154, BR-267, BR-268

#### FR-583: Anchor the latest hash to S3 Object Lock
At the completion of each step (1 to 13), the worker anchors the latest hash to S3 Object Lock in governance mode, with the step and the hash recorded. Realizes UJ-40. Planner refs: FR-463, M3-F12-SF03.

**Consequences (testable):**
- Completing a step creates an anchor that records the step number and the latest hash.
- The anchor is held in governance mode with 90 days retention.

Rules: BR-269

#### FR-584: On-demand verify job
The reviewer runs a verify job through an API or command, with no front end. The job fails when any row is altered, deleted or re-ordered, names the first bad row, and compares the latest hash with the anchored copy. Realizes UJ-41. Planner refs: FR-464, M3-F12-SF04.

**Consequences (testable):**
- An untouched chain passes.
- A row altered directly in the database by a privileged user makes the job fail and name that row (M3-F12-AC01).
- A deleted or re-ordered row makes the job fail and name the first bad row (M3-F12-AC01).
- A latest hash that differs from the anchored copy makes the job fail.
- Tamper test evidence is part of the Definition of Done.

Rules: VAL-55, VAL-56

**Out of Scope:** A verify button or audit screen.

#### FR-585: Export audit rows by date range
The reviewer calls one API that exports audit rows for a start date and an end date. Realizes UJ-41. Planner refs: FR-464, M3-F12-US01.

**Consequences (testable):**
- A call with a start date and an end date returns the audit rows for that range.

Rules: VAL-57

**Out of Scope:** An audit screen.

## 5. Business rules this feature owns

- BR-267 Each chained entry includes the previous entry's SHA-256, plus the FR link and tx hash where relevant.
  feature: m3-f12-hash-chained-audit-trail
  source: plan:02-master-prd/Master_PRD.md#M3-F12-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-268 The chain starts from a genesis entry. Earlier M1 audit rows are left as they are.
  feature: m3-f12-hash-chained-audit-trail
  source: plan:02-master-prd/Master_PRD.md#M3-F12-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-269 The latest hash is anchored to S3 Object Lock in governance mode at the completion of each step (1 to 13), recording the step and the hash. Retention is 90 days (D-021).
  feature: m3-f12-hash-chained-audit-trail
  source: plan:02-master-prd/Master_PRD.md#M3-F12-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-55 The verify job fails when any audit row is altered, deleted or re-ordered, and names the first bad row.
  feature: m3-f12-hash-chained-audit-trail
  source: plan:02-master-prd/Master_PRD.md#M3-F12-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-56 The verify job compares the latest hash with the anchored copy and fails when they differ.
  feature: m3-f12-hash-chained-audit-trail
  source: plan:02-master-prd/Master_PRD.md#M3-F12-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-57 The export API takes a start date and an end date.
  feature: m3-f12-hash-chained-audit-trail
  source: plan:02-master-prd/Master_PRD.md#M3-F12-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-146 When an audit row is altered directly in the database by a privileged user → the verify job fails and names the first bad row.
  feature: m3-f12-hash-chained-audit-trail
  source: plan:02-master-prd/Master_PRD.md#M3-F12-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-147 When audit rows are deleted or re-ordered → the verify job fails and names the first bad row.
  feature: m3-f12-hash-chained-audit-trail
  source: plan:02-master-prd/Master_PRD.md#M3-F12-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-148 When any state change is committed → a pending audit row exists in the same commit and a chained entry exists later.
  feature: m3-f12-hash-chained-audit-trail
  source: plan:02-master-prd/Master_PRD.md#M3-F12-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-149 When a step (1 to 13) completes → the worker anchors the latest hash to S3 Object Lock and records the step and the hash.
  feature: m3-f12-hash-chained-audit-trail
  source: plan:02-master-prd/Master_PRD.md#M3-F12-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-150 When the latest chain hash differs from the anchored copy → the verify job fails.
  feature: m3-f12-hash-chained-audit-trail
  source: plan:02-master-prd/Master_PRD.md#M3-F12-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-10 Audit row: pending → chained when the worker appends it to the hash chain.
  feature: m3-f12-hash-chained-audit-trail
  source: plan:02-master-prd/Master_PRD.md#M3-F12-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> Pending
  Pending --> Chained
```

## 9. Exceptions and error handling

None recorded.

## 10. Notifications and integrations

None recorded. The feature calls S3 Object Lock for anchoring (see BR-269).

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M3-F15 (worker signing policy and ChainInstruction processing).
- Module: M3-MOD-06 Audit, Reconciliation & Traceability.
- Definition of Done is the global DoD plus tamper test evidence (BR-161).

**Open questions**
- Related open question: Q-40 (defined in prd/assumptions-log.md).

**Decisions**
- None recorded.
