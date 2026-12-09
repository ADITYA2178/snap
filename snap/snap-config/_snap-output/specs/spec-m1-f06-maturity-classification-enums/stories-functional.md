# M1-F06 Maturity, classification and enumerated fields — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M1-F06 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99166](https://teamipreo.atlassian.net/jira/browse/FIBB-99166)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint behind the Termsheet applies a deny-by-default authorization check, so an unauthorized call returns no deal data and changes nothing. (SPEC constraint; PRD D-003.)
- **CC-2** Validation of every field, including every enumeration, runs on the server; client-side validators are a convenience only. A value outside the stated list is rejected by the server and not stored. Messages, Blocking errors and Continue state are decided by the server's validation result. (SPEC constraint; PRD Scope D-04.)
- **CC-3** Continue is enabled only when Blocking errors is 0. The counter and the Continue state belong to M1-F03; this spec only adds the errors that feed them. (SPEC constraint; PRD BR-010.)
- **CC-4** Message strings are exact and asserted verbatim: 'Required field' and 'Maturity date must be at least 1 year after the trade date'. (SPEC constraint.)
- **CC-5** The lists are exact and closed: Offering Type 2 options, Product Type 3, Use of Proceeds 9, Day Count Convention 6, Coupon Frequency 7. Option labels are shown as written, in the order stated, and no other option is offered. (SPEC constraint; PRD D-025.)
- **CC-6** A deal with Status SIGNED opens with every Termsheet field non-editable, including the fields in this spec. (SPEC constraint; M1-F02.)
- **CC-7** Where this spec and the PRD differ, the product owner's overrides in the SPEC take precedence (1-year Maturity Date rule and its message; defaults for Day Count Convention, Coupon Frequency and Use of Proceeds). Showing these values in the BDT panel belongs to M1-F08. (SPEC constraint.)
- **CC-8** Test data is synthetic only. (PRD S-01.)

## Story 1: Maturity Date validation against the Trade Date

**User Story**

As a Deal User, I want the Maturity Date accepted only when it is at least 1 year after the Trade Date, so that a bond is not created with a maturity too close to its trade date.

**Context**

Maturity Date is the one date the Deal User fills; it starts empty and is chosen with a date picker, and typing is not accepted (M1-F03). The product owner's rule replaces the PRD's "after the current date" rule: the Maturity Date must be at least 1 year after the Trade Date, where the Trade Date is the one defined in M1-F03 (current date at draft creation). A date on or after the Trade Date plus one calendar year is accepted.  If the Trade Date is 29 February, one calendar year later is 28 February of the following year.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Maturity Date field is empty
**WHEN** the field is blurred or the form is validated
**THEN** 'Required field' is shown
**AND** the field is marked invalid
**AND** Continue is disabled.

_Scenario 2_
**GIVEN** a Trade Date
**WHEN** the user enters a Maturity Date on or after the Trade Date plus one calendar year
**THEN** the date is accepted and retained
**AND** no error is shown.

_Scenario 3_
**GIVEN** a Trade Date
**WHEN** the user enters a Maturity Date earlier than the Trade Date plus one calendar year, including today and past dates
**THEN** 'Maturity date must be at least 1 year after the trade date' is shown
**AND** the field is marked invalid
**AND** Continue is disabled.

_Scenario 4_
**GIVEN** the Maturity Date is in error and Blocking errors is N
**WHEN** the user corrects it to a permitted date
**THEN** the error is cleared
**AND** Blocking errors becomes N minus 1.

_Scenario 5_
**GIVEN** the Maturity Date field
**WHEN** the user tries to type text into it
**THEN** the typed text is not accepted
**AND** a date can only be chosen with the date picker.

_Scenario 6_
**GIVEN** a request carries a Maturity Date that breaks the 1-year rule, sent without going through the screen
**WHEN** the server validates it
**THEN** the server returns the same message as the screen and rejects the value.

**Validations**

- Mandatory: empty shows 'Required field'.
- At least 1 year after the Trade Date, inclusive of the date exactly one calendar year after the Trade Date.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Maturity Date equal to the Trade Date plus one calendar year | Accepted |
| Maturity Date one day before the Trade Date plus one calendar year | 'Maturity date must be at least 1 year after the trade date' |
| Trade Date of 29 February | One calendar year later is 28 February of the following year, which is the first accepted date |
| Maturity Date equal to today or in the past | 'Maturity date must be at least 1 year after the trade date' |

**Out of Scope**

The Trade Date and Settlement Date generation (M1-F03); the Blocking errors counter and Continue behaviour themselves (M1-F03); the Load Test Data feature itself (M1-F03); showing the value in the BDT panel (M1-F08).

**Assumptions**

- "At least 1 year" is inclusive (SPEC assumption).
- Because Maturity Date is a date picker, no non-date message is needed.

**References & Dependencies**

CC-1 to CC-4, CC-6 to CC-8. PRD M1-F06 SF01, FR-031, BR-020 and AC01 as amended (TS-085..088). Depends on M1-F03 (Termsheet screen, Trade Date, Blocking errors counter, Continue).

