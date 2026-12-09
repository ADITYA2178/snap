# M1-F05 Economic terms validation — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M1-F05 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99166](https://teamipreo.atlassian.net/jira/browse/FIBB-99166)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint behind the Termsheet applies a deny-by-default authorization check, so an unauthorized call returns no deal data and changes nothing. (SPEC constraint; PRD D-003.)
- **CC-2** Validation of every field runs on the server; client-side validators are a convenience only. Validation messages, notes, Blocking errors and Continue state are decided by the server's validation result. (SPEC constraint; PRD Scope D-04.)
- **CC-3** Continue is enabled only when Blocking errors is 0. The counter and the Continue state belong to M1-F03; this spec only adds the errors that feed them. (SPEC constraint; PRD BR-010.)
- **CC-4** Message strings are exact and asserted verbatim: 'Amount is required', 'Amount cannot be negative', 'Amount must be numeric', 'Value must be in thousands', 'Minimum value is 1000', 'Required field', 'Enter a decimal price as % of par', 'Numeric rate', 'Coupon normalized to decimal', 'Coupon rate must be numeric'. (SPEC constraint.)
- **CC-5** Where this spec and the PRD differ, the product owner's overrides in the SPEC take precedence (zero accepted for the issuance amount; Minimum and Multiple at least 1000; the new message texts; empty Fixed Coupon Rate shows 'Required field'). Where the workbook, UI deck and older QA pack differ, the workbook wins; garbled or truncated source (the non-numeric coupon rejection) is built as written. (SPEC constraint; PRD D-005..D-007.)
- **CC-6** Test data is synthetic only. (PRD S-01.)
- **CC-7** An invalid value marks its field invalid, shows the stated message and counts as a Blocking error in the M1-F03 counter, so Continue is disabled until it is corrected and no other blocking error remains. Showing values or results in the BDT panel belongs to M1-F08.

## Story 1: Expected Tranche Issuance Amount validation

**User Story**

As a Deal User, I want the Expected Tranche Issuance Amount accepted only as a whole amount in digits, so that there is no shorthand ambiguity about its magnitude.

**Context**

The amount feeds the contract configuration and on-chain steps, so it is stored exactly as typed. It is never normalized and never accepts M, K or B shorthand (BR-016). On the product owner's answer, zero is accepted for this field and only negatives are rejected as below zero. The amount has no relationship to Minimum or Multiple and no upper limit is stated.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Expected Tranche Issuance Amount field
**WHEN** the user enters a whole amount in digits, such as 500000000, 750000000, 400000000 or 5000000
**THEN** the value is accepted and retained exactly as entered
**AND** no error is shown.

_Scenario 2_
**GIVEN** the Expected Tranche Issuance Amount field
**WHEN** the user enters 0
**THEN** the value is accepted and retained as 0
**AND** no error is shown.

_Scenario 3_
**GIVEN** the Expected Tranche Issuance Amount field
**WHEN** the user enters shorthand (5m, 5mm, 5000k, 0.5b or 0.5bn), words, a decimal such as 1000.5, a value with thousands separators, or a value with a currency prefix
**THEN** 'Amount must be numeric' is shown
**AND** the field is marked invalid
**AND** Continue is disabled.

_Scenario 4_
**GIVEN** the Expected Tranche Issuance Amount field
**WHEN** the field is empty
**THEN** 'Amount is required' is shown
**AND** the field is marked invalid
**AND** Continue is disabled.

_Scenario 5_
**GIVEN** the Expected Tranche Issuance Amount field
**WHEN** the user enters a negative value
**THEN** 'Amount cannot be negative' is shown
**AND** the field is marked invalid
**AND** Continue is disabled.

_Scenario 6_
**GIVEN** a request carries an amount that breaks these rules, sent without going through the screen
**WHEN** the server validates it
**THEN** the server returns the same message as the screen and rejects the value.

**Validations**

