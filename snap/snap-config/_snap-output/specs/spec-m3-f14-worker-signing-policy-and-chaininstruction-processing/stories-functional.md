# M3-F15 Worker signing policy and ChainInstruction processing — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M3-F15 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99270](https://teamipreo.atlassian.net/jira/browse/FIBB-99270)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature has no screen: the worker, the queue and the status call are backend only.

## Cross-cutting rules

- **CC-1** Only the worker signs, sends and appends to the audit log. The api records intent and never touches KMS or the chain. Only the worker role has kms:Sign. (SPEC constraints; PRD BR-140, S-03.)
- **CC-2** One KMS key is used in the proof of value, and there are no separate keys. The signing policy alone limits each request, as a configured table of role against allowed contract and function, with the role set by the instruction type. (SPEC constraints; user answers.)
- **CC-3** Retries are bounded at 3 and only for send errors (KMS or RPC). A reverted transaction is never auto-retried and raises an alert and a log entry. The operator same-nonce re-send is not built, so a stuck or dropped transaction shows as failed. (SPEC constraints; PRD BR-142.)
- **CC-4** Alerts are a log entry and an email to the Deal User, with no external pager. No key material appears in logs. (SPEC constraints; PRD S-12.)
- **CC-5** Dev and QA use real AWS SNS and SQS, and unit tests use a local stand-in. Integration tests run against a local Hardhat node. The database row is the source of truth and the queue only signals the worker. (SPEC constraints; PRD S-16.)
- **CC-6** Mint approval governance, settlement instructions, reconciliation (M3-F13) and the audit chain (M3-F12) are not built here. The instruction types, the status call format and the operation id format are set in the build. Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence. Test data is synthetic only. (SPEC non-goals, assumptions.)

## Story 1: The worker refuses a request with no Queued instruction or one not allowed for its role, and alerts

**User Story**

As a security reviewer, I want the worker to sign only what policy allows, so that off-policy signatures are impossible.

**Context**

Every signing request must match a Queued ChainInstruction and a role allowed to call the target contract and function.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a signing request that does not match a Queued ChainInstruction
**WHEN** the worker evaluates it
**THEN** it is refused
**AND** an alert is raised

_Scenario 2_
**GIVEN** a request for a contract or function not allowed for its role
**WHEN** the worker evaluates it
**THEN** it is refused
**AND** an alert is raised

_Scenario 3_
**GIVEN** a request that matches a Queued instruction and an allowed contract and function
**WHEN** the worker evaluates it
**THEN** it is signed

_Scenario 4_
**GIVEN** each role in the policy table
**WHEN** a negative test is run
**THEN** each role is refused for a function outside its allowance

**Validations**