**Traceability:** SF M1-F06-SF01; FR FR-031; AC M1-F06-AC01; BR BR-020; Lake rules BR-160, BR-376, BR-383, VAL-121, VAL-122.

## Story 2: Offering Type options and fixed Governing Law

**User Story**

As a Deal User, I want to choose an Offering Type from the permitted values and see Governing Law fixed, so that the legal classification is standardized.

**Context**

Offering Type is optional and has no default. It offers exactly Domestic and Regulation S; withdrawn values are not offered. Governing Law shows exactly German law and is read-only. A Germany-only Listing Venue and a change of Governing Law position were not adopted (BR-024, D-009), so all venues stay offered and the Governing Law position is unchanged.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Offering Type field
**WHEN** the user opens it
**THEN** exactly Domestic and Regulation S are offered
**AND** no withdrawn value is offered.

_Scenario 2_
**GIVEN** the Offering Type field
**WHEN** the user selects Domestic or Regulation S
**THEN** the selection is accepted and no error is shown
**AND** Blocking errors does not change.

_Scenario 3_
**GIVEN** an Offering Type is selected
**WHEN** the user navigates to another section and back
**THEN** the selected Offering Type is still shown.

_Scenario 4_
**GIVEN** Offering Type has not been selected
**WHEN** the form is validated
**THEN** no error is shown against Offering Type
**AND** it adds nothing to Blocking errors.

_Scenario 5_
**GIVEN** the Governing Law field
**WHEN** the user views or tries to edit it
**THEN** it shows exactly German law
**AND** it cannot be changed.

_Scenario 6_
**GIVEN** a request carries an Offering Type outside Domestic and Regulation S, or a Governing Law other than German law, sent without going through the screen
**WHEN** the server validates it
**THEN** the server rejects the value.

**Validations**

- Offering Type is optional and limited to Domestic and Regulation S.
- Governing Law is German law only and read-only.

**Out of Scope**

A default Offering Type; a Germany-only Listing Venue and moving Governing Law (not adopted, D-009); the Governing Law shown in the Termsheet header and Jurisdictional Profile (M1-F03, M1-F09); showing the values in the BDT panel (M1-F08).

**Assumptions**

- Offering Type has no default and stays non-mandatory (SPEC assumption).

**References & Dependencies**

CC-1 to CC-3, CC-5 to CC-8. PRD M1-F06 SF02, FR-032, BR-021, BR-024 and AC02 (TS-089..092). Depends on M1-F03 (Termsheet screen, Blocking errors counter).

**Traceability:** SF M1-F06-SF02; FR FR-032; AC M1-F06-AC02; BR BR-021, BR-024; Lake rules BR-160, BR-377, BR-380, BR-382, BR-383, VAL-124.

## Story 3: Product Type classification

**User Story**

As a Deal User, I want to classify the instrument by Product Type from a fixed list, so that the later steps receive a classification they understand.

**Context**

Product Type is shown in the Instrument & issuer section with an asterisk. It is mandatory, has no default, and offers exactly Corporate Bonds, Structured Notes and Syndicated Loan. No additional product types (SSA, ABS) are offered (D-025). The selection is saved with the drafted deal when the step is completed with Continue (as in M1-F03).

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Instrument & issuer section
**WHEN** the user views Product Type
**THEN** it is shown with an asterisk as mandatory
**AND** it offers exactly Corporate Bonds, Structured Notes and Syndicated Loan.

_Scenario 2_
**GIVEN** Product Type is empty
**WHEN** the form is validated
**THEN** 'Required field' is shown
**AND** the field is marked invalid
**AND** Continue is disabled.

_Scenario 3_
**GIVEN** Product Type is in error and Blocking errors is N
**WHEN** the user selects any one of the three options
**THEN** the error is released
**AND** Blocking errors becomes N minus 1.

_Scenario 4_
**GIVEN** a Product Type is selected
**WHEN** the user navigates to another section and back
**THEN** the selection is retained
**AND** the user can replace it with another option.

_Scenario 5_
**GIVEN** a Product Type is selected
**WHEN** the user completes the Termsheet step with Continue
**THEN** the selected Product Type is saved with the drafted deal.

_Scenario 6_
**GIVEN** a request carries a Product Type outside the three options, such as Commercial Paper, SSA or ABS, sent without going through the screen
**WHEN** the server validates it
**THEN** the server rejects the value.

**Validations**

- Mandatory: empty shows 'Required field'.
- Limited to Corporate Bonds, Structured Notes and Syndicated Loan.

**Out of Scope**

Additional product types (SSA, ABS; D-025); a default Product Type; showing the value in the BDT panel (M1-F08); the Blocking errors counter and Continue behaviour themselves (M1-F03).

**References & Dependencies**

CC-1 to CC-8. PRD M1-F06 SF03, FR-033, BR-022 and AC03 (TS-093..099). Depends on M1-F03 (Termsheet screen, Instrument & issuer section, Blocking errors counter, Continue, Load Test Data uses a permitted Product Type).

