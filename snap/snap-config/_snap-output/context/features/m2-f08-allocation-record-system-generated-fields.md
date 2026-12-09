---
type: Feature
title: "Allocation record & system-generated fields"
slug: m2-f08-allocation-record-system-generated-fields
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M2-F08
release: M2
origin: snapct-intake
owner: needs-confirmation
---

# Allocation record & system-generated fields

## 1. Purpose and scope

The Allocation & Issuance Preparation step opens with a system-generated allocation record and an action bar. The Deal User sees the record fields but cannot edit them.

**In scope**
- Page title, description, four sections and the action bar (Back, Load Test Data, Continue).
- System identifiers: Deal ID, Tranche ID, Correlation ID, Allocation ID.
- Allocation Version and Allocation Source.
- Allocation Date & Time, and Pricing Date, Trade Date and Settlement Date.

**Out of scope**
- Allocation rows, validation and reconciliation (M2-F09).
- File upload and drafts (M2-F10), including later increments of Allocation Version on a new allocation file version.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Opens the step, reads the record fields, uses Back, Load Test Data (non-production) and Continue. Cannot edit record fields. |
| The system | Generates the record fields. Rejects client-supplied values. Serves Load Test Data. |

## 3. Feature journeys

#### UJ-10: Open the allocation record
scope: feature
feature: m2-f08-allocation-record-system-generated-fields

**Actor:** Deal User · **Goal:** See a reliable, system-generated allocation record.

1. The Deal User continues from Transfer Controls into the step for the first time.
2. The system creates the allocation record.
3. The step shows the title, description, four sections and the action bar.
4. The Allocation record section shows all fields filled and disabled.

**Alternate paths**
- At step 1: the record already exists (reopen, or Back then Continue) → the same values are shown.
- At step 3: the user chooses Back → Transfer Controls opens with its values kept.

**Error paths**
- At step 4: the user or a client tries to change a record field → the change is refused and the value is unchanged.

```mermaid
flowchart LR
  A[Continue from Transfer Controls] --> B[Record created] --> C[Step shown, fields disabled]
  C --> D[Back to Transfer Controls]
```

#### UJ-11: Fill the step with test data
scope: feature
feature: m2-f08-allocation-record-system-generated-fields

**Actor:** Deal User · **Goal:** Fill the editable inputs with synthetic demo data.

1. The Deal User chooses Load Test Data in a non-production environment.
2. The system makes one API call to the server.
3. The editable Issuance inputs and allocation rows are filled with synthetic demo data.
4. The system-generated record fields are unchanged.

**Alternate paths**
- After step 3: the user edits the filled values → they accept edits.

**Error paths**
- At step 2: the call fails → the user stays on the step and the response's error message is shown in a toaster.
- At step 1: the environment is production → Load Test Data is not shown and the server rejects the call.

```mermaid
flowchart LR
  A[Load Test Data] --> B[One API call] --> C[Inputs and rows filled]
  B --> D[Error toaster, stay on step]
```

## 4. Functional requirements

#### FR-468: Allocation step page frame
The Deal User can open the step and see the title, description, four sections and the action bar, and go Back. Realizes UJ-10. Planner ref FR-272 (M2-F08-SF01), AC01.

**Consequences (testable):**
- The title reads 'Allocation & Issuance Preparation'.
- The description reads 'Capture final issuance inputs and investor allocations for review and downstream readiness checks.'
- The four sections are Allocation record, Issuance inputs, Reconciliation and Allocation File Upload.
- The action bar shows Back, Load Test Data and Continue.
- Back returns to Transfer Controls with its values kept.

Rules: BR-190, BR-192

**Out of Scope:** Content of the Issuance inputs, Reconciliation and Allocation File Upload sections (M2-F09, M2-F10).

#### FR-469: Load Test Data
The Deal User can fill the editable inputs with synthetic demo data in non-production environments. Realizes UJ-11. Planner ref FR-272 (M2-F08-SF01), AC01.

**Consequences (testable):**
- Load Test Data is shown only in non-production environments.
- One click makes one API call.
- The server returns synthetic demo data for the editable Issuance inputs and allocation rows.
- The filled values stay editable.
- The system-generated record fields are untouched.
- The server rejects the call in production.
- If the call fails, the user stays on the step and the response's error message is shown in a toaster.

Rules: VAL-6, BR-188

#### FR-470: System identifiers
The system generates Deal ID, Tranche ID, Correlation ID and Allocation ID, and the Deal User sees them disabled. Realizes UJ-10. Planner ref FR-273 (M2-F08-SF02), AC02, BR-120.

**Consequences (testable):**
- Each of the four identifiers is system-generated in an incremental format.
- Each is non-empty under Allocation record and disabled.
- A change attempt is refused and the value is unchanged.
- The record is created the first time the user continues from Transfer Controls into the step.
- Reopening the step shows the same values.
- Deal ID, Tranche ID and Correlation ID are carried to Review unchanged.

Rules: BR-188, BR-190, VAL-9

#### FR-471: Allocation Version and Allocation Source
The system generates Allocation Version and Allocation Source, and the Deal User sees them disabled. Realizes UJ-10. Planner refs FR-274 and FR-275 (M2-F08-SF03), AC03, AC04.

**Consequences (testable):**
- Allocation Version is system-generated and incremental, starting at 1.
- Allocation Version is non-empty, disabled and refuses edits.
- No validation message is ever shown against Allocation Version.
- Allocation Source is auto-generated as IssueBook, non-empty, disabled and refuses edits.
- No other allocation source is offered.

Rules: BR-188, BR-189, BR-191, VAL-9

