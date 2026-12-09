---
type: Feature
title: "Worker signing policy & ChainInstruction processing"
slug: m3-f15-worker-signing-policy-chaininstruction-processing
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M3-F15
release: M3
origin: snapct-intake
owner: needs-confirmation
---

# Worker signing policy & ChainInstruction processing

## 1. Purpose and scope

The worker is the only component that signs and sends transactions. It signs only under a strict signing policy, and it processes every ChainInstruction safely and idempotently. Module: M3-MOD-07 Chain instruction processing. Depends on M1-F14. Moved from M2 to M3 by D-015; planner IDs FR-321..FR-329 and BR-140..BR-142 are kept (Q-13, Q-35).

**In scope**
- Signing policy: every request matches a Queued ChainInstruction and is limited to the contracts and functions allowed for its role (M3-F15-SF01).
- ChainInstruction lifecycle and retries (M3-F15-SF02).
- Idempotency key and the one-commit rule (M3-F15-SF03).
- Single sender per key, nonce management and finalized blocks (M3-F15-SF04).
- Database-row hand-off and SNS + SQS signalling, both delivered in M3 (D-015).
- One KMS key in the POV (D-016).

**Out of scope**
- Mint approval governance (M3).
- Settlement instructions.
- The operator same-nonce re-send of a stuck or dropped transaction. It is not built.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| worker role (system actor) | Signs, sends and indexes ChainInstructions under the signing policy. Appends audit rows. Is the only holder of `kms:Sign`. |
| api role (system actor) | Records intent: writes the business change, the Queued ChainInstruction and the pending audit row in one transaction. Never touches KMS or the chain. |
| Deal User | Receives the email when an off-policy request is refused. Fixes business failures by re-triggering the action. |

## 3. Feature journeys

#### UJ-86: ChainInstruction is signed, sent and confirmed
scope: feature
feature: m3-f15-worker-signing-policy-chaininstruction-processing

**Actor:** worker role · **Goal:** Move a Queued ChainInstruction to Confirmed with exactly one transaction.

1. The api records a Queued ChainInstruction with its idempotency key, in the same commit as the business change and the pending audit row.
2. The worker picks up the Queued row. The queue only signals; the database row is the source of truth.
3. The worker takes the single-sender lock for the key and checks the request against the signing policy.
4. The worker sets the nonce and signs with KMS. The instruction becomes Signed.
5. The worker saves the transaction hash, then sends. The instruction becomes Broadcast, then Pending.
6. After finalized blocks the event is indexed and the instruction becomes Confirmed.

**Alternate paths**
- At step 4 or 5: a KMS or RPC call fails → the instruction returns to Queued and is retried, at most 3 times.

**Error paths**
- At step 6: the transaction is reverted (status 0) → no retry, an alert and a log entry are raised.
- At step 6: the transaction times out → it is not re-sent and it shows as failed.

```mermaid
flowchart LR
  A[Queued] --> B[Signed] --> C[Broadcast] --> D[Pending] --> E[Confirmed]
  B -. send error .-> A
  C -. send error .-> A
```

#### UJ-87: Off-policy signing request is refused
scope: feature
feature: m3-f15-worker-signing-policy-chaininstruction-processing

**Actor:** worker role · **Goal:** Refuse any signing request the policy does not allow.

1. The worker receives a signing request.
2. The worker checks that it matches a Queued ChainInstruction and that its contract and function are allowed for its role.
3. The check fails. The worker refuses the request and raises an alert.
4. The alert is a log entry and an email to the Deal User. There is no external pager.

**Alternate paths**
- At step 2: the request matches no Queued ChainInstruction → refused and alerted, the same as step 3.

**Error paths**
- At step 3: no signature is produced and no transaction is sent.

```mermaid
flowchart LR
  A[Signing request] --> B{Policy check}
  B -- allowed --> C[Sign]
  B -- off-policy --> D[Refuse + alert]
```

## 4. Functional requirements

#### FR-730: Match every signing request to a Queued ChainInstruction
The worker refuses and alerts on any signing request that does not match a Queued ChainInstruction (planner FR-321, SCO-FR-17, M3-F15-SF01). Realizes UJ-86, UJ-87.

**Consequences (testable):**
- A request with a Queued ChainInstruction is evaluated further.
- A request with no matching Queued ChainInstruction is refused and an alert is raised.

Rules: VAL-130, BR-154

#### FR-731: Limit each request to its role's contracts and functions
The worker allows a request only if its contract and function are in the configured table of role against allowed contract and function. The instruction type sets the role. An off-policy request is refused and alerted as a log entry and an email to the Deal User, with no external pager (planner FR-322, M3-F15-SF01). Realizes UJ-87.

