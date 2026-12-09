# M2-F08 Allocation record and system-generated fields — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M2-F08 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99208](https://teamipreo.atlassian.net/jira/browse/FIBB-99208)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint behind the Allocation step applies a deny-by-default authorization check, so an unauthorized call returns no deal data and changes nothing. (SPEC constraint; PRD BR-100, D-003.)
- **CC-2** The system-generated record fields are never user-editable. The server generates them and rejects any client-supplied or tampered value, and nothing is stored from it. (SPEC constraint; PRD BR-120, Scope D-04.)
- **CC-3** Strings are exact and asserted verbatim: the title 'Allocation & Issuance Preparation', the description 'Capture final issuance inputs and investor allocations for review and downstream readiness checks.', the section names Allocation record, Issuance inputs, Reconciliation and Allocation File Upload, the source 'IssueBook', and the button labels 'Back', 'Load Test Data' and 'Continue'. (SPEC constraint.)
- **CC-4** Formats: the identifiers are incremental system-generated values like the Termsheet identifiers; Allocation Date & Time is ISO 8601 in UTC shown as YYYY-MM-DDThh:mm; the Pricing, Trade and Settlement dates are YYYY-MM-DD. (SPEC constraint; memlog direction.)
- **CC-5** The allocation record is created the first time the user continues from Transfer Controls into the step and is kept thereafter, so reopening shows the same values. (SPEC constraint; memlog direction.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: the action bar is Back, Load Test Data and Continue instead of Back: Transfer Controls, Save Draft and Next; the dates carry the Termsheet values; Allocation Version is incremental from 1. The rows, validation, reconciliation and Continue gating belong to M2-F09, and the upload, drafts and version increments to M2-F10. (SPEC constraint.)
- **CC-7** Test data is synthetic only. Load Test Data is available only in non-production environments. (PRD BR-042, S-01.)

## Story 1: Page frame and action bar

**User Story**

As a Deal User, I want the allocation step to open with a clear frame and three actions, so that I know where I am and what I can do.

**Context**

The step opens with the title 'Allocation & Issuance Preparation', the description 'Capture final issuance inputs and investor allocations for review and downstream readiness checks.' and four sections: Allocation record, Issuance inputs, Reconciliation and Allocation File Upload. The action bar has Back, Load Test Data and Continue. Back returns to Transfer Controls with its values kept and the allocation record unchanged. Continue is enabled only when the rows are valid and reconcile, which M2-F09 decides. If loading the step fails, the user stays on the step and the error message from the response is shown in a toaster.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the user continues from Transfer Controls
**WHEN** the Allocation step opens
**THEN** the title 'Allocation & Issuance Preparation' is shown
**AND** the description 'Capture final issuance inputs and investor allocations for review and downstream readiness checks.' is shown
**AND** the four sections Allocation record, Issuance inputs, Reconciliation and Allocation File Upload are shown.

_Scenario 2_
**GIVEN** the step has opened
**WHEN** the action bar is viewed
**THEN** it shows Back, Load Test Data and Continue
**AND** it does not show Save Draft or Next.

_Scenario 3_
**GIVEN** the user is on the Allocation step
**WHEN** the user presses Back
**THEN** Transfer Controls opens
**AND** its values are kept
**AND** the allocation record is unchanged.

_Scenario 4_
**GIVEN** loading the step fails
**WHEN** the failure is returned
**THEN** the user stays on the step
**AND** the error message from the response is shown in a toaster.

**Validations**

- Strings are exact (CC-3).
- Continue follows M2-F09 (CC-6).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The user opens the step again from the rail | The same frame and the same record values are shown. |
| The step is opened in production | Load Test Data is not shown. |

**Out of Scope**

The rows, validation, reconciliation and Continue gating (M2-F09); upload and drafts (M2-F10); Save Draft and Next.

**Assumptions**

- Continue's enabled state is decided by M2-F09 and the button is shown here.

**References & Dependencies**

CC-1, CC-3, CC-6, CC-7. PRD M2-F08 SF01, FR-272 as amended, AC01 (TS-084). Depends on M2-F07 (the step before).

**Traceability:** SF M2-F08-SF01; FR FR-272; AC M2-F08-AC01; Lake rules BR-190, VAL-6.

## Story 2: System identifiers and record creation

**User Story**

As a Deal User, I want identifiers I cannot edit, so that the allocation's identity is reliable.

**Context**

Deal ID, Tranche ID, Correlation ID and Allocation ID are system-generated in an incremental format when the allocation record is created. They are shown non-empty and disabled under Allocation record. Change attempts are refused with the value unchanged. The record is created the first time the user continues from Transfer Controls into the step and is kept thereafter, so reopening shows the same values.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the user continues into the step for the first time
**WHEN** the Allocation record section is viewed
**THEN** Deal ID, Tranche ID, Correlation ID and Allocation ID are shown
**AND** each is non-empty and disabled.

_Scenario 2_
**GIVEN** an identifier is shown
**WHEN** the user tries to change it
**THEN** the value is refused
**AND** the value is unchanged.

_Scenario 3_
**GIVEN** the record has been created
**WHEN** the step is reopened or reloaded
**THEN** the same identifiers are shown
**AND** no new record is created.

_Scenario 4_
**GIVEN** Deal ID, Tranche ID and Correlation ID exist on the deal
**WHEN** the record is shown
**THEN** they are the same values as on the deal and are unchanged.

**Validations**

- Identifiers are generated by the server (CC-2).
- The format is incremental (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The user goes Back and continues again | The record and its identifiers are the same as before. |
| Two deals are created close together | Each has its own identifiers. |

**Out of Scope**

The identifier rules of the Termsheet (M1-F04); the tamper rejection (story 6).

**Assumptions**

- Deal ID, Tranche ID and Correlation ID come from the deal; Allocation ID is new for the record.

**References & Dependencies**

CC-1, CC-2, CC-4 to CC-7. PRD M2-F08 SF02, FR-273, BR-120, AC02 (TS-085). Depends on story 1 and on M1-F03 (identifiers).

**Traceability:** SF M2-F08-SF02; FR FR-273; AC M2-F08-AC02; BR BR-120; Lake rules BR-188, BR-190, VAL-9.

## Story 3: Allocation Version and Allocation Source

**User Story**

As a Deal User, I want the version and source of the allocation shown and locked, so that its provenance is reliable.

**Context**

Allocation Version is system-generated and incremental, starting at 1, non-empty and disabled, and refuses edits. No validation message is ever shown against it. Allocation Source shows IssueBook, the only source in this release, non-empty and disabled, and refuses edits. A later increase of the version on a new allocation file version belongs to M2-F10.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a new allocation record is created
**WHEN** Allocation Version is viewed
**THEN** it shows 1
**AND** it is non-empty and disabled.

_Scenario 2_
**GIVEN** Allocation Version is shown
**WHEN** the user tries to edit it
**THEN** the edit is refused
**AND** no validation message is shown against it.

_Scenario 3_
**GIVEN** the Allocation record is shown
**WHEN** Allocation Source is viewed
**THEN** it shows 'IssueBook'
**AND** it is non-empty and disabled.

_Scenario 4_
**GIVEN** Allocation Source is shown
**WHEN** the user tries to edit it
**THEN** the edit is refused
**AND** no other source is offered.

**Validations**

- The version is incremental from 1 (CC-4).
- 'IssueBook' is exact (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The record is reopened | The same version and source are shown. |
| A new file version is saved later (M2-F10) | The version shown is the new value from M2-F10. |

**Out of Scope**

Increasing the version on a new file version (M2-F10); other allocation sources.

**Assumptions**

- The PRD gives no value for the version; the system-generated incremental value is used.

**References & Dependencies**

CC-1 to CC-4, CC-6, CC-7. PRD M2-F08 SF03, FR-274, FR-275, BR-121, AC03, AC04 (TS-086, TS-087). Depends on story 2.

**Traceability:** SF M2-F08-SF03; FR FR-274, FR-275; AC M2-F08-AC03, M2-F08-AC04; BR BR-121; Lake rules BR-188, BR-189, BR-191, VAL-9.

## Story 4: Allocation Date & Time and the deal dates

**User Story**

As a Deal User, I want the time and dates filled automatically, so that I do not mis-enter them.

**Context**

Allocation Date & Time holds a system-generated ISO 8601 timestamp in UTC shown as YYYY-MM-DDThh:mm, matching the system date and time of record creation within 60 seconds. It is disabled, with no back- or forward-dating. Pricing Date and Trade Date equal the Termsheet Trade Date, and Settlement Date equals the Termsheet Settlement Date, all in YYYY-MM-DD, disabled with change refused.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the allocation record is created
**WHEN** Allocation Date & Time is viewed
**THEN** it shows a timestamp in the format YYYY-MM-DDThh:mm in UTC
**AND** it matches the system date and time of creation within 60 seconds
**AND** it is disabled.

_Scenario 2_
**GIVEN** Allocation Date & Time is shown
**WHEN** the user tries to back-date or forward-date it
**THEN** the change is refused.

_Scenario 3_
**GIVEN** the Termsheet has a Trade Date and a Settlement Date
**WHEN** the dates are viewed
**THEN** Pricing Date and Trade Date show the Termsheet Trade Date
**AND** Settlement Date shows the Termsheet Settlement Date
**AND** all are in YYYY-MM-DD and disabled.

_Scenario 4_
**GIVEN** a date is shown
**WHEN** the user tries to change it
**THEN** the change is refused
**AND** the value is unchanged.

**Validations**

- The formats are as in CC-4.
- The dates come from the Termsheet, not today's date.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The record is reopened later | The same timestamp is shown, not the current time. |
| The deal was created on an earlier day | The dates show the Termsheet values. |

**Out of Scope**

Editing the Termsheet dates (M1-F03); the tamper rejection (story 6).

**Assumptions**

- The timestamp is stored in UTC and shown without an offset.

**References & Dependencies**

CC-1, CC-2, CC-4, CC-6, CC-7. PRD M2-F08 SF04, FR-276, FR-277 as amended, AC05, AC06 (TS-088, TS-089). Depends on story 2 and on M1-F03 (Termsheet dates).

**Traceability:** SF M2-F08-SF04; FR FR-276, FR-277; AC M2-F08-AC05, M2-F08-AC06; Lake rules BR-188, VAL-7, VAL-8.

## Story 5: Load Test Data

**User Story**

As a demo or test user, I want to fill the step with synthetic data in one action, so that I can reach the later steps quickly.

**Context**

Load Test Data makes one API call that fills the editable form fields of the step, the Issuance inputs and the allocation rows, with the synthetic demo deal data from the server. The user can edit the filled values afterwards. The system-generated record fields are not touched. The reconciliation then evaluates the values normally (M2-F09). The button is shown only in non-production environments, and the server rejects the call in production. Pressing it again fills the same synthetic data and overwrites earlier edits. If the call fails, the user stays on the step and the error message from the response is shown in a toaster.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the step is open in a non-production environment
**WHEN** the action bar is viewed
**THEN** Load Test Data is shown.

_Scenario 2_
**GIVEN** the step is open in a non-production environment
**WHEN** the user presses Load Test Data
**THEN** one API call is made
**AND** the editable Issuance inputs and the allocation rows are filled with synthetic demo data
**AND** the system-generated record fields are unchanged.

_Scenario 3_
**GIVEN** the fields were filled
**WHEN** the user edits a filled value
**THEN** the edit is accepted and the reconciliation evaluates the edited value.

_Scenario 4_
**GIVEN** the fields were filled and edited
**WHEN** the user presses Load Test Data again
**THEN** the same synthetic data is filled again
**AND** earlier edits are overwritten.

_Scenario 5_
**GIVEN** the call is made in production
**WHEN** it reaches the server
**THEN** it is rejected and nothing is filled.

_Scenario 6_
**GIVEN** the call fails
**WHEN** the failure is returned
**THEN** the user stays on the step
**AND** the error message from the response is shown in a toaster.

**Validations**

- Only synthetic data is loaded (CC-7).
- The system-generated fields are never changed (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The button is pressed with the rows already filled by upload | The synthetic data replaces the editable values. |
| The button is pressed twice quickly | One fill is applied and the screen shows the final values. |

**Out of Scope**

The content of the demo dataset (M1-F14 data and the demo deal); validation and reconciliation of the loaded rows (M2-F09); upload (M2-F10).

**Assumptions**

- The demo deal data is supplied by the server as a build input.

**References & Dependencies**

CC-1, CC-2, CC-6, CC-7. User addition replacing the PRD's Save Draft and Next (memlog direction). Depends on story 1 and on M2-F09 (evaluation of the loaded values).

**Traceability:** SF M2-F08-SF01; FR FR-272; AC M2-F08-AC01; Lake rules BR-188, VAL-6.

## Story 6: Server rejection of tampered system-generated values

**User Story**

As a Deal User, I want the server to refuse tampered record values, so that the allocation record cannot be forged.

**Context**

A request that supplies or changes any system-generated record field is rejected by the server and nothing is stored. The fields are the identifiers, the Allocation Version, the Allocation Source, Allocation Date & Time and the Pricing, Trade and Settlement dates.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a request supplies a different Deal ID, Tranche ID, Correlation ID or Allocation ID
**WHEN** it reaches the server
**THEN** it is rejected and nothing is stored.

_Scenario 2_
**GIVEN** a request supplies a different Allocation Version or Allocation Source
**WHEN** it reaches the server
**THEN** it is rejected and nothing is stored.

_Scenario 3_
**GIVEN** a request supplies a different Allocation Date & Time
**WHEN** it reaches the server
**THEN** it is rejected and nothing is stored.

_Scenario 4_
**GIVEN** a request supplies different Pricing, Trade or Settlement dates
**WHEN** it reaches the server
**THEN** it is rejected and nothing is stored.

_Scenario 5_
**GIVEN** a request names a source other than IssueBook
**WHEN** it reaches the server
**THEN** it is rejected and nothing is stored.

**Validations**

- The server decides the value of every system-generated field (CC-2).
- No new message wording is asserted.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A request repeats the stored values unchanged | It is accepted and nothing changes. |
| A request for another deal's record | It is refused by the authorization check (CC-1). |

**Out of Scope**

The behaviour of the screen when edits are attempted (stories 2 to 4).

**Assumptions**

- A rejected request returns an error that the screen shows in a toaster.

**References & Dependencies**

CC-1, CC-2, CC-4, CC-7. PRD M2-F08 BR-120, AC02..AC06. Depends on stories 2 to 4.

**Traceability:** SF M2-F08-SF02, M2-F08-SF03, M2-F08-SF04; AC M2-F08-AC02, M2-F08-AC03, M2-F08-AC04, M2-F08-AC05, M2-F08-AC06; BR BR-120; Lake rules BR-188.
