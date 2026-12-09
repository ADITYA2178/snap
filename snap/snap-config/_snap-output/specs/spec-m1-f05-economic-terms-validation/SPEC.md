---
id: SPEC-m1-f05-economic-terms-validation
companions:
  - ../../context/features/m1-f05-economic-terms-validation.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m1-f05-economic-terms-validation
refs: [M1-F05-SF01, M1-F05-SF02, M1-F05-SF03, M1-F05-SF04]
covers: [FR-026, FR-027, FR-028, FR-029, FR-030]
acceptance: [M1-F05-AC01, M1-F05-AC02, M1-F05-AC03, M1-F05-AC04, M1-F05-AC05]
planner_rules: [BR-016, BR-017, BR-018, BR-019]
epic: FIBB-99166
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99166
order: 5
depends_on_specs:
  - spec-m1-f03-termsheet-workspace-and-gating
rules_touched: [BR-160, BR-351, BR-352, BR-353, BR-354, BR-355, VAL-95, VAL-96, VAL-97, VAL-98, VAL-99, VAL-100, VAL-101, VAL-102, VAL-103, VAL-104, VAL-105, ST-35, ST-36, ST-37]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M1-F05 Economic terms validation

## Why

A mandate to meet. The economic terms of the tranche (issuance amount, denominations, price and coupon) feed the contract configuration and the on-chain steps, so they must be captured in unambiguous formats. Shorthand such as `5m` or `0.5bn` is rejected, so no one has to guess a magnitude, and a percentage coupon is stored as a decimal so the stored rate is consistent. M1 is baselined from the finalized M1 workbook (D-006), with the product owner's rules noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The Deal User can enter the Expected Tranche Issuance Amount as a whole amount in digits and is told at once when it is not valid.
  - **success:** A whole amount in digits, including zero, is retained exactly as entered. Shorthand (`5m`, `5mm`, `5000k`, `0.5b`, `0.5bn`), words, thousands separators or a currency prefix show 'Amount must be numeric'. Empty shows 'Amount is required'. A negative value shows 'Amount cannot be negative'. In every error case the field is invalid and Continue is disabled (AC01, AC02).

- **CAP-2**
  - **intent:** The Deal User can enter Minimum and Multiple denominations in thousands and is told at once when they are not valid.
  - **success:** Both fields are mandatory. A whole number of thousands of at least 1000 is accepted and retained. A value that is not a whole number of thousands shows 'Value must be in thousands'. A value below 1000, including zero, shows 'Minimum value is 1000'. Empty shows 'Amount is required', shorthand or words show 'Amount must be numeric', a negative shows 'Amount cannot be negative'. Continue stays disabled while either is invalid (AC03).

- **CAP-3**
  - **intent:** The Deal User can enter the Reoffer Price as a percentage of par.
  - **success:** The field indicates it is a percentage of par. 98, 99 and 99.9 are accepted as entered. A value with a trailing percent sign shows status 'Pending Normalisation' without blocking Continue, and is reduced to the numeric value when Continue is pressed (M1-F08). Empty shows 'Required field'. Non-decimal input shows 'Enter a decimal price as % of par' and the field is invalid. Continue is disabled while the field is invalid (AC04).

- **CAP-4**
  - **intent:** The Deal User can enter the Fixed Coupon Rate as a number or a percentage and gets a consistent decimal rate stored.
  - **success:** Empty shows 'Required field'. 3.93 and 3.375 are accepted with the note 'Numeric rate'. 3.93% and 3.375% show status 'Pending Normalisation' without blocking Continue, and are rewritten to 0.0393 and 0.03375 with the note 'Coupon normalized to decimal' when Continue is pressed (M1-F08). Non-numeric input, including floating-rate terms, shows 'Coupon rate must be numeric' and keeps Continue disabled (AC05).

- **CAP-5**
  - **intent:** The Deal User can choose only a supported currency.
  - **success:** The Currency field offers exactly EUR and USD, with EUR as the default as in the baseline (PRD BR-019, D-008).

## Constraints

- Validation of every field runs on the server; client-side validators are only a convenience (Scope D-04). One Deal User, no roles (D-003).
- Amount fields (Expected Tranche Issuance Amount, Minimum, Multiple) are never normalized and never accept M, K or B shorthand (PRD BR-016). Minimum and Multiple are expressed in thousands (PRD BR-017).
- Product owner rules that go beyond the PRD: Minimum and Multiple must each be at least 1000; zero is accepted for the Expected Tranche Issuance Amount only.
- Message strings are exact and tests assert them verbatim: 'Amount is required', 'Amount cannot be negative', 'Amount must be numeric', 'Value must be in thousands', 'Minimum value is 1000', 'Required field', 'Enter a decimal price as % of par', 'Numeric rate', 'Coupon normalized to decimal', 'Coupon rate must be numeric'.
- Where the workbook, the UI deck and the older QA pack differ, the workbook wins. Garbled or truncated source, such as the non-numeric coupon rejection, is built as written (D-005..D-007). Making Currency mandatory and removing the EUR default were not adopted (D-008).
- The Blocking errors counter and Continue state are those of M1-F03; this spec only adds the errors that feed them.

## Non-goals

- Floating coupon terms: rejected by the fixed-rate field (TS-080), not supported.
- Minimum and Multiple shorthand (`k`, `m`): not accepted.
- Showing normalized values in the BDT panel: M1-F08.
- Other Termsheet fields: M1-F03, M1-F04, M1-F06, M1-F07. Termsheet gating: M1-F03.
- Any relationship between the issuance amount and Minimum or Multiple, and any upper limit on the Reoffer Price: the PRD states none.

## Success signal

- Scenarios TS-064..080 pass on the dev environment, with boundary tests for each shorthand and malformed pattern and for the 1000 minimum: a tester enters valid and invalid economic terms and sees the exact messages, normalized coupon values and the correct Continue state. No baseline or target measure is stated.

## Assumptions

- EUR remains the default currency (inferred from D-008: removing the EUR default was not adopted, so the baseline stands).
- Zero is accepted for the Expected Tranche Issuance Amount on the product owner's answer; the PRD rejects only negatives.

## Open Questions

- Business impact and success measure for economic terms validation: TBD, deferred by the owner (D-037).