- Whole amount in digits only; no shorthand, words, thousands separators or currency prefix.
- Never normalized; the stored value equals the entered value.
- Mandatory: empty shows 'Amount is required'.
- Zero is accepted; negative is rejected.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Each of 5m, 5mm, 5000k, 0.5b, 0.5bn | 'Amount must be numeric'; field invalid; Continue disabled |
| Value with a thousands separator or currency prefix | 'Amount must be numeric' |
| Decimal value such as 1000.5 | 'Amount must be numeric' |
| Value of 0 | Accepted |

**Out of Scope**

Normalizing or reformatting the amount; accepting M, K or B shorthand; any relationship between the amount and Minimum or Multiple; an upper limit; showing the value in the BDT panel (M1-F08); the Blocking errors counter and Continue behaviour themselves (M1-F03).

**Assumptions**

- Zero is accepted for this field on the product owner's answer; the PRD rejects only negatives (SPEC assumption).

**References & Dependencies**

CC-1 to CC-7. PRD M1-F05 SF01, FR-026, FR-027, BR-016 and AC01, AC02 as amended (TS-064..067). Depends on M1-F03 (Termsheet screen, Blocking errors counter, Continue).

**Traceability:** SF M1-F05-SF01; FR FR-026, FR-027; AC M1-F05-AC01, M1-F05-AC02; BR BR-016; Lake rules BR-160, BR-351, VAL-95, VAL-96, VAL-105, ST-37.

## Story 2: Minimum and Multiple denominations validation

**User Story**

As a Deal User, I want Minimum and Multiple entered as whole thousands of at least 1000, so that the denominations are unambiguous and valid.

**Context**

Both fields are mandatory and are expressed in thousands (BR-017). Per the product owner, each must be at least 1000, so zero and values below 1000 are rejected; this is a stricter rule than the PRD. The same shorthand ban as the issuance amount applies: no `k`, `m` or `b` (BR-016, non-goal). Values are retained exactly as entered. Accepted examples are 100000, 1000 and 200000. The two fields validate independently of each other and of the issuance amount.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Minimum or Multiple field
**WHEN** the user enters a whole number of thousands of at least 1000, such as 1000, 100000 or 200000
**THEN** the value is accepted and retained exactly as entered
**AND** no error is shown.

_Scenario 2_
**GIVEN** the Minimum or Multiple field
**WHEN** the user enters a value of at least 1000 that is not a multiple of 1000, such as 1500, or a decimal such as 1000.5
**THEN** 'Value must be in thousands' is shown
**AND** the field is marked invalid
**AND** Continue is disabled.

_Scenario 3_
**GIVEN** the Minimum or Multiple field
**WHEN** the user enters 0 or a value below 1000, including one that is also not a multiple of 1000, such as 500
**THEN** 'Minimum value is 1000' is shown
**AND** the field is marked invalid
**AND** Continue is disabled.

_Scenario 4_
**GIVEN** the Minimum or Multiple field
**WHEN** the field is empty
**THEN** 'Amount is required' is shown
**AND** the field is marked invalid
**AND** Continue is disabled.

_Scenario 5_
**GIVEN** the Minimum or Multiple field
**WHEN** the user enters shorthand or words
**THEN** 'Amount must be numeric' is shown
**AND** the field is marked invalid
**AND** Continue is disabled.

_Scenario 6_
**GIVEN** the Minimum or Multiple field
**WHEN** the user enters a negative value
**THEN** 'Amount cannot be negative' is shown
**AND** the field is marked invalid
**AND** Continue is disabled.

_Scenario 7_
**GIVEN** one of Minimum and Multiple is invalid and the other is valid
**WHEN** the user views the Termsheet
**THEN** only the invalid field shows its error
**AND** Continue stays disabled until both are valid and no other blocking error remains.

_Scenario 8_
**GIVEN** a request carries a Minimum or Multiple that breaks these rules, sent without going through the screen
**WHEN** the server validates it
**THEN** the server returns the same message as the screen and rejects the value.

**Validations**

- Both fields are mandatory.
- Whole number of thousands, at least 1000.
- No shorthand, words or negatives.
- Retained as entered; never normalized.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Value of 1000 | Accepted (lower boundary) |
| Value of 0 | 'Minimum value is 1000' |
| Value of 500 (below 1000 and not a multiple of 1000) | 'Minimum value is 1000' takes precedence |
| Value of 1500 or 1000.5 | 'Value must be in thousands' |
| Shorthand such as `1k` or `1m` | 'Amount must be numeric' |