**Consequences (testable):**
- The B&D role can call only the DVD Transfer Manager.
- An off-policy request is refused, logged and emailed to the Deal User.
- No external pager is called.

Rules: BR-396, BR-402, VAL-130

#### FR-732: Keep platform private keys inside KMS
No platform private key leaves KMS. Only the worker IAM role has `kms:Sign` (planner FR-323, S-03, M3-F15-SF01). Realizes UJ-86.

**Consequences (testable):**
- A principal other than the worker IAM role cannot call `kms:Sign`.
- The api role cannot sign.

Rules: BR-397, BR-154, BR-429

#### FR-733: Progress a ChainInstruction through its lifecycle
A ChainInstruction moves Queued (idempotency key saved), Signed (nonce set, KMS signature), Broadcast (hash saved, then sent), Pending (waiting for receipt), Confirmed (finalized, event indexed) (planner FR-324, M3-F15-SF02). Realizes UJ-86.

**Consequences (testable):**
- Each state change is recorded in order.
- The transaction hash is saved before the transaction is sent.
- The nonce is set at Signed.

Rules: BR-156, BR-400

#### FR-734: Retry after a send error, at most 3 times
A send error (KMS or RPC call failed) returns the instruction to Queued for retry, maximum 3 (planner FR-325, M3-F15-SF02). Realizes UJ-86.

**Consequences (testable):**
- After a KMS or RPC failure the instruction is Queued again.
- No more than 3 retries occur.

Rules: BR-167

#### FR-735: Do not re-send or retry failed transactions
The operator re-send with the same nonce and more gas is not built. A stuck or dropped transaction (timeout) shows as failed. A reverted transaction (status 0) is not retried and raises an alert and a log entry (planner FR-326, M3-F15-SF02). Realizes UJ-86.

**Consequences (testable):**
- A timed-out transaction shows as failed and is not re-sent.
- A reverted transaction is not retried and an alert and a log entry exist.

Rules: BR-398, BR-403, BR-167

**Out of Scope:** The operator same-nonce re-send.

#### FR-736: Keep retries from creating a second transaction
Every ChainInstruction carries an idempotency key saved at Queued. A retry never creates a second transaction (planner FR-327, M3-F15-SF03). A replacement transaction would reuse the same nonce; this applies only if a replacement is added, and none is built. Realizes UJ-86.

**Consequences (testable):**
- A ChainInstruction without an idempotency key cannot be Queued.
- Repeating a send error and retry leaves one transaction for the instruction.

Rules: BR-401, VAL-131, BR-156

#### FR-737: Commit the business change, instruction and audit row together
The api writes the business change, any Queued ChainInstruction and the pending audit row in the same database transaction. The instruction and the audit entry exist if and only if the business change committed (planner FR-328, M3-F15-SF03). Realizes UJ-86.

**Consequences (testable):**
- If the business change rolls back, no ChainInstruction and no audit row exist.
- If it commits, both exist.
- The queue signals the worker; the database row is the source of truth.

Rules: BR-155, BR-404

#### FR-738: Enforce a single sender and confirm only on finalized blocks
A single sender per key is enforced: the worker holds a PostgreSQL advisory lock. An instruction is marked Confirmed only after finalized blocks (planner FR-329, M3-F15-SF04). Realizes UJ-86.

**Consequences (testable):**
- Two workers cannot send for the same key at the same time.
- An instruction stays Pending until its block is finalized.

Rules: BR-399, BR-400

## 5. Business rules this feature owns

- BR-396 The signing policy is a configured table of role against allowed contract and function, and the instruction type sets the role. One KMS key is used; the policy, not separate keys, limits each request.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#M3-F15-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-397 No platform private key leaves KMS, and only the worker IAM role has `kms:Sign`.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-323
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-398 The operator same-nonce re-send of a stuck or dropped transaction is not built, and such a transaction shows as failed.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-326
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-399 A single sender per key is enforced by a PostgreSQL advisory lock held by the worker.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-329
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-400 A ChainInstruction is marked Confirmed only after finalized blocks.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-329
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-401 A retry never creates a second transaction for the same ChainInstruction.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-327
  verified: planned by snapct-intake
  confirmed: needs-confirmation

Product rules BR-154 (only the worker signs), BR-155 (one commit), BR-156 (idempotency key), BR-158 (202 with operation id, planner BR-141) and BR-167 (bounded retries, no retry on revert) also apply. They live in `prd/product-rules.md`.

## 6. Critical validations

