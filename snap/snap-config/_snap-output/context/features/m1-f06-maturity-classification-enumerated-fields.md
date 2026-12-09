---
type: Feature
title: "Maturity, classification & enumerated fields"
slug: m1-f06-maturity-classification-enumerated-fields
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M1-F06
release: M1
origin: snapct-intake
owner: needs-confirmation
---

# Maturity, classification & enumerated fields

## 1. Purpose and scope

The Termsheet step (M1-MOD-02) limits date and classification inputs to permitted values. The Deal User cannot create a bond with a past or too-near maturity, and picks classification values from fixed lists. The feature depends on M1-F03 (Termsheet workspace, Blocking errors counter, step gating).

**In scope**
- Maturity Date (M1-F06-SF01).
- Offering Type and Governing Law (SF02).
- Product Type, shown in Instrument & issuer (SF03).
- Use of Proceeds, nine categories (SF04).
- Day Count Convention and Coupon Frequency enumerations (SF05).
- Server-side validation of every enumeration.

**Out of scope**
- Free-text use of proceeds.
- Additional product types such as SSA and ABS (05 pack, not baselined, D-025).
- Currency, Listing Venue, Central Registrar, B&D Agent and Correlation Id behaviour beyond BR-381.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Enter Maturity Date. Select Offering Type, Product Type, Use of Proceeds, Day Count Convention and Coupon Frequency. Read Governing Law (read-only). |
| The system | Validates dates and enumerations on the server. Updates the Blocking errors counter. |

## 3. Feature journeys

#### UJ-79: Enter the maturity date
scope: feature
feature: m1-f06-maturity-classification-enumerated-fields

**Actor:** Deal User · **Goal:** Record a valid Maturity Date so that no past-dated bond is created (M1-F06-US01).

1. The Deal User opens Maturity Date on the Termsheet step.
2. The Deal User enters a date at least 1 year after the Trade Date.
3. The system accepts the date and shows no error.

**Alternate paths**
- At step 2: the Deal User leaves the field empty → 'Required field' shows.

**Error paths**
- At step 2: the date is earlier than Trade Date plus one calendar year → 'Maturity date must be at least 1 year after the trade date' shows, the field is invalid and Continue is disabled. The Deal User corrects the date, the error clears and Blocking errors decreases by 1.

```mermaid
flowchart LR
  A[Open Maturity Date] --> B[Enter date] --> C{At least 1 year after Trade Date?}
  C -- yes --> D[Accepted]
  C -- no --> E[Error, Continue disabled] --> B
```

#### UJ-80: Select classification and enumerated values
scope: feature
feature: m1-f06-maturity-classification-enumerated-fields

**Actor:** Deal User · **Goal:** Set classification fields from fixed dropdowns so that values are standardized (M1-F06-US02).

1. The Deal User opens a dropdown (Offering Type, Product Type, Use of Proceeds, Day Count Convention or Coupon Frequency).
2. The system offers only the permitted options.
3. The Deal User selects an option.
4. The system keeps the selection after navigation to another section, after Continue and in the drafted deal.

**Alternate paths**
- At step 3: the Deal User replaces the selection with another permitted option → the new option is kept.
- At step 1: Offering Type or Use of Proceeds is left empty → no error, and no Blocking errors contribution.

**Error paths**
- At step 3: Product Type is left empty → 'Required field' shows, the field is invalid and Continue is disabled. Selecting an option releases the error and lowers Blocking errors.
- At step 3: a value outside the lists reaches the server → the server rejects it (SC-335).

```mermaid
flowchart LR
  A[Open dropdown] --> B[Permitted options only] --> C[Select] --> D[Retained in deal]
```

## 4. Functional requirements

#### FR-711: Validate Maturity Date
The Deal User can enter a Maturity Date that must be at least 1 year after the Trade Date. Realizes UJ-79. Planner ref FR-031 (M1-F06-SF01).

**Consequences (testable):**
- Empty Maturity Date shows 'Required field'.
- A date on or after Trade Date plus one calendar year is accepted.
- An earlier date shows 'Maturity date must be at least 1 year after the trade date', the field is invalid and Continue is disabled.
- Correcting an invalid date reduces Blocking errors by 1.

Rules: BR-376, VAL-121, VAL-122, BR-382, BR-383, BR-160

#### FR-712: Select Offering Type and read Governing Law
The Deal User can select Offering Type from Domestic and Regulation S, and sees Governing Law as German law only. Realizes UJ-80. Planner ref FR-032 (M1-F06-SF02).

**Consequences (testable):**
- The Offering Type list has exactly Domestic and Regulation S.
- Governing Law offers exactly German law and is read-only.
- A permitted option is selectable and raises no error.
- The selection is kept after navigating to another section and back.
- Offering Type does not block: it is non-mandatory (TS-091).
- Withdrawn values are not offered (TS-092).

Rules: BR-377, BR-380, BR-381, BR-382, BR-383, VAL-124, BR-160

#### FR-713: Select Product Type
The Deal User can select a mandatory Product Type in Instrument & issuer. Realizes UJ-80. Planner ref FR-033 (M1-F06-SF03).

**Consequences (testable):**
- The Product Type field is shown with an asterisk.
- The list has exactly Corporate Bonds, Structured Notes and Syndicated Loan.
- Empty Product Type shows 'Required field', the field is invalid and Continue is disabled.
- Each option is selectable, kept across section navigation, and replaceable.
- Selecting an option releases the blocking error and lowers Blocking errors.
- The selection is carried into the drafted deal.

Rules: BR-378, VAL-123, VAL-124, BR-382, BR-383, BR-160