**Out of Scope:** Increments of Allocation Version on a new allocation file version (M2-F10).

#### FR-472: Allocation Date & Time
The system sets Allocation Date & Time at record creation, and the Deal User sees it disabled. Realizes UJ-10. Planner ref FR-276 (M2-F08-SF04), AC05.

**Consequences (testable):**
- The value is a system-generated ISO 8601 timestamp in UTC, shown as YYYY-MM-DDThh:mm.
- It matches the system date and time of record creation within 60 seconds.
- It is disabled and refuses edits.
- It cannot be back-dated or forward-dated.

Rules: BR-188, VAL-7

#### FR-473: Pricing, Trade and Settlement dates
The system fills Pricing Date, Trade Date and Settlement Date from the Termsheet, and the Deal User sees them disabled. Realizes UJ-10. Planner ref FR-277 (M2-F08-SF04), AC06.

**Consequences (testable):**
- Pricing Date and Trade Date equal the Termsheet Trade Date.
- Settlement Date equals the Termsheet Settlement Date.
- The format is YYYY-MM-DD.
- The fields are disabled and a change is refused.
- The values do not use today's date.

Rules: BR-188, VAL-8

## 5. Business rules this feature owns

- BR-188 System-generated allocation record fields are never user-editable, and the server rejects tampered values (planner BR-120).
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#m2-f08-allocation-record--system-generated-fields
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-189 IssueBook is the only Allocation Source in this release, and no other allocation source is offered (planner BR-121).
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#m2-f08-allocation-record--system-generated-fields
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-190 The allocation record is created once, the first time the user continues from Transfer Controls into the step, and is kept. Reopening shows the same values.
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#M2-F08-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-191 Allocation Version is system-generated and incremental from 1. The workbook gives no value, so 1 is the product owner's answer (D-007).
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#M2-F08-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-192 The supply cap is frozen at the allocation total. Supply is Final Issuance Amount x 10^18 wei (18 decimals), and the allocation total must reconcile to the Final Issuance Amount.
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#72-data-validation
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-6 The server rejects the Load Test Data call in production.
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#M2-F08-FR-272
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-7 Allocation Date & Time is an ISO 8601 UTC timestamp shown as YYYY-MM-DDThh:mm, within 60 seconds of record creation time, with no back- or forward-dating.
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#M2-F08-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-8 Pricing Date, Trade Date and Settlement Date use format YYYY-MM-DD. Pricing Date and Trade Date equal the Termsheet Trade Date. Settlement Date equals the Termsheet Settlement Date.
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#M2-F08-AC06
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-9 Deal ID, Tranche ID, Correlation ID, Allocation ID and Allocation Version are non-empty and in an incremental format. No validation message is shown against any system-generated field.
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#M2-F08-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-18 When the user opens the step → it shows the title 'Allocation & Issuance Preparation', the description, the four sections and the action bar with Back, Load Test Data and Continue.
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#M2-F08-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-19 When the user chooses Back → Transfer Controls opens with its values kept.
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#M2-F08-FR-272
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-20 When the user attempts to change a system-generated record field → the change is refused and the value is unchanged.
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#M2-F08-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-21 When a client sends a tampered value for a system-generated field → the server rejects it.
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#m2-f08-allocation-record--system-generated-fields
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-22 When the user reopens the step after the record exists → the same Deal ID, Tranche ID, Correlation ID and Allocation ID are shown.
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#M2-F08-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-23 When the user chooses Load Test Data in a non-production environment → one API call fills the editable Issuance inputs and allocation rows with synthetic data, and the record fields are untouched.
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#M2-F08-FR-272
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-26 When Allocation Version is shown → no validation message appears against it.
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#M2-F08-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

None recorded.

## 9. Exceptions and error handling

- SC-24 When the environment is production → Load Test Data is not shown and the server rejects the call.
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#M2-F08-FR-272
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-25 When the Load Test Data call fails → the user stays on the step and the response's error message is shown in a toaster.
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#m2-f08-allocation-record--system-generated-fields
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F03 (Termsheet Trade Date and Settlement Date) and M2-F07 (Transfer Controls, the step before this one).
- M2-F09 owns allocation rows, validation and reconciliation. M2-F10 owns file upload, drafts and later Allocation Version increments.
- Module: M2-MOD-04 Allocation & Issuance Preparation. Server-side generation and rejection of client-supplied values.
- Correlation Id follows the workbook (D-011).
- Pending change requests (version default 1, auto-generated Allocation ID, IssueBook non-editable, Pricing date same as Trade date, no Blocking Issues card, Warning card or Settlement Venue option) are treated as reflected (D-033).
- The supply-cap rule (BR-192) is held here as routed by intake. Its freeze is built in M2-F14 and its reconciliation in M2-F09.

**Open questions**
- Q-49 [NEEDS HUMAN INPUT] What is the exact incremental format of Deal ID, Tranche ID, Correlation ID and Allocation ID? The PRD says only "incremental format".
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#M2-F08-FR-273
- Q-50 [NEEDS HUMAN INPUT] If the Termsheet Trade Date or Settlement Date changes after the record is created, do the record dates follow the change? The PRD does not say.
  feature: m2-f08-allocation-record-system-generated-fields
  source: plan:02-master-prd/Master_PRD.md#M2-F08-FR-277

**Decisions**
- Resolved Q-51: The three dates carry the Termsheet values (not today's date) and the action bar is Back, Load Test Data and Continue (product owner, via spec-m2-f08-allocation-record-and-system-generated-fields).
  feature: m2-f08-allocation-record-system-generated-fields

## Retired

None.
