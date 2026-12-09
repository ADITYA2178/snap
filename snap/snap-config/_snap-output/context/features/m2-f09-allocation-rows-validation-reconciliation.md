---
type: Feature
title: "Allocation rows, validation & reconciliation"
slug: m2-f09-allocation-rows-validation-reconciliation
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M2-F09
release: M2
origin: snapct-intake
owner: needs-confirmation
---

# Allocation rows, validation & reconciliation

## 1. Purpose and scope

The Deal User enters investor allocations row by row. The step validates each row. It reconciles the allocation total to the Final Issuance Amount. The user cannot continue until rows are valid and the total matches. Module: M2-MOD-04 Allocation & Issuance Preparation. Depends on M2-F08.

**In scope**
- Final Issuance Amount input, shown with the Termsheet currency.
- Reconciliation badge (MATCH or MISMATCH) and signed difference.
- Add and remove allocation rows, and the empty state.
- Row validation messages.
- Continue gating with a stated reason. The action bar is Back, Load Test Data and Continue (M2-F08).

**Out of scope**
- File upload (M2-F10).
- Server-side checks beyond the workbook (see D-52).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Enter the Final Issuance Amount, add, edit and remove allocation rows, read reconciliation and row errors, and continue when the step is valid. |

## 3. Feature journeys

#### UJ-91: Enter allocations and reconcile to the issuance amount
scope: feature
feature: m2-f09-allocation-rows-validation-reconciliation

**Actor:** Deal User · **Goal:** Capture valid allocation rows whose total equals the Final Issuance Amount, then continue.

1. The Deal User opens the step. The rows table is empty and shows the empty-state message.
2. The user enters the Final Issuance Amount. The Termsheet currency is shown beside it.
3. The user selects + Add Allocation Row. One empty row appears and the empty message disappears.
4. The user fills Investor ID, Investor Name, Allocation Amount, Investor Wallet Address and, optionally, Investor LEI.
5. Reconciliation shows MATCH when the total equals the Final Issuance Amount.
6. Continue is enabled.

**Alternate paths**
- At step 1: in a non-production environment the user selects Load Test Data to fill test rows.
- At step 5: the total differs from the Final Issuance Amount → Reconciliation shows MISMATCH and a signed difference, and Continue stays disabled.
- At any step after 3: the user removes a row with per-row Remove. Removing the last row returns the empty-state message.

**Error paths**
- At step 4: a value is missing or malformed → the row shows an error message and Continue is disabled.

```mermaid
flowchart LR
  A[Empty table] --> B[Add row] --> C[Fill row] --> D{Total = target?}
  D -- yes --> E[MATCH, Continue enabled]
  D -- no --> F[MISMATCH, Continue disabled]
```

#### UJ-92: Correct row errors to unblock Continue
scope: feature
feature: m2-f09-allocation-rows-validation-reconciliation

**Actor:** Deal User · **Goal:** Clear every row error and the stated reason so Continue is enabled.

1. Continue is disabled. A reason is shown beside it.
2. The user reads the row error messages.
3. The user enters a valid value in the same column.
4. The row error clears. When no error and no MISMATCH remain, Continue is enabled and the reason clears.

**Alternate paths**
- At step 3: the user leaves Investor LEI empty → no error, because LEI is optional.

**Error paths**
- At step 3: the new value is still invalid → the error stays and Continue stays disabled.

```mermaid
flowchart LR
  A[Continue disabled with reason] --> B[Fix value in column] --> C{Errors or MISMATCH left?}
  C -- no --> D[Continue enabled, reason cleared]
  C -- yes --> A
```

## 4. Functional requirements

#### FR-754: Final Issuance Amount and MATCH reconciliation
The Deal User can enter the Final Issuance Amount in the Issuance inputs section. Realizes UJ-91. Planner ref: FR-278 (M2-F09-SF01).

**Consequences (testable):**
- The field is required, greater than 0, and empty until filled.
- The Termsheet currency is shown beside the field.
- When the sum of the Allocation Amount column equals the Final Issuance Amount, Reconciliation shows the allocation total and the final issuance target as the same figure with a MATCH badge and no difference text.

Rules: VAL-140, SC-381, BR-160

#### FR-755: MISMATCH reconciliation with signed difference
The Deal User sees a MISMATCH badge and a signed difference when the allocation total diverges from the Final Issuance Amount. Realizes UJ-91. Planner ref: FR-279 (M2-F09-SF01).

**Consequences (testable):**
- The badge reads MISMATCH.
- The difference equals allocation total minus issuance target.
- Over-allocation shows a positive difference. Under-allocation shows a negative difference.

Rules: BR-416, SC-382, SC-383, ST-63, ST-64

#### FR-756: Empty state of the rows table
The Deal User sees an empty rows table with a message when the step loads. Realizes UJ-91. Planner ref: FR-280 (M2-F09-SF02).

