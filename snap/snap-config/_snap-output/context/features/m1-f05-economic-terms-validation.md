---
type: Feature
title: "Economic terms validation"
slug: m1-f05-economic-terms-validation
status: proposed
source_commit: none
timestamp: 2026-12-09
owner: needs-confirmation
ref: M1-F05
release: M1
origin: snapct-intake
---

# Economic terms validation

## 1. Purpose and scope

Captures issuance amount, denominations, price and coupon in unambiguous formats. It sits in module M1-MOD-02 Termsheet, depends on M1-F03, and serves the Deal User. Validation runs on the server (BR-160).

**In scope**
- Expected Tranche Issuance Amount: whole digits (M1-F05-SF01).
- Minimum and Multiple in thousands (M1-F05-SF02).
- Reoffer Price as % of par (M1-F05-SF03).
- Fixed Coupon Rate, numeric or percentage normalized to decimal (M1-F05-SF04).
- Currency limited to EUR and USD.

**Out of scope**
- Floating coupon terms: rejected by the Fixed Coupon Rate field (TS-080).
- Minimum and Multiple shorthand k or m: not accepted.
- The BDT validation and normalization panel (M1-F08).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Enters the economic terms and corrects invalid values. Continue is available when every field is valid. |

## 3. Feature journeys

#### UJ-68: Enter valid economic terms
scope: feature
feature: m1-f05-economic-terms-validation

**Actor:** Deal User · **Goal:** Record amount, denominations, price and coupon, and continue.

1. The Deal User enters Expected Tranche Issuance Amount, Minimum, Multiple, Reoffer Price and Fixed Coupon Rate.
2. The system accepts each valid value and keeps Continue enabled.
3. The Deal User presses Continue.
4. The system normalizes any percent-sign Reoffer Price and Fixed Coupon Rate and retains the terms.

**Alternate paths**
- At step 1: Reoffer Price or Fixed Coupon Rate has a percent sign → status 'Pending Normalisation' shows and Continue stays enabled.

**Error paths**
- At step 1: a value is invalid → see UJ-69.

```mermaid
flowchart LR
  A[Enter terms] --> B[All valid] --> C[Continue] --> D[Normalize and retain]
```

#### UJ-69: Correct an invalid economic term
scope: feature
feature: m1-f05-economic-terms-validation

**Actor:** Deal User · **Goal:** Fix a rejected value so Continue is enabled.

1. The Deal User enters an invalid value, for example 5m as the amount.
2. The system shows the field message, marks the field invalid and disables Continue.
3. The Deal User replaces the value with a valid one.
4. The system clears the message and enables Continue when every field is valid.

**Alternate paths**
- At step 1: several fields are invalid → Continue stays disabled until all are valid.

**Error paths**
- At step 1: Fixed Coupon Rate holds floating coupon terms → 'Coupon rate must be numeric' shows and Continue stays disabled.

```mermaid
flowchart LR
  A[Invalid value] --> B[Message and Continue disabled] --> C[Correct value] --> D[Continue enabled]
```

## 4. Functional requirements

#### FR-673: Expected Tranche Issuance Amount
The Deal User can enter Expected Tranche Issuance Amount as a whole amount in digits (for example 500000000, 750000000, 400000000, 5000000). It is retained as entered, and zero is accepted. Realizes UJ-68, UJ-69. Covers M1-F05-SF01, M1-F05-AC01, M1-F05-AC02. Planner FR-026, FR-027.

**Consequences (testable):**
- 500000000 is retained as entered.
- Zero is accepted.
- 5m, 5mm, 5000k, 0.5b and 0.5bn show 'Amount must be numeric'; the field is invalid and Continue is disabled.
- Empty shows 'Amount is required'; negative shows 'Amount cannot be negative'; words, thousands separators or a currency prefix show 'Amount must be numeric'.

Rules: BR-351, VAL-95, VAL-96, BR-160

#### FR-674: Minimum and Multiple in thousands
The Deal User can enter Minimum and Multiple, both mandatory, in thousands, each at least 1000. Realizes UJ-68, UJ-69. Covers M1-F05-SF02, M1-F05-AC03. Planner FR-028.

