# M2-F05 Uniqueness, wallet counter and step progression — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M2-F05 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99193](https://teamipreo.atlassian.net/jira/browse/FIBB-99193)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint behind the Stakeholders step applies a deny-by-default authorization check, so an unauthorized call returns no deal data and changes nothing. The acting user is recorded on write. (SPEC constraint; PRD BR-100, D-003.)
- **CC-2** Uniqueness is enforced on the server across all seven roles, including the derived registrar. A save with a duplicate is rejected with the same message and nothing is stored. Any other failure shows the error message from the response in a toaster. (SPEC constraint; PRD Scope D-04.)
- **CC-3** Name uniqueness ignores case and surrounding whitespace only, so spaces inside a name make names different. LEI uniqueness is case-insensitive. Wallet uniqueness is case-insensitive after whitespace is stripped, and a duplicate error applies only to a format-valid wallet. (SPEC constraint; PRD BR-111..113.)
- **CC-4** A duplicate is flagged on the card being edited; the original card stays untouched and error-free. Continue is disabled while any error stands. (SPEC constraint; PRD FR-251..253.)
- **CC-5** Strings are exact and asserted verbatim: 'Stakeholder name must be unique across all stakeholders.', 'Stakeholder LEI must be unique across all stakeholders.', 'Wallet address must be unique across all stakeholders.', 'Wallet address is required for DLT issuances.', 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles', 'Wallet address must be an EVM address (0x + 40 hex chars).' and 'Wallets captured: 7 / 7'. A counter reading between 0 and 7 follows 'Wallets captured: N / 7'. (SPEC constraint.)
- **CC-6** The Stakeholders step is Complete only when all seven roles are complete, valid and unique. The Transfer Controls step opens after Continue, and its content is out of scope. Formats belong to M2-F04, the cards to M2-F03, and the rail and Back and Continue shell to M1-F12. (SPEC constraint; PRD BR-114.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: Name uniqueness across the seven roles

**User Story**

As a Deal User, I want a duplicate stakeholder name flagged on the card I edit, so that each stakeholder is distinct.

**Context**

Stakeholder Name is unique across all seven roles, ignoring case and surrounding whitespace. A duplicate is marked invalid on the edited card with 'Stakeholder name must be unique across all stakeholders.'. The original card stays untouched and error-free, and Continue is disabled. Correcting the duplicate clears the error and keeps the value. Spaces inside a name are significant, so 'Acme  Bank' and 'Acme Bank' are different names.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** seven roles with one name already entered
**WHEN** a second card is given the same name, ignoring case and surrounding whitespace
**THEN** the edited card shows 'Stakeholder name must be unique across all stakeholders.'
**AND** the original card is untouched and shows no error
**AND** Continue is disabled.

_Scenario 2_
**GIVEN** a duplicate name is flagged
**WHEN** the user corrects it to a different name
**THEN** the error clears
**AND** the value is kept.

_Scenario 3_
**GIVEN** all seven roles have distinct names
**WHEN** the names are validated
**THEN** all are accepted and no uniqueness error is shown.

_Scenario 4_
**GIVEN** a request to save a card with a duplicate name reaches the server
**WHEN** it is processed
**THEN** it is rejected with the same message and nothing is stored.

_Scenario 5_
**GIVEN** two names differ only by spaces inside the name
**WHEN** the names are compared
**THEN** they are treated as different and neither is flagged.

**Validations**

- The message is exact (CC-5).
- Comparison follows CC-3.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Names differ only in letter case | They are duplicates. |
| The duplicate is entered on the first card against a later card | The edited first card is flagged and the other stays error-free. |

**Out of Scope**

The LEI and wallet uniqueness (stories 2 and 3); the format of the fields (M2-F04); the cards (M2-F03).

**Assumptions**

- When the user later edits the other duplicate, that card shows the error and the first clears.

**References & Dependencies**

CC-1 to CC-5, CC-7. PRD M2-F05 SF01, FR-251, BR-111, AC01 (TS-054..056). Depends on M2-F03 and M2-F04.

**Traceability:** SF M2-F05-SF01; FR FR-251; AC M2-F05-AC01; BR BR-111; Lake rules BR-204, BR-209, VAL-16.

## Story 2: LEI uniqueness across the seven roles

**User Story**

As a Deal User, I want a duplicate LEI flagged on the card I edit, so that each stakeholder has its own identifier.

**Context**

Stakeholder LEI is unique across all seven roles, including the derived registrar card, and the comparison ignores case. A duplicate shows 'Stakeholder LEI must be unique across all stakeholders.' on the edited card, the original card stays untouched and Continue is disabled. Correcting it clears the error. Distinct format-valid LEIs are accepted.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** seven roles with one LEI already entered
**WHEN** a second card, including the registrar card, is given the same LEI ignoring case
**THEN** the edited card shows 'Stakeholder LEI must be unique across all stakeholders.'
**AND** the original card is untouched
**AND** Continue is disabled.

_Scenario 2_
**GIVEN** a duplicate LEI is flagged
**WHEN** the user corrects it to a distinct LEI
**THEN** the error clears.

_Scenario 3_
**GIVEN** all seven roles have distinct format-valid LEIs
**WHEN** they are validated
**THEN** all are accepted.

_Scenario 4_
**GIVEN** a request to save a card with a duplicate LEI reaches the server
**WHEN** it is processed
**THEN** it is rejected with the same message and nothing is stored.

**Validations**

- The message is exact (CC-5).
- Comparison follows CC-3.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The duplicate is on the derived registrar card | It is flagged the same way. |
| An invalid-format LEI that equals another | It shows the LEI format error of M2-F04 before any uniqueness check. |

**Out of Scope**

The LEI format rule and its cleaning (M2-F04).

**Assumptions**

- LEIs are compared after the cleaning of M2-F04.

**References & Dependencies**

CC-1 to CC-5, CC-7. PRD M2-F05 SF01, FR-252, BR-112, AC02 (TS-057..059). Depends on story 1 and M2-F04.

**Traceability:** SF M2-F05-SF01; FR FR-252; AC M2-F05-AC02; BR BR-112; Lake rules BR-205, BR-209, VAL-17.

## Story 3: Wallet uniqueness and the wallet counter

**User Story**

As a Deal User, I want duplicate wallets flagged and a counter that shows only valid unique wallets, so that I can see true progress.

**Context**

Wallet Address is unique across the seven roles, ignoring case and after whitespace is stripped. A duplicate shows 'Wallet address must be unique across all stakeholders.', the counter does not increment and Continue is disabled. A malformed value shows the EVM format error 'Wallet address must be an EVM address (0x + 40 hex chars).' and not the uniqueness error. The counter counts only unique, format-valid wallets out of seven. Correcting a malformed or duplicate wallet increments it, clearing a captured address decrements it and shows 'Wallet address is required for DLT issuances.', and seven distinct valid addresses read 'Wallets captured: 7 / 7'.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** seven roles with one wallet already entered
**WHEN** a second card is given the same wallet ignoring case and whitespace
**THEN** the edited card shows 'Wallet address must be unique across all stakeholders.'
**AND** the counter does not increment
**AND** Continue is disabled.

_Scenario 2_
**GIVEN** a malformed wallet is entered
**WHEN** it is validated
**THEN** 'Wallet address must be an EVM address (0x + 40 hex chars).' is shown, not the uniqueness error
**AND** the counter does not count it.

_Scenario 3_
**GIVEN** a malformed or duplicate wallet is corrected to a distinct valid address
**WHEN** it is validated
**THEN** the error clears and the value is kept
**AND** the counter increments.

_Scenario 4_
**GIVEN** a captured address is cleared
**WHEN** the field is validated
**THEN** the counter decrements
**AND** 'Wallet address is required for DLT issuances.' is shown.

_Scenario 5_
**GIVEN** distinct valid addresses are entered on all seven roles
**WHEN** the counter is read
**THEN** it reads 'Wallets captured: 7 / 7'.

_Scenario 6_
**GIVEN** a request to save a card with a duplicate wallet reaches the server
**WHEN** it is processed
**THEN** it is rejected with the same message and nothing is stored.

**Validations**

- Messages are exact (CC-5).
- The counter counts only unique, format-valid wallets.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Two addresses that differ only in letter case | They are duplicates. |
| A duplicate of a malformed address | It is not a duplicate; each malformed value shows the format error. |

**Out of Scope**

The wallet format and the Copy action (M2-F04).

**Assumptions**

- The counter reads 'Wallets captured: N / 7' between 0 and 7.

**References & Dependencies**

CC-1 to CC-5, CC-7. PRD M2-F05 SF01, SF02, FR-253..256, BR-113, AC03, AC04 (TS-060..066). Depends on story 1 and M2-F04.

**Traceability:** SF M2-F05-SF01, M2-F05-SF02; FR FR-253, FR-254, FR-255, FR-256; AC M2-F05-AC03, M2-F05-AC04; BR BR-113; Lake rules BR-206, BR-208, BR-209, VAL-18, VAL-19, VAL-21.

## Story 4: Continue gating with the blocking reason

**User Story**

As a Deal User, I want Continue enabled only when the whole set is valid, so that I cannot proceed with incomplete stakeholders.

**Context**

While any role is missing a Name, an LEI or a Wallet, breaks the LEI or EVM format rule, or duplicates another role's name, LEI or wallet, Continue stays disabled, the step is not marked Complete and 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed beside Continue.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** any role is missing a Name, an LEI or a Wallet
**WHEN** the step is viewed
**THEN** Continue is disabled
**AND** the step is not marked Complete
**AND** 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed.

_Scenario 2_
**GIVEN** any role breaks the LEI or EVM format rule
**WHEN** the step is viewed
**THEN** Continue is disabled
**AND** 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed.

_Scenario 3_
**GIVEN** any role duplicates another role's name, LEI or wallet
**WHEN** the step is viewed
**THEN** Continue is disabled
**AND** 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed.

_Scenario 4_
**GIVEN** a request to complete the step with an incomplete or invalid set reaches the server
**WHEN** it is processed
**THEN** it is rejected and the step is not marked Complete.

**Validations**

- The reason is exact (CC-5).
- One failing role is enough to block.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Six roles complete and one role with a single missing field | The step stays blocked. |
| The blocking reason when everything is valid | It is not shown. |

**Out of Scope**

The format rules (M2-F04); the cards (M2-F03); the complete case (story 5).

**Assumptions**

- The blocking reason is displayed beside Continue.

**References & Dependencies**

CC-1, CC-2, CC-5, CC-6, CC-7. PRD M2-F05 SF03, FR-257, BR-114, AC05 (TS-067, TS-068). Depends on stories 1 to 3.

**Traceability:** SF M2-F05-SF03; FR FR-257; AC M2-F05-AC05; BR BR-114; Lake rules BR-207, VAL-20.

## Story 5: Step completion, retention on return and revert on a bad edit

**User Story**

As a Deal User, I want to continue when the set is valid and find my entries when I return, so that I can move on without re-entering anything.

**Context**

A complete, valid, unique set of seven enables Continue, advances to Transfer Controls and marks the Stakeholders step 'Complete', for either registrar type. Reselecting Stakeholders in the rail shows every captured value including the derived registrar card, 'Wallets captured: 7 / 7', no uniqueness error and Continue enabled. If the user edits a Complete step into a duplicate or invalid value, the step goes back to incomplete with Continue disabled. If completing fails on the server for a reason other than a duplicate, the user stays on the step and the response's error message is shown in a toaster.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a complete, valid, unique set of seven with Central Registrar
**WHEN** the user presses Continue
**THEN** Continue is enabled
**AND** the Transfer Controls step opens
**AND** the Stakeholders step is marked 'Complete'.

_Scenario 2_
**GIVEN** a complete, valid, unique set of seven with Crypto Securities Registrar
**WHEN** the user presses Continue
**THEN** the Transfer Controls step opens
**AND** the Stakeholders step is marked 'Complete'.

_Scenario 3_
**GIVEN** the Stakeholders step is Complete
**WHEN** the user reselects Stakeholders in the rail
**THEN** every captured value is shown including the derived registrar card
**AND** the counter reads 'Wallets captured: 7 / 7'
**AND** no uniqueness error is shown
**AND** Continue is enabled.

_Scenario 4_
**GIVEN** the Stakeholders step is Complete
**WHEN** the user edits a value into a duplicate or an invalid one
**THEN** the step is no longer Complete
**AND** Continue is disabled.

_Scenario 5_
**GIVEN** completing the step fails on the server for a reason other than a duplicate
**WHEN** the failure is returned
**THEN** the user stays on the step
**AND** the error message from the response is shown in a toaster.

**Validations**

- The step is Complete only when all seven roles are complete, valid and unique (CC-6).
- Completion is decided on the server (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The user goes Back to the Jurisdictional Profile and returns | The captured values are all still present. |
| Register Type is changed after completion | The registrar card is replaced as in M2-F03 and the step is incomplete until it is filled. |

**Out of Scope**

The Transfer Controls content (M2-F06); the rail and Back and Continue shell (M1-F12); copy from a previous draft.

**Assumptions**

- Transfer Controls opens after Continue and its content is out of scope.

**References & Dependencies**

CC-1, CC-2, CC-5 to CC-7. PRD M2-F05 SF04, FR-258, FR-259, BR-114, AC06 (TS-069, TS-070). Depends on stories 3 and 4 and on M1-F12 (rail).

**Traceability:** SF M2-F05-SF04; FR FR-258, FR-259; AC M2-F05-AC06; BR BR-114; Lake rules BR-207, VAL-21, ST-4, ST-5.
