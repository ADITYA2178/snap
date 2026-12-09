# M1-F12 Workflow navigation, deal header and draft save/resume — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M1-F12 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99183](https://teamipreo.atlassian.net/jira/browse/FIBB-99183)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint behind the workflow applies a deny-by-default authorization check, so an unauthorized call returns no deal data and changes nothing. (SPEC constraint; PRD D-003.)
- **CC-2** Step gating is decided on the server using the rules of M1-F03 and M1-F09; the rail and the buttons only reflect it. A gated or unfinished step cannot be reached through the rail, a direct address or a request. (SPEC constraint.)
- **CC-3** Step order and numbering follow the 13-step UI deck: Review is Step 6 and Obligations is Step 7. The phases are Deal Setup (steps 1 to 5), Review and Authorization (steps 6 to 9) and Execution and Settlement (steps 10 to 13). (SPEC constraint; PRD BR-038, D-004.)
- **CC-4** An audit record carries the acting user, the event and a timestamp, and is written in the same commit as the state change it records. (SPEC constraint; PRD Global DoD.)
- **CC-5** A deal with Status SIGNED opens with every Termsheet field non-editable (M1-F02); the rail, the header and the read-only fields behave the same for it. (SPEC constraint.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: the header content, the rail showing all 13 steps with later steps not reachable, automatic draft save and reopening at the last step reached, the location of the post-deployment fields, and audit records without a viewing screen. (SPEC constraint.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: Workflow rail with phases, 13 steps and step status

**User Story**

As a Deal User, I want to see all workflow steps and how far my deal has got, so that I know what is done and what is next.

**Context**

The rail shows 13 steps grouped into three phases. A step shows its status, such as 'Complete'. A completed step can be reopened from the rail. Only the Termsheet and the Jurisdictional Profile exist in M1; steps beyond the Jurisdictional Profile are shown but are not reachable. A step that M1-F03 or M1-F09 holds closed cannot be reached through the rail either.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal is open
**WHEN** the rail is viewed
**THEN** 13 steps are shown in three phases: Deal Setup (1 to 5), Review and Authorization (6 to 9) and Execution and Settlement (10 to 13)
**AND** Review is Step 6 and Obligations is Step 7.

_Scenario 2_
**GIVEN** a step has been completed
**WHEN** the rail is viewed
**THEN** that step shows its status 'Complete'.

_Scenario 3_
**GIVEN** a completed step is shown in the rail
**WHEN** the user selects it
**THEN** that step opens with its entered values present.

_Scenario 4_
**GIVEN** a step beyond the Jurisdictional Profile is shown
**WHEN** the user selects it
**THEN** it does not open
**AND** no data changes.

_Scenario 5_
**GIVEN** the Termsheet has Blocking errors, so the next step is gated
**WHEN** the user selects that step in the rail
**THEN** it does not open
**AND** the user stays on the current step.

**Validations**

- Step order and numbering are as in CC-3.
- Reachability is decided on the server (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The user opens a gated step by typing its address | The server refuses it and the user stays on a reachable step. |
| A new deal with no step complete | No step shows 'Complete' and only the first step is reachable. |

**Out of Scope**

The screens of steps beyond the Jurisdictional Profile (M2, M3); the gating rules themselves (M1-F03, M1-F09); Back and Continue (story 2).

**Assumptions**

- Status values other than 'Complete', such as the current step and not started, are set during the build.

**References & Dependencies**

CC-1 to CC-3, CC-5 to CC-7. PRD M1-F12 SF01, FR-056, BR-038, AC01. Depends on M1-F03 (gating) and M1-F09 (Jurisdictional Profile step).

**Traceability:** SF M1-F12-SF01; FR FR-056; AC M1-F12-AC01; BR BR-038; Lake rules BR-275, BR-277, ST-11, VAL-63.

## Story 2: Back and Continue navigation that keeps entered data

**User Story**

As a Deal User, I want Back and Continue to move me between steps without losing what I entered, so that I can correct earlier entries.

**Context**

Back and Continue change the step. Every value entered stays when the user comes back to a step, including after Back to Terms from the Jurisdictional Profile. Continue follows the gating of M1-F03 and M1-F09: it moves on only when the current step allows it.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the user is on the Jurisdictional Profile with answers entered
**WHEN** the user presses Back to Terms and then returns
**THEN** the Termsheet shows every previously entered term
**AND** the Jurisdictional Profile shows its entered answers.

_Scenario 2_
**GIVEN** Continue is enabled on a step
**WHEN** the user presses Continue
**THEN** the next step opens
**AND** the previous step's values are kept.

_Scenario 3_
**GIVEN** Continue is disabled on a step
**WHEN** the user looks for a way forward
**THEN** no next step opens
**AND** the user stays on the step.

_Scenario 4_
**GIVEN** the user moves Back and Continue several times
**WHEN** each step is reopened
**THEN** every entered value is still present.

**Validations**

- Continue follows CC-2.
- No entered value is cleared by navigation.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Back pressed on the first step | Back is not offered or has no effect. |
| Continue pressed twice quickly | The next step opens once. |

**Out of Scope**

The rail (story 1); automatic draft save (story 4); the Continue rules (M1-F03, M1-F09).

**Assumptions**

- Back returns to the previous step in the 13-step order.

**References & Dependencies**

CC-1 to CC-3, CC-7. PRD M1-F12 SF02, FR-057, AC01. Depends on story 1.

**Traceability:** SF M1-F12-SF02; FR FR-057; AC M1-F12-AC01; Lake rules VAL-62.

## Story 3: Deal header

**User Story**

As a Deal User, I want a header that shows which deal is open, so that I always know what I am working on.

**Context**

The deal header is shown on every step of an opened deal. It shows Issuer, Governing Law and Update (as carried from the Termsheet) plus Deal ID, Tranche ID and the deal Status. All of them are read-only.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal is open on any step
**WHEN** the header is viewed
**THEN** it shows Issuer, Governing Law and Update
**AND** it shows Deal ID, Tranche ID and the deal Status.

_Scenario 2_
**GIVEN** the header is shown
**WHEN** the user tries to edit any value in it
**THEN** none of them can be changed.

_Scenario 3_
**GIVEN** the user moves between steps
**WHEN** each step opens
**THEN** the same header is shown on every step.

_Scenario 4_
**GIVEN** a deal with Status SIGNED
**WHEN** it is opened
**THEN** the header shows the Status SIGNED
**AND** all values are read-only.

**Validations**

- Header values are read-only.
- Values come from the stored deal.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Issuer or Governing Law not yet set on a new draft | The field is shown empty; nothing is invented. |
| A value edited in the Termsheet | The header shows the new value when the user returns to a step. |

**Out of Scope**

The Deal Calendar listing (M1-F01); editing the Termsheet fields (M1-F03).

**Assumptions**

- The deal Status in the header is the Draft or Signed status of M1-F02.

**References & Dependencies**

CC-1, CC-5 to CC-7. PRD M1-F12 SF03, FR-058, AC02. Depends on M1-F02 (identifiers and Status) and M1-F03.

**Traceability:** SF M1-F12-SF03; FR FR-058; AC M1-F12-AC02.

## Story 4: Draft auto-save and resume at the last step reached

**User Story**

As a Deal User, I want my draft saved automatically and reopened where I left it, so that I do not re-enter terms.

**Context**

Entries are saved automatically as the user moves between fields and steps; there is no Save Draft action. Reopening a draft from the Deal Calendar opens the last step reached with every entered value present. If an automatic save fails, the user stays on the current step and the error message from the response is shown in a toaster.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a draft deal with entries on the Termsheet
**WHEN** the user leaves and reopens it from the Deal Calendar
**THEN** every entered value is present.

_Scenario 2_
**GIVEN** the user had reached the Jurisdictional Profile
**WHEN** the draft is reopened from the Deal Calendar
**THEN** the Jurisdictional Profile opens
**AND** the entered answers are present.

_Scenario 3_
**GIVEN** the user edits a field and moves to the next field
**WHEN** the value is saved
**THEN** it is stored on the server without a Save Draft action.

_Scenario 4_
**GIVEN** an automatic save fails
**WHEN** the failure is returned
**THEN** the user stays on the current step
**AND** the error message from the response is shown in a toaster.

**Validations**

- Saving is done on the server (CC-1).
- The draft opens at the last step reached.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The user closes the browser mid-entry | The values saved before closing are present on reopening. |
| A SIGNED deal | It opens read-only and nothing is saved. |

**Out of Scope**

A Save Draft button; conflict handling and optimistic locking (not a PRD requirement); creating a draft (M1-F02).

**Assumptions**

- The exact save timing is set during the build; values are saved when the user moves between fields and steps.

**References & Dependencies**

CC-1, CC-5 to CC-7. PRD M1-F12 SF04, FR-059, AC03. Depends on M1-F02 (draft creation and Deal Calendar) and story 2.

**Traceability:** SF M1-F12-SF04; FR FR-059; AC M1-F12-AC03; Lake rules BR-144, BR-151.

## Story 5: Read-only post-deployment fields

**User Story**

As a Deal User, I want to see the contract address and DTI without being able to change them, so that I can read them once the deal is deployed.

**Context**

Contract address and DTI are shown in the DLT section of the Termsheet. They are read-only and empty until deployment, which is M2. The section's other fields belong to M1-F07.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the DLT section of the Termsheet is displayed
**WHEN** it is viewed
**THEN** Contract address and DTI are shown
**AND** both are read-only.

_Scenario 2_
**GIVEN** the deal is not yet deployed
**WHEN** the fields are viewed
**THEN** both are empty.

_Scenario 3_
**GIVEN** the user tries to edit either field
**WHEN** an edit is attempted
**THEN** nothing changes.

_Scenario 4_
**GIVEN** a request to change either field reaches the server
**WHEN** it is processed
**THEN** it is rejected and nothing is stored.

**Validations**

- Neither field is editable in M1 (BR-039).
- The server rejects a change (CC-1).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Navigating to another section and back | The fields keep showing as read-only and empty. |
| A SIGNED deal | The fields are shown the same way. |

**Out of Scope**

Generating the contract address and DTI at deployment (M2); the other DLT fields (M1-F07).

**Assumptions**

- The fields stay empty in M1 because no deployment happens.

**References & Dependencies**

CC-1, CC-5, CC-7. PRD M1-F12 SF05, FR-060, BR-039, AC04. Depends on M1-F03 and M1-F07 (DLT section).

**Traceability:** SF M1-F12-SF05; FR FR-060; AC M1-F12-AC04; BR BR-039; Lake rules BR-276.

## Story 6: Deal audit records

**User Story**

As a Deal User, I want my deal changes recorded, so that the deal's history is traceable.

**Context**

Creating a deal and completing a step each write an audit record under the acting user, in the same commit as the state change. The record carries the user, the event and a timestamp. M1 has no screen to view the records; they are checked through the server or the database. The session audit of sign-in and sign-out belongs to M1-F11.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal is created
**WHEN** the creation commits
**THEN** an audit record exists under the acting user with the deal-created event and a timestamp.

_Scenario 2_
**GIVEN** a step is completed
**WHEN** the completion commits
**THEN** an audit record exists under the acting user with the step-completed event, the step and a timestamp.

_Scenario 3_
**GIVEN** a state change fails and is rolled back
**WHEN** the failure occurs
**THEN** no audit record is left for it.

_Scenario 4_
**GIVEN** the user looks for audit records in the application
**WHEN** the screens are searched
**THEN** no audit viewing screen exists in M1.

**Validations**

- Each audit record carries user, event and timestamp (CC-4).
- The record is written in the same commit as the change (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Completing the same step twice | Each completion writes its own record. |
| A draft reopened without changes | No audit record is written. |

**Out of Scope**

Audit viewing screens; the session audit (M1-F11); events beyond deal creation and step completion.

**Assumptions**

- Step completion means the step is marked 'Complete'.

**References & Dependencies**

CC-1, CC-4, CC-7. PRD M1-F12 SF06, FR-061, AC05. Depends on M1-F02 (deal creation) and stories 1 and 2.

**Traceability:** SF M1-F12-SF06; FR FR-061; AC M1-F12-AC05; Lake rules BR-144, BR-151, BR-155.
