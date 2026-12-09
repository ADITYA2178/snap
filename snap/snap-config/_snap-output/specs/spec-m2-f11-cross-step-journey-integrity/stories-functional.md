# M2-F11 Cross-step journey integrity Deal Calendar→Allocation→Review — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M2-F11 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99263](https://teamipreo.atlassian.net/jira/browse/FIBB-99263)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

Every story is an automated journey check: it builds no screen or field, and the behaviour it asserts is owned by the earlier specs.

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. (SPEC constraint; PRD BR-100, D-003.)
- **CC-2** The journeys are automated with Playwright using Java and BDD (Given, When, Then) on the QA environment, replacing the PRD's dev environment. There is no manual-only journey. (SPEC constraint; user answer.)
- **CC-3** Two synthetic data sets are used, one per registrar type (Central Registrar and Crypto Securities Registrar), each a full set of Termsheet, Jurisdictional Profile, Stakeholders, Transfer Controls and Allocation values. Stories 1, 2 and 5 run on both sets; stories 3, 4 and 6 run on the Central Registrar set only. (SPEC constraint; user answers.)
- **CC-4** A downstream step is reachable only when its upstream step is valid and Complete. Field errors and messages are those owned by the step specs (M1, M2-F04, M2-F05, M2-F09); these journeys check that they chain, not their wording. (SPEC constraint; PRD BR-127.)
- **CC-5** Earlier decisions apply: Next is Continue; a MISMATCH blocks Continue; the allocation Pricing, Trade and Settlement dates carry the Termsheet dates; the Unrestricted popup text is the M1 string 'Unrestricted transferability is not permitted. Please select "Whitelist Only" to proceed.' (M2-F08, M2-F09, M1-F10.)
- **CC-6** Reaching the Review step depends on the later Review spec (M3). These stories assert the move to Review and that Deal ID, Tranche ID and Correlation ID are unchanged, and not the Review content. (SPEC assumption.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: Deal carries from the Deal Calendar to a complete stakeholder set

**User Story**

As a Deal User, I want my deal's values to carry from the Deal Calendar through the Termsheet and Jurisdictional Profile to a complete set of stakeholders, so that nothing is re-entered or lost between steps.

**Context**

The journey opens a deal from the Deal Calendar, completes the Termsheet and the Jurisdictional Profile, and captures all seven stakeholder cards, once for each registrar type. Each step shows 'Complete' on hand-off.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal opened from the Deal Calendar and a full data set for the registrar type
**WHEN** the Termsheet is completed and Continue is used
**THEN** the Jurisdictional Profile opens with the Termsheet values carried
**AND** the Termsheet shows 'Complete'

_Scenario 2_
**GIVEN** the Jurisdictional Profile is completed with Whitelist Only
**WHEN** Continue is used
**THEN** the Stakeholders step opens
**AND** the Jurisdictional Profile shows 'Complete'

_Scenario 3_
**GIVEN** all seven stakeholder cards are filled with valid values
**WHEN** the step is viewed
**THEN** the counter shows 'Wallets captured: 7 / 7'
**AND** Continue is enabled
**AND** Stakeholders shows 'Complete'

_Scenario 4_
**GIVEN** the Stakeholders step is Complete
**WHEN** Continue is used
**THEN** Transfer Controls opens with Termsheet, Jurisdictional Profile and Stakeholders each 'Complete'

**Validations**

- Each step's own rules apply (CC-4).
- Both registrar data sets pass the same journey (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The Central Registrar data set is used | The registrar card is derived as that set requires (M2-F03) and the journey passes. |
| The Crypto Securities Registrar data set is used | The same journey passes with that registrar card. |

**Out of Scope**

The field rules of each step (M1, M2-F03 to M2-F05); the Register Type change (story 2).

**Assumptions**

- The workflow rail shows each step's 'Complete' status (M1-F12).

**References & Dependencies**

CC-1 to CC-4, CC-7. PRD M2-F11 SF01, FR-292, FR-293, AC01 (TS-097). Depends on M1-F01, M2-F05.

**Traceability:** SF M2-F11-SF01; FR FR-292; AC M2-F11-AC01, M2-F11-AC02; Lake rules BR-297, VAL-70.

## Story 2: Changing Register Type takes Stakeholders back to incomplete

**User Story**

As a Deal User, I want a change of Register Type after Stakeholders is complete to take that step back to incomplete, so that I never advance on a stale registrar.

**Context**

Register Type is the one upstream change this feature asserts (BR-128). The other upstream links stay covered by each step's own spec.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** Stakeholders is 'Complete' with seven cards filled
**WHEN** Register Type is changed on the Jurisdictional Profile
**THEN** the registrar card is replaced with an empty one
**AND** the counter shows 'Wallets captured: 6 / 7'

_Scenario 2_
**GIVEN** the registrar card is empty after the change
**WHEN** the Stakeholders step is viewed
**THEN** Continue is disabled
**AND** the 'Complete' mark on Stakeholders is gone

_Scenario 3_
**GIVEN** the Register Type was changed
**WHEN** the other six cards are viewed
**THEN** they keep their values

_Scenario 4_
**GIVEN** the new registrar card is filled with valid values
**WHEN** the step is viewed
**THEN** the counter shows 'Wallets captured: 7 / 7'
**AND** Continue is enabled
**AND** Stakeholders shows 'Complete' again

**Validations**

- The change affects only the registrar card (BR-128, option A).
- Both registrar data sets run this journey, changing to the other registrar type (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Register Type is set again to its earlier value | The registrar card is still treated as a change and is empty until filled. |

**Out of Scope**

Invalidation for any upstream value other than Register Type.

**Assumptions**

- The registrar card is replaced with an empty card, as M2-F03 and M2-F05 define.

**References & Dependencies**

CC-1 to CC-4, CC-7. PRD M2-F11 SF01, FR-293, BR-128, AC02 (TS-098). Depends on M2-F05.

**Traceability:** SF M2-F11-SF01; FR FR-293; AC M2-F11-AC02; BR BR-128; Lake rules BR-298, ST-19.

## Story 3: Transfer Controls chain completes with a transfer note

**User Story**

As a Deal User, I want a new deal to reach Transfer Controls with the right defaults and complete the step, so that the journey continues to Allocation.

**Context**

A new deal passes the Termsheet, Jurisdictional Profile and Stakeholders and reaches Transfer Controls. Eligibility Policy and Lock-up Days are fixed, the settlement date is shown, and a transfer note with the three compliance controls On completes the step.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a new deal that has passed Stakeholders
**WHEN** Transfer Controls is opened
**THEN** Eligibility Policy shows Professional Only and is disabled
**AND** Lock-up Days shows 0 and is disabled
**AND** the settlement date is shown

_Scenario 2_
**GIVEN** a transfer note is entered and the three compliance controls are On
**WHEN** the step is viewed
**THEN** no validation error is shown along the journey
**AND** the step shows 'Complete'

_Scenario 3_
**GIVEN** Transfer Controls is Complete
**WHEN** Continue is used
**THEN** the Allocation step opens

**Validations**

- The values come from M2-F06 and M2-F07 (CC-4).
- No manual edit of the fixed fields is needed.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A transfer note is empty | The step is not Complete until one is entered (M2-F07). |

**Out of Scope**

The field rules of Transfer Controls (M2-F06, M2-F07).

**Assumptions**

- The Central Registrar data set is used (CC-3).

**References & Dependencies**

CC-1 to CC-4, CC-7. PRD M2-F11 SF02, FR-294, FR-295, AC03 (TS-099). Depends on M1-F10, M2-F07.

**Traceability:** SF M2-F11-SF02; FR FR-294; AC M2-F11-AC03; BR BR-127; Lake rules BR-297.

## Story 4: Invalid input and Unrestricted block the next step

**User Story**

As a Deal User, I want invalid input and the Unrestricted setting to stop me where they happen, so that I cannot move on until they are fixed.

**Context**

The journey enters an invalid value on the Termsheet and on Stakeholders, and selects Unrestricted on the Jurisdictional Profile, and checks that the next step is unreachable until each is corrected.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Termsheet has an invalid ISIN
**WHEN** Continue is used
**THEN** the user stays on the Termsheet with the ISIN error stated by M1-F04
**AND** the Jurisdictional Profile is not reachable

_Scenario 2_
**GIVEN** a valid ISIN is entered
**WHEN** Continue is used
**THEN** the Jurisdictional Profile opens

_Scenario 3_
**GIVEN** a stakeholder card has an invalid wallet address
**WHEN** the step is viewed
**THEN** the error stated by M2-F04 is shown
**AND** Continue is disabled and Transfer Controls is not reachable

_Scenario 4_
**GIVEN** a valid wallet address is entered
**WHEN** the step is viewed
**THEN** the error is gone
**AND** Continue can be enabled once all seven cards are valid

_Scenario 5_
**GIVEN** Unrestricted is selected on the Jurisdictional Profile
**WHEN** the selection is made
**THEN** the popup 'Unrestricted transferability is not permitted. Please select "Whitelist Only" to proceed.' is shown
**AND** Continue is disabled
**AND** Transfer Controls is not reachable

_Scenario 6_
**GIVEN** the popup was shown
**WHEN** Whitelist Only is selected
**THEN** Continue is enabled
**AND** the journey continues

**Validations**

- Error wording is owned by M1-F04, M1-F10 and M2-F04 (CC-4, CC-5).
- The step the user is on does not change until the value is valid.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The invalid value is corrected and then made invalid again | The step blocks again. |

**Out of Scope**

The validation rules and message wording themselves.

**Assumptions**

- The Central Registrar data set is used (CC-3).

**References & Dependencies**

CC-1 to CC-5, CC-7. PRD M2-F11 SF02, FR-296, BR-127, AC04 (TS-100, TS-101). Depends on M1-F10, M2-F05.

**Traceability:** SF M2-F11-SF02; FR FR-295, FR-296; AC M2-F11-AC04; BR BR-127; Lake rules BR-297, VAL-70, VAL-71.

## Story 5: Allocation happy path reaches Review with identifiers unchanged

**User Story**

As a Deal User, I want a complete allocation to reach Review with my deal's identity intact, so that the deal I created is the one I review.

**Context**

On the Allocation step the record fields are generated and disabled, a Final Issuance Amount is entered, and two valid investor rows sum to it. The step shows MATCH and Continue moves to Review.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Allocation step is open
**WHEN** the record fields are viewed
**THEN** they are generated and disabled
**AND** Pricing, Trade and Settlement dates carry the Termsheet dates

_Scenario 2_
**GIVEN** a Final Issuance Amount is entered and two valid investor rows sum to it
**WHEN** the step is viewed
**THEN** MATCH is shown
**AND** Continue is enabled

_Scenario 3_
**GIVEN** MATCH is shown
**WHEN** Continue is used
**THEN** the Review step opens
**AND** Deal ID, Tranche ID and Correlation ID are unchanged from the Deal Calendar

**Validations**

- The record and row rules are owned by M2-F08 and M2-F09 (CC-4).
- Both registrar data sets run this journey (CC-3).
- Review content is not asserted (CC-6).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The two row amounts are decimals that sum exactly to the Final Issuance Amount | MATCH is shown. |

**Out of Scope**

The content of the Review step and the sign-off (M3).

**Assumptions**

- The move to Review depends on the later Review spec.

**References & Dependencies**

CC-1 to CC-7. PRD M2-F11 SF03, FR-297, AC05 (TS-102, TS-103). Depends on M2-F09; later M3 Review spec.

**Traceability:** SF M2-F11-SF03; FR FR-297; AC M2-F11-AC05; Lake rules BR-297, VAL-73.

## Story 6: Tampered, incomplete and under-allocated allocations never reach Review

**User Story**

As a Deal User, I want tampering and bad or short allocations to stop at the Allocation step, so that only a valid, fully matched allocation reaches Review.

**Context**

The journey tampers with system-generated fields, enters incomplete or malformed rows, and under-allocates, and checks that Review is never reached.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the request to save sets Allocation ID, Allocation Source or Settlement Date to other values
**WHEN** the save is made
**THEN** the system values are kept
**AND** the tampered values are not stored

_Scenario 2_
**GIVEN** an investor row is incomplete or has a malformed value
**WHEN** the step is viewed
**THEN** the M2-F09 row error is shown
**AND** Continue is disabled and Review is not reached

_Scenario 3_
**GIVEN** the investor rows sum to less than the Final Issuance Amount
**WHEN** the step is viewed
**THEN** MISMATCH is shown with the signed difference
**AND** Continue is disabled

**Validations**

- The server rejection of tampered fields is owned by M2-F08 (CC-4).
- The row errors and the MISMATCH are owned by M2-F09.
- The Central Registrar data set is used (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The rows sum to more than the Final Issuance Amount | MISMATCH is shown with a signed difference and Continue is disabled. |

**Out of Scope**

The DvP failure scenarios (M3).

**Assumptions**

- The signed difference format is that of M2-F09.

**References & Dependencies**

CC-1 to CC-5, CC-7. PRD M2-F11 SF03, FR-298, AC06 (TS-104). Depends on M2-F08, M2-F09.

**Traceability:** SF M2-F11-SF03; FR FR-298; AC M2-F11-AC06; Lake rules BR-297, BR-299, VAL-72, VAL-73, ST-20.
