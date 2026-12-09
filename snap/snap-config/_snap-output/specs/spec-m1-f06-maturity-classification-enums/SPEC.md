---
id: SPEC-m1-f06-maturity-classification-enums
companions:
  - ../../context/features/m1-f06-maturity-classification-enumerated-fields.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m1-f06-maturity-classification-enumerated-fields
refs: [M1-F06-SF01, M1-F06-SF02, M1-F06-SF03, M1-F06-SF04, M1-F06-SF05]
covers: [FR-031, FR-032, FR-033, FR-034, FR-035]
acceptance: [M1-F06-AC01, M1-F06-AC02, M1-F06-AC03, M1-F06-AC04]
planner_rules: [BR-020, BR-021, BR-022, BR-023, BR-024]
epic: FIBB-99166
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99166
order: 6
depends_on_specs:
  - spec-m1-f03-termsheet-workspace-and-gating
rules_touched: [BR-160, BR-376, BR-377, BR-378, BR-379, BR-380, BR-382, BR-383, BR-384, VAL-121, VAL-122, VAL-123, VAL-124]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M1-F06 Maturity, classification and enumerated fields

## Why

A mandate to meet. Date and classification inputs on the Termsheet must be limited to permitted values, so that a bond cannot be created with a maturity too close to its trade date or with a classification the later steps do not understand. Fixed dropdowns standardize the values the contract configuration relies on. M1 is baselined from the finalized M1 workbook (D-006), with the product owner's rules noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The Deal User can enter a Maturity Date and is stopped when it is too close to the Trade Date.
  - **success:** Maturity Date is mandatory; empty shows 'Required field'. A date at least 1 year after the Trade Date is accepted. An earlier date shows 'Maturity date must be at least 1 year after the trade date', the field is invalid and Continue is disabled. Correcting the date clears the error and lowers Blocking errors by 1 (AC01, as amended).

- **CAP-2**
  - **intent:** The Deal User can choose an Offering Type from permitted values and sees Governing Law fixed.
  - **success:** Offering Type offers exactly Domestic and Regulation S, is not mandatory, and a chosen option raises no error and is retained after navigating away and back. Withdrawn values are not offered. Governing Law shows exactly German law and is read-only (AC02).

- **CAP-3**
  - **intent:** The Deal User must classify the instrument by Product Type.
  - **success:** Product Type is shown in Instrument & issuer, is mandatory, and offers exactly Corporate Bonds, Structured Notes and Syndicated Loan. Empty shows 'Required field', the field is invalid and Continue is disabled. Each option is selectable, retained, replaceable, and selecting one releases the blocking error and lowers Blocking errors. The selection is carried into the drafted deal (AC03).

- **CAP-4**
  - **intent:** The Deal User can state the use of proceeds from a fixed list of categories.
  - **success:** Exactly nine categories are offered and no other option: Renewable_Energy, Energy_Efficiency, Pollution_Prevention_Control, Sustainable_Water_Wastewater, Clean_Transportation, Green_Buildings, Sustainable_Land_Use_Biodiversity, Climate_Change_Adaptation, Circular_Economy, shown as written. Energy_Efficiency is selected by default. Each is selectable, retained across navigation and after Continue, replaceable and carried into the drafted deal. The field adds nothing to Blocking errors, and free text cannot be entered (AC04).

- **CAP-5**
  - **intent:** The Deal User gets a valid Day Count Convention and Coupon Frequency without typing them.
  - **success:** Day Count Convention offers exactly 30/360 method, 30/365 method, Act/Act ICMA method, Actual/360 method, Actual/365 method and Actual/Actual method, with 30/360 method as the default. Coupon Frequency offers exactly Annually, Semi-Annually, Quarterly, Monthly, Bi-Weekly, Weekly and Daily, with Annually as the default. The server rejects any value outside these lists.

## Constraints

- The server validates every enumeration and rejects a value outside the stated lists (Scope D-04). One Deal User, no roles (D-003).
- The lists are exact and closed: Offering Type has 2 options, Product Type 3, Use of Proceeds 9, Day Count Convention 6, Coupon Frequency 7. No additional product types are offered (D-025).
- Product owner rule that replaces the PRD: Maturity Date must be at least 1 year after the Trade Date, not merely after the current date (replacing FR-031, BR-020 and AC01).
- Governing Law is German law only and read-only. A Germany-only Listing Venue and a change of Governing Law position were not adopted (PRD BR-024, D-009).
- Message strings are exact and tests assert them verbatim: 'Required field' and 'Maturity date must be at least 1 year after the trade date'.
- A deal with Status SIGNED opens with every Termsheet field non-editable (from M1-F02).
- The Blocking errors counter and Continue state are those of M1-F03; this spec only adds the errors that feed them.

## Non-goals

- Free-text use of proceeds, and additional product types such as SSA and ABS: not baselined (D-025).
- A Germany-only Listing Venue, and moving the Governing Law field: not adopted (D-009).
- Showing these values in the BDT panel: M1-F08. The DLT / Tokenised Issuance section: M1-F07.
- Other Termsheet fields: M1-F03..F05. Termsheet gating: M1-F03.

## Success signal

- Scenarios TS-085..099 and TS-113..118 pass on the dev environment, adjusted for the 1-year Maturity Date rule: a tester sees each dropdown offer exactly its list, the defaults, the retained selections and the carried-over values, and the server rejects any out-of-list value. No baseline or target measure is stated.

## Assumptions

- "At least 1 year" is inclusive: a Maturity Date on or after the Trade Date plus one calendar year is accepted. The Trade Date is the one defined in M1-F03.
- Offering Type has no default and stays non-mandatory; the PRD is silent on a default.

## Open Questions

- Business impact and success measure for these fields: TBD, deferred by the owner (D-037).