**Consequences (testable):**
- Where Load Test Data is shown (non-production), the message is 'No allocation rows. Add a row, or use Load Test Data to load test allocation data.'
- In production the message is 'No allocation rows. Add a row.'
- The table shows no grid when empty.

Rules: BR-419, SC-384, SC-385, ST-67

#### FR-757: Add and remove allocation rows
The Deal User can add and remove allocation rows. Realizes UJ-91. Planner ref: FR-281 (M2-F09-SF02).

**Consequences (testable):**
- + Add Allocation Row appends one row with all editable columns empty and removes the empty message.
- Per-row Remove deletes that row.
- Removing the last row shows the empty-state message, not an empty grid.
- Row values are rendered as plain text.
- Rows are saved with the allocation record.

Rules: SC-386, SC-387, ST-67, ST-68, BR-420, BR-421, BR-430

#### FR-758: Required-field messages
The Deal User sees 'Required field' on an empty required row value. Realizes UJ-92. Planner ref: FR-282 (M2-F09-SF03).

**Consequences (testable):**
- An empty Investor ID, Investor Name, Allocation Amount or Investor Wallet Address shows 'Required field'.
- An empty Investor LEI shows no required error.

Rules: VAL-141, BR-417, SC-388, SC-389

#### FR-759: Format messages for amount, wallet and LEI
The Deal User sees a format message on a malformed row value. Realizes UJ-92. Planner ref: FR-283 (M2-F09-SF03).

**Consequences (testable):**
- A non-numeric Allocation Amount shows 'Numeric amount'.
- An Allocation Amount of 0 or less shows 'Amount must be greater than 0'. Decimals are allowed.
- A malformed or unprefixed Investor Wallet Address shows '0x + 40 hexadecimal characters'.
- A malformed Investor LEI shows 'Invalid LEI format'.

Rules: VAL-142, VAL-143, VAL-144, VAL-145, BR-166, BR-160, SC-390, SC-391, SC-392, SC-398

#### FR-760: Continue disabled while a row error stands
The Deal User cannot continue while any row error stands. Realizes UJ-92. Planner ref: FR-284 (M2-F09-SF03).

**Consequences (testable):**
- Continue is disabled while any row error is shown.
- Investor LEI is the only optional column. It can show a format error, never a required error.

Rules: BR-417, BR-418, SC-393, SC-394, ST-65

#### FR-761: Continue reason for missing required values
The Deal User sees the reason beside a disabled Continue when a required value is missing. Realizes UJ-92. Planner ref: FR-285 (M2-F09-SF04).

**Consequences (testable):**
- A missing required value disables Continue.
- 'Complete required fields in every allocation row' is shown beside Continue.

Rules: VAL-146, BR-418, SC-394

#### FR-762: Continue reasons for invalid values and MISMATCH, and recovery
The Deal User sees the reason beside a disabled Continue for an invalid value or a MISMATCH, and Continue recovers when the cause is fixed. Realizes UJ-92. Planner ref: FR-286 (M2-F09-SF04).

**Consequences (testable):**
- A malformed wallet or an invalid amount disables Continue with 'Fix invalid allocation row values'.
- A MISMATCH disables Continue with 'Allocation total must equal the final issuance amount'.
- Entering a valid value in the same column re-enables Continue and clears the reason.

Rules: VAL-146, BR-418, SC-395, SC-396, SC-397, ST-66

## 5. Business rules this feature owns

- BR-416 Reconciliation difference = allocation total minus Final Issuance Amount (signed).
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#BR-122
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-417 Investor LEI is the only optional allocation row column.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#BR-123
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-418 Continue is blocked until every row is complete and valid and the total equals the Final Issuance Amount. A MISMATCH blocks Continue (product owner, amended).
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#BR-124
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-419 Load Test Data is shown only in non-production. The empty-state message depends on it.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-420 Row values are rendered as plain text, as set by product rule BR-430.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#m2-f09--allocation-rows-validation--reconciliation
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-421 Allocation rows are saved with the allocation record.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#m2-f09--allocation-rows-validation--reconciliation
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-140 Final Issuance Amount is required, greater than 0, shown with the Termsheet currency, and empty until filled.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-141 Investor ID, Investor Name, Allocation Amount and Investor Wallet Address are required. An empty one shows 'Required field'.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-282
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-142 A non-numeric Allocation Amount shows 'Numeric amount'.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-283
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-143 An Allocation Amount of 0 or less shows 'Amount must be greater than 0'. Decimals are allowed.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-283
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-144 A malformed or unprefixed Investor Wallet Address shows '0x + 40 hexadecimal characters'.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-283
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-145 A malformed Investor LEI shows 'Invalid LEI format'.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#FR-283
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-146 The reason beside a disabled Continue is one of the three messages in the table below.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

