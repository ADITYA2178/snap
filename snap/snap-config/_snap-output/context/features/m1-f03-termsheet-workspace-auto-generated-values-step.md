---
type: Feature
title: "Termsheet workspace, auto-generated values & step gating"
slug: m1-f03-termsheet-workspace-auto-generated-values-step
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M1-F03
release: M1
origin: snapct-intake
owner: needs-confirmation
---

# Termsheet workspace, auto-generated values & step gating

## 1. Purpose and scope

Step 1 (Termsheet, single tranche) is where the Deal User captures the deal terms. The system fills identifiers and dates. A Continue gate stops the user from advancing with invalid data. The screen was formerly named "Taxonomy Standardization" (renamed "Termsheet", CR-07).

**In scope**
- Screen structure, header and mandatory-field legend (M1-F03-SF01).
- Auto-generated read-only Deal ID, Tranche ID, Trade Date and Settlement Date (M1-F03-SF02).
- Continue gating, Blocking errors counter and retention of entered values (M1-F03-SF03).
- Derived instrument name (M1-F03-SF04).
- Load Test Data (M1-F03-SF05).
- Advance to the next step on a valid deal (M1-F03-SF06).

**Out of scope**
- Save Draft action. The workbook does not offer it.
- Multi-tranche deals.
- Field-level validation rules and the BDT panel. They belong to M1-F04 to M1-F08.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Enters commercial terms, loads the reference deal, and presses Continue. The POV has one authenticated user and no roles (BR-150). |
| The system | Generates Deal ID, Tranche ID, Trade Date and Settlement Date. Composes the Derived instrument name. Computes the Blocking errors count. |

## 3. Feature journeys

#### UJ-56: Complete the termsheet and advance
scope: feature
feature: m1-f03-termsheet-workspace-auto-generated-values-step

**Actor:** Deal User · **Goal:** Enter valid terms and move past Step 1.

1. The user opens a new draft. The Termsheet opens with the prototype banner, six sections and auto-generated values.
2. The user enters the mandatory terms, or presses Load Test Data to fill them from the reference deal.
3. The Blocking errors counter reaches 0 and Continue is enabled.
4. The user presses Continue. Step 1 completes and the next step opens.
5. The user returns to Step 1 through the workflow rail. The entered data is still there.

**Alternate paths**
- At step 2: the user types Issuer Name, Fixed Coupon Rate and Maturity Date → the Derived instrument name is composed from them.
- At step 2: the user moves between sections → entered values are kept.

**Error paths**
- At step 2: Load Test Data produces an invalid reference deal → blocking errors show on screen and Continue stays disabled.

```mermaid
flowchart LR
  A[Open draft] --> B[Enter or load terms] --> C{Blocking errors = 0?}
  C -- yes --> D[Continue enabled] --> E[Step 1 complete]
  C -- no --> F[Continue disabled]
```

#### UJ-57: Blocked by an incomplete termsheet
scope: feature
feature: m1-f03-termsheet-workspace-auto-generated-values-step

**Actor:** Deal User · **Goal:** See why the user cannot advance.

1. The user opens a new draft with mandatory fields empty.
2. The system shows Blocking errors above 0 and Continue disabled.
3. The user clicks Continue. The user stays on the Termsheet step.

**Alternate paths**
- At step 3: the user fills the mandatory fields → Blocking errors falls to 0 and Continue is enabled.

**Error paths**
- At step 3: the user tries to type in Trade Date or Settlement Date → the field keeps the current date.

```mermaid
flowchart LR
  A[Empty mandatory fields] --> B[Blocking errors above 0] --> C[Continue disabled] --> D[User stays on Step 1]
```

## 4. Functional requirements

#### FR-628: Termsheet screen structure
The Deal User sees the Termsheet screen when a new draft opens (planner FR-014). Realizes UJ-56.

**Consequences (testable):**
- The single-tranche prototype banner is shown.
- The legend "* Mandatory fields" is shown.
- Six sections are shown: Identifiers, Instrument & issuer, Economics, Dates, Legal & distribution, DLT / Tokenised Issuance.
- Every mandatory field carries an asterisk.

