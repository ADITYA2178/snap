# M1-F03 Termsheet workspace, auto-generated values and step gating — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M1-F03.

Epic: [FIBB-99166](https://teamipreo.atlassian.net/jira/browse/FIBB-99166)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint behind the Termsheet applies a deny-by-default authorization check, so an unauthorized call returns no deal data and changes nothing. (SPEC constraint; PRD D-003.)
- **CC-2** Validation of every field runs on the server; client-side validators are a convenience only. Blocking errors, Continue state and step advance are decided by the server's validation result. (SPEC constraint; PRD Scope D-04.)
- **CC-3** Continue is enabled only when Blocking errors is 0. (PRD BR-010.)
- **CC-4** The Termsheet has no Save Draft action; a draft is persisted through Continue. The save and resume mechanism is owned by M1-F12. (PRD BR-011.)
- **CC-5** Test data is synthetic only. (SPEC constraint; PRD S-01.)
- **CC-6** Where the workbook, UI deck and older QA pack differ, the workbook wins; garbled or truncated source (the reference deal's Maturity Date wording, the Blocking errors counter wording) is built as written. (PRD D-005..D-007.)
- **CC-7** The Termsheet is a single-tranche screen; multiple tranches are not built. Which fields are mandatory, and their validation rules and vocabulary, are defined in M1-F04..F08; this spec treats them as given.

## Story 1: Termsheet screen structure and header

**User Story**

As a Deal User, I want a structured single-tranche Termsheet screen with a clear header and actions, so that I know where to capture each term and which fields are mandatory.

**Context**

A new draft (created by M1-F02) opens on the Termsheet, step 1 of the workflow. The screen shows the single-tranche prototype banner, the '* Mandatory fields' legend and six sections: Identifiers, Instrument & issuer, Economics, Dates, Legal & distribution, DLT / Tokenised Issuance, each with its documented fields. Every mandatory field carries an asterisk. The header shows Issuer, Governing Law and Update; the actions are Load Test Data and Continue. There is no Save Draft action. The screen was formerly named 'Taxonomy Standardization' and is now 'Termsheet' (already reflected).

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a Deal User creates a new draft
**WHEN** the Termsheet step opens
**THEN** the single-tranche prototype banner is shown
**AND** the '* Mandatory fields' legend is shown
**AND** the six sections Identifiers, Instrument & issuer, Economics, Dates, Legal & distribution and DLT / Tokenised Issuance are shown with their documented fields.

_Scenario 2_
**GIVEN** the Termsheet is shown
**WHEN** the user inspects the fields
**THEN** every mandatory field is marked with an asterisk.

_Scenario 3_
**GIVEN** the Termsheet is shown
**WHEN** the user looks at the header
**THEN** Issuer, Governing Law and Update are shown
**AND** the actions Load Test Data and Continue are offered
**AND** no Save Draft action is offered.

**Validations**

- The set of sections is exactly the six named above, in that order.
- The asterisk marks mandatory fields only; which fields are mandatory comes from M1-F04..F08.

**Out of Scope**

Field-level validation rules and vocabulary (M1-F04..F08); the BDT validation and normalization panel (M1-F08); Save Draft and save and resume (M1-F12); multiple tranches; opening or creating the draft (M1-F02); behaviour of Load Test Data, Continue and the Blocking errors counter (stories 3 and 5).

**References & Dependencies**

CC-1, CC-4, CC-7. PRD M1-F03 SF01, FR-014, FR-015, AC01 (TS-042). Depends on M1-F02 for opening a draft on the Termsheet.

**Traceability:** SF M1-F03-SF01; FR FR-014, FR-015; AC M1-F03-AC01; BR BR-011; Lake rules VAL-78, BR-308.

## Story 2: Auto-generated identifiers and dates

**User Story**

As a Deal User, I want Deal ID, Tranche ID, Trade Date and Settlement Date filled in by the system, so that I only enter commercial terms.

**Context**

Deal ID and Tranche ID hold system-generated read-only values. Trade Date holds the current date at draft creation in YYYY-MM-DD; Settlement Date equals Trade Date. Both dates are read-only: typing leaves the current date. They raise no 'Required' error and do not count toward Blocking errors. They are retained when the user returns via the workflow rail. Maturity Date is the one date the user fills: it starts empty and editable. The current date is the server date.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a new draft is created
**WHEN** the Termsheet opens
**THEN** Deal ID and Tranche ID show system-generated values
**AND** both are read-only.

_Scenario 2_
**GIVEN** a new draft is created on a given date
**WHEN** the Termsheet opens
**THEN** Trade Date shows that current date in YYYY-MM-DD
**AND** Settlement Date shows the same date as Trade Date.

_Scenario 3_
**GIVEN** the Termsheet is shown
**WHEN** the user tries to type in Trade Date or Settlement Date
**THEN** the field keeps the current date unchanged.

_Scenario 4_
**GIVEN** Trade Date and Settlement Date hold the current date and other mandatory fields are empty
**WHEN** validation runs
**THEN** no 'Required' error is shown for Trade Date or Settlement Date
**AND** neither counts toward Blocking errors.

_Scenario 5_
**GIVEN** a draft with generated Trade Date and Settlement Date
**WHEN** the user leaves the step and returns via the workflow rail
**THEN** Trade Date and Settlement Date show the same values as before.

_Scenario 6_
**GIVEN** a new draft is created
**WHEN** the Termsheet opens
**THEN** Maturity Date is empty and editable.

**Validations**

- Trade Date and Settlement Date format is YYYY-MM-DD; Settlement Date equals Trade Date (PRD BR-009).
- Deal ID and Tranche ID are never user-editable.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-- | :-- |
| User types into Trade Date or Settlement Date | The current date remains; no error is raised. |

**Out of Scope**

Format, uniqueness and validation rules for Deal ID and Tranche ID (M1-F04); Maturity Date rules (M1-F06); the workflow rail itself and its navigation (M1-F12); regenerating or changing the dates after draft creation.

**Assumptions**

- The current date is the server date; the timezone is not specified in the PRD (SPEC assumption).
- The Trade Date rule stays as the PRD states it, current date at draft creation (confirmed by the product owner).

**References & Dependencies**

CC-1, CC-2, CC-3, CC-6, CC-7. PRD M1-F03 SF02, FR-016, FR-017, BR-008, BR-009, AC01, AC03 (TS-042, TS-081). Depends on story 1. M1-F02 uses the Deal ID in the breadcrumb.

**Traceability:** SF M1-F03-SF02; FR FR-016, FR-017; AC M1-F03-AC01, M1-F03-AC03; BR BR-008, BR-009; Lake rules BR-305, BR-306, VAL-79.

## Story 3: Continue gating with Blocking errors and value retention

**User Story**

As a Deal User, I want Continue disabled while mandatory fields are empty and my entries kept as I move around, so that invalid data cannot reach the Jurisdictional Profile and I do not lose my work.

**Context**

While mandatory fields are empty, the Blocking errors counter is above 0 and Continue is disabled (BR-010). If the user presses Continue anyway, they stay on the Termsheet and the Jurisdictional Profile step is not displayed. Values entered are retained when the user moves between sections. Which fields are mandatory and the rules that produce Blocking errors come from M1-F04..F08.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a new draft with mandatory fields empty
**WHEN** the Termsheet is shown
**THEN** Blocking errors is greater than 0
**AND** Continue is disabled.

_Scenario 2_
**GIVEN** mandatory fields are empty
**WHEN** the user presses Continue
**THEN** the user stays on the Termsheet step
**AND** the Jurisdictional Profile step is not displayed.

_Scenario 3_
**GIVEN** the user has entered values in one section
**WHEN** the user moves to another section and back
**THEN** the entered values are still shown.

_Scenario 4_
**GIVEN** the user fills the last empty mandatory field with a valid value and no other blocking error remains
**WHEN** validation completes
**THEN** Blocking errors is 0
**AND** Continue is enabled.

**Validations**

- Continue enabled if and only if Blocking errors is 0 (CC-3). The decision comes from server validation (CC-2).
- Trade Date and Settlement Date never count toward Blocking errors (story 2).

**Out of Scope**

Individual field rules (M1-F04..F08); advancing to the next step on a valid deal (story 5); persistence and resume across sessions (M1-F12); the BDT panel (M1-F08).

**Assumptions**

- Blocking errors counter wording in the source is garbled and is built as written (CC-6).
- Pressing the disabled Continue is an attempted activation that changes nothing (FR-018).

**References & Dependencies**

CC-1, CC-2, CC-3, CC-4, CC-6, CC-7. PRD M1-F03 SF03, FR-018, FR-019, BR-010, AC02 (TS-043..045). Depends on story 1.

**Traceability:** SF M1-F03-SF03; FR FR-018, FR-019; AC M1-F03-AC02; BR BR-010; Lake rules BR-160, BR-307, ST-24.

## Story 4: Derived instrument name

**User Story**

As a Deal User, I want a read-only instrument name composed from the issuer, coupon and maturity I enter, so that I can see the instrument identified without typing it.

**Context**

The read-only Derived instrument name shows '-' until Issuer Name, Fixed Coupon Rate and Maturity Date are all present. Once all three are present it is composed from them and recomposes immediately when any one changes. The composition format is not stated in the workbook and is built as written (D-006), left to the build.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a new draft where Issuer Name, Fixed Coupon Rate and Maturity Date are empty
**WHEN** the Termsheet is shown
**THEN** Derived instrument name shows '-'.

_Scenario 2_
**GIVEN** only one or two of Issuer Name, Fixed Coupon Rate and Maturity Date are present
**WHEN** the user views Derived instrument name
**THEN** it still shows '-'.

_Scenario 3_
**GIVEN** Issuer Name, Fixed Coupon Rate and Maturity Date are all present
**WHEN** the user views Derived instrument name
**THEN** it shows a name composed from those three values.

_Scenario 4_
**GIVEN** Derived instrument name is composed
**WHEN** the user changes any one of the three contributing fields
**THEN** the name recomposes immediately to reflect the new value.

_Scenario 5_
**GIVEN** the Termsheet is shown
**WHEN** the user tries to edit Derived instrument name
**THEN** it cannot be edited.

**Validations**

- Read-only at all times.
- Composition inputs are exactly Issuer Name, Fixed Coupon Rate and Maturity Date.

**Out of Scope**

Validation and normalization of Issuer Name, Fixed Coupon Rate and Maturity Date (M1-F05, M1-F06, M1-F07); a prescribed composition format; whether the derived name is itself a mandatory field.

**Assumptions**

- The composition format is not specified; it is built as written (D-006) and left to the build (SPEC assumption). The user may override.

**References & Dependencies**

CC-1, CC-6, CC-7. PRD M1-F03 SF04, FR-020, AC04 (TS-107..108 range). Depends on story 1.

**Traceability:** SF M1-F03-SF04; FR FR-020; AC M1-F03-AC04; Lake rules BR-309, VAL-80, ST-25.

## Story 5: Load Test Data and complete the Termsheet step

**User Story**

As a Deal User, I want to load a reference deal and, once the terms are valid, press Continue to complete the step, so that I can demonstrate the flow quickly and move on to the Jurisdictional Profile.

**Context**

Load Test Data is fed by the backend through an API; the reference values are never embedded in the client and this spec carries no dataset. It populates every mandatory field from the reference deal: alphanumeric Deal ID and Tranche ID, permitted Product Type, ISIN with status 'Normalized', whole-digit issuance amount, Minimum and Multiple in whole thousands, Reoffer Price as % of par, Maturity Date at least 1 year after the Trade Date, Fixed Coupon Rate normalized to decimal, and both Bill & Deliver Agent fields. After loading a valid deal, Blocking errors is 0 and Continue is enabled. Continue then completes the step and advances, and data is retained on return. If an invalid reference deal is entered, blocking errors show on screen, the counter reflects them and Continue is disabled. Synthetic data only (CC-5).

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a draft with mandatory fields empty
**WHEN** the user presses Load Test Data
**THEN** every mandatory field is populated with the reference deal values returned by the backend API
**AND** Blocking errors is 0
**AND** Continue is enabled.

_Scenario 2_
**GIVEN** the reference deal is loaded and valid
**WHEN** the user presses Continue
**THEN** the Termsheet step is completed
**AND** the workflow advances to the Jurisdictional Profile step.

_Scenario 3_
**GIVEN** the user has completed the Termsheet and advanced
**WHEN** the user returns to the Termsheet
**THEN** the entered and loaded values are still shown.

_Scenario 4_
**GIVEN** the user enters an invalid reference deal
**WHEN** validation runs
**THEN** the blocking errors are shown on screen
**AND** the Blocking errors counter reflects them
**AND** Continue is disabled.

_Scenario 5_
**GIVEN** the Load Test Data API call fails
**WHEN** the user presses Load Test Data
**THEN** the error message from the response is shown in a toaster
**AND** no field is changed.

_Scenario 6_
**GIVEN** a deal with Status SIGNED is open with every Termsheet field non-editable
**WHEN** the Termsheet is shown
**THEN** Load Test Data is disabled.

**Validations**

- Reference values are served by the backend and never embedded in the client (CC-2 for validation; SPEC constraint).
- Continue advances only when Blocking errors is 0 (CC-3).
- A failed Load Test Data call shows only the response's error message in a toaster and changes no field.
- Load Test Data is disabled for a SIGNED deal (M1-F02); Continue gating is unchanged.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-- | :-- |
| Maturity Date of the reference deal | At least 1 year after the Trade Date (M1-F06 rule, replacing the PRD's later-than-current-date wording); the source wording is garbled and is built as written (CC-6). |

**Out of Scope**

The reference deal's dataset and its individual field rules (backend, M1-F04..F08); the Jurisdictional Profile step content (M1-F09); the Clear All action (no PRD requirement); workflow rail navigation and save and resume (M1-F12).

**References & Dependencies**

CC-1, CC-2, CC-3, CC-4, CC-5, CC-6, CC-7. PRD M1-F03 SF05, SF06, FR-021, AC05, AC06 (TS-109..112). Depends on stories 1 and 3 (Continue and counter); story 2 supplies the dates retained on return. Next step owned by M1-F09.

**Traceability:** SF M1-F03-SF05, M1-F03-SF06; FR FR-021; AC M1-F03-AC05, M1-F03-AC06; BR BR-010, BR-011; Lake rules BR-160, BR-307, BR-308, VAL-81, ST-26.
