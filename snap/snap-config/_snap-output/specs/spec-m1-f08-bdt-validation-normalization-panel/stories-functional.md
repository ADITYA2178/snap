# M1-F08 BDT validation and normalization panel — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M1-F08 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99166](https://teamipreo.atlassian.net/jira/browse/FIBB-99166)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint behind the Termsheet applies a deny-by-default authorization check, so an unauthorized call returns no deal data and changes nothing. (SPEC constraint; PRD D-003.)
- **CC-2** Validation and normalization run on the server through the normalization service; the panel shows the server's results and never decides a status, a counter or a rewritten value itself. (SPEC constraint; PRD Scope D-04.)
- **CC-3** Blocking errors is the number of fields in blocking error, and Continue is enabled only when it is 0. The counter and the Continue state belong to M1-F03; this spec only displays the counter and guarantees a pending normalization is never counted in it. (SPEC constraint; PRD BR-028, BR-010.)
- **CC-4** Strings are exact and asserted verbatim: the hint 'Blur any field to reveal validation and normalization outcomes. Only blocking errors and changes are shown.' and the statuses 'Valid', 'Pending Normalisation' and 'Normalized'. (SPEC constraint.)
- **CC-5** Whole-amount fields (Expected Tranche Issuance Amount, Minimum, Multiple) are never offered for normalization and are stored as entered. Currency is a fixed dropdown and needs no normalization. (SPEC constraint; PRD BR-027, BR-016.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: normalization is applied automatically when Continue is pressed, there is no bulk-normalize button or success message, and the status label is 'Pending Normalisation' without the 'ERROR' prefix. (SPEC constraint; memlog direction.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: BDT panel summary and per-field result cards

**User Story**

As a Deal User, I want a panel beside the Termsheet form that shows the outcome of every checked field, so that I always understand why Continue is disabled.

**Context**

The right-hand 'BDT Step in Action' panel sits to the right of the form. It shows the hint, three counters (Checks run, Normalized fields, Blocking errors) and one result card per Termsheet field that has a validation rule in M1-F04..F07. Each card shows title, severity, rule, current value, status and validation note; severity is taken from the validation result of M1-F04..F07 and no new labels are added. Checks run equals the number of result cards; no fixed number is asserted. The rules, notes and Blocking errors logic are owned by M1-F04..F07 and M1-F03; this story presents the server's results.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Termsheet is open with an empty form
**WHEN** the BDT panel is shown
**THEN** the hint 'Blur any field to reveal validation and normalization outcomes. Only blocking errors and changes are shown.' is displayed
**AND** Normalized fields is 0
**AND** Checks run equals the number of result cards
**AND** each validated field has one result card.

_Scenario 2_
**GIVEN** a result card is shown
**WHEN** the user reads it
**THEN** it shows the field title, severity, rule, current value, status and validation note.

_Scenario 3_
**GIVEN** the user leaves a field after entering a value that breaks its rule
**WHEN** the server returns the validation result
**THEN** the field's card shows the server's status and note for that value
**AND** Blocking errors in the panel equals the number of fields in blocking error
**AND** Continue is disabled while that count is above 0 (CC-3).

_Scenario 4_
**GIVEN** a field was in blocking error
**WHEN** the user corrects it and leaves the field
**THEN** its card shows the status 'Valid'
**AND** Blocking errors decreases accordingly.

_Scenario 5_
**GIVEN** the panel counters and cards are shown
**WHEN** the user changes a field value
**THEN** the cards and counters reflect the latest server result for every field without a page reload.

**Validations**

- Checks run equals the number of result cards.
- Blocking errors equals the number of fields in blocking error (CC-3).
- Hint and status strings are exact (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Empty form on first load | Hint shown, Normalized fields 0, a card per validated field, Checks run equal to the card count. |
| Whole-amount field (issuance amount, Minimum, Multiple) | Card shows its validation outcome only; the value is never offered for normalization (CC-5). |

**Out of Scope**

The field validation rules and messages (M1-F04..F07); the Blocking errors logic and the Continue state (M1-F03); the pending status and normalization (stories 2 and 3); a bulk-normalize button and any success message.

**Assumptions**

- None beyond the SPEC; the business impact and success measure of the panel are deferred by the owner (SPEC Open Questions).

**References & Dependencies**

CC-1 to CC-5, CC-7. PRD M1-F08 SF01, FR-040, BR-028, AC01 (TS-104). Depends on M1-F03 for the counter and Continue, and on M1-F04..F07 for the validated fields, their rules and notes.

**Traceability:** SF M1-F08-SF01; FR FR-040; AC M1-F08-AC01; BR BR-028; Lake rules BR-239, BR-240, VAL-39, VAL-40, VAL-41.

## Story 2: Pending Normalisation status for normalizable values

**User Story**

As a Deal User, I want values that only need a mechanical fix to be marked as pending instead of blocking, so that I am not stopped by something the system will correct for me.

**Context**

A value that needs normalizing shows the status 'Pending Normalisation' on its card. This applies to a lower-case ISIN, Issuer LEI or Bill & Deliver Agent LEI, a percentage Fixed Coupon Rate, and a percent-signed Reoffer Price. The PRD called this 'ERROR / Pending Normalisation' and counted it as blocking; the product owner replaced that. A pending value is not a blocking error, so it adds nothing to Blocking errors and does not disable Continue.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a lower-case but otherwise valid ISIN, Issuer LEI or Bill & Deliver Agent LEI
**WHEN** the user leaves the field
**THEN** its card shows the status 'Pending Normalisation'
**AND** Blocking errors does not increase.

_Scenario 2_
**GIVEN** a Fixed Coupon Rate in percentage form (such as 3.93%)
**WHEN** the user leaves the field
**THEN** its card shows the status 'Pending Normalisation'
**AND** Blocking errors does not increase.

_Scenario 3_
**GIVEN** a Reoffer Price with a trailing percent sign
**WHEN** the user leaves the field
**THEN** its card shows the status 'Pending Normalisation'
**AND** Blocking errors does not increase.

_Scenario 4_
**GIVEN** the only open items are pending normalizations and no field is in blocking error
**WHEN** the panel is shown
**THEN** Blocking errors is 0
**AND** Continue is enabled
**AND** Normalized fields is unchanged.

_Scenario 5_
**GIVEN** a field shows 'Pending Normalisation'
**WHEN** the user edits it to a value that no longer needs normalizing, or to an invalid value
**THEN** the card shows the status the server now returns ('Valid' or the field's error status)
**AND** Blocking errors reflects the new result.

_Scenario 6_
**GIVEN** a Minimum, Multiple or Expected Tranche Issuance Amount value
**WHEN** the value is entered in any form
**THEN** the field is never shown as 'Pending Normalisation' (CC-5).

**Validations**

- The set of normalizable values is exactly: lower-case ISIN, Issuer LEI, agent LEI; percentage Fixed Coupon Rate; percent-signed Reoffer Price.
- A pending normalization is never counted as a blocking error (CC-3).
- The status string is exactly 'Pending Normalisation' (CC-4, CC-6).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Lower-case value that is also invalid (wrong length or characters) | The field's own invalid-format error from M1-F04 applies and counts as blocking; it is not shown as pending. |
| Optional agent LEI left empty | No card status of pending; empty is valid (M1-F04). |
| Currency | Never pending; it is a fixed dropdown (CC-5). |

**Out of Scope**

Rewriting the values (story 3); the format rules that decide whether a value is valid (M1-F04, M1-F05); the 'ERROR' prefix and treating pending as blocking.

**Assumptions**

- The status label is 'Pending Normalisation' without the 'ERROR' prefix (SPEC assumption).

**References & Dependencies**

CC-1 to CC-7. PRD M1-F08 SF02, FR-041 as amended, AC01 as amended (TS-104). Depends on story 1 and on M1-F04 (ISIN and LEI rules), M1-F05 (coupon and Reoffer Price rules) which also describe the pending state per field; this story owns the panel status and the guarantee that pending is non-blocking.

**Traceability:** SF M1-F08-SF02; FR FR-041; AC M1-F08-AC01; BR BR-027; Lake rules BR-239, BR-241, BR-243, VAL-40.

## Story 3: Normalize pending fields when Continue is pressed

**User Story**

As a Deal User, I want pending values corrected automatically when I press Continue, so that I do not need a separate normalization step.

**Context**

There is no bulk-normalize button and no success message. When the user presses Continue, the server rewrites every pending field: ISIN, Issuer LEI and agent LEI to upper case, a percentage Fixed Coupon Rate to decimal (3.93% to 0.0393, 3.375% to 0.03375), and a percent-signed Reoffer Price to its numeric value. The statuses become 'Normalized' and Normalized fields counts them. Whole-amount fields are never rewritten. If the server cannot normalize, the user stays on the Termsheet, the fields stay 'Pending Normalisation' and the response's error message is shown in a toaster. Rewritten values, statuses and the count are retained when the user returns to the Termsheet. Advancing to the next step on a valid deal belongs to M1-F03.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** one or more fields show 'Pending Normalisation' and Continue is enabled
**WHEN** the user presses Continue
**THEN** the server rewrites every pending field to its normalized value
**AND** each rewritten field's card shows the new value and the status 'Normalized'.

_Scenario 2_
**GIVEN** the pending fields have been rewritten
**WHEN** the panel is shown
**THEN** Normalized fields equals the number of fields rewritten
**AND** Blocking errors is unchanged.

_Scenario 3_
**GIVEN** a lower-case ISIN, a percentage Fixed Coupon Rate and a percent-signed Reoffer Price are pending
**WHEN** the user presses Continue
**THEN** the ISIN is stored in upper case, the coupon as a decimal and the Reoffer Price as a numeric value.

_Scenario 4_
**GIVEN** whole-amount fields (issuance amount, Minimum, Multiple) hold valid values
**WHEN** the user presses Continue
**THEN** those values are stored exactly as entered and are not counted in Normalized fields.

_Scenario 5_
**GIVEN** no field is pending
**WHEN** the user presses Continue
**THEN** Normalized fields is unchanged
**AND** no field value is rewritten
**AND** no bulk-normalize button is shown.

_Scenario 6_
**GIVEN** the server cannot normalize when Continue is pressed
**WHEN** the failure is returned
**THEN** the user stays on the Termsheet
**AND** the fields stay 'Pending Normalisation'
**AND** the error message from the response is shown in a toaster.

_Scenario 7_
**GIVEN** fields were rewritten and show 'Normalized'
**WHEN** the user returns to the Termsheet
**THEN** the rewritten values, the 'Normalized' statuses and the Normalized fields count are retained.

**Validations**

- Rewrite rules: ISIN and LEIs to upper case; percentage coupon to decimal; percent-signed Reoffer Price to numeric; nothing else (CC-5).
- The rewritten values come from the server (CC-2).
- The status string is exactly 'Normalized' (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Normalized value is later edited back to a form needing normalization | The field returns to 'Pending Normalisation' and is rewritten on the next Continue. |
| Request to normalize sent without the screen | The server applies the same rules and the same result as from the screen (CC-2). |

**Out of Scope**

A bulk-normalize button, its label and a success message; normalizing whole-amount fields or Currency; the Continue gating and advance to the next step (M1-F03); the format rules (M1-F04, M1-F05).

**Assumptions**

- No success message is shown on normalization (SPEC assumption); only a failure shows the response's error message in a toaster.

**References & Dependencies**

CC-1 to CC-7. PRD M1-F08 SF03, FR-042 as amended, BR-027, AC02 as amended (TS-105, TS-106). Depends on stories 1 and 2 and on M1-F03 (Continue and step advance). M1-F03 Load Test Data shows a valid ISIN with status 'Normalized'; that status is the one defined here. The decision for the open cases listed under 'Needs your input' applies to this story.

**Traceability:** SF M1-F08-SF03; FR FR-042; AC M1-F08-AC02; BR BR-027; Lake rules BR-239, BR-242, BR-243, BR-244, BR-245, ST-8, VAL-40.