| Condition | Reason shown beside Continue |
|---|---|
| A required value is missing | Complete required fields in every allocation row |
| A wallet is malformed or an amount is invalid | Fix invalid allocation row values |
| MISMATCH | Allocation total must equal the final issuance amount |

## 7. Critical scenarios

- SC-381 When the sum of the Allocation Amount column equals the Final Issuance Amount → Reconciliation shows the same figure for total and target, a MATCH badge, and no difference text.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-382 When the allocation total is above the Final Issuance Amount → Reconciliation shows MISMATCH and a positive difference.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-383 When the allocation total is below the Final Issuance Amount → Reconciliation shows MISMATCH and a negative difference.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-384 When the step loads in a non-production environment → the rows table is empty and shows 'No allocation rows. Add a row, or use Load Test Data to load test allocation data.'
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-385 When the step loads in production → the rows table is empty and shows 'No allocation rows. Add a row.'
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-386 When the user selects + Add Allocation Row → one row with all editable columns empty is appended and the empty message is removed.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-387 When the user removes the last row → the empty-state message returns, not an empty grid.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-388 When Investor LEI is left empty → no error is shown for it.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-63 Reconciliation: MATCH → MISMATCH when the allocation total diverges from the Final Issuance Amount
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-64 Reconciliation: MISMATCH → MATCH when the allocation total equals the Final Issuance Amount
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-65 Continue: Enabled → Disabled when a row error stands, a required value is missing, or the total is a MISMATCH
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-66 Continue: Disabled → Enabled when every row is complete and valid and the total matches; the reason clears
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-67 Rows table: Populated → Empty when the last row is removed (and Empty on load)
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-68 Rows table: Empty → Populated when + Add Allocation Row is selected
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> ContinueDisabled
  ContinueDisabled --> ContinueEnabled: rows valid and MATCH
  ContinueEnabled --> ContinueDisabled: error, missing value or MISMATCH
```

## 9. Exceptions and error handling

- SC-389 When a required value is empty (Investor ID, Investor Name, Allocation Amount or Investor Wallet Address) → the row shows 'Required field'.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-390 When Allocation Amount is non-numeric → the row shows 'Numeric amount'.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-391 When Allocation Amount is 0 or less → the row shows 'Amount must be greater than 0'.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-392 When Investor Wallet Address is malformed or has no 0x prefix → the row shows '0x + 40 hexadecimal characters'. When Investor LEI is malformed → the row shows 'Invalid LEI format'.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-393 When any row error stands → Continue is disabled.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-394 When a required value is missing → Continue is disabled with 'Complete required fields in every allocation row' beside it.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-395 When a wallet is malformed or an amount is invalid → Continue is disabled with 'Fix invalid allocation row values'.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-396 When the total is a MISMATCH → Continue is disabled with 'Allocation total must equal the final issuance amount'.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-397 When the user enters a valid value in the same column → Continue is re-enabled and the reason is cleared.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-398 When the server receives an allocation row that fails validation → the server rejects it. Angular validators are a convenience only (BR-160).
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#m2-f09--allocation-rows-validation--reconciliation
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M2-F08 (allocation record and system-generated fields).
- The Termsheet currency shown beside the Final Issuance Amount comes from the Termsheet step. The FSD does not name the source feature.
- M2-F10 (file upload) is out of scope here. M2-F13 (deploy gate) and M2-F11 read the reconciliation result.
- Existing question Q-11 mentions this feature's neighbours (M2-F13 dependency on M3-F15). It does not change this page.

**Open questions**
- Q-161 [NEEDS HUMAN INPUT] The format of Investor ID beyond "required" is not specified. What format applies?
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#m2-f09--allocation-rows-validation--reconciliation
- Q-164 [NEEDS HUMAN INPUT] The FSD does not say which reason shows when several conditions apply at once (for example a missing value and a MISMATCH). It does not say what Reconciliation shows when there are no rows or the Final Issuance Amount is empty.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#M2-F09-AC05

**Decisions**
- D-52 Server-side checks in Scope D-11 and S-08 (whole units, checksummed wallets, row-level errors, formula injection) exceed the workbook. They are candidate enhancements (planner D-025) and are not added to the acceptance criteria.
  feature: m2-f09-allocation-rows-validation-reconciliation
  source: plan:02-master-prd/Master_PRD.md#m2-f09--allocation-rows-validation--reconciliation
- Resolved Q-162: Allocation Amount must be a number greater than 0 and decimals are allowed (product owner, via spec-m2-f09-allocation-rows-validation-and-reconciliation).
  feature: m2-f09-allocation-rows-validation-reconciliation
- Resolved Q-163: The Master PRD wording applies: the action bar is Back, Load Test Data and Continue, the message 'Amount must be greater than 0' is shown, and a MISMATCH blocks Continue (product owner, via spec-m2-f09-allocation-rows-validation-and-reconciliation).
  feature: m2-f09-allocation-rows-validation-reconciliation