- The role comes from the instruction type, not from a separate key (CC-2).
- The alert is a log entry and an email to the Deal User (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The policy table is missing an instruction type | The request is refused. |

**Out of Scope**

The instruction types themselves (CC-6).

**Assumptions**

- The table is held in configuration.

**References & Dependencies**

CC-1, CC-2, CC-4. PRD M3-F15 SF01, FR-321, FR-322, AC01. Depends on M1-F14.

**Traceability:** SF M3-F15-SF01; FR FR-17, FR-321, FR-322; AC M3-F15-AC01; BR BR-140; Lake rules BR-154, BR-396, BR-402, VAL-130.

## Story 2: No key leaves KMS, only the worker role can sign, and no key material is logged

**User Story**

As a security reviewer, I want the key to be unreachable, so that a stolen app or log gives no signing power.

**Context**

Signing happens inside KMS and only the worker role holds kms:Sign.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the platform key
**WHEN** its material is requested by any component
**THEN** it never leaves KMS

_Scenario 2_
**GIVEN** the api role
**WHEN** it tries to sign
**THEN** it is refused by KMS

_Scenario 3_
**GIVEN** the worker role
**WHEN** it signs an allowed request
**THEN** it succeeds

_Scenario 4_
**GIVEN** the logs of a processed instruction
**WHEN** they are searched
**THEN** no key material appears

**Validations**

- Only the worker role has kms:Sign (CC-1).
- No key material in logs (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A debug log level is on | Key material still does not appear. |

**Out of Scope**

Production key setup and key rotation.

**Assumptions**

- There is one KMS key (CC-2).

**References & Dependencies**

CC-1, CC-2, CC-4. PRD M3-F15 FR-323, S-03, S-12. Depends on M1-F14.

**Traceability:** SF M3-F15-SF01; FR FR-323; BR BR-140; Lake rules BR-154, BR-397, BR-429.

## Story 3: A ChainInstruction follows the lifecycle to Confirmed, retrying a send error at most 3 times

**User Story**

As an operator, I want every instruction to move through clear states, so that I can tell where it is.

**Context**

Queued, Signed, Broadcast, Pending and Confirmed. A send error returns the instruction to Queued.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a Queued ChainInstruction
**WHEN** it is processed
**THEN** it goes Signed (nonce set, KMS signature), Broadcast (hash saved, then sent), Pending, then Confirmed after finalized blocks

_Scenario 2_
**GIVEN** a KMS or RPC send error
**WHEN** it occurs
**THEN** the instruction returns to Queued
**AND** it is retried up to 3 times
**AND** after 3 failures the failure is surfaced

_Scenario 3_
**GIVEN** a reverted transaction
**WHEN** it is detected
**THEN** it is not retried
**AND** an alert and a log entry are raised

_Scenario 4_
**GIVEN** a stuck or dropped transaction
**WHEN** the timeout passes
**THEN** it shows as failed
**AND** no same-nonce re-send is made

**Validations**

- Retries are bounded at 3 and only for send errors (CC-3).
- Confirmed only after finalized blocks.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The send error clears on the second attempt | One transaction results and the instruction continues. |

**Out of Scope**

The operator re-send (CC-3); failure codes of M3-F11.

**Assumptions**

- Integration tests run on a local Hardhat node (CC-5).

**References & Dependencies**

CC-1, CC-3, CC-5. PRD M3-F15 SF02, FR-324, FR-325, BR-142, AC02. Depends on story 1.

**Traceability:** SF M3-F15-SF02; FR FR-324, FR-325, FR-326; AC M3-F15-AC02; BR BR-142; Lake rules BR-156, BR-167, BR-398, BR-400, BR-403, ST-53, ST-54, ST-55, ST-56, ST-57, ST-58.

## Story 4: A retry never creates a second transaction, and the change, instruction and audit row commit together

**User Story**

As an operator, I want retries to be safe and records to agree, so that deployment and settlement never duplicate or drift.

**Context**

Every instruction carries an idempotency key saved at Queued. The api writes the business change, the Queued instruction and the pending audit row in one database transaction.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an instruction with an idempotency key
**WHEN** it is retried after a send error
**THEN** no second transaction is created

_Scenario 2_
**GIVEN** a business change with its instruction and audit row
**WHEN** the database transaction commits
**THEN** all three exist

_Scenario 3_
**GIVEN** the database transaction fails
**WHEN** it rolls back
**THEN** none of the business change, the instruction and the audit row exists

_Scenario 4_
**GIVEN** the same request made twice with the same key
**WHEN** it is received
**THEN** only one instruction exists

**Validations**

- One instruction, one key, at most one transaction (CC-1).
- An instruction exists only if the change committed.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The api crashes after the commit | The worker still finds the Queued row. |

**Out of Scope**

A replacement transaction with a reused nonce, unless the build adds one.

**Assumptions**

- The pending audit row is chained by M3-F12.

**References & Dependencies**

CC-1, CC-3. PRD M3-F15 SF03, FR-327, FR-328. Depends on story 3, M3-F12.

**Traceability:** SF M3-F15-SF03; FR FR-327, FR-328; AC M3-F15-AC02; Lake rules BR-155, BR-156, BR-401, VAL-131.

## Story 5: One sender per key, correct nonces, and Confirmed only after finalized blocks

**User Story**

As an operator, I want transactions sent one at a time and counted only when final, so that nonces never clash.

**Context**

A PostgreSQL advisory lock keeps a single sender per key. Nonces are managed, and an instruction is Confirmed only on finalized blocks.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** two workers running
**WHEN** both try to send for the same key
**THEN** only one holds the advisory lock and sends

_Scenario 2_
**GIVEN** several instructions for one key
**WHEN** they are sent
**THEN** nonces are consecutive with no gap or reuse

_Scenario 3_
**GIVEN** a transaction mined in a block that is not finalized
**WHEN** its status is read
**THEN** the instruction stays Pending

_Scenario 4_
**GIVEN** a transaction in a finalized block with its event indexed
**WHEN** its status is read
**THEN** the instruction is Confirmed

**Validations**

- One sender per key (CC-1).
- Finality is the only route to Confirmed.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The worker restarts while holding the lock | The lock is released and another worker continues from the stored nonce. |

**Out of Scope**

Reconciliation (M3-F13).

**Assumptions**

- The lock is held for the whole send of one instruction.

**References & Dependencies**

CC-1, CC-5. PRD M3-F15 SF04, FR-329. Depends on story 3.

**Traceability:** SF M3-F15-SF04; FR FR-329; AC M3-F15-AC02; Lake rules BR-399, BR-400.

## Story 6: A long-running action returns 202 with an operation id, and the runbooks are written

**User Story**

As an operator, I want to follow a long action and know what to do when the worker stops, so that I can run the demo with confidence.

**Context**

The api answers a long-running action with 202 and an operation id. A status call reports the state, and the existing screens read the status from the instruction.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a long-running action such as a deployment
**WHEN** it is requested
**THEN** the api returns 202 with an operation id

_Scenario 2_
**GIVEN** an operation id
**WHEN** the status call is made
**THEN** it returns the instruction's state

_Scenario 3_
**GIVEN** the database row
**WHEN** the queue is down
**THEN** the row stays the source of truth and the worker picks it up when the queue returns

_Scenario 4_
**GIVEN** the evidence pack
**WHEN** it is reviewed before M3 exit
**THEN** it holds a runbook for a worker restart and a runbook for a stuck or failed transaction

**Validations**

- The row is the source of truth; the queue only signals (CC-5).
- Runbooks are short and written (CC-6).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| An operation id is unknown | The status call returns not found. |

**Out of Scope**

A new screen; the operator re-send.

**Assumptions**

- The format of the operation id and the status call is set in the build.

**References & Dependencies**

CC-1, CC-5, CC-6. PRD M3-F15 BR-141, DoD. Depends on story 3.

**Traceability:** BR BR-141; Lake rules BR-404.
