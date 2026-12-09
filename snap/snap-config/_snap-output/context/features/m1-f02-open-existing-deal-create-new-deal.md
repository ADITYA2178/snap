---
type: Feature
title: "Open existing deal & create new deal"
slug: m1-f02-open-existing-deal-create-new-deal
status: proposed
source_commit: none
timestamp: 2026-12-09
owner: needs-confirmation
ref: M1-F02
release: M1
origin: snapct-intake
---

# Open existing deal & create new deal

## 1. Purpose and scope

Lets the Deal User continue an existing deal or start a new issuance workflow from the Deal Calendar. Depends on M1-F01.

**In scope**
- Open a deal from the Open button in the Action cell, or by clicking anywhere on its row (M1-F02-SF01).
- Return to the calendar through the breadcrumb (M1-F02-SF02).
- Create New Deal opens a draft on the Termsheet step (M1-F02-SF03).

**Out of scope**
- Opening a deal at its last stage. It is in the 05 acceptance pack only and is not baselined (D-025).
- Blocking blank drafts. It is not baselined (D-025).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Open a deal, return by breadcrumb, create a new deal. The POV has one authenticated user and no roles. |

## 3. Feature journeys

#### UJ-15: Open an existing deal
scope: feature
feature: m1-f02-open-existing-deal-create-new-deal

**Actor:** Deal User · **Goal:** Open a deal to work on its terms.

1. On the Deal Calendar, the user clicks Open in the deal's Action cell.
2. The deal workflow opens on the Termsheet step with breadcrumb "Deal Calendar / Deal <code>" and the deal's Issuer, Governing Law and Status.
3. The user clicks "Deal Calendar" in the breadcrumb.
4. The calendar shows all N deals.

**Alternate paths**
- At step 1: the user clicks any point on the row instead of Open → the same workflow opens.

**Error paths**
- None recorded.

```mermaid
flowchart LR
  A[Deal Calendar] --> B[Open or row click] --> C[Termsheet step] --> D[Breadcrumb] --> A
```

#### UJ-16: Create a new deal
scope: feature
feature: m1-f02-open-existing-deal-create-new-deal

**Actor:** Deal User · **Goal:** Start a new issuance workflow.

1. On the Deal Calendar, the user presses Create New Deal.
2. A new draft opens on the Termsheet step with mandatory fields empty and Continue disabled.
3. The user clicks "Deal Calendar" in the breadcrumb.
4. The calendar shows "N deals", unchanged.

**Alternate paths**
- None recorded.

**Error paths**
- None recorded.

```mermaid
flowchart LR
  A[Deal Calendar] --> B[Create New Deal] --> C[Draft on Termsheet step] --> D[Breadcrumb] --> E[N deals unchanged]
```

## 4. Functional requirements

#### FR-490: Open a deal from Open or its row
The Deal User can open a deal from Open or from any point on its row. The deal workflow opens on the Termsheet step. Realizes UJ-15. Planner ref FR-011 (M1-F02-SF01).

**Consequences (testable):**
- The Open button is present in every Action cell, and the whole row is clickable.
- The workflow opens on the Termsheet step.
- The breadcrumb reads "Deal Calendar / Deal <code>".
- The deal context shows the correct Issuer, Governing Law and Status (M1-F02-AC01).

Rules: BR-203, VAL-15, BR-152

#### FR-491: Return to the calendar by breadcrumb
The Deal User can click "Deal Calendar" in the breadcrumb to return to the calendar. Realizes UJ-15 and UJ-16. Planner ref FR-012 (M1-F02-SF02).

**Consequences (testable):**
- The calendar lists all N deals (M1-F02-AC01).

Rules: VAL-15

#### FR-492: Create a new draft deal
The Deal User can press Create New Deal. A new draft opens on the Termsheet step. Realizes UJ-16. Planner ref FR-013 (M1-F02-SF03).

**Consequences (testable):**
- The draft opens on the Termsheet step.
- All mandatory fields are empty.
- Continue is disabled (M1-F02-AC02).
- Returning through the breadcrumb shows "N deals" unchanged (M1-F02-AC02).

Rules: BR-202, BR-152

**Out of Scope:** Blocking blank drafts (D-025).

## 5. Business rules this feature owns

- BR-202 A newly created draft has all mandatory fields empty and Continue disabled.
  feature: m1-f02-open-existing-deal-create-new-deal
  source: plan:02-master-prd/Master_PRD.md#M1-F02-BR-006
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-203 Opening an existing deal lands on the Termsheet step. Resume at the deal's last stage is not baselined.
  feature: m1-f02-open-existing-deal-create-new-deal
  source: plan:02-master-prd/Master_PRD.md#M1-F02-BR-007
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-15 The breadcrumb string is "Deal Calendar / Deal <code>".
  feature: m1-f02-open-existing-deal-create-new-deal
  source: plan:02-master-prd/Master_PRD.md#M1-F02-validations
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-41 When the user clicks Open in a deal's Action cell → the workflow opens on the Termsheet step with the correct Issuer, Governing Law, Status and breadcrumb.
  feature: m1-f02-open-existing-deal-create-new-deal
  source: plan:02-master-prd/Master_PRD.md#M1-F02-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-42 When the user clicks anywhere on a deal row → the same workflow opens as from Open.
  feature: m1-f02-open-existing-deal-create-new-deal
  source: plan:02-master-prd/Master_PRD.md#M1-F02-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-43 When the user clicks "Deal Calendar" in the breadcrumb → the calendar lists all N deals.
  feature: m1-f02-open-existing-deal-create-new-deal
  source: plan:02-master-prd/Master_PRD.md#M1-F02-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-44 When the user presses Create New Deal → a draft opens on the Termsheet step with mandatory fields empty and Continue disabled.
  feature: m1-f02-open-existing-deal-create-new-deal
  source: plan:02-master-prd/Master_PRD.md#M1-F02-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 9. Exceptions and error handling

- SC-45 When the user creates a deal and returns through the breadcrumb → the calendar shows "N deals", unchanged.
  feature: m1-f02-open-existing-deal-create-new-deal
  source: plan:02-master-prd/Master_PRD.md#M1-F02-error-handling
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F01 (Deal Calendar browse). M1-F03 and M1-F12 depend on this feature.
- A draft deal is persisted (Scope D-03). The API contract is not specified in the workbook.
- Authenticated access applies (BR-152). The POV has one user (BR-150).

**Open questions**
- None.

**Decisions**
- Resolved Q-58: An untouched new draft is not persisted or counted by the calendar until Continue on the Termsheet, so 'N deals' is unchanged on return (product owner, via spec-m1-f02-open-and-create-deal).
  feature: m1-f02-open-existing-deal-create-new-deal
