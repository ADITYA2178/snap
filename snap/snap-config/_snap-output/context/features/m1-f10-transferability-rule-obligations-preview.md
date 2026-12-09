---
type: Feature
title: "Transferability rule & obligations preview"
slug: m1-f10-transferability-rule-obligations-preview
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M1-F10
release: M1
origin: snapct-intake
owner: needs-confirmation
---

# Transferability rule & obligations preview

## 1. Purpose and scope

Shows the live obligations count on the jurisdiction profile step and blocks the Unrestricted transferability model, which is not permitted. Serves the Deal User. Depends on M1-F09 (profile questionnaire) and M1-F13 (German-law obligations derivation).

**In scope**
- Transferability popup (M1-F10-SF01).
- Obligations preview resolution: total and blocking counts (M1-F10-SF02).
- Consistent counts across the four Token Representation Model and Register Type combinations (M1-F10-SF03).

**Out of scope**
- Obligation detail list (Step 6, M3).
- Overrides.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Selects the Transferability answer and reads the obligations preview. The POV has one authenticated user and no roles (BR-150). |

## 3. Feature journeys

#### UJ-21: Answer Transferability and read the obligations preview
scope: feature
feature: m1-f10-transferability-rule-obligations-preview

**Actor:** Deal User · **Goal:** See how many obligations the answers create and continue to Stakeholders.

1. The Deal User selects a Transferability answer on the profile step.
2. The preview shows the obligations count and the Continue state.
3. With Whitelist Only the preview shows 2 total and 2 blocking, and Continue is enabled.

**Alternate paths**
- At step 1: Deal User selects Whitelist Only after Unrestricted → the preview resolves to 2 total and Continue is enabled, once the other two answers are given.

**Error paths**
- At step 1: Deal User selects Unrestricted → the popup appears, Total obligations shows '-', Continue is disabled and Stakeholders is unreachable.
- At step 2: Deal User acknowledges the popup with OK → the dropdown stays on Unrestricted, the preview shows 'Blocked' and 'All', and Continue stays disabled.

```mermaid
flowchart LR
  A[Select Transferability] -->|Whitelist Only| B[2 total, 2 blocking, Continue enabled]
  A -->|Unrestricted| C[Popup, total '-']
  C -->|OK| D[Blocked / All, Continue disabled]
  D -->|Select Whitelist Only| B
```

## 4. Functional requirements

#### FR-510: Block Unrestricted transferability with a popup
Deal User selects Transferability = Unrestricted and the system raises the popup, sets Total obligations to '-' while the popup is open, disables Continue and keeps Stakeholders unreachable. After OK the dropdown stays on Unrestricted and the preview shows 'Blocked' and 'All'. Realizes UJ-21. Covers M1-F10-SF01, planner FR-050.

**Consequences (testable):**
- The popup text is exactly the string in VAL-25.
- While the popup is open, Total obligations shows '-'.
- Continue is disabled and Stakeholders cannot be opened.
- After OK, the dropdown still shows Unrestricted and the preview shows 'Blocked' and 'All' (M1-F10-AC01).

Rules: BR-219, VAL-25, VAL-26

#### FR-511: Resolve the preview when corrected to Whitelist Only
Deal User changes Transferability from Unrestricted to Whitelist Only and the preview resolves to 2 total obligations and Continue is enabled. Continue is enabled only once the other two answers are given. Otherwise the M1-F09 unresolved state applies. Realizes UJ-21. Covers M1-F10-SF01, planner FR-050.

**Consequences (testable):**
- After the correction the preview shows 2 total obligations (M1-F10-AC01).
- With all three answers given, Continue is enabled.
- With another answer missing, the M1-F09 unresolved state applies.

Rules: BR-218, BR-221

#### FR-512: Reject a profile saved with Unrestricted
The server rejects a profile saved with Transferability = Unrestricted and stores nothing. Realizes UJ-21. Covers M1-F10-SF01, planner FR-050.

**Consequences (testable):**
- A save request with Unrestricted returns a rejection.
- No profile data from that request is persisted.

Rules: BR-219, VAL-27

#### FR-513: Show 2 total and 2 blocking for Whitelist Only
With Transferability = Whitelist Only the preview shows 2 total and 2 blocking obligations and Continue is enabled. Realizes UJ-21. Covers M1-F10-SF02, planner FR-051.

**Consequences (testable):**
- Preview shows 2 total and 2 blocking (M1-F10-AC02).
- Continue is enabled.
- Counts come from the M1-F13 obligations logic and are persisted.

Rules: BR-218, BR-222, VAL-26

#### FR-514: Blocked state takes precedence over the unresolved state
With Transferability = Unrestricted, after the popup is acknowledged, the preview shows 'Blocked' and 'All' and Continue is disabled, whatever the other two answers are, including when they are unanswered. Realizes UJ-21. Covers M1-F10-SF02, planner FR-051.

**Consequences (testable):**
- Unrestricted with both other answers given: 'Blocked', 'All', Continue disabled.
- Unrestricted with the other answers unanswered: 'Blocked', 'All', Continue disabled (M1-F10-AC02).

Rules: BR-219, BR-221, VAL-26

#### FR-515: Display the step note throughout
The step note is displayed in every preview state. Realizes UJ-21. Covers M1-F10-SF02, planner FR-051.

**Consequences (testable):**
- The note is visible with Whitelist Only, with Unrestricted before and after the popup, and with unanswered answers (M1-F10-AC02, M1-F10-AC03).
- The note refers to Step 6 (Obligations).

