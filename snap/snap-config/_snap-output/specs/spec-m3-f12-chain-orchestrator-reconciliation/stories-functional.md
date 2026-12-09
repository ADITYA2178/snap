# M3-F13 Chain and orchestrator reconciliation — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M3-F13 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99255](https://teamipreo.atlassian.net/jira/browse/FIBB-99255)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature has no screen: the on-demand run is an API or a command.

## Cross-cutting rules

- **CC-1** The on-demand reconciliation run is authenticated and deny-by-default under the one-Deal-User rule. An unauthenticated call returns nothing and changes nothing. (SPEC constraint; PRD D-003.)
- **CC-2** The RPC provider is never trusted, and only finalized blocks count. (SPEC constraints; PRD S-17, FR-465, FR-466.)
- **CC-3** The reconciliation covers the deal's own instructions and contracts, for deployment, registry, mint and settlement events. The idempotency key of M3-F11 links each instruction to at most one event. (SPEC CAP-3, assumptions.)
- **CC-4** Alerts are a log entry and an email to the Deal User, with no external pager. Each run's result and each mismatch are written to the audit chain of M3-F12. (SPEC constraints.)
- **CC-5** There is no reconciliation screen, and mismatches are not corrected automatically. The traceability view is M3-F14 and the worker M3-F15. (SPEC non-goals.)
- **CC-6** The form of the on-demand run (API or command) is set in the build. Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence. Test data is synthetic only. (SPEC constraints.)

## Story 1: The indexer reads finalized blocks only and resumes from its cursor

**User Story**

As a reviewer, I want the platform to read only final chain data without losing its place, so that reconciliation rests on settled facts.

**Context**

The indexer reads finalized blocks and keeps a cursor in PostgreSQL.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** blocks that are not yet finalized
**WHEN** the indexer runs
**THEN** they are not read

_Scenario 2_
**GIVEN** finalized blocks
**WHEN** the indexer reads them
**THEN** the cursor is saved in PostgreSQL after each batch

_Scenario 3_
**GIVEN** the indexer restarts
**WHEN** it resumes
**THEN** it continues from the cursor without gaps or repeats

_Scenario 4_
**GIVEN** a chain reorganisation of non-finalized blocks
**WHEN** it happens
**THEN** nothing indexed is affected

**Validations**

- Only finalized blocks are read (CC-2).
- The cursor is persisted.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The cursor is lost | The indexer rebuilds from the deal's first deployment block without duplicates. |

**Out of Scope**

The matching (story 3).

**Assumptions**

- The indexer follows the deal's own contracts.

**References & Dependencies**

CC-2. PRD M3-F13 SF01, FR-465. Depends on M3-F12.

**Traceability:** SF M3-F13-SF01; FR FR-465; Lake rules BR-168, BR-317.

## Story 2: Forged logs are rejected

**User Story**

As a reviewer, I want logs checked before they are believed, so that a lying RPC provider cannot create a false record.

**Context**

The RPC provider is untrusted. Each log is checked against the expected contract and event signature and de-duplicated by transaction hash and log index.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a log from a wrong contract address
**WHEN** it is indexed
**THEN** it is rejected

_Scenario 2_
**GIVEN** a log with a wrong event signature
**WHEN** it is indexed
**THEN** it is rejected

_Scenario 3_
**GIVEN** a log with the same transaction hash and log index as one already indexed
**WHEN** it is indexed
**THEN** it is ignored as a duplicate

_Scenario 4_
**GIVEN** a log from a block that is not finalized
**WHEN** it is indexed
**THEN** it is rejected

_Scenario 5_
**GIVEN** a valid log from the expected contract
**WHEN** it is indexed
**THEN** it is accepted once

**Validations**

- Contract, signature and uniqueness are checked on every log (CC-2).
- The four forged cases are separate tests.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The same valid log arrives twice | It is stored once. |

**Out of Scope**

Matching to instructions (story 3).

**Assumptions**

- The expected contracts and events are those of the deal.

**References & Dependencies**

CC-2. PRD M3-F13 SF01, FR-466, AC01. Depends on story 1.

**Traceability:** SF M3-F13-SF01; FR FR-466; AC M3-F13-AC01; Lake rules BR-168, BR-318, VAL-82, VAL-83.

## Story 3: Every instruction is matched to exactly one event across the four event groups

**User Story**

As a reviewer, I want each instruction matched to one event, so that no on-chain action is unexplained.

