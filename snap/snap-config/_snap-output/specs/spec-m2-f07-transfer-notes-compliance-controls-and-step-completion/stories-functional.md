# M2-F07 Transfer notes, compliance controls and step completion — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M2-F07 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99202](https://teamipreo.atlassian.net/jira/browse/FIBB-99202)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint behind the Transfer Controls step applies a deny-by-default authorization check, so an unauthorized call returns no deal data and changes nothing. (SPEC constraint; PRD BR-100, D-003.)
- **CC-2** The note length and the stored values are enforced on the server; the screen only reflects them. If saving fails, the user stays on the step and the error message from the response is shown in a toaster. (SPEC constraint; PRD Security, Scope D-04.)
- **CC-3** The note and the switches are saved by the same automatic draft save as the other steps (M1-F12) and also when the user continues. (SPEC constraint; memlog direction.)
- **CC-4** Strings are exact and asserted verbatim: 'Transfer notes cannot exceed 128 characters.', the counter 'n / 128' including '128 / 128', and 'This step is locked after the deal is signed off.'. (SPEC constraint.)
- **CC-5** The compliance controls and the note are configuration only: there is no on-chain enforcement of freeze, forced transfer or lock-up, and there are no KYC or AML controls. (SPEC constraint; PRD BR-118, D-026, D-028.)
- **CC-6** Audit: completing the step writes the step-completion audit record of M1-F12 (user, event, timestamp). Saving the transfer controls writes no extra audit record, and the note text and switch values are not written to it. (SPEC constraint; memlog direction.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: Transfer Notes with the 128-character limit

**User Story**

As a Deal User, I want to add a short transfer note, so that transfer context is recorded with the deal.

**Context**

Transfer Notes is an optional field limited to 128 characters. It accepts 0, 1, 127 or 128 characters, and the counter shows the length out of 128 with no error. A typed 129th character or a pasted 500-character note is capped at 128, the counter reads '128 / 128' and 'Transfer notes cannot exceed 128 characters.' is shown. The server rejects a note longer than 128 characters.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Transfer Notes field is empty
**WHEN** the user views the step
**THEN** the counter shows '0 / 128'
**AND** no error is shown.

_Scenario 2_
**GIVEN** 0, 1, 127 or 128 characters are entered
**WHEN** the counter is read
**THEN** it shows the length out of 128
**AND** no error is shown.

_Scenario 3_
**GIVEN** the field holds 128 characters
**WHEN** the user types a 129th character
**THEN** the character is not added
**AND** the counter reads '128 / 128'
**AND** 'Transfer notes cannot exceed 128 characters.' is shown.

_Scenario 4_
**GIVEN** a 500-character note is pasted
**WHEN** the paste is applied
**THEN** the note is capped at 128 characters
**AND** the counter reads '128 / 128'
**AND** 'Transfer notes cannot exceed 128 characters.' is shown.

_Scenario 5_
**GIVEN** a request saves a note longer than 128 characters
**WHEN** it reaches the server
**THEN** it is rejected and nothing is stored.

**Validations**

- The limit is 128 characters (CC-4).
- The note is optional.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A note of exactly 128 characters | It is accepted with no error. |
| Characters that take more than one code unit | They count as characters as the user sees them, up to the same limit. |

**Out of Scope**

Plain-text storage and script safety (story 2); the switches (story 3); step completion (story 4).

**Assumptions**

- Counting is by characters as typed by the user.

**References & Dependencies**

CC-1 to CC-4, CC-7. PRD M2-F07 SF01, FR-265, FR-266, BR-117, AC01 (TS-077, TS-078). Depends on M2-F06 (the step).

**Traceability:** SF M2-F07-SF01; FR FR-265, FR-266; AC M2-F07-AC01; BR BR-117; Lake rules BR-286, VAL-68.

## Story 2: Plain-text storage of the transfer note

**User Story**

As a Deal User, I want my note saved exactly as typed and never executed, so that the deal data stays safe.

**Context**

A saved note is redisplayed after reload exactly as typed, as plain text. Text that looks like a script is stored and shown as text; no script runs and no popup appears. Output is encoded so that nothing in the note is executed.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a note is saved
**WHEN** the step is reloaded
**THEN** the note is shown exactly as typed.

_Scenario 2_
**GIVEN** a note holds script-like text, such as a script tag or an event attribute
**WHEN** it is saved and the step is reloaded
**THEN** the text is shown as plain text
**AND** no script runs
**AND** no popup appears.

_Scenario 3_
**GIVEN** a note holds markup characters
**WHEN** it is saved and shown on the step
**THEN** the characters are shown as typed and not interpreted.

_Scenario 4_
**GIVEN** the note is read back from the server
**WHEN** the response is inspected
**THEN** the note is returned as plain text.

**Validations**

- The note is stored and displayed as plain text (CC-5 of the SPEC, BR-117).
- Output is encoded.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A note with quotes, angle brackets and ampersands | It is shown exactly as typed. |
| A note with only spaces | It is stored as typed or treated as empty as the build decides, and never executed. |

**Out of Scope**

The Review display (story 5); the length limit (story 1).

**Assumptions**

- Whitespace-only notes are treated as an empty note; the exact handling is set during the build.

**References & Dependencies**

CC-1, CC-2, CC-4, CC-7. PRD M2-F07 SF01, FR-267, BR-117, AC01 (TS-079). Depends on story 1.

**Traceability:** SF M2-F07-SF01; FR FR-267; AC M2-F07-AC01; BR BR-117; Lake rules BR-286.

## Story 3: Compliance enforcement controls

**User Story**

As a Deal User, I want to switch each compliance control on or off, so that the deal configuration reflects the required enforcement.

**Context**

Three independent controls are shown: Wallet Registration Required, Freeze Wallet Capability and Forced Transfer Capability. They start Off and each switches on and off independently. Each is shown in the state selected with no validation error. They are stored as configuration only, with no on-chain enforcement. The KYC Required and AML Required controls are not part of the step.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Transfer Controls step loads for the first time
**WHEN** the controls are viewed
**THEN** Wallet Registration Required, Freeze Wallet Capability and Forced Transfer Capability are shown
**AND** all three are Off.

_Scenario 2_
**GIVEN** a control is Off
**WHEN** the user switches it On
**THEN** it is shown On
**AND** the other two are unchanged
**AND** no validation error is shown.

_Scenario 3_
**GIVEN** a control is On
**WHEN** the user switches it Off
**THEN** it is shown Off
**AND** the other two are unchanged.

_Scenario 4_
**GIVEN** the three controls are set in any combination
**WHEN** the step is viewed
**THEN** each is shown in the state selected.

_Scenario 5_
**GIVEN** a switch changes
**WHEN** the change is saved
**THEN** it is stored as configuration with the deal.

**Validations**

- Each control is independent.
- No KYC or AML control is shown (CC-5).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| All three On | It is accepted with no error. |
| A switch toggled quickly several times | The final state shown is the state stored. |

**Out of Scope**

On-chain enforcement of freeze, forced transfer or lock-up; KYC and AML controls; step completion (story 4).

**Assumptions**

- The default Off state is the default for a new deal and for a deal that has never saved the step.

**References & Dependencies**

CC-1 to CC-3, CC-5, CC-7. PRD M2-F07 SF02, FR-268, BR-118, AC02 (TS-080). Depends on M2-F06 (the step).

**Traceability:** SF M2-F07-SF02; FR FR-268; AC M2-F07-AC02; BR BR-118; Lake rules BR-165, BR-287, ST-14.

## Story 4: Complete the step and keep the captured values

**User Story**

As a Deal User, I want to complete Transfer Controls and find my entries when I return, so that nothing is lost.

**Context**

A note (optional), the three compliance controls and the locked Lock-up Days of 0 complete the step on Continue. The step moves to the next step in the rail, is marked 'Complete' and raises no validation error. The captured values survive navigating away, returning and reloading, with Lock-up Days still 0 and disabled and the counter restored. Completing the step writes the step-completion audit record of M1-F12. If saving fails, the user stays on the step and the error message from the response is shown in a toaster.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a note, the three controls and Lock-up Days 0 are in place
**WHEN** the user presses Continue
**THEN** the step completes
**AND** the next step in the rail opens
**AND** the step is marked 'Complete'
**AND** no validation error is shown.

_Scenario 2_
**GIVEN** the step has no note
**WHEN** the user presses Continue
**THEN** the step still completes.

_Scenario 3_
**GIVEN** values were captured
**WHEN** the user navigates away, returns and reloads
**THEN** the note, the three switches and the counter are restored
**AND** Lock-up Days is still 0 and disabled.

_Scenario 4_
**GIVEN** the step completes
**WHEN** the completion commits
**THEN** a step-completion audit record exists under the acting user with a timestamp
**AND** the record does not contain the note text or the switch values.

_Scenario 5_
**GIVEN** saving fails on Continue
**WHEN** the failure is returned
**THEN** the user stays on the step
**AND** the error message from the response is shown in a toaster
**AND** the step is not marked 'Complete'.

**Validations**

- The step completes with an optional note.
- Completion is decided on the server (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The user returns to Stakeholders and back | The values are all still present. |
| A switch is changed after completion | The step stays Complete and the new value is saved by the draft save. |

**Out of Scope**

The Review display and the sign-off lock (story 5); the audit of each save of the controls (not done); the next step's content.

**Assumptions**

- Completing the step is the only audit event added by this spec.

**References & Dependencies**

CC-1 to CC-3, CC-6, CC-7. PRD M2-F07 SF03, FR-269, FR-270, AC03 (TS-081, TS-082). Depends on stories 1 to 3 and on M1-F12 (rail and audit).

**Traceability:** SF M2-F07-SF03; FR FR-269, FR-270; AC M2-F07-AC03; Lake rules BR-165, BR-286, BR-288, ST-15.

## Story 5: Review display and read-only lock after sign-off

**User Story**

As a Deal User, I want the saved controls shown on Review and locked after sign-off, so that the signed deal cannot be changed.

**Context**

The saved transfer note and compliance controls are displayed on the Review step. Once the deal is signed off, every field and control on the Transfer Controls step is read-only and the message 'This step is locked after the deal is signed off.' is shown. The Review step and the sign-off belong to later specs, so the scenarios here depend on them and are verified once they exist.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Transfer Controls values are saved
**WHEN** the user opens the Review step
**THEN** the transfer note and the three compliance controls are displayed with their saved values.

_Scenario 2_
**GIVEN** the deal has been signed off
**WHEN** the Transfer Controls step is opened
**THEN** every field and control is read-only
**AND** 'This step is locked after the deal is signed off.' is shown.

_Scenario 3_
**GIVEN** the deal has been signed off
**WHEN** a request changes the note or a switch
**THEN** it is rejected and nothing is stored.

_Scenario 4_
**GIVEN** the deal has not been signed off
**WHEN** the step is opened
**THEN** the fields are editable as before and the locked message is not shown.

**Validations**

- The message is exact (CC-4).
- The lock is enforced on the server (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The deal is signed off while the user has the step open | The next action is refused and the locked state is shown. |
| A deal with Status SIGNED opened from the Deal Calendar | The step is read-only as for every Termsheet field (M1-F02). |

**Out of Scope**

The content of the Review step and the sign-off transition (later M3 specs).

**Assumptions**

- These scenarios are verified once the Review and sign-off specs exist.

**References & Dependencies**

CC-1, CC-2, CC-4, CC-7. PRD M2-F07 SF03, FR-270, FR-271, BR-119, AC03 (TS-083). Depends on story 4 and on the later Review and sign-off specs (M3).

**Traceability:** SF M2-F07-SF03; FR FR-271; AC M2-F07-AC03; BR BR-119; Lake rules BR-153, ST-16.