**Consequences (testable):**
- 100000, 1000 and 200000 are accepted and retained.
- 1000.5 shows 'Value must be in thousands'.
- A value below 1000, including zero, shows 'Minimum value is 1000'.
- Empty shows 'Amount is required'; shorthand or words show 'Amount must be numeric'; negative shows 'Amount cannot be negative'.
- Continue stays disabled while any of these is invalid.

Rules: BR-351, BR-352, VAL-97, VAL-98, VAL-99, VAL-100, VAL-105

#### FR-675: Reoffer Price as % of par
The Deal User can enter Reoffer Price as a percentage of par, and the field indicates so. Realizes UJ-68, UJ-69. Covers M1-F05-SF03, M1-F05-AC04. Planner FR-029.

**Consequences (testable):**
- 98, 99 and 99.9 are accepted as entered.
- A trailing percent sign shows 'Pending Normalisation', does not block Continue, and is reduced to the numeric value when Continue is pressed.
- Empty shows 'Required field'.
- Non-decimal input shows 'Enter a decimal price as % of par'; the field is invalid and Continue is disabled.

Rules: BR-353, BR-355, VAL-101, VAL-102

#### FR-676: Fixed Coupon Rate
The Deal User can enter Fixed Coupon Rate, which is required, as a numeric rate or in percentage form. Realizes UJ-68, UJ-69. Covers M1-F05-SF04, M1-F05-AC05. Planner FR-030.

**Consequences (testable):**
- Empty shows 'Required field'.
- 3.93 and 3.375 are accepted with note 'Numeric rate'.
- 3.93% and 3.375% show 'Pending Normalisation', do not block Continue, and become 0.0393 and 0.03375 with note 'Coupon normalized to decimal' when Continue is pressed.
- Non-numeric input shows 'Coupon rate must be numeric' and Continue stays disabled.

Rules: BR-355, VAL-103, VAL-104

**Out of Scope:** Floating coupon terms.

#### FR-677: Continue gating
The Deal User can press Continue only when every economic-terms field is valid. Realizes UJ-68, UJ-69. Covers M1-F05-AC01 to M1-F05-AC05.

**Consequences (testable):**
- Continue is disabled while any of the five fields is invalid.
- Continue is enabled when all are valid, including fields in 'Pending Normalisation'.

Rules: VAL-105, BR-355

#### FR-678: Currency EUR and USD
The Deal User can choose a currency from EUR and USD only. Realizes UJ-68. Covers planner BR-019.

**Consequences (testable):**
- EUR and USD are offered; no other currency is accepted.

Rules: BR-354

## 5. Business rules this feature owns

