# M2-F06 Eligibility policy and lock-up controls — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M2-F06 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99202](https://teamipreo.atlassian.net/jira/browse/FIBB-99202)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint behind the Transfer Controls step applies a deny-by-default authorization check, so an unauthorized call returns no deal data and changes nothing. (SPEC constraint; PRD BR-100, D-003.)
- **CC-2** The fixed values are decided on the server. A request that tries to set an Eligibility Policy other than Professional Only or a Lock-up Days other than 0 is rejected and nothing is stored; no new message wording is asserted. If saving or loading the step fails, the user stays on the step and the error message from the response is shown in a toaster. (SPEC constraint; PRD Definition of Done, Scope D-04.)
- **CC-3** The fixed values, Professional Only and 0, are stored with the deal when the user first continues into the step, and reopening the deal shows the same values. (SPEC constraint; memlog direction.)
- **CC-4** Strings are exact and asserted verbatim: 'Professional Only' and the tooltip 'As this is an atomic transaction, lock-up days are locked to the default of 0.' Dates use YYYY-MM-DD. (SPEC constraint.)
- **CC-5** The fields raise no validation error and add nothing that blocks Continue. The notes, the compliance switches and the step completion belong to M2-F07. (SPEC constraint; PRD FR-261..263.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: a read-only Settlement date beside Lock-up Days, the tooltip also on keyboard focus, and the fixed values stored on first continue. The removed Transfer Model field and KYC/AML boxes stay out. (SPEC constraint; PRD D-026.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: Deal header carried from the Termsheet

**User Story**

As a Deal User, I want the deal header carried over to Transfer Controls, so that I know which deal I am configuring.

**Context**

When the user reaches Transfer Controls, either by continuing from Stakeholders or by reopening a saved deal from the Deal Calendar and opening the step, the deal header shows the issuer, the governing law and today's date against Updated, as recorded on the Termsheet. Updated shows today's date even when the deal is reopened later. Dates use YYYY-MM-DD.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the issuer name and governing law are recorded on the Termsheet
**WHEN** the user reaches Transfer Controls by continuing
**THEN** the deal header shows that issuer and that governing law
**AND** the header shows today's date in YYYY-MM-DD against Updated.

_Scenario 2_
**GIVEN** a saved deal
**WHEN** the user reopens it from the Deal Calendar and opens the Transfer Controls step
**THEN** the deal header shows the issuer and governing law from the Termsheet
**AND** the header shows today's date against Updated.

_Scenario 3_
**GIVEN** the deal is reopened on a later day
**WHEN** the step is opened
**THEN** Updated shows that day's date.

_Scenario 4_
**GIVEN** loading the step fails
**WHEN** the failure is returned
**THEN** the user stays on the step
**AND** the error message from the response is shown in a toaster.

**Validations**

- Header values come from the Termsheet and are read-only.
- The date format is YYYY-MM-DD (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The issuer or governing law is missing on the Termsheet | The header shows the field empty; nothing is invented. |
| The user moves from Stakeholders to Transfer Controls and back | The same header is shown on both. |

**Out of Scope**

The header on other steps (M1-F12); editing Termsheet values (M1-F03).

**Assumptions**

- The header is the same shell used on the Stakeholders step (M2-F03).

**References & Dependencies**

CC-1, CC-2, CC-4, CC-6, CC-7. PRD M2-F06 SF01, FR-260, AC01 (TS-071, TS-072). Depends on M2-F05 (the step is reached by continuing) and M1-F12 (header shell).

**Traceability:** SF M2-F06-SF01; FR FR-260; AC M2-F06-AC01.

## Story 2: Eligibility Policy fixed to Professional Only

**User Story**

As a Deal User, I want Eligibility Policy shown as a fixed value, so that I cannot set a policy the atomic settlement does not support.

**Context**

Eligibility Policy is pre-selected with its only value, Professional Only, and is disabled. An attempt to change or clear it leaves it Professional Only and raises no validation error. The server rejects any other value. The value is stored with the deal when the user first continues into the step.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Transfer Controls step loads
**WHEN** Eligibility Policy is viewed
**THEN** it is pre-selected with 'Professional Only'
**AND** it is disabled.

_Scenario 2_
**GIVEN** Eligibility Policy shows Professional Only
**WHEN** the user tries to change or clear it
**THEN** it stays 'Professional Only'
**AND** no validation error is raised.

_Scenario 3_
**GIVEN** a request sets Eligibility Policy to a value other than Professional Only
**WHEN** it reaches the server
**THEN** it is rejected and nothing is stored.

_Scenario 4_
**GIVEN** the user continues into the step for the first time
**WHEN** the step opens
**THEN** Professional Only is stored with the deal.

_Scenario 5_
**GIVEN** the deal is reopened
**WHEN** the step is opened
**THEN** Eligibility Policy shows 'Professional Only'.

**Validations**

- Professional Only is the only value (CC-3).
- The server rejects any other value (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The control is cleared by keyboard or paste | It stays Professional Only. |
| A deal reopened after being stored | It shows the stored value, the same one. |

**Out of Scope**

Other eligibility policies; the notes and compliance switches (M2-F07); on-chain enforcement.

**Assumptions**

- Professional Only is an option label on a single-value control.

**References & Dependencies**

CC-1 to CC-7. PRD M2-F06 SF02, FR-261, BR-115, AC02 (TS-073). Depends on story 1.

**Traceability:** SF M2-F06-SF02; FR FR-261; AC M2-F06-AC02; BR BR-115; Lake rules BR-230, BR-232, VAL-31, VAL-33.

## Story 3: Lock-up Days fixed at 0 with the Settlement date

**User Story**

As a Deal User, I want Lock-up Days shown as 0 with the settlement date, so that I see there is no lock-up and cannot change it.

**Context**

Lock-up Days shows 0 and is disabled. A read-only Settlement date, equal to the Termsheet Trade Date in YYYY-MM-DD, is shown beside it, since the trade date equals the settlement date for an atomic transaction. A whole number, a cleared value or letters are each refused: the field stays 0, no validation error is raised and Continue stays enabled. The server rejects any non-zero Lock-up Days. The value 0 is stored with the deal when the user first continues into the step.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Transfer Controls step loads
**WHEN** Lock-up Days is viewed
**THEN** it shows 0
**AND** it is disabled
**AND** no validation error is shown on it.

_Scenario 2_
**GIVEN** the Transfer Controls step loads
**WHEN** the dates are viewed
**THEN** a read-only Settlement date is shown beside Lock-up Days
**AND** it equals the Termsheet Trade Date in YYYY-MM-DD.

_Scenario 3_
**GIVEN** Lock-up Days shows 0
**WHEN** the user enters a whole number, clears the value or enters letters
**THEN** each is refused
**AND** the field stays 0
**AND** no validation error is raised
**AND** Continue stays enabled.

_Scenario 4_
**GIVEN** a request sets Lock-up Days to a non-zero value
**WHEN** it reaches the server
**THEN** it is rejected and nothing is stored.

_Scenario 5_
**GIVEN** the user continues into the step for the first time
**WHEN** the step opens
**THEN** Lock-up Days 0 is stored with the deal.

**Validations**

- Lock-up Days is always 0 (CC-3).
- No validation error appears on Lock-up Days (CC-5).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A negative number or a decimal is typed | It is refused like any other value. |
| The Termsheet Trade Date changes later | The Settlement date shown follows it. |

**Out of Scope**

On-chain enforcement of lock-up; the Termsheet dates themselves (M1-F03); the tooltip (story 4).

**Assumptions**

- The label and placement of the Settlement date are set during the build.

**References & Dependencies**

CC-1 to CC-7. PRD M2-F06 SF03, FR-262, FR-263, BR-116, AC03, AC04 (TS-074, TS-075). Depends on story 1.

**Traceability:** SF M2-F06-SF03; FR FR-262, FR-263; AC M2-F06-AC03, M2-F06-AC04; BR BR-116; Lake rules BR-165, BR-231, BR-232, VAL-32, VAL-33.

## Story 4: Lock-up Days info tooltip

**User Story**

As a Deal User, I want an explanation beside Lock-up Days, so that I understand why it is fixed at 0.

**Context**

An info icon beside Lock-up Days shows the tooltip 'As this is an atomic transaction, lock-up days are locked to the default of 0.' when the pointer hovers over it or the icon has keyboard focus. The tooltip hides when the pointer leaves or the focus leaves.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Transfer Controls step is shown
**WHEN** the pointer hovers over the info icon beside Lock-up Days
**THEN** the tooltip 'As this is an atomic transaction, lock-up days are locked to the default of 0.' is shown.

_Scenario 2_
**GIVEN** the tooltip is shown by hover
**WHEN** the pointer leaves the icon
**THEN** the tooltip is hidden.

_Scenario 3_
**GIVEN** the info icon has keyboard focus
**WHEN** the focus arrives on it
**THEN** the tooltip 'As this is an atomic transaction, lock-up days are locked to the default of 0.' is shown.

_Scenario 4_
**GIVEN** the tooltip is shown by focus
**WHEN** the focus leaves the icon
**THEN** the tooltip is hidden.

**Validations**

- The tooltip text is exact (CC-4).
- The tooltip opens on hover and on keyboard focus.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The pointer moves quickly across the icon | The tooltip shows and hides without staying open. |
| The tooltip opens near the screen edge | It stays fully readable. |

**Out of Scope**

The Lock-up Days value and its validation (story 3).

**Assumptions**

- The tooltip is the standard info tooltip of the platform.

**References & Dependencies**

CC-4, CC-6, CC-7. PRD M2-F06 SF03, FR-264, AC04 (TS-076). Depends on story 3.

**Traceability:** SF M2-F06-SF03; FR FR-264; AC M2-F06-AC04; BR BR-116; Lake rules BR-231.
