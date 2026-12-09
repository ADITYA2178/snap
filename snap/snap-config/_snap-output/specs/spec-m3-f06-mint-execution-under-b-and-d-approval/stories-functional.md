# M3-F07 Mint execution under B&D approval — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M3-F07 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99238](https://teamipreo.atlassian.net/jira/browse/FIBB-99238)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** The user is authenticated, every endpoint is deny-by-default, and the acting user is recorded. The mint is approved off-chain by the single Deal User, with no multi-signature. An unauthenticated call returns nothing and changes nothing. (SPEC constraint; PRD BR-100, D-003, D-017.)
- **CC-2** Only the token-agent role mints, using the single KMS key and only through the signing policy of M3-F15. The supply is minted once. (SPEC constraint; PRD BR-211, BR-212, S-04, D-016.)
- **CC-3** The statuses are queued, sending, confirmed and failed, with a percentage, delivered over SSE with polling as fallback, as in M2-F14. The mint action returns 202 with an operation id. (SPEC CAP-2; PRD FR-434.)
- **CC-4** A reverted mint is never retried automatically. A send error is retried at most 3 times by M3-F15. A manual retry button on a failed mint starts a new audited attempt under the same approval and the same idempotency key, never when a mint is confirmed. (SPEC CAP-3; user answers.)
- **CC-5** The supply to mint is the supply in wei from M3-F06 (Final Issuance Amount times 10^18), minted to the B&D wallet only. (SPEC CAP-2; M3-F06.)
- **CC-6** The revert and supply checks run as Hardhat invariant tests (S-15) in CI and as QA scenarios on Amoy for the holder and `totalSupply` check. A revert or send failure is simulated in the test setup. (SPEC constraint; user answers.)
- **CC-7** The time format, any explorer link and the refusal wording are not asserted. Readiness and the snapshot belong to M3-F06, and the signing policy and lifecycle to M3-F15. Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence. Test data is synthetic only. (SPEC constraint; PRD S-01.)

## Story 1: An explicit approve action enables the Mint action

**User Story**

As a Deal User, I want to approve the mint deliberately before it can be run, so that nothing is minted by accident.

**Context**

Once the deal is READY, Step 11 offers an approve action. It records the approver, the UTC timestamp and the snapshot values. The Mint action is enabled only after the approval.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal that is READY and not yet approved
**WHEN** Step 11 is opened
**THEN** the approve action is available
**AND** the Mint action is disabled

_Scenario 2_
**GIVEN** the approve action is used
**WHEN** the approval is recorded
**THEN** the approver is the logged-in user
**AND** the UTC timestamp and the snapshot values are recorded

_Scenario 3_
**GIVEN** the deal is approved
**WHEN** Step 11 is viewed
**THEN** the Mint action is enabled

_Scenario 4_
**GIVEN** the deal is not READY
**WHEN** Step 11 is opened
**THEN** the approve action is not available

**Validations**

- Approve and Mint are two separate clicks (CC-1).
- The snapshot is that of M3-F06.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The approve action is used twice quickly | One approval is recorded. |

**Out of Scope**

The final nature of the approval (story 2).

**Assumptions**

- The approver is the Issuer, the single Deal User.

**References & Dependencies**

CC-1, CC-5, CC-7. PRD M3-F07 SF01, FR-432, AC01. Depends on M3-F06.

**Traceability:** SF M3-F07-SF01; FR FR-432; AC M3-F07-AC01; Lake rules BR-422, BR-426, VAL-147, ST-70.

## Story 2: The server refuses a mint without approval and an approval is final

**User Story**

As a reviewer, I want the server to refuse an unapproved mint and approvals to be final, so that approval cannot be bypassed or undone.

**Context**

The server refuses a mint request without approval. An approval cannot be withdrawn and a second approval request is refused. Every attempt is audited.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal that is READY and not approved
**WHEN** a mint request is made
**THEN** the server refuses it
**AND** no mint is started

_Scenario 2_
**GIVEN** an approved deal
**WHEN** a withdrawal of the approval is requested
**THEN** it is refused
**AND** the approval is unchanged

_Scenario 3_
**GIVEN** an approved deal
**WHEN** a second approval request is made
**THEN** it is refused

