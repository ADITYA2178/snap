---
type: Feature
title: "BDT validation & normalization panel"
slug: m1-f08-bdt-validation-normalization-panel
status: proposed
source_commit: none
timestamp: 2026-12-09
owner: needs-confirmation
ref: M1-F08
release: M1
origin: snapct-intake
---

# BDT validation & normalization panel

## 1. Purpose and scope

The right-hand "BDT Step in Action" panel on the Termsheet shows validation outcomes. The Deal User sees which fields fail or are normalized. Pending normalizations are applied when Continue is pressed. BDT is the bond data taxonomy. Priority: Must. Depends on M1-F03, M1-F04, M1-F05.

**In scope**
- Panel summary: hint, Checks run, Normalized fields, Blocking errors.
- One result card per validated field.
- Status 'Pending Normalisation' and its change to 'Normalized'.
- Normalization applied on Continue, with no bulk-normalize button.

**Out of scope**
- Normalization of whole-amount fields.
- Normalization of Currency (a fixed dropdown).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Read the panel and result cards. Press Continue to apply pending normalizations. |
| The system (normalization service) | Rewrites pending fields on the server when Continue is pressed. |

## 3. Feature journeys

#### UJ-5: Read validation outcomes
scope: feature
feature: m1-f08-bdt-validation-normalization-panel

**Actor:** Deal User · **Goal:** Understand which fields fail or are normalized, and why Continue is disabled.

1. The Deal User opens the Termsheet. The panel shows the hint, Checks run, Normalized fields and Blocking errors, and a card per validated field.
2. The Deal User blurs a field.
3. The card for that field shows its status and validation note.

**Alternate paths**
- At step 3: the value needs normalizing → the card shows 'Pending Normalisation'. Blocking errors does not change and Continue stays enabled.

**Error paths**
- At step 3: the value is in blocking error → the card shows the failure and Blocking errors counts the field. Continue is disabled (M1-F03).

```mermaid
flowchart LR
  A[Open Termsheet] --> B[Blur field] --> C[Read card status]
  C --> D{Value state}
  D -->|Valid| E[Valid]
  D -->|Needs normalizing| F[Pending Normalisation]
  D -->|Blocking error| G[Counted in Blocking errors]
```

#### UJ-6: Normalize on Continue
scope: feature
feature: m1-f08-bdt-validation-normalization-panel

**Actor:** Deal User · **Goal:** Have pending normalizations applied without extra effort.

1. The Deal User has fields in 'Pending Normalisation'.
2. The Deal User presses Continue.
3. The server rewrites every pending field. The cards show 'Normalized' and Normalized fields counts them.

**Alternate paths**
- At step 2: the user returns to the Termsheet later → rewritten values and statuses are retained.

**Error paths**
- At step 3: the server cannot normalize → the user stays on the Termsheet, fields stay 'Pending Normalisation' and a toaster shows the response's error message.

```mermaid
flowchart LR
  A[Pending fields] --> B[Press Continue] --> C{Server normalizes?}
  C -->|Yes| D[Normalized, counter updated]
  C -->|No| E[Stay on Termsheet, error toaster]
```

## 4. Functional requirements

#### FR-549: Panel summary and result cards
The Deal User can see the panel summary and one result card per validated field. Realizes UJ-5. Planner ref: FR-040, M1-F08-SF01.

**Consequences (testable):**
- The panel shows the hint text in VAL-39.
- Checks run equals the total number of validated fields.
- Normalized fields is 0 on an empty form.
- Each validated field has a card with title, severity, rule, current value, status and validation note.
- Blocking errors shows the count of fields in blocking error.

Rules: BR-240, VAL-39, VAL-40, VAL-41

#### FR-550: Pending Normalisation status
The Deal User can see a value that needs normalizing marked 'Pending Normalisation' without being blocked. Realizes UJ-5. Planner ref: FR-041, M1-F08-SF02.

**Consequences (testable):**
- A lower-case ISIN, Issuer LEI or agent LEI shows 'Pending Normalisation'.
- A percentage Fixed Coupon Rate shows 'Pending Normalisation'.
- A percent-signed Reoffer Price shows 'Pending Normalisation'.
- These values add nothing to Blocking errors.
- Continue is not disabled because of them.
- The status becomes 'Normalized' when Continue is pressed.

Rules: BR-239, BR-240, BR-241, BR-243, VAL-40

#### FR-551: Normalize on Continue
The Deal User can have all pending normalizations applied by pressing Continue. Realizes UJ-6. Planner ref: FR-042, M1-F08-SF03.

**Consequences (testable):**
- No bulk-normalize button exists.
- On Continue, the server rewrites every pending field as in the table below.
- Statuses become 'Normalized' and Normalized fields counts them.
- Currency is not normalized.
- Whole-amount fields are never offered for normalization.
- If the server cannot normalize, the user stays on the Termsheet and fields stay 'Pending Normalisation'.
- On failure, a toaster shows the response's error message.
- On success, no success message is shown.
- Rewritten values and statuses are retained when the user returns.

| Field | Pending value | Rewritten to |
|---|---|---|
| ISIN, Issuer LEI, agent LEI | lower case | upper case |
| Fixed Coupon Rate | percentage | decimal |
| Reoffer Price | percent-signed | numeric |