**Out of Scope**

Accepting k or m shorthand; any relationship between Minimum, Multiple and the issuance amount; any rule that Multiple divides Minimum or the reverse (none stated); the Blocking errors counter and Continue behaviour (M1-F03); BDT panel display (M1-F08).

**Assumptions**

None beyond the product owner's rule that each value is at least 1000.

**References & Dependencies**

CC-1 to CC-7. PRD M1-F05 SF02, FR-028, BR-016, BR-017 and AC03 as amended (TS-068..072). Depends on M1-F03.

**Traceability:** SF M1-F05-SF02; FR FR-028; AC M1-F05-AC03; BR BR-016, BR-017; Lake rules BR-351, BR-352, VAL-97, VAL-98, VAL-99, VAL-100, VAL-105, ST-37.

## Story 3: Reoffer Price as percentage of par

**User Story**

As a Deal User, I want to enter the Reoffer Price as a percentage of par, so that the price is captured in a clear and consistent form.

**Context**

The field indicates it is a percentage of par (BR-018). Values such as 98, 99 and 99.9 are accepted as entered. A value with a trailing percent sign is pending normalization and is reduced to the numeric value when Continue is pressed (M1-F08). Input that is not a decimal price (non-numeric text other than a trailing percent sign) shows 'Enter a decimal price as % of par' and the field is invalid. The PRD states no upper limit on the price.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Termsheet is open
**WHEN** the user looks at the Reoffer Price field
**THEN** the field indicates that the value is a percentage of par.

_Scenario 2_
**GIVEN** the Reoffer Price field
**WHEN** the user enters 98, 99 or 99.9
**THEN** the value is accepted and retained as entered
**AND** no error is shown.

_Scenario 3_
**GIVEN** the Reoffer Price field
**WHEN** the user enters a numeric value with a trailing percent sign
**THEN** no error is shown
**AND** the status is 'Pending Normalisation'
**AND** the field does not disable Continue.

_Scenario 4_
**GIVEN** a Reoffer Price with a trailing percent sign is pending normalization
**WHEN** the user presses Continue
**THEN** the percent sign is removed and the numeric value is kept
**AND** the status is 'Normalized'.

_Scenario 5_
**GIVEN** the Reoffer Price field
**WHEN** the field is empty
**THEN** 'Required field' is shown
**AND** the field is marked invalid
**AND** Continue is disabled.

_Scenario 6_
**GIVEN** the Reoffer Price field
**WHEN** the user enters non-decimal input, meaning non-numeric text such as words or symbols other than a trailing percent sign
**THEN** 'Enter a decimal price as % of par' is shown
**AND** the field is marked invalid
**AND** Continue is disabled.

_Scenario 7_
**GIVEN** a request carries a Reoffer Price that breaks these rules, sent without going through the screen
**WHEN** the server validates it
**THEN** the server returns the same result as the screen.

**Validations**

- Mandatory: empty shows 'Required field'.
- Decimal price as a percentage of par; trailing percent sign reduced to the number.
- No upper limit.

**Out of Scope**

An upper limit on the price; showing the normalized value in the BDT panel (M1-F08); the Blocking errors counter and Continue behaviour (M1-F03).

**References & Dependencies**

CC-1 to CC-7. PRD M1-F05 SF03, FR-029, BR-018 and AC04 (TS-073..076). Depends on M1-F03. The PRD's mention of normalizable values handled via the BDT panel belongs to M1-F08.

**Traceability:** SF M1-F05-SF03; FR FR-029; AC M1-F05-AC04; BR BR-018; Lake rules BR-353, BR-355, VAL-101, VAL-102, VAL-105, ST-35, ST-37.

## Story 4: Fixed Coupon Rate validation and normalization

**User Story**

As a Deal User, I want a percentage coupon converted to a decimal, so that the stored rate is consistent.

**Context**