Rules: VAL-78

#### FR-629: Header and actions
The Deal User sees the header and actions on the Termsheet (planner FR-015). Realizes UJ-56.

**Consequences (testable):**
- The header shows Issuer, Governing Law and Update.
- The actions are Load Test Data and Continue.
- No Save Draft action is offered.

Rules: BR-308

#### FR-630: Auto-generated identifiers and empty Maturity Date
The system holds Deal ID and Tranche ID as auto-generated read-only values (planner FR-016). Realizes UJ-56.

**Consequences (testable):**
- Deal ID and Tranche ID are filled and read-only when the draft opens.
- Maturity Date is empty and editable.

Rules: BR-305

#### FR-631: Auto-generated Trade Date and Settlement Date
The system sets Trade Date and Settlement Date at draft creation (planner FR-017). Realizes UJ-56, UJ-57.

**Consequences (testable):**
- Both fields hold the current date at draft creation.
- Settlement Date equals Trade Date.
- Typing in either field leaves the current date.
- Neither field raises a "Required" error.
- Neither field counts toward Blocking errors.
- Both values are retained when the user returns through the workflow rail.

Rules: BR-306, VAL-79

#### FR-632: Continue gating and Blocking errors counter
The Deal User cannot continue while mandatory fields are empty (planner FR-018). Realizes UJ-57.

**Consequences (testable):**
- While a mandatory field is empty, Continue is disabled and Blocking errors is above 0.
- Clicking Continue leaves the user on the Termsheet step.
- The Jurisdictional Profile step is not displayed.

Rules: BR-307, BR-160

#### FR-633: Retention of entered values across sections
The Deal User keeps entered values when moving between sections (planner FR-019). Realizes UJ-56, UJ-57.

**Consequences (testable):**
- A value entered in one section is still present after the user visits another section and returns.

Rules: None.

#### FR-634: Derived instrument name
The system shows a read-only Derived instrument name (planner FR-020). Realizes UJ-56.

**Consequences (testable):**
- The name shows "-" until Issuer Name, Fixed Coupon Rate and Maturity Date are all present.
- When all three are present, the name is composed from them.
- When a contributing field changes, the name recomposes immediately.

Rules: BR-309, VAL-80

#### FR-635: Load Test Data
The Deal User can load the built-in reference deal into an empty termsheet (planner FR-021, SF05; amended by the product owner in spec-m1-f06). Realizes UJ-56.

**Consequences (testable):**
- Every mandatory field is populated from the reference deal.
- ISIN has status "Normalized".
- Fixed Coupon Rate is normalized to decimal.
- Both Bill & Deliver Agent fields are filled.
- Blocking errors is 0 and Continue is enabled.

Rules: VAL-81

#### FR-636: Advance on a valid deal
The Deal User can complete Step 1 when the deal is valid (planner FR-021, SF06). Realizes UJ-56.

**Consequences (testable):**
- With Blocking errors at 0, pressing Continue completes Step 1 and advances.
- Data is retained when the user returns to Step 1.

Rules: BR-307, BR-308

#### FR-637: Invalid reference deal is blocked
The Deal User sees blocking errors when an invalid reference deal is entered (planner FR-021, SF06). Realizes UJ-56.

**Consequences (testable):**
- Blocking errors show on screen.
- The Blocking errors counter reflects them.
- Continue is disabled.

Rules: BR-307

## 5. Business rules this feature owns

- BR-305 Deal ID and Tranche ID are system-generated. The ID generation method is left to the build team. Correlation ID format and visibility follow the final workbook (planner BR-008, D-011).
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-306 Trade Date is the current date at draft creation. Settlement Date equals Trade Date (planner BR-009).
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-307 Continue is enabled only when Blocking errors is 0 (planner BR-010). The count is defined in M1-F08.
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-308 The Termsheet has no Save Draft action. Draft persistence happens through Continue (planner BR-011, TS-111).
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-309 The Derived instrument name is composed from Issuer Name, Fixed Coupon Rate and Maturity Date, and only when all three are present.
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-78 The legend reads "* Mandatory fields", and every mandatory field carries an asterisk.
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-79 Trade Date and Settlement Date are read-only and reject typing.
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-80 The Derived instrument name placeholder is "-" until its three inputs are present.
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-81 The reference deal for Load Test Data meets the constraints in the table under FR-635 (below).
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-SF05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