#### FR-714: Select Use of Proceeds
The Deal User can select an optional Use of Proceeds from nine categories. Realizes UJ-80. Planner ref FR-034 (M1-F06-SF04).

**Consequences (testable):**
- The list has exactly the nine categories in BR-379, shown as written (underscored), and no other option.
- Energy_Efficiency is selected by default.
- Each category is selectable, kept across section navigation and after Continue, and replaceable.
- The selection is carried into the drafted deal.
- Empty Use of Proceeds raises no error and does not count in Blocking errors.
- Free text cannot be entered.

Rules: BR-379, BR-382, BR-383, VAL-124, BR-160

**Out of Scope:** free-text use of proceeds statement.

#### FR-715: Select Day Count Convention and Coupon Frequency
The Deal User can select Day Count Convention and Coupon Frequency from fixed lists, and each always has a value. Realizes UJ-80. Planner ref FR-035 (M1-F06-SF05).

**Consequences (testable):**
- Day Count Convention offers 30/360 method, 30/365 method, Act/Act ICMA method, Actual/360 method, Actual/365 method and Actual/Actual method.
- Day Count Convention defaults to 30/360 method.
- Coupon Frequency offers Annually, Semi-Annually, Quarterly, Monthly, Bi-Weekly, Weekly and Daily.
- Coupon Frequency defaults to Annually.
- The server rejects any value outside the lists.

Rules: BR-384, VAL-124, BR-382, BR-160

## 5. Business rules this feature owns

- BR-376 Maturity Date must be at least 1 year after the Trade Date (planner BR-020).
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-377 Offering Type options are only Domestic and Regulation S. Governing Law is only German law and is read-only (planner BR-021).
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-378 Product Type has exactly three options: Corporate Bonds, Structured Notes, Syndicated Loan (planner BR-022).
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-379 Use of Proceeds categories are Renewable_Energy, Energy_Efficiency, Pollution_Prevention_Control, Sustainable_Water_Wastewater, Clean_Transportation, Green_Buildings, Sustainable_Land_Use_Biodiversity, Climate_Change_Adaptation and Circular_Economy. Energy_Efficiency is the default (planner BR-023).
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-380 The Governing Law position change (CR-05) and a Germany-only Listing Venue (CR-03, CR-04) are not adopted. All venues are offered (D-009, planner BR-024).
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-381 Currency is EUR and USD only. Listing Venue offers all venues. Central Registrar, B&D Agent and Correlation Id stay as in the workbooks. Change requests CR-01..CR-09, CR-13..CR-16, CR-O1 and CR-R1 are not adopted.
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#102-decision-log-product-owner-answers-2026-12-09
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-382 A selected value is kept after navigation to another section and after Continue, can be replaced, and is carried into the drafted deal.
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-383 Maturity Date and Product Type are mandatory and count in Blocking errors. Offering Type and Use of Proceeds are optional and do not count.
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-384 Day Count Convention and Coupon Frequency always have a value. The defaults are 30/360 method and Annually.
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-SF05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-121 Empty Maturity Date is rejected with 'Required field'.
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-122 A Maturity Date earlier than Trade Date plus one calendar year is rejected with 'Maturity date must be at least 1 year after the trade date'. A date on or after it is accepted.
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-123 Empty Product Type is rejected with 'Required field'.
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-124 The server rejects any offeringType, governingLaw, productType, useOfProceeds, dayCountConvention or couponFrequency value outside its list.
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-SF05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-326 When Maturity Date is empty → 'Required field' shows, the field is invalid and Continue is disabled.
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-327 When a date at least 1 year after the Trade Date is entered → it is accepted.
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-328 When an earlier date is entered, then corrected → the error message shows, the field is invalid and Continue is disabled; after correction the error clears and Blocking errors decreases by 1.
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-329 When Offering Type is opened → exactly Domestic and Regulation S are offered and Governing Law shows exactly German law. A permitted option is selectable, raises no error and is kept after navigating away and back. Offering Type does not block.
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-330 When Product Type is empty → 'Required field' shows, the field is invalid and Continue is disabled.
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-331 When a Product Type option is selected → the blocking error is released, Blocking errors decreases, the selection is kept, can be replaced, and is carried into the drafted deal.
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-332 When Use of Proceeds is opened → exactly the nine categories are offered, Energy_Efficiency is selected by default, and free text cannot be entered.
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-333 When a Use of Proceeds category is selected, or the field is empty → the selection is kept across navigation and after Continue, can be replaced, and is carried into the drafted deal; an empty field raises no error and does not count in Blocking errors.
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

None recorded.

## 9. Exceptions and error handling

- SC-334 When a withdrawn option value is looked for in a dropdown → it is not offered (TS-092).
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-335 When a value outside an enumeration list reaches the server → the server rejects it.
  feature: m1-f06-maturity-classification-enumerated-fields
  source: plan:02-master-prd/Master_PRD.md#M1-F06-SF05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F03 for the Termsheet workspace, the Trade Date and the Blocking errors counter.
- Maturity Date is validated against the Trade Date, not against today's date (product owner).
- AC02 is baselined as written in the final workbook (D-006): the source wording is garbled and the Governing Law element is not covered by scenarios.
- Data fields: maturityDate, offeringType, governingLaw, productType, useOfProceeds, dayCountConvention, couponFrequency.
- Day Count Convention and Coupon Frequency have no workbook acceptance criterion; they come from Discussions V2 (Implemented).

**Open questions**
- None.

**Decisions**
- Resolved Q-144: Maturity Date must be at least 1 year after the Trade Date, not merely after the current date (product owner, via spec-m1-f06-maturity-classification-enums).
  feature: m1-f06-maturity-classification-enumerated-fields

## Retired

None.
