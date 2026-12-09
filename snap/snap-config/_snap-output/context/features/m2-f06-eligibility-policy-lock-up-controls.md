---
type: Feature
title: "Eligibility policy & lock-up controls"
slug: m2-f06-eligibility-policy-lock-up-controls
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M2-F06
release: M2
origin: snapct-intake
owner: needs-confirmation
---

# Eligibility policy & lock-up controls

## 1. Purpose and scope

The Transfer Controls step shows fixed, non-editable eligibility and lock-up settings. The settings reflect an atomic Delivery-versus-Payment transaction. The Deal User sees which deal is being configured and cannot set a policy the atomic settlement does not support. Module: M2-MOD-03 Transfer Controls. Priority: Must. Depends on M2-F05.

**In scope**
- Transfer Controls deal header carried from the Termsheet (M2-F06-SF01).
- Eligibility Policy fixed to Professional Only (M2-F06-SF02).
- Lock-up Days fixed to 0, read-only Settlement date equal to the Termsheet Trade Date, and an explanatory tooltip (M2-F06-SF03).

**Out of scope**
- Notes and compliance switches (M2-F07).
- Transfer Model field and KYC/AML check boxes. They were removed per Discussions V2. Stored KYC/AML flags are out of scope (D-026).
- On-chain enforcement of lock-up. Lock-up is configuration only (BR-165).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Open the Transfer Controls step, read the deal header, Eligibility Policy, Lock-up Days and Settlement date, read the tooltip, and continue. Cannot change Eligibility Policy or Lock-up Days. |

## 3. Feature journeys

#### UJ-24: Review fixed transfer controls
scope: feature
feature: m2-f06-eligibility-policy-lock-up-controls

**Actor:** Deal User · **Goal:** Confirm which deal is configured and see the fixed eligibility and lock-up values.

1. The Deal User continues from the previous step, or reopens a saved deal from Deal Calendar and opens Transfer Controls.
2. The step shows the deal header: issuer, governing law, and today's date (YYYY-MM-DD) against Updated.
3. The step shows Eligibility Policy as Professional Only, disabled.
4. The step shows Lock-up Days as 0, disabled, with a read-only Settlement date equal to the Termsheet Trade Date beside it.
5. The Deal User hovers or focuses the info icon beside Lock-up Days. The tooltip appears. It hides when the pointer or focus leaves.
6. The fixed values are stored with the deal when the Deal User first continues into the step.

**Alternate paths**
- At step 1: the Deal User reopens a saved deal → the header still shows today's date against Updated.
- At step 5: the Deal User uses keyboard focus instead of the pointer → the tooltip shows and hides on focus.

**Error paths**
- At step 2: saving or loading the step fails → the Deal User stays on the step and the error message from the response shows in a toaster.

```mermaid
flowchart LR
  A[Open Transfer Controls] --> B[Header, Eligibility Policy, Lock-up Days shown] --> C[Fixed values stored on first continue]
```

#### UJ-25: Attempt to edit fixed fields
scope: feature
feature: m2-f06-eligibility-policy-lock-up-controls

**Actor:** Deal User · **Goal:** Try to change a fixed value and find that it stays fixed.

1. The Deal User tries to change or clear Eligibility Policy.
2. The field stays Professional Only. No validation error appears.
3. The Deal User enters a whole number, clears the value, or types letters in Lock-up Days.
4. The input is refused and the field stays 0. No validation error is raised. Continue stays enabled.

**Alternate paths**
- At step 3: the Deal User clears the value instead of typing → the field stays 0.

**Error paths**
- At step 2: a request sets a non-default value outside the UI → the server rejects it.

```mermaid
flowchart LR
  A[Edit attempt] --> B[Input refused] --> C[Field keeps fixed value, Continue enabled]
```

## 4. Functional requirements

#### FR-526: Deal header carried from Termsheet
Deal User can see the deal header on Transfer Controls when continuing or reopening a saved deal from Deal Calendar and opening the step. Realizes UJ-24. Planner ref: FR-260, M2-F06-SF01, M2-F06-US01.

**Consequences (testable):**
- The header shows the issuer and governing law as recorded on the Termsheet.
- The header shows today's date in YYYY-MM-DD format against Updated.
- On reopen of a saved deal the header shows today's date against Updated.
- If saving or loading the step fails, the user stays on the step and the error message from the response shows in a toaster.

Rules: BR-232

#### FR-527: Eligibility Policy fixed value
Deal User can see Eligibility Policy pre-selected as Professional Only and disabled. Realizes UJ-24. Planner ref: FR-261, M2-F06-SF02, M2-F06-US02.

**Consequences (testable):**
- Eligibility Policy has only one value, Professional Only, and it is pre-selected when the step loads.
- The field is disabled.
- An attempt to change or clear it leaves it Professional Only and raises no validation error.
- The server rejects any other value.

Rules: BR-230, BR-232, VAL-31, VAL-33, BR-141

**Out of Scope:** Transfer Model field and KYC/AML check boxes.

#### FR-528: Lock-up Days fixed value and Settlement date
Deal User can see Lock-up Days as 0, disabled, with a read-only Settlement date beside it. Realizes UJ-24. Planner ref: FR-262, M2-F06-SF03, M2-F06-US02.

**Consequences (testable):**
- Lock-up Days displays default 0 and is disabled.
- A read-only Settlement date equal to the Termsheet Trade Date shows beside Lock-up Days.
- No validation error appears on Lock-up Days.
- The server rejects any non-zero Lock-up Days.
- The fixed values are stored with the deal when the user first continues into the step.

