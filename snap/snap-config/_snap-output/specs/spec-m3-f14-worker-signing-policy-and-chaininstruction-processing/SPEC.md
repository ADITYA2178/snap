---
id: SPEC-m3-f14-worker-signing-policy-and-chaininstruction-processing
companions:
  - ../../context/features/m3-f15-worker-signing-policy-chaininstruction-processing.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m3-f15-worker-signing-policy-chaininstruction-processing
refs: [M3-F15-SF01, M3-F15-SF02, M3-F15-SF03, M3-F15-SF04]
covers: [FR-17, FR-321, FR-322, FR-323, FR-324, FR-325, FR-326, FR-327, FR-328, FR-329]
acceptance: [M3-F15-AC01, M3-F15-AC02]
planner_rules: [BR-140, BR-141, BR-142]
epic: FIBB-99270
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99270
order: 44
depends_on_specs:
  - spec-m1-f14-environments-cicd-and-key-vault-baseline
rules_touched: [BR-154, BR-155, BR-156, BR-167, BR-396, BR-397, BR-398, BR-399, BR-400, BR-401, BR-402, BR-403, BR-404, BR-429, ST-53, ST-54, ST-55, ST-56, ST-57, ST-58, VAL-130, VAL-131]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M3-F15 Worker signing policy and ChainInstruction processing

## Why

Make the worker the only component that signs and sends transactions, only under a strict policy, with safe and idempotent processing. The api records intent and never touches the key or the chain. The deployment, mint, registry and settlement features of M2 and M3 all depend on this one path. This feature was moved from M2 to M3 (D-015), and M3 is derived from non-workbook sources (D-018, S-03, S-04, S-16), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The worker signs only what policy allows.
  - **success:** Every signing request must match a Queued ChainInstruction, and each request may call only the contracts and functions allowed for its role. Anything else is refused and alerted (FR-321, FR-322, AC01).

- **CAP-2**
  - **intent:** No key can be taken.
  - **success:** No platform private key leaves KMS, only the worker role can sign, and no key material appears in logs (FR-323).

- **CAP-3**
  - **intent:** Every instruction follows one visible lifecycle.
  - **success:** A ChainInstruction goes Queued (idempotency key saved), Signed (nonce set, KMS signature), Broadcast (hash saved, then sent), Pending (waiting for the receipt), then Confirmed (finalized, event indexed). A send error (KMS or RPC) returns it to Queued, at most 3 times (FR-324, FR-325, AC02). A reverted transaction is not retried and raises an alert and a log entry.

- **CAP-4**
  - **intent:** A retry never makes a second transaction, and records never disagree.
  - **success:** Every ChainInstruction carries an idempotency key saved at Queued. The api writes the business change, any Queued instruction and the pending audit row in one database transaction, so an instruction or audit entry exists if and only if the change committed (FR-327, FR-328).

- **CAP-5**
  - **intent:** Transactions are sent one at a time per key and only counted when final.
  - **success:** A single sender per key is enforced by a PostgreSQL advisory lock, nonces are managed, and an instruction is marked Confirmed only after finalized blocks (FR-329).

- **CAP-6**
  - **intent:** The api hands work to the worker safely and callers can follow it.
  - **success:** The database row is the source of truth and SNS + SQS only signal the worker. A long-running action returns 202 with an operation id and a status call (BR-141), and the existing screens read the status from the instruction.

## Constraints

- Only the worker signs, sends and appends to the audit log (BR-140). Only the worker IAM role has kms:Sign (S-03).
- One KMS key is used in the proof of value (D-016); there are no separate keys. The signing policy alone limits each request, as a configured table of role against allowed contract and function, with the role set by the instruction type.
- Retries are bounded at 3 and reverts are never auto-retried (BR-142). The operator re-send with the same nonce and more gas (FR-326) is not built, so a stuck or dropped transaction shows as failed (consistent with M3-F11).
- Dev and QA use real AWS SNS and SQS; unit tests use a local stand-in. Integration tests run against a local Hardhat node (S-16). Off-policy alerts are a log entry and an email to the Deal User, with no external pager.
- Restart and stuck-transaction runbooks are written and kept with the evidence pack before M3 exit.

## Non-goals

- Mint approval governance and the settlement instructions themselves, reconciliation (M3-F13), and the audit chain (M3-F12).
- Separate keys per role, a production key setup, and the same-nonce re-send by an operator.

## Success signal

- AC01 and AC02 pass on dev and QA, and on a local Hardhat node for the integration tests: a tester sees a request with no Queued instruction, and a request for a function not allowed for its role, refused with an alert; sees an instruction go through Queued, Signed, Broadcast, Pending and Confirmed, a send error retried at most 3 times with only one transaction, and Confirmed only after finalized blocks; and finds no key material in the logs. The two runbooks exist. No baseline or target measure is stated.

## Assumptions

- The instruction types and their allowed contracts and functions are set in the build, with a negative test per role.
- The status call and the operation id format are set in the build.

## Open Questions

- Business impact and success measure for the worker: TBD, deferred by the owner (D-037).