Rules: BR-239, BR-242, BR-243, BR-244, BR-245, VAL-40

**Out of Scope:** Normalization of whole-amount fields.

## 5. Business rules this feature owns

- BR-239 Whole-amount fields (Expected Tranche Issuance Amount, Minimum, Multiple) are never offered for normalization. (Planner BR-027)
  feature: m1-f08-bdt-validation-normalization-panel
  source: plan:02-master-prd/Master_PRD.md#BR-027
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-240 The Blocking errors counter equals the number of fields in blocking error. Continue (M1-F03) depends on it. (Planner BR-028)
  feature: m1-f08-bdt-validation-normalization-panel
  source: plan:02-master-prd/Master_PRD.md#BR-028
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-241 A value in 'Pending Normalisation' adds nothing to Blocking errors and does not disable Continue.
  feature: m1-f08-bdt-validation-normalization-panel
  source: plan:02-master-prd/Master_PRD.md#M1-F08-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-242 Normalization is applied automatically when Continue is pressed. There is no bulk-normalize button.
  feature: m1-f08-bdt-validation-normalization-panel
  source: plan:02-master-prd/Master_PRD.md#M1-F08-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-243 Currency is a fixed dropdown and is not normalized.
  feature: m1-f08-bdt-validation-normalization-panel
  source: plan:02-master-prd/Master_PRD.md#M1-F08-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-244 The server rewrites ISIN and LEIs to upper case, percentage Fixed Coupon Rate to decimal and percent-signed Reoffer Price to numeric (table under FR-551).
  feature: m1-f08-bdt-validation-normalization-panel
  source: plan:02-master-prd/Master_PRD.md#M1-F08-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-39 The panel hint reads 'Blur any field to reveal validation and normalization outcomes. Only blocking errors and changes are shown.'
  feature: m1-f08-bdt-validation-normalization-panel
  source: plan:02-master-prd/Master_PRD.md#M1-F08-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-40 A field result status is one of 'Valid', 'Pending Normalisation' or 'Normalized'.
  feature: m1-f08-bdt-validation-normalization-panel
  source: plan:02-master-prd/Master_PRD.md#validations
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-41 Checks run equals the total validated fields. Normalized fields is 0 on an empty form.
  feature: m1-f08-bdt-validation-normalization-panel
  source: plan:02-master-prd/Master_PRD.md#M1-F08-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-110 When the form is empty → the hint is shown, Checks run equals the validated field count, Normalized fields is 0 and each validated field has a result card.
  feature: m1-f08-bdt-validation-normalization-panel
  source: plan:02-master-prd/Master_PRD.md#M1-F08-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-111 When a value needs normalizing → its status is 'Pending Normalisation', it adds nothing to Blocking errors and Continue is not disabled.
  feature: m1-f08-bdt-validation-normalization-panel
  source: plan:02-master-prd/Master_PRD.md#M1-F08-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-112 When Continue is pressed with pending normalizable values → the server rewrites them, statuses become 'Normalized' and Normalized fields counts them.
  feature: m1-f08-bdt-validation-normalization-panel
  source: plan:02-master-prd/Master_PRD.md#M1-F08-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-113 When the user returns to the Termsheet after normalization → rewritten values and statuses are retained.
  feature: m1-f08-bdt-validation-normalization-panel
  source: plan:02-master-prd/Master_PRD.md#M1-F08-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-8 Field result status: Pending Normalisation → Normalized when Continue is pressed and the server normalizes the field
  feature: m1-f08-bdt-validation-normalization-panel
  source: plan:02-master-prd/Master_PRD.md#M1-F08-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> Valid
  [*] --> PendingNormalisation
  PendingNormalisation --> Normalized: Continue pressed, server normalizes
```

## 9. Exceptions and error handling

- SC-114 When the server cannot normalize on Continue → the user stays on the Termsheet, fields stay 'Pending Normalisation' and a toaster shows the response's error message.
  feature: m1-f08-bdt-validation-normalization-panel
  source: plan:02-master-prd/Master_PRD.md#M1-F08-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

- BR-245 Normalization on Continue shows no success message. Only a failure shows the response's error message in a toaster.
  feature: m1-f08-bdt-validation-normalization-panel
  source: plan:02-master-prd/Master_PRD.md#M1-F08-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F03 (Continue gating), M1-F04 (identifier, ISIN and LEI validation) and M1-F05 (economic terms validation).
- Module: M1-MOD-02 Termsheet. The normalization service is planned for WBS Sprint 2.
- The POV has one authenticated user and no roles (BR-150). Shared field validation is in BR-166.

**Open questions**
- Q-69 [NEEDS HUMAN INPUT] The normalization service API contract is not specified. What are the request and response shapes?
  feature: m1-f08-bdt-validation-normalization-panel
  source: plan:02-master-prd/Master_PRD.md#m1-f08-bdt-validation-normalization-panel

**Decisions**
- Resolved Q-68: Normalization is applied automatically when Continue is pressed with no bulk-normalize button, Currency is not normalized and Pending Normalisation is not a blocking error (product owner, via spec-m1-f08-bdt-validation-normalization-panel).
  feature: m1-f08-bdt-validation-normalization-panel

## Retired

None.