**Context**

Each ChainInstruction for deployment, registry, mint and settlement is matched to exactly one accepted event.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an instruction for each of deployment, registry, mint and settlement
**WHEN** its event is indexed
**THEN** each instruction is matched to exactly one event

_Scenario 2_
**GIVEN** an instruction that was retried under the same idempotency key
**WHEN** it is matched
**THEN** it counts as one instruction with at most one event

_Scenario 3_
**GIVEN** a transaction that was dropped and never reached the chain
**WHEN** the deal is reconciled
**THEN** it counts as nothing sent, not as an unmatched instruction

_Scenario 4_
**GIVEN** an event with no instruction
**WHEN** it is indexed
**THEN** it is passed to the alerts of story 4

**Validations**

- One instruction, one event (CC-3).
- The match is by the instruction's transaction and idempotency key.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Two instructions would match one event | Only one matches and the other is reported as missing. |

**Out of Scope**

Alerts (story 4); the worker and the pipeline (M3-F15).

**Assumptions**

- Instructions are those of M3-F15's pipeline.

**References & Dependencies**

CC-3. PRD M3-F13 SF02, FR-467, FR-468. Depends on story 2, M3-F11.

**Traceability:** SF M3-F13-SF02; FR FR-467, FR-468; Lake rules BR-319, BR-320.

## Story 4: Missing and unexpected events raise alerts

**User Story**

As a Deal User, I want a gap between the platform and the chain to be flagged, so that I can look into it.

**Context**

A missing event or an unexpected event on the deal's own contracts raises an alert.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an instruction whose event never appears
**WHEN** the deal is reconciled
**THEN** it is reported as missing
**AND** an alert is raised as a log entry and an email to the Deal User

_Scenario 2_
**GIVEN** an event on the deal's own contracts with no instruction
**WHEN** it is indexed
**THEN** it is reported as unexpected
**AND** an alert is raised

_Scenario 3_
**GIVEN** a successful transfer by an outsider wallet on the deal's contracts
**WHEN** it is indexed
**THEN** it is flagged as unexpected

_Scenario 4_
**GIVEN** an alert
**WHEN** it is raised
**THEN** it is written to the audit chain of M3-F12

_Scenario 5_
**GIVEN** an event on a contract that is not the deal's
**WHEN** it is seen
**THEN** it is not part of the check

**Validations**

- No external pager (CC-4).
- Mismatches are not corrected automatically (CC-5).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The same gap is found on every run | It is reported on each run, not silently dropped. |

**Out of Scope**

A reconciliation screen (CC-5).

**Assumptions**

- The email goes to the Deal User.

**References & Dependencies**

CC-3 to CC-5. PRD M3-F13 SF03, FR-467. Depends on story 3.

**Traceability:** SF M3-F13-SF03; FR FR-467; Lake rules BR-323.

## Story 5: A completed deal reconciles to 100%, and the result is written to the audit chain

**User Story**

As a reviewer, I want to show that a finished deal reconciles completely, so that the proof of value is credible.

**Context**

Reconciliation runs on demand per deal and automatically when the last settlement is Settled.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a completed deal
**WHEN** reconciliation runs
**THEN** 100% of instructions match an event
**AND** the result states matched, missing and unexpected counts

_Scenario 2_
**GIVEN** the last settlement of a deal becoming Settled
**WHEN** it happens
**THEN** reconciliation runs automatically

_Scenario 3_
**GIVEN** a run
**WHEN** it ends
**THEN** its result is written to the audit chain of M3-F12

_Scenario 4_
**GIVEN** a deal with one missing event
**WHEN** reconciliation runs
**THEN** the match is below 100% and the missing event is named

_Scenario 5_
**GIVEN** an unauthenticated call
**WHEN** the on-demand run is requested
**THEN** it is refused and nothing runs

**Validations**

- The 100% is per deal (CC-3).
- The run reads only (CC-1).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A deal has no instructions yet | The run reports zero matched, zero missing, zero unexpected. |

**Out of Scope**

A screen for the result (CC-5); validation on the UAT build (M4).

**Assumptions**

- The run form is set in the build (CC-6).

**References & Dependencies**

CC-1, CC-3 to CC-6. PRD M3-F13 FR-468, AC02. Depends on stories 3 and 4, M3-F12.

**Traceability:** SF M3-F13-SF02; FR FR-468; AC M3-F13-AC02; Lake rules BR-321, BR-322, BR-324.
