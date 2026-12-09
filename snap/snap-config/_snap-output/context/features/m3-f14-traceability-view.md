---
type: Feature
title: "Traceability view"
slug: m3-f14-traceability-view
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M3-F14
release: M3
origin: snapct-intake
owner: needs-confirmation
---

# Traceability view

## 1. Purpose and scope

A reviewer traces one obligation from rule to capability to contract function to transaction hash. This proves obligation explainability. The trace is an API only.

**In scope**
- Trace of a selected obligation (M3-F14-SF01).
- The verify result of the audit verify job in the same response.

**Out of scope**
- A screen, panel, new step or "Verify now" action.
- A contract function or tx hash for an obligation. Obligations are off-chain.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Traces a selected obligation through the API as reviewer. The POV has one authenticated user and no roles (BR-150). |

## 3. Feature journeys

#### UJ-12: Trace an obligation
scope: feature
feature: m3-f14-traceability-view

**Actor:** Deal User · **Goal:** Prove that an obligation can be explained from rule to transaction hash.

1. The Deal User selects an obligation and calls the trace API.
2. The system returns the rule, the capability where one exists, the contract function and the tx hash, in that order.
3. The response carries the verify result of the audit verify job for the deal.

**Alternate paths**
- At step 2: the obligation is overridden → the system returns its rule and override status only.

**Error paths**
- None recorded.

```mermaid
flowchart LR
  A[Select obligation] --> B[Trace API] --> C[Rule, capability, none off-chain] --> D[Verify result]
```

## 4. Functional requirements

#### FR-474: Trace an obligation
A Deal User can trace a selected obligation through the API and receive its rule, its capability where one exists, and its contract function and tx hash in that order. Realizes UJ-12. Planner ref: FR-469, M3-F14-SF01.

**Consequences (testable):**
- The response lists, in order, the rule, the capability (where one exists), the contract function and the tx hash.
- For an off-chain obligation, the contract function and the tx hash read 'none (off-chain)'.
- For an overridden obligation, the response holds the rule and the override status only.
- The rule and capability links are returned for a non-overridden off-chain obligation (M3-F14-AC01).
- No screen, panel, step or "Verify now" action exists for the trace.

Rules: BR-185, BR-186, BR-187, BR-144, BR-149, BR-150

**Out of Scope:** A user interface for the trace.

#### FR-475: Return the verify result with the trace
The system returns the audit verify job result for the traced deal in the trace API response, and the job passes. Realizes UJ-12. Planner ref: FR-470.

**Consequences (testable):**
- The trace response carries a verify result field.
- For the traced deal, the verify result is pass (M3-F14-AC01).

Rules: VAL-5, BR-144

## 5. Business rules this feature owns

- BR-185 The trace returns its items in a fixed order: rule, capability, contract function, tx hash.
  feature: m3-f14-traceability-view
  source: plan:02-master-prd/Master_PRD.md#M3-F14-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-186 Obligations are off-chain, so the contract function and the tx hash are stated as 'none (off-chain)'.
  feature: m3-f14-traceability-view
  source: plan:02-master-prd/Master_PRD.md#FR-469
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-187 An overridden obligation returns its rule and override status only.
  feature: m3-f14-traceability-view
  source: plan:02-master-prd/Master_PRD.md#FR-469
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-5 The trace API response carries the audit verify job result, and the verify job must pass for the traced deal.
  feature: m3-f14-traceability-view
  source: plan:02-master-prd/Master_PRD.md#FR-470
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-16 When one off-chain obligation is traced through the API → the rule and capability links are returned, the contract function and tx hash are 'none (off-chain)', and the verify job passes.
  feature: m3-f14-traceability-view
  source: plan:02-master-prd/Master_PRD.md#M3-F14-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-17 When an overridden obligation is traced → only its rule and override status are returned.
  feature: m3-f14-traceability-view
  source: plan:02-master-prd/Master_PRD.md#FR-469
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

None recorded.

## 9. Exceptions and error handling

None recorded.

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M3-F12 (hash-chained audit trail), M3-F13 (chain and orchestrator reconciliation) and M3-F02 (obligations resolution and overrides).
- Module: M3-MOD-06 Audit, Reconciliation & Traceability. Priority: Must. Status in the PRD: Derived from non-workbook sources.

**Open questions**
- None.

**Decisions**
- Resolved Q-48: The trace is available through an API only, with no screen, panel or new step (product owner, via spec-m3-f13-traceability-view).
  feature: m3-f14-traceability-view