Reference deal constraints (FR-635):

| Field | Constraint |
|---|---|
| Deal ID, Tranche ID | Alphanumeric |
| Product Type | A permitted value |
| ISIN | Status "Normalized" |
| Issuance amount | Whole digits |
| Minimum, Multiple | Whole thousands |
| Reoffer Price | Percent of par |
| Maturity Date | At least 1 year after Trade Date |
| Fixed Coupon Rate | Normalized to decimal |
| Bill & Deliver Agent | Both fields filled |

Shared validation rules also apply (BR-166).

## 7. Critical scenarios

- SC-216 When mandatory fields are empty and the user clicks Continue → Continue is disabled, Blocking errors is above 0, the user stays on the step, and the Jurisdictional Profile step is not displayed.
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-217 When the user returns to the Termsheet through the workflow rail → Trade Date and Settlement Date still hold the current date, read-only.
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-218 When Issuer Name, Fixed Coupon Rate or Maturity Date changes and all three are present → the Derived instrument name recomposes immediately.
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-219 When Load Test Data is used on an empty termsheet → every mandatory field is populated, Blocking errors is 0, and Continue is enabled.
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-220 When a valid reference deal is complete and Continue is pressed → Step 1 completes, the flow advances, and the data is retained on return.
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-AC06
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-221 When the user moves between sections → entered values are retained.
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-24 Continue: disabled → enabled when Blocking errors becomes 0.
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-25 Derived instrument name: "-" → composed name when Issuer Name, Fixed Coupon Rate and Maturity Date are all present.
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-26 Termsheet step: in progress → complete when Continue is pressed on a valid deal.
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-SF06
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> ContinueDisabled
  ContinueDisabled --> ContinueEnabled: Blocking errors = 0
  ContinueEnabled --> StepComplete: Continue pressed
```

## 9. Exceptions and error handling

- SC-222 When the user types in Trade Date or Settlement Date → the field keeps the current date and raises no error.
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-223 When an invalid reference deal is entered → blocking errors show on screen, the Blocking errors counter reflects them, and Continue is disabled.
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-AC06
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F02 (open or create a deal). The draft exists before the Termsheet opens.
- Field definitions and validation vocabulary come from M1-F04 to M1-F07. The BDT panel (M1-F08) supplies the Blocking errors count.
- Server-side validation of all fields applies (BR-160).
- Termsheet data is synthetic test data only.
- Layout follows the UI deck (D-005). Workflow rail navigation belongs to M1-F12.
- Baselined from the final workbook (D-006): wording flaws in the source are recorded as written.

**Open questions**
- Q-106 [NEEDS HUMAN INPUT] The Derived instrument name composition format is not stated in the workbook. What is the format?
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-SF04
- Q-107 [NEEDS HUMAN INPUT] Correlation ID format and visibility are given only as "as in the final workbook" (D-011). What are they?
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-SF02
- Q-108 [NEEDS HUMAN INPUT] ID generation is left to "creative liberty". What format do Deal ID and Tranche ID take?
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-SF02
- Q-109 [NEEDS HUMAN INPUT] The mechanism for draft persistence and resume is not specified (D-007, see M1-F12). How does Continue persist the draft?
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-SF03
- Q-111 [NEEDS HUMAN INPUT] The counter wording in the invalid-deal scenario is truncated in the source ("counter to x"). What does the counter show?
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
  source: plan:02-master-prd/Master_PRD.md#M1-F03-AC06

**Decisions**
- Resolved Q-110: The reference deal Maturity Date is at least 1 year after the Trade Date. (product owner, via spec-m1-f03-termsheet-workspace-and-gating).
  feature: m1-f03-termsheet-workspace-auto-generated-values-step