**Traceability:** SF M1-F06-SF03; FR FR-033; AC M1-F06-AC03; BR BR-022; Lake rules BR-160, BR-378, BR-382, BR-383, VAL-123, VAL-124.

## Story 4: Use of Proceeds categories

**User Story**

As a Deal User, I want to state the use of proceeds from a fixed list of categories, so that the value is standardized and cannot be free text.

**Context**

Exactly nine categories are offered, shown as written with underscores: Renewable_Energy, Energy_Efficiency, Pollution_Prevention_Control, Sustainable_Water_Wastewater, Clean_Transportation, Green_Buildings, Sustainable_Land_Use_Biodiversity, Climate_Change_Adaptation, Circular_Economy. On the product owner's answer Energy_Efficiency is selected by default. The field stays optional per the PRD and never feeds Blocking errors.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Use of Proceeds field on a new Termsheet
**WHEN** the user views it
**THEN** Energy_Efficiency is selected
**AND** no error is shown.

_Scenario 2_
**GIVEN** the Use of Proceeds field
**WHEN** the user opens it
**THEN** exactly the nine categories are offered, shown as written
**AND** no other option is offered.

_Scenario 3_
**GIVEN** the Use of Proceeds field
**WHEN** the user tries to type free text
**THEN** no free text is accepted
**AND** only one of the nine categories can be held.

_Scenario 4_
**GIVEN** a category is selected
**WHEN** the user navigates to another section and back, or presses Continue
**THEN** the selection is retained
**AND** the user can replace it with another category.

_Scenario 5_
**GIVEN** a category is selected
**WHEN** the user completes the Termsheet step with Continue
**THEN** the selected category is saved with the drafted deal.

_Scenario 6_
**GIVEN** Use of Proceeds has any value or is empty
**WHEN** Blocking errors is calculated
**THEN** Use of Proceeds adds nothing to Blocking errors.

_Scenario 7_
**GIVEN** a request carries a Use of Proceeds outside the nine categories, sent without going through the screen
**WHEN** the server validates it
**THEN** the server rejects the value.

**Validations**

- Optional; never contributes to Blocking errors.
- Limited to the nine categories; no free text.

**Out of Scope**

Free-text use of proceeds (D-025); additional categories; showing the value in the BDT panel (M1-F08).

**References & Dependencies**

CC-1 to CC-3, CC-5 to CC-8. PRD M1-F06 SF04, FR-034, BR-023 and AC04 (TS-113..118), default per the product owner. Depends on M1-F03 (Termsheet screen, Blocking errors counter, Continue).

**Traceability:** SF M1-F06-SF04; FR FR-034; AC M1-F06-AC04; BR BR-023; Lake rules BR-160, BR-379, BR-382, BR-383, VAL-124.

## Story 5: Day Count Convention and Coupon Frequency enumerations

**User Story**

As a Deal User, I want Day Count Convention and Coupon Frequency chosen from fixed lists with defaults, so that I always get a valid value without typing it.

**Context**

Day Count Convention offers exactly 30/360 method, 30/365 method, Act/Act ICMA method, Actual/360 method, Actual/365 method and Actual/Actual method, with 30/360 method as the default. Coupon Frequency offers exactly Annually, Semi-Annually, Quarterly, Monthly, Bi-Weekly, Weekly and Daily, with Annually as the default. Both always hold a value, so neither can be empty and neither adds a Blocking error. The PRD has no workbook acceptance criterion for these (Discussions V2 Implemented).

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a new Termsheet
**WHEN** the user views Day Count Convention and Coupon Frequency
**THEN** Day Count Convention shows 30/360 method
**AND** Coupon Frequency shows Annually.

_Scenario 2_
**GIVEN** the Day Count Convention field
**WHEN** the user opens it
**THEN** exactly the six conventions are offered, with no other option
**AND** the user can select any of them.

_Scenario 3_
**GIVEN** the Coupon Frequency field
**WHEN** the user opens it
**THEN** exactly the seven frequencies are offered, with no other option
**AND** the user can select any of them.

_Scenario 4_
**GIVEN** a Day Count Convention and a Coupon Frequency are selected
**WHEN** the user navigates to another section and back
**THEN** both selections are retained.

_Scenario 5_
**GIVEN** a request carries a Day Count Convention or Coupon Frequency outside its list, or an empty value, sent without going through the screen
**WHEN** the server validates it
**THEN** the server rejects the value.

**Validations**

- Day Count Convention limited to its six values; Coupon Frequency limited to its seven values.
- Both always have a value; neither adds to Blocking errors.

**Out of Scope**

Free-text entry; additional values; the Fixed Coupon Rate (M1-F05); showing the values in the BDT panel (M1-F08).

**Assumptions**

- Both fields always hold a value (product owner answer), so no 'Required field' message applies.

**References & Dependencies**

CC-1, CC-2, CC-5 to CC-8. PRD M1-F06 SF05 and FR-035 (Discussions V2 Implemented); defaults per the product owner. Depends on M1-F03 (Termsheet screen).

**Traceability:** SF M1-F06-SF05; FR FR-035; Lake rules BR-160, BR-382, BR-384, VAL-124.