_Scenario 4_
**GIVEN** an approval or a refusal
**WHEN** the audit is read
**THEN** an entry exists with the acting user and the outcome

_Scenario 5_
**GIVEN** an unauthenticated call
**WHEN** an approval or a mint is requested
**THEN** it is refused and returns nothing

**Validations**

- The refusal is made on the server (CC-1).
- The refusal wording is not asserted (CC-7).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The approval is requested for a deal that is not READY | It is refused. |

**Out of Scope**

The mint itself (story 3).

**Assumptions**

- The audit trail is the one used by the other features.

**References & Dependencies**

CC-1, CC-7. PRD M3-F07 SF01, FR-432, AC01. Depends on story 1.

**Traceability:** SF M3-F07-SF01; FR FR-432; AC M3-F07-AC01; Lake rules BR-422, BR-425.

## Story 3: The mint returns 202, shows progress and mints the full supply to the B&D wallet only

**User Story**

As a Deal User, I want to run the mint and follow it, so that I know when the full supply is in the B&D wallet.

**Context**

After approval, the Mint action starts a long-running mint. It returns 202 with an operation id and shows progress. The full supply from the snapshot goes to the B&D wallet only.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an approved deal
**WHEN** the Mint action is used
**THEN** it returns 202 with an operation id
**AND** the status starts as queued

_Scenario 2_
**GIVEN** the mint is under way
**WHEN** progress is followed over SSE
**THEN** the status moves through queued, sending and confirmed
**AND** a percentage is shown

_Scenario 3_
**GIVEN** SSE is not available
**WHEN** the client polls the operation
**THEN** it receives the same status and percentage

_Scenario 4_
**GIVEN** the mint is confirmed
**WHEN** the recipient is checked
**THEN** the full supply is minted to the B&D wallet only

**Validations**

- Statuses are those of CC-3.
- The supply is that of CC-5.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The client reconnects mid-way | It resumes from the current status. |

**Out of Scope**

Failures and retry (story 5); the on-chain rules (story 6).

**Assumptions**

- The worker processes the instruction under M3-F15.

**References & Dependencies**

CC-1 to CC-3, CC-5, CC-7. PRD M3-F07 SF02, FR-433, FR-434, AC01. Depends on M3-F06, M3-F15.

**Traceability:** SF M3-F07-SF02; FR FR-433, FR-434; AC M3-F07-AC01; BR BR-211, BR-212; Lake rules BR-422, BR-423, BR-424, ST-71.

## Story 4: A double submission gives one mint and a confirmed mint cannot be repeated

**User Story**

As a Deal User, I want a double click to mint once, so that the supply is never doubled.

**Context**

The idempotency key is per deal. A double submission gives one mint, and a further mint request after a confirmed mint is refused.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an approved deal
**WHEN** the Mint action is used twice quickly
**THEN** one mint is made
**AND** one instruction exists

_Scenario 2_
**GIVEN** a confirmed mint
**WHEN** a further mint request is made
**THEN** it is refused
**AND** no second mint is made

_Scenario 3_
**GIVEN** the mint is confirmed
**WHEN** the supply is read
**THEN** it is minted once

**Validations**