- VAL-130 The signing policy is checked on every signing request: it must match a Queued ChainInstruction and use a contract and function allowed for its role.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#M3-F15-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-131 A ChainInstruction must carry an idempotency key when it is saved as Queued.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-327
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-356 When a request matches a Queued ChainInstruction and is allowed for its role → the worker signs it with KMS and the instruction becomes Signed.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#M3-F15-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-357 When a ChainInstruction is retried after a send error → it follows Queued, Signed, Broadcast, Pending, Confirmed and no second transaction is created.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#M3-F15-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-358 When the business change does not commit → no Queued ChainInstruction and no audit entry exist.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-328
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-359 When a transaction is sent but its block is not yet finalized → the instruction stays Pending and is not marked Confirmed.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#M3-F15-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-53 ChainInstruction: Queued → Signed when the nonce is set and KMS signs.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-324
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-54 ChainInstruction: Signed → Broadcast when the transaction hash is saved and the transaction is sent.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-324
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-55 ChainInstruction: Broadcast → Pending when the worker waits for the receipt.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-324
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-56 ChainInstruction: Pending → Confirmed when the block is finalized and the event is indexed.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-324
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-57 ChainInstruction: (state at the failing call) → Queued when a KMS or RPC call fails, up to 3 retries.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-325
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-58 ChainInstruction: Pending → shown as failed when the transaction times out (stuck or dropped).
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-326
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> Queued
  Queued --> Signed
  Signed --> Broadcast
  Broadcast --> Pending
  Pending --> Confirmed
  Signed --> Queued: send error
  Broadcast --> Queued: send error
  Pending --> Failed: timeout
  Confirmed --> [*]
```

## 9. Exceptions and error handling

- SC-360 When a signing request targets a contract or function not allowed for its role → the worker refuses it and raises an alert (log entry and email to the Deal User).
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#M3-F15-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-361 When a signing request does not match a Queued ChainInstruction → the worker refuses it and raises an alert.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#M3-F15-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-362 When a KMS or RPC call fails during sending → the instruction returns to Queued and is retried, at most 3 times.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-325
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-363 When a transaction is reverted (status 0) → it is not retried and an alert and a log entry are raised.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-326
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-364 When a transaction times out (stuck or dropped) → it is not re-sent and it shows as failed.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-326
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

- BR-402 An off-policy request raises an alert as a log entry and an email to the Deal User, with no external pager.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-322
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-403 A reverted transaction (status 0) raises an alert and a log entry.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-326
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-404 The api-to-worker queue is SNS + SQS, delivered in M3 together with the database-row hand-off. The queue only signals; the database row is the source of truth.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#M3-F15 Description and scope
  verified: planned by snapct-intake
  confirmed: needs-confirmation

Integrations: AWS KMS (signing), the chain RPC endpoint (send, receipt), PostgreSQL (advisory lock, ChainInstruction row), SNS + SQS (signal).

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F14 (environments, CI/CD and key vault baseline).
- Required by M2-F14, M2-F15, M2-F17, M3-F07, M3-F08, M3-F11, M3-F12 and M3-F13 (Feature_Dependency_Matrix). See Q-11.
- The `chain` module has an api side (intake) and a worker side (sign, send, index). No API contract is defined in the sources.
- Data: ChainInstruction (status, idempotency key, nonce, tx hash).
- Definition of Done adds: negative signing-policy tests and local Hardhat integration tests green; restart and stuck-transaction runbooks available before M3 exit.
- Existing open questions that touch this feature: Q-8, Q-11, Q-13, Q-33, Q-35, Q-39, Q-40.

**Open questions**
- Q-150 [NEEDS HUMAN INPUT] What happens to a ChainInstruction after the 3rd retry fails? The PRD gives the retry limit but not the end state or who is told.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-325
- Q-151 [NEEDS HUMAN INPUT] Which roles and which contract and function pairs are in the policy table, and which instruction type sets which role? The PRD names only the B&D role with the DVD Transfer Manager as an example.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-322
- Q-152 [NEEDS HUMAN INPUT] What is the stored status name for a timed-out transaction and for a reverted transaction? The PRD says a timeout 'shows as failed' and gives no status for a revert.
  feature: m3-f15-worker-signing-policy-chaininstruction-processing
  source: plan:02-master-prd/Master_PRD.md#FR-326

**Decisions**

- Resolved Q-153: The amended wording applies: one KMS key with a role-to-contract/function policy table (not per key), no operator same-nonce re-send (a stuck or dropped transaction shows as failed), and a replacement reusing the same nonce applies only if one is added (product owner, via spec-m3-f14-worker-signing-policy-and-chaininstruction-processing).
  feature: m3-f15-worker-signing-policy-chaininstruction-processing

## Retired

None.