- BR-351 Amount fields (Expected Tranche Issuance Amount, Minimum, Multiple) are never normalized. No M, K or B shorthand is accepted. (planner BR-016)
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- BR-352 Minimum and Multiple are expressed in thousands, and each must be at least 1000. (planner BR-017)
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- BR-353 Reoffer Price is a percentage of par, and the field says so. (planner BR-018)
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- BR-354 Currency supports EUR and USD only. 'Currency mandatory' and 'EUR default removed' (CR-01, CR-02) are not adopted. (planner BR-019, D-008)
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- BR-355 A Reoffer Price or Fixed Coupon Rate entered with a percent sign shows status 'Pending Normalisation' and does not block Continue. It is normalized when Continue is pressed: Reoffer Price to its numeric value, Fixed Coupon Rate to decimal.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-95 An Expected Tranche Issuance Amount in shorthand (5m, 5mm, 5000k, 0.5b, 0.5bn) or with a decimal part is rejected with 'Amount must be numeric'. The field is invalid and Continue is disabled.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- VAL-96 An empty Expected Tranche Issuance Amount shows 'Amount is required'. A negative one shows 'Amount cannot be negative'. Words, thousands separators or a currency prefix show 'Amount must be numeric'. Continue is disabled in every case.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- VAL-97 Minimum and Multiple are both mandatory. An empty value shows 'Amount is required'.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- VAL-98 A Minimum or Multiple that is not a whole number of thousands (for example 1000.5) is rejected with 'Value must be in thousands'. The field is invalid.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- VAL-99 A Minimum or Multiple below 1000, including zero, is rejected with 'Minimum value is 1000'. This message takes precedence over 'Value must be in thousands' for values below 1000.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- VAL-100 A Minimum or Multiple in shorthand or words shows 'Amount must be numeric'. A negative one shows 'Amount cannot be negative'.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- VAL-101 An empty Reoffer Price shows 'Required field'.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- VAL-102 Non-decimal Reoffer Price input (non-numeric text other than a trailing %) shows 'Enter a decimal price as % of par'. The field is invalid and Continue is disabled.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- VAL-103 An empty Fixed Coupon Rate shows 'Required field'.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- VAL-104 Non-numeric Fixed Coupon Rate input shows 'Coupon rate must be numeric' and keeps Continue disabled.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- VAL-105 Continue stays disabled while any economic-terms field is invalid.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-272 When a whole amount in digits is entered as Expected Tranche Issuance Amount (for example 500000000) → it is retained as entered with no normalization.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-273 When Expected Tranche Issuance Amount is zero → it is accepted.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-274 When Minimum or Multiple is a whole number of thousands of at least 1000 (for example 100000, 1000, 200000) → it is accepted and retained.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-275 When Minimum or Multiple is 1000.5 → 'Value must be in thousands' shows and the field is invalid.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-276 When Minimum or Multiple is 0 → 'Minimum value is 1000' shows.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-277 When Reoffer Price is 98, 99 or 99.9 → it is accepted as entered and the field indicates % of par.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-278 When Reoffer Price has a trailing percent sign → status 'Pending Normalisation' shows, Continue is not blocked, and the value is reduced to its numeric value when Continue is pressed.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-279 When Fixed Coupon Rate is 3.93 or 3.375 → it is accepted with note 'Numeric rate'.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-280 When Fixed Coupon Rate is 3.93% or 3.375% → status 'Pending Normalisation' shows, Continue is not blocked, and on Continue the value becomes 0.0393 or 0.03375 with note 'Coupon normalized to decimal'.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-35 Reoffer Price field: Entered → Pending Normalisation when a trailing percent sign is typed; → numeric value when Continue is pressed.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- ST-36 Fixed Coupon Rate field: Entered → Pending Normalisation when percentage form is typed; → decimal value when Continue is pressed.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- ST-37 Continue: Enabled → Disabled when any economic-terms field becomes invalid; Disabled → Enabled when all are valid.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> Entered
  Entered --> PendingNormalisation: percent sign typed
  PendingNormalisation --> Normalized: Continue pressed
  Entered --> Invalid: invalid value
  Invalid --> Entered: corrected
```

## 9. Exceptions and error handling

- SC-281 When the amount is 5m, 5mm, 5000k, 0.5b or 0.5bn → 'Amount must be numeric' shows, the field is invalid and Continue is disabled.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-282 When the amount is empty, negative, words, comma-separated or has a currency prefix → the message in VAL-96 shows, the field is invalid and Continue is disabled.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-283 When Reoffer Price is non-decimal text → 'Enter a decimal price as % of par' shows, the field is invalid and Continue is disabled.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-284 When Fixed Coupon Rate holds floating coupon terms or other non-numeric input (TS-080) → it is rejected with 'Coupon rate must be numeric' and Continue stays disabled.
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F03 (Termsheet workspace, auto-generated values and step gating).
- M1-F08 (BDT validation and normalization panel) depends on this feature and handles normalizable values.
- Module: M1-MOD-02 Termsheet. Data fields: expectedTrancheIssuanceAmount, minimum, multiple, reofferPrice, fixedCouponRate, currency.
- Server-side validation applies (BR-160; Scope D-04).

**Open questions**
- Q-128  [NEEDS HUMAN INPUT] The planner marks the Fixed Coupon Rate rejection behaviour for non-numeric or floating input as 'source truncated', baselined as written in the final workbook (D-006). Only the message 'Coupon rate must be numeric' (M1-F05-AC05) is given. What are the exact rejection rules?
  feature: m1-f05-economic-terms-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F05-SF04



**Decisions**
- Resolved Q-129: The Master PRD wording stands, with a minimum of 1000 for Minimum and Multiple, non-decimal Reoffer Price rejected as invalid, and a Pending Normalisation status for percent-signed values (product owner, via spec-m1-f05-economic-terms-validation).
  feature: m1-f05-economic-terms-validation
- Resolved Q-130: A whole number of thousands means a multiple of 1000, so decimals such as 1000.5 are rejected with Value must be in thousands (product owner, via spec-m1-f05-economic-terms-validation).
  feature: m1-f05-economic-terms-validation
