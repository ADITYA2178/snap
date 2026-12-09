# M1-F10 Transferability rule and obligations preview — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M1-F10 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99174](https://teamipreo.atlassian.net/jira/browse/FIBB-99174)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint behind Step 2 applies a deny-by-default authorization check, so an unauthorized call returns no deal data and changes nothing. (SPEC constraint; PRD D-003.)
- **CC-2** The profile is validated on the server: a profile with Transferability = Unrestricted is rejected and nothing is stored. If the save fails, the user stays on Step 2 and the error message from the response is shown in a toaster. (SPEC constraint; PRD Scope D-04.)
- **CC-3** Obligation contributions are Token Representation Model 0, Register Type 1 (either option) and Whitelist Only 1, giving 2 total and 2 blocking. The count is computed and persisted by M1-F13; this spec shows the result. (SPEC constraint; PRD BR-033.)
- **CC-4** Strings are exact and asserted verbatim: the popup 'Unrestricted transferability is not permitted. Please select "Whitelist Only" to proceed.', the preview values '-', 'Blocked' and 'All', and the note 'This profile drives the obligations reviewed in Step 7.'. (SPEC constraint.)
- **CC-5** The Blocked state takes precedence over the unresolved state: with Unrestricted selected the preview shows 'Blocked' and 'All' even if another dropdown is unanswered. The unresolved state of M1-F09 applies only while Transferability is not Unrestricted. (SPEC constraint; memlog direction.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: Total obligations shows '-' while the popup is open and 'Blocked' and 'All' after OK, and the dropdown stays on Unrestricted after OK. (SPEC constraint.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: Unrestricted transferability popup and block

**User Story**

As a Deal User, I want to be stopped when I choose Unrestricted transferability, so that I do not continue with a model that is not permitted.

**Context**

Unrestricted transferability is not permitted (BR-034). Selecting Unrestricted in Transferability Model raises the popup 'Unrestricted transferability is not permitted. Please select "Whitelist Only" to proceed.', shows Total obligations '-' while it is open, disables Continue and keeps the Stakeholders step unreachable. When the user presses OK, the popup closes, the selection stays Unrestricted, the preview shows 'Blocked' and 'All', and Continue stays disabled until the user picks Whitelist Only. The server also rejects a profile saved with Unrestricted.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** Step 2 is open with the dropdowns enabled
**WHEN** the user selects Unrestricted in Transferability Model
**THEN** the popup with the exact text is shown
**AND** Total obligations shows '-'
**AND** Continue is disabled
**AND** the Stakeholders step is unreachable.

_Scenario 2_
**GIVEN** the popup is shown
**WHEN** the user presses OK
**THEN** the popup closes
**AND** the selection stays Unrestricted
**AND** the preview shows 'Blocked' and 'All'
**AND** Continue stays disabled.

_Scenario 3_
**GIVEN** a request to save a profile with Unrestricted reaches the server
**WHEN** it is processed
**THEN** it is rejected and nothing is stored.

_Scenario 4_
**GIVEN** the server rejects the save when Continue is pressed
**WHEN** the failure is returned
**THEN** the user stays on Step 2
**AND** the error message from the response is shown in a toaster.

**Validations**

- The popup text and the preview values are exact (CC-4).
- The server rejects Unrestricted (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Unrestricted selected while Token Representation Model or Register Type is unanswered | The popup and the Blocked state apply anyway (CC-5). |
| Unrestricted selected a second time after switching away and back | The popup is shown again each time. |

**Out of Scope**

The Whitelist Only result (story 2); the combination checks (story 3); the DLT popup and enabling the dropdowns (M1-F09); counting and persistence of obligations (M1-F13).

**Assumptions**

- The popup has a single OK action, as in M1-F09.

**References & Dependencies**

CC-1 to CC-7. PRD M1-F10 SF01, FR-050, BR-034, AC01 (TS-125). Depends on M1-F09 (Step 2, dropdowns and Continue).

**Traceability:** SF M1-F10-SF01; FR FR-050; AC M1-F10-AC01; BR BR-034; Lake rules BR-219, BR-221, VAL-25, VAL-26, VAL-27.

## Story 2: Whitelist Only preview resolution and step note

**User Story**

As a Deal User, I want the preview to show how many obligations my permitted answer creates, so that I know the effort ahead.

**Context**

With Whitelist Only the preview shows 2 total and 2 blocking obligations and Continue is enabled once the rest of the profile is complete. Correcting from Unrestricted to Whitelist Only closes any Blocked state and resolves the preview straight away when the other two dropdowns are answered; if either is unanswered the preview returns to the unresolved state of M1-F09. The note 'This profile drives the obligations reviewed in Step 7.' is displayed throughout. The 2 / 2 result follows BR-033 and is computed by M1-F13.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** Yes and all three dropdowns are answered with Whitelist Only
**WHEN** the preview is read
**THEN** it shows 2 total and 2 blocking obligations
**AND** Continue is enabled.

_Scenario 2_
**GIVEN** Transferability is Unrestricted and the other two dropdowns are answered
**WHEN** the user corrects it to Whitelist Only
**THEN** the Blocked state clears
**AND** the preview resolves to 2 total and 2 blocking
**AND** Continue is enabled.

_Scenario 3_
**GIVEN** Transferability is Unrestricted and one of the other dropdowns is unanswered
**WHEN** the user corrects it to Whitelist Only
**THEN** the preview returns to the unresolved state
**AND** Continue stays disabled.

_Scenario 4_
**GIVEN** any answer state
**WHEN** the screen is viewed
**THEN** the note 'This profile drives the obligations reviewed in Step 7.' is displayed.

**Validations**

- The note text and the values are exact (CC-4).
- The counts follow CC-3.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Correcting to Whitelist Only after the server rejected a save with Unrestricted | The preview resolves and a new save is attempted normally. |
| Reopening Step 2 after completion | The preview still shows 2 and 2. |

**Out of Scope**

The Unrestricted block (story 1); the combination checks (story 3); the obligation detail list (Step 7, M3); counting and persistence (M1-F13).

**Assumptions**

- The preview shows the persisted count from M1-F13 where one exists; the display rules here do not change it.

**References & Dependencies**

CC-1, CC-3 to CC-7. PRD M1-F10 SF01, SF02, FR-050, FR-051, BR-033, BR-035, AC01, AC02 (TS-126, TS-127). Depends on story 1 and M1-F09.

**Traceability:** SF M1-F10-SF01, M1-F10-SF02; FR FR-050, FR-051; AC M1-F10-AC01, M1-F10-AC02; BR BR-033, BR-035; Lake rules BR-218, BR-220, BR-221, BR-222, VAL-26.

## Story 3: Consistent result across answer combinations

**User Story**

As a Deal User, I want the same result whichever Representation and Register answers I choose, so that the preview is predictable.

**Context**

The result depends only on the Transferability answer. Whitelist Only gives 2 total and 2 blocking with Continue enabled for either Token Representation Model and either Register Type, so all four combinations are identical. Unrestricted gives 'Blocked' and 'All' with Continue disabled regardless of the other two answers, including when they are unanswered.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** Whitelist Only is selected with any of the four Representation and Register combinations
**WHEN** the preview is read
**THEN** it shows 2 total and 2 blocking
**AND** Continue is enabled.

_Scenario 2_
**GIVEN** Unrestricted is selected with any combination
**WHEN** the preview is read
**THEN** it shows 'Blocked' and 'All'
**AND** Continue is disabled.

_Scenario 3_
**GIVEN** Unrestricted is selected while a dropdown is unanswered
**WHEN** the preview is read
**THEN** it shows 'Blocked' and 'All'
**AND** it does not show the unresolved state.

_Scenario 4_
**GIVEN** any combination
**WHEN** the note is checked
**THEN** the note 'This profile drives the obligations reviewed in Step 7.' is displayed.

**Validations**

- The same values are produced by the server logic as shown on screen (CC-3).
- Strings are exact (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Changing Token Representation Model or Register Type after Whitelist Only is chosen | The result stays 2 and 2. |
| Changing only Transferability between the two options | The preview switches between 2 / 2 and Blocked / All. |

**Out of Scope**

The popup (story 1); the counting logic (M1-F13); Step 2 layout and the other dropdowns (M1-F09).

**Assumptions**

- Register Type contributes 1 for either option and Token Representation Model contributes 0 (BR-033).

**References & Dependencies**

CC-3 to CC-5, CC-7. PRD M1-F10 SF03, FR-051, FR-052, AC02, AC03 (TS-127, TS-131). Depends on stories 1 and 2.

**Traceability:** SF M1-F10-SF03; FR FR-051, FR-052; AC M1-F10-AC02, M1-F10-AC03; BR BR-033, BR-035; Lake rules BR-218, BR-220, BR-221, BR-222, VAL-26.