Rules: BR-220

#### FR-516: Give consistent counts across answer combinations
Whitelist Only gives 2 total, 2 blocking and Continue enabled for either Token Representation Model and either Register Type. Unrestricted gives Blocked, all blocked and Continue disabled. Realizes UJ-21. Covers M1-F10-SF03, planner FR-052.

**Consequences (testable):**
- All four Token Representation Model and Register Type combinations show 2 total and 2 blocking with Whitelist Only (M1-F10-AC03).
- Unrestricted shows 'Blocked' and 'All' in each combination, with Continue disabled (M1-F10-AC03).

Rules: BR-218, BR-221

## 5. Business rules this feature owns

- BR-218 Obligation contributions are: Token Representation Model 0, Register Type 1 (either option), Whitelist Only 1. The total is 2 and all are blocking (planner BR-033).
  feature: m1-f10-transferability-rule-obligations-preview
  source: plan:02-master-prd/Master_PRD.md#BR-033
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-219 Unrestricted transferability is not permitted (planner BR-034, D-033). The workbook popup string is baselined although the Discussions V2 wording differs.
  feature: m1-f10-transferability-rule-obligations-preview
  source: plan:02-master-prd/Master_PRD.md#BR-034
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-220 The 'Step 6' reference in the step note is Obligations in the amended step order (planner BR-035, D-004, D-040).
  feature: m1-f10-transferability-rule-obligations-preview
  source: plan:02-master-prd/Master_PRD.md#BR-035
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-221 The Blocked state takes precedence over the unresolved state: with Unrestricted selected, the preview is Blocked even if other answers are unanswered.
  feature: m1-f10-transferability-rule-obligations-preview
  source: plan:02-master-prd/Master_PRD.md#M1-F10-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-25 The popup text is: 'Unrestricted transferability is not permitted. Please select "Whitelist Only" to proceed.'
  feature: m1-f10-transferability-rule-obligations-preview
  source: plan:02-master-prd/Master_PRD.md#M1-F10-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-26 Preview values are '-' while the popup is open, then 'Blocked' and 'All' for Unrestricted, and numeric totals for Whitelist Only.
  feature: m1-f10-transferability-rule-obligations-preview
  source: plan:02-master-prd/Master_PRD.md#M1-F10-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-27 The server rejects a profile saved with Transferability = Unrestricted and stores nothing.
  feature: m1-f10-transferability-rule-obligations-preview
  source: plan:02-master-prd/Master_PRD.md#M1-F10-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-67 When Transferability = Unrestricted is selected → the popup appears, Total obligations shows '-', Continue is disabled and Stakeholders is unreachable.
  feature: m1-f10-transferability-rule-obligations-preview
  source: plan:02-master-prd/Master_PRD.md#M1-F10-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-68 When OK is acknowledged on the popup → the dropdown stays on Unrestricted, the preview shows 'Blocked' and 'All', and Continue stays disabled.
  feature: m1-f10-transferability-rule-obligations-preview
  source: plan:02-master-prd/Master_PRD.md#M1-F10-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-69 When Unrestricted is corrected to Whitelist Only → the preview resolves to 2 total obligations and Continue is enabled.
  feature: m1-f10-transferability-rule-obligations-preview
  source: plan:02-master-prd/Master_PRD.md#M1-F10-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-70 When Unrestricted is corrected to Whitelist Only and not all three answers are given → the M1-F09 unresolved state applies and Continue is not enabled.
  feature: m1-f10-transferability-rule-obligations-preview
  source: plan:02-master-prd/Master_PRD.md#M1-F10-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-71 When Unrestricted is selected and the other two answers are unanswered → the preview shows 'Blocked' and 'All' and Continue is disabled.
  feature: m1-f10-transferability-rule-obligations-preview
  source: plan:02-master-prd/Master_PRD.md#M1-F10-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-72 When Whitelist Only is selected with any Token Representation Model and Register Type → the preview shows 2 total and 2 blocking and Continue is enabled.
  feature: m1-f10-transferability-rule-obligations-preview
  source: plan:02-master-prd/Master_PRD.md#M1-F10-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

None recorded.

## 9. Exceptions and error handling

- SC-73 When a profile is saved with Transferability = Unrestricted → the server rejects it and stores nothing.
  feature: m1-f10-transferability-rule-obligations-preview
  source: plan:02-master-prd/Master_PRD.md#M1-F10-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

- BR-222 Obligation counts come from the German-law obligations logic (M1-F13) and are persisted as obligationsTotal and obligationsBlocking.
  feature: m1-f10-transferability-rule-obligations-preview
  source: plan:02-master-prd/Master_PRD.md#M1-F10-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F09 (profile questionnaire, unresolved state, Continue rule) and M1-F13 (German-law obligations derivation).
- Module: M1-MOD-03 Jurisdictional Requirements Profile.
- Single POV user (D-003, BR-150).

**Open questions**
- None.

**Decisions**
- Resolved Q-64: The step note reads 'This profile drives the obligations reviewed in Step 6.' because Step 6 is Obligations in the amended step order (the M1-F10 spec still says Step 7; see PRD-AND-SPEC-UPDATES-NEEDED Part A) (product owner, via spec-m1-f10-transferability-rule-and-obligations-preview).
  feature: m1-f10-transferability-rule-obligations-preview