- The idempotency key is per deal (CC-4).
- The supply is minted once (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Two browsers submit at the same time | One mint is made. |

**Out of Scope**

Failures and retry (story 5).

**Assumptions**

- The idempotency is provided by M3-F15.

**References & Dependencies**

CC-2, CC-4, CC-7. PRD M3-F07 SF02, FR-435, BR-212, AC02. Depends on story 3.

**Traceability:** SF M3-F07-SF02; FR FR-435; AC M3-F07-AC02; BR BR-212; Lake rules BR-424, BR-427.

## Story 5: A failed mint shows failed and can be retried manually

**User Story**

As a Deal User, I want to retry a failed mint myself, so that a failure does not leave me stuck.

**Context**

A reverted mint is shown as failed with no automatic retry. A send error is retried at most 3 times by M3-F15. A manual retry button on a failed mint starts a new audited attempt under the same approval.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a mint that reverts (simulated)
**WHEN** the status is read
**THEN** it shows failed
**AND** no automatic retry is made

_Scenario 2_
**GIVEN** a send error (simulated)
**WHEN** the mint is processed
**THEN** it is retried at most 3 times by M3-F15

_Scenario 3_
**GIVEN** a failed mint
**WHEN** the screen is viewed
**THEN** a manual retry button is shown

_Scenario 4_
**GIVEN** the manual retry button is used
**WHEN** the attempt is processed
**THEN** a new attempt starts under the same approval and the same idempotency key
**AND** the attempt is audited

_Scenario 5_
**GIVEN** a confirmed mint
**WHEN** the screen is viewed
**THEN** the manual retry button is not shown
**AND** a retry request is refused

**Validations**

- The manual retry is only for a failed mint (CC-4).
- A revert or failure is simulated in the test setup (CC-6).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A retry is used after a manual retry also fails | Another attempt can be started and each is audited. |

**Out of Scope**

The retry mechanics and alerts (M3-F15).

**Assumptions**

- The number of manual retries is not limited.

**References & Dependencies**

CC-1, CC-3, CC-4, CC-6, CC-7. PRD M3-F07 SF02, FR-435, AC02. Depends on story 3, M3-F15.

**Traceability:** SF M3-F07-SF02; FR FR-435; AC M3-F07-AC02; Lake rules BR-428, ST-72, ST-73.

## Story 6: Only the token agent can mint and not above the cap

**User Story**

As a reviewer, I want the chain itself to prevent a wrong mint, so that supply is protected even if the application is bypassed.

**Context**

The token contract refuses a mint by anyone but the token agent and any amount above the cap. After a confirmed mint the supply and the holder are checked.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a caller that is not the token agent
**WHEN** it tries to mint
**THEN** the transaction reverts

_Scenario 2_
**GIVEN** an amount above the supply cap
**WHEN** a mint is attempted
**THEN** the transaction reverts

_Scenario 3_
**GIVEN** a confirmed mint
**WHEN** totalSupply is read
**THEN** it equals the supply in wei of the deal

_Scenario 4_
**GIVEN** a confirmed mint
**WHEN** the holders are checked
**THEN** all tokens are held by the B&D wallet
**AND** no other wallet holds tokens

**Validations**

- The checks are Hardhat invariant tests in CI and a QA check on Amoy (CC-6).
- The supply is the supply in wei (CC-5).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The mint is attempted for zero tokens | It is refused. |

**Out of Scope**

The signing policy itself (M3-F15).

**Assumptions**

- The contract is the one deployed by M2-F14.

**References & Dependencies**

CC-2, CC-5, CC-6, CC-7. PRD M3-F07 SF02, FR-436, BR-211, AC03, AC04. Depends on M2-F14, M3-F06.

**Traceability:** SF M3-F07-SF02; FR FR-436; AC M3-F07-AC03, M3-F07-AC04; BR BR-211; Lake rules BR-423, VAL-148, VAL-149, VAL-150.

## Story 7: The mint is indexed and the result is shown

**User Story**

As a Deal User, I want to see the result of the mint, so that I can confirm what was minted.

**Context**

The `TokensMinted` event and the tx hash are indexed on finalized blocks only and recorded. On confirmation the screen shows the result.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a mint whose block is not yet finalized
**WHEN** the status is read
**THEN** it is not confirmed
**AND** the event is not yet recorded

_Scenario 2_
**GIVEN** the block is finalized
**WHEN** the record is read
**THEN** the TokensMinted event and the tx hash are recorded

_Scenario 3_
**GIVEN** the mint is confirmed
**WHEN** Step 11 is viewed
**THEN** it shows the token supply, the issuance amount, the executed-at time and the tx hash

_Scenario 4_
**GIVEN** the shown values
**WHEN** they are compared with the record
**THEN** each equals the recorded value

**Validations**

- Only finalized blocks confirm a mint (CC-3).
- The time format and any explorer link are not asserted (CC-7).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The indexing is delayed | The status stays pending until the event is recorded. |

**Out of Scope**

The reconciliation of chain and orchestrator records (M3-F13).

**Assumptions**

- The indexing is provided by the worker of M3-F15.

**References & Dependencies**

CC-3, CC-7. PRD M3-F07 SF03, FR-437, AC01. Depends on story 3, M3-F15.

**Traceability:** SF M3-F07-SF03; FR FR-437; AC M3-F07-AC01; Lake rules ST-71.
