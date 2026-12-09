---
type: Feature
title: "Chain ↔ orchestrator reconciliation"
slug: m3-f13-chain-orchestrator-reconciliation
status: proposed
source_commit: none
timestamp: 2026-12-09
owner: needs-confirmation
ref: M3-F13
release: M3
origin: snapct-intake
---

# Chain ↔ orchestrator reconciliation

## 1. Purpose and scope

Every issued instruction must match exactly one confirmed chain event. A finalized-block indexer reads chain events. A reconciliation run matches them to ChainInstructions and alerts on any mismatch. It serves the Deal User and the reviewer who traces each on-chain action.

**In scope**
- Finalized-block indexer with a PostgreSQL cursor (M3-F13-SF01).
- Validation of logs against the expected contract and event signature, and de-duplication by tx hash and log index (M3-F13-SF01).
- Matching of deployment, registry, mint and settlement events to ChainInstructions (M3-F13-SF02).
- Alerts on missing and unexpected events (M3-F13-SF03).

**Out of scope**
- A reconciliation screen. The run is available by API or command only.
- An external pager.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Starts a reconciliation for a deal. Receives the mismatch email. |
| [worker role](../prd/personas/worker-role.md) | System actor. Indexes chain events and appends audit entries. |

## 3. Feature journeys

#### UJ-60: Index finalized chain events
scope: feature
feature: m3-f13-chain-orchestrator-reconciliation

**Actor:** worker role · **Goal:** Hold a trusted, de-duplicated record of finalized chain events.

1. The indexer reads the next finalized block from the cursor.
2. The indexer checks each log against the expected contract and event signature.
3. The indexer stores each valid log once and moves the cursor forward.

**Alternate paths**
- At step 3: the log's tx hash and log index are already stored → the duplicate is not stored again.

**Error paths**
- At step 2: the log fails the contract or event signature check → the log is rejected.

```mermaid
flowchart LR
  A[Finalized block] --> B[Verify log] --> C[De-duplicate] --> D[Store and advance cursor]
```

#### UJ-61: Reconcile a deal
scope: feature
feature: m3-f13-chain-orchestrator-reconciliation

**Actor:** Deal User · **Goal:** Confirm that every ChainInstruction of a deal matches one chain event.

1. A run starts on demand for a deal, or automatically when the last settlement is Settled.
2. The system matches each ChainInstruction to one event across deployment, registry, mint and settlement.
3. The system writes the matched, missing and unexpected counts to the audit chain.
4. The Deal User gets an alert for each missing or unexpected event.

**Alternate paths**
- At step 1: the run is automatic → no user action starts it.
- At step 4: all instructions match → no alert is raised.

**Error paths**
- At step 2: an instruction has no event, or an event has no instruction → it counts as missing or unexpected and is alerted.

```mermaid
flowchart LR
  A[Run starts] --> B[Match instructions to events] --> C[Write counts to audit] --> D[Alert on mismatch]
```

## 4. Functional requirements

#### FR-643: Read finalized blocks with a cursor
The worker role indexer reads finalized blocks only and persists a cursor. Realizes UJ-60. (M3-F13-SF01, FR-465)

**Consequences (testable):**
- The indexer reads no block that is not finalized.
- After a restart, the indexer resumes from the stored cursor.

Rules: BR-168, BR-317

#### FR-644: Treat the RPC provider as untrusted
The indexer verifies the contract and event signature of each log and de-duplicates by tx hash and log index. Realizes UJ-60. (M3-F13-SF01, FR-466, M3-F13-AC01)

**Consequences (testable):**
- A forged log is rejected when indexed.
- A log from an unexpected contract or with an unexpected event signature is rejected.
- A log with a known tx hash and log index is stored once.

Rules: BR-168, BR-318, VAL-82, VAL-83

#### FR-645: Match each instruction to one event
Every ChainInstruction matches one chain event. Reconciliation covers deployment, registry, mint and settlement events. Realizes UJ-61. (M3-F13-SF02, FR-467, FR-468, M3-F13-AC02)

**Consequences (testable):**
- For a completed deal, 100% of ChainInstructions match an event.
- Deployment, registry, mint and settlement instructions are each matched.

Rules: BR-319, BR-320, BR-324

#### FR-646: Run on demand and automatically, and record counts
The Deal User can run reconciliation for a deal on demand by API or command. It also runs automatically when the last settlement is Settled. Realizes UJ-61. (M3-F13-SF02, FR-468)

**Consequences (testable):**
- An on-demand run works for one deal and needs no screen.
- The last settlement reaching Settled starts a run without user action.
- Each run writes its matched, missing and unexpected counts to the audit chain.

Rules: BR-321, BR-322

#### FR-647: Alert on missing and unexpected events
The system alerts on a missing or unexpected event on the deal's own contracts, including a successful outsider transfer. Realizes UJ-61. (M3-F13-SF03, FR-467)

**Consequences (testable):**
- A missing event produces a log entry and an email to the Deal User.
- An unexpected event, including a successful outsider transfer, produces a log entry and an email to the Deal User.
- No external pager is called.

Rules: BR-323

## 5. Business rules this feature owns

- BR-317 The indexer persists its cursor in PostgreSQL.
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M3-F13-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-318 The RPC provider is untrusted. A log counts only after its contract and event signature are verified.
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-466
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-319 Every ChainInstruction matches exactly one confirmed chain event.
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-467
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-320 Reconciliation covers deployment, registry, mint and settlement events.
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-468
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-321 Reconciliation runs on demand per deal (API or command, no screen) and automatically when the last settlement is Settled.
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-468
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-324 The reconciliation match target is 100% of instructions (Success Factors §4.3).
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M3-F13-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-82 A log is accepted only if its contract is the expected contract and its event signature is the expected signature.
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-466
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-83 A log is stored once per tx hash and log index.
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-466
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-233 When a forged log is indexed → it is rejected.
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M3-F13-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-234 When a log arrives with a tx hash and log index already stored → it is not stored again.
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-466
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-235 When a completed deal is reconciled → 100% of its instructions match an event.
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M3-F13-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-236 When a ChainInstruction has no matching event → the run counts it as missing and alerts.
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-467
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-237 When an event on the deal's own contracts has no ChainInstruction, including a successful outsider transfer → the run counts it as unexpected and alerts.
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-467
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-238 When the last settlement of a deal is Settled → reconciliation runs automatically for that deal.
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-468
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-239 When a reconciliation run finishes → its matched, missing and unexpected counts are written to the audit chain.
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-468
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 9. Exceptions and error handling

None recorded.

## 10. Notifications and integrations

- BR-322 Each reconciliation run writes its matched, missing and unexpected counts to the audit chain (M3-F12).
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-468
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-323 A missing or unexpected event alerts as a log entry and an email to the Deal User, with no external pager.
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-467
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M3-F15 (worker signing policy and ChainInstruction processing) and M3-F12 (hash-chained audit trail).
- M3-F14 (traceability view) depends on this feature.

**Open questions**
- Q-115 [NEEDS HUMAN INPUT] The API route or command name for the on-demand run is not stated.
  feature: m3-f13-chain-orchestrator-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-468

**Decisions**
- Resolved Q-114: The product owner amendments apply: mismatch alerts are a log entry and an email to the Deal User, a successful outsider transfer is flagged as unexpected, reconciliation runs on demand per deal and automatically when the last settlement is Settled, and each run writes its matched, missing and unexpected counts to the audit chain (product owner, via spec-m3-f12-chain-orchestrator-reconciliation).
  feature: m3-f13-chain-orchestrator-reconciliation