The Fixed Coupon Rate is required. A plain number is accepted as entered with the note 'Numeric rate'. A percentage form is pending normalization and is rewritten to decimal (3.93% to 0.0393, 3.375% to 0.03375) with the note 'Coupon normalized to decimal' when Continue is pressed (M1-F08). Non-numeric input, including floating-rate terms, is rejected with 'Coupon rate must be numeric'. The non-numeric rejection is built as written in the workbook (source truncated; D-006). Floating coupon terms are not supported (TS-080).

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Fixed Coupon Rate field
**WHEN** the user enters 3.93 or 3.375
**THEN** the value is accepted as entered
**AND** the note 'Numeric rate' is shown.

_Scenario 2_
**GIVEN** the Fixed Coupon Rate field
**WHEN** the user enters 3.93% or 3.375%
**THEN** no error is shown
**AND** the status is 'Pending Normalisation'
**AND** the field does not disable Continue.

_Scenario 3_
**GIVEN** a Fixed Coupon Rate in percentage form is pending normalization
**WHEN** the user presses Continue
**THEN** the stored value is 0.0393 or 0.03375 respectively
**AND** the note 'Coupon normalized to decimal' is shown
**AND** the status is 'Normalized'.

_Scenario 4_
**GIVEN** the Fixed Coupon Rate field
**WHEN** the field is empty
**THEN** 'Required field' is shown
**AND** the field is marked invalid
**AND** Continue is disabled.

_Scenario 5_
**GIVEN** the Fixed Coupon Rate field
**WHEN** the user enters non-numeric input, including floating-rate terms
**THEN** 'Coupon rate must be numeric' is shown
**AND** the field is marked invalid
**AND** Continue is disabled.

_Scenario 6_
**GIVEN** a request carries a Fixed Coupon Rate that breaks these rules, sent without going through the screen
**WHEN** the server validates it
**THEN** the server returns the same message as the screen and rejects the value
**AND** the normalized decimal is decided by the server.

**Validations**

- Mandatory: empty shows 'Required field'.
- Numeric or percentage form only; percentage form is converted to decimal.
- Floating-rate terms are rejected.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| 3.93% | Pending until Continue, then stored as 0.0393; note 'Coupon normalized to decimal' |
| 3.375% | Pending until Continue, then stored as 0.03375; note 'Coupon normalized to decimal' |
| Floating coupon terms | 'Coupon rate must be numeric' |

**Out of Scope**

Floating coupon terms support; showing the normalized rate in the BDT panel (M1-F08); the Blocking errors counter and Continue behaviour (M1-F03).

**References & Dependencies**

CC-1 to CC-7. PRD M1-F05 SF04, FR-030, BR-018 and AC05 as amended (TS-077..080). Depends on M1-F03.

**Traceability:** SF M1-F05-SF04; FR FR-030; AC M1-F05-AC05; BR BR-018; Lake rules BR-355, VAL-103, VAL-104, VAL-105, ST-36, ST-37.

## Story 5: Currency choice limited to EUR and USD

**User Story**

As a Deal User, I want to choose only a supported currency, so that the tranche is never set in an unsupported currency.

**Context**

The Currency field offers exactly EUR and USD, with EUR as the default, as in the baseline. Making Currency mandatory and removing the EUR default were not adopted (D-008), so the field always has a value.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a new Termsheet is opened
**WHEN** the user views the Currency field
**THEN** it shows EUR as the selected value
**AND** the only choices offered are EUR and USD.

_Scenario 2_
**GIVEN** the Currency field
**WHEN** the user selects USD
**THEN** USD is retained.

_Scenario 3_
**GIVEN** a request carries a currency other than EUR or USD, sent without going through the screen
**WHEN** the server validates it
**THEN** the server rejects the value
**AND** nothing is changed.

**Out of Scope**

Making Currency mandatory; removing the EUR default; additional currencies; currency conversion.

**Assumptions**

- EUR remains the default currency (inferred from D-008, SPEC assumption).

**References & Dependencies**

CC-1, CC-2, CC-4, CC-5, CC-6. PRD M1-F05 BR-019 (V2 Implemented, D-008). Depends on M1-F03.

**Traceability:** BR BR-019; Lake rules BR-354.