Rules: BR-231, BR-232, VAL-32, VAL-33, BR-165

#### FR-529: Edits to Lock-up Days are refused
Deal User gets no change when entering a whole number, a cleared value or letters in Lock-up Days. Realizes UJ-25. Planner ref: FR-263, M2-F06-SF03.

**Consequences (testable):**
- A whole number entered in Lock-up Days is refused and the field stays 0.
- A cleared value is refused and the field stays 0.
- Letters are refused and the field stays 0.
- No validation error is raised.
- Continue stays enabled.

Rules: BR-231, VAL-33

#### FR-530: Lock-up Days tooltip
Deal User can read an info tooltip beside Lock-up Days. Realizes UJ-24. Planner ref: FR-264, M2-F06-SF03.

**Consequences (testable):**
- An info tooltip icon sits beside Lock-up Days.
- On hover or keyboard focus it shows: 'As this is an atomic transaction, lock-up days are locked to the default of 0.'
- It hides when the pointer or the focus leaves.

Rules: BR-231

## 5. Business rules this feature owns

- BR-230 Eligibility Policy has a single value, Professional Only, and cannot be edited (planner BR-115).
  feature: m2-f06-eligibility-policy-lock-up-controls
  source: plan:02-master-prd/Master_PRD.md#M2-F06-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-231 Lock-up Days is fixed at 0 because the deal settles as an atomic transaction; trade date equals settlement date (planner BR-116).
  feature: m2-f06-eligibility-policy-lock-up-controls
  source: plan:02-master-prd/Master_PRD.md#M2-F06-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-232 The fixed Eligibility Policy and Lock-up Days values are stored with the deal as configuration when the user first continues into the step.
  feature: m2-f06-eligibility-policy-lock-up-controls
  source: plan:02-master-prd/Master_PRD.md#M2-F06-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-31 The server rejects any Eligibility Policy value other than Professional Only.
  feature: m2-f06-eligibility-policy-lock-up-controls
  source: plan:02-master-prd/Master_PRD.md#M2-F06-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-32 The server rejects any Lock-up Days value other than 0.
  feature: m2-f06-eligibility-policy-lock-up-controls
  source: plan:02-master-prd/Master_PRD.md#M2-F06-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-33 Attempts to change Eligibility Policy or Lock-up Days in the UI are refused, the field keeps its fixed value, and no validation error is shown.
  feature: m2-f06-eligibility-policy-lock-up-controls
  source: plan:02-master-prd/Master_PRD.md#M2-F06-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-83 When the user continues to Transfer Controls or reopens a saved deal from Deal Calendar and opens the step → the header shows issuer, governing law and today's date (YYYY-MM-DD) against Updated.
  feature: m2-f06-eligibility-policy-lock-up-controls
  source: plan:02-master-prd/Master_PRD.md#M2-F06-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-84 When the user tries to change or clear Eligibility Policy → it stays Professional Only and no validation error appears.
  feature: m2-f06-eligibility-policy-lock-up-controls
  source: plan:02-master-prd/Master_PRD.md#M2-F06-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-85 When the step loads → Lock-up Days shows 0 disabled, a read-only Settlement date equal to the Termsheet Trade Date shows beside it, and no validation error appears.
  feature: m2-f06-eligibility-policy-lock-up-controls
  source: plan:02-master-prd/Master_PRD.md#M2-F06-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-86 When a whole number, a cleared value or letters are entered in Lock-up Days → each is refused, the field stays 0, no validation error is raised and Continue stays enabled.
  feature: m2-f06-eligibility-policy-lock-up-controls
  source: plan:02-master-prd/Master_PRD.md#M2-F06-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-87 When the pointer or keyboard focus enters the info icon beside Lock-up Days → the tooltip shows the atomic-transaction text, and it hides when the pointer or focus leaves.
  feature: m2-f06-eligibility-policy-lock-up-controls
  source: plan:02-master-prd/Master_PRD.md#M2-F06-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

None recorded.

## 9. Exceptions and error handling

- SC-88 When saving or loading the step fails → the user stays on the step and the error message from the response shows in a toaster.
  feature: m2-f06-eligibility-policy-lock-up-controls
  source: plan:02-master-prd/Master_PRD.md#M2-F06-error-handling-edge-cases
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-89 When a request carries a tampered Eligibility Policy or non-zero Lock-up Days → the server rejects it.
  feature: m2-f06-eligibility-policy-lock-up-controls
  source: plan:02-master-prd/Master_PRD.md#M2-F06-security-permissions
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M2-F05. M2-F07 depends on this feature.
- The pending change request V3 (Lock-up default 0) is already reflected in the workbook (D-033).
- Lock-up is configuration only, with no on-chain enforcement (D-026, BR-165).

**Open questions**
- Q-66 [NEEDS HUMAN INPUT] The documents do not give the error code or message the server returns for a rejected Eligibility Policy or Lock-up Days value.
  feature: m2-f06-eligibility-policy-lock-up-controls
  source: plan:02-master-prd/Master_PRD.md#M2-F06-security-permissions

**Decisions**

- Resolved Q-65: The step shows one read-only Settlement date equal to the Termsheet Trade Date (YYYY-MM-DD) beside Lock-up Days (product owner, via spec-m2-f06-eligibility-policy-and-lock-up-controls).
  feature: m2-f06-eligibility-policy-lock-up-controls
