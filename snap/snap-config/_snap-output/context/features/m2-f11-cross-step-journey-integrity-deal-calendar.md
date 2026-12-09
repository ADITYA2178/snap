---
type: Feature
title: "Cross-step journey integrity Deal Calendar to Allocation to Review"
slug: m2-f11-cross-step-journey-integrity-deal-calendar
status: proposed
source_commit: none
timestamp: 2026-12-09
owner: needs-confirmation
ref: M2-F11
release: M2
origin: snapct-intake
---

# Cross-step journey integrity Deal Calendar to Allocation to Review

## 1. Purpose and scope

The feature proves that a deal moves intact from Deal Calendar through Termsheet, Jurisdictional Profile, Stakeholders, Transfer Controls and Allocation to the Review step. It also proves that invalid input blocks progress until it is corrected. It serves the Deal User. It adds no screen of its own: it checks the chaining of the step features. The six acceptance criteria are End-to-End, all P1. Journeys are automated with Playwright in Java and BDD (Given, When, Then) on the QA environment.

"Both test data sets" means two synthetic data sets, one per registrar type (Central Registrar and Crypto Securities Registrar). Each is a full set of Termsheet, Jurisdictional Profile, Stakeholders, Transfer Controls and Allocation values.

**In scope**
- Stakeholder chain journey (M2-F11-SF01).
- Transfer Controls chain journey (M2-F11-SF02).
- Allocation journey and tamper resistance (M2-F11-SF03).
- Register Type change as the only upstream-change invalidation asserted here.

**Out of scope**
- Review step content (M3).
- Termsheet and Jurisdictional field rules (M1). The ISIN and transferability error texts belong to M1.
- Invalid ISIN and invalid wallet "stated errors" are not reproduced here. They belong to M1 and M2-F04.
- Other upstream-change invalidations stay with the step specs.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Moves one deal through the steps, also called syndicate manager in the Allocation criteria. Single authenticated POV user, no roles (BR-150). |

## 3. Feature journeys

#### UJ-50: Stakeholder chain
scope: feature
feature: m2-f11-cross-step-journey-integrity-deal-calendar

**Actor:** Deal User · **Goal:** Carry a deal from Deal Calendar to a complete Stakeholders step and hand off to Transfer Controls.

1. The user creates a deal from Deal Calendar and completes the Termsheet (0 blocking errors, Continue enabled).
2. The Jurisdictional Requirements Profile shows the governing law.
3. Stakeholders opens with exactly seven cards, including the derived registrar. The Issuer card is auto-fetched and disabled.
4. The user completes the other six roles with seven unique format-valid wallets.
5. The counter shows 'Wallets captured: 7 / 7' and Continue is enabled.
6. The deal reaches Transfer Controls with Termsheet, Jurisdictional Profile and Stakeholders each 'Complete'.

**Alternate paths**
- At step 3: the registrar type is the other one → the chosen registrar is the seventh card and the other never appears.
- After step 6: Register Type changes → the registrar card is replaced with an empty one and Stakeholders loses 'Complete'.

**Error paths**
- At step 4: a wallet is invalid → the stated field error shows and the user stays on Stakeholders.

```mermaid
flowchart LR
  A[Deal Calendar] --> B[Termsheet] --> C[Jurisdictional Profile] --> D[Stakeholders 7/7] --> E[Transfer Controls]
```

#### UJ-51: Transfer Controls chain
scope: feature
feature: m2-f11-cross-step-journey-integrity-deal-calendar

**Actor:** Deal User · **Goal:** Pass the first three steps and complete Transfer Controls with no validation error.

1. The new deal passes Termsheet, Jurisdictional Requirements Profile and Stakeholders, each 'Complete' in turn.
2. Transfer Controls shows Eligibility Policy Professional Only (disabled), Lock-up Days 0 (disabled) and the settlement date.
3. The user enters a transfer note and switches all three compliance controls on.
4. The step is 'Complete'. Every step from Termsheet to Transfer Controls is 'Complete'.

**Alternate paths**
- None recorded.

**Error paths**
- At step 1: an invalid ISIN on Termsheet or an invalid wallet on Stakeholders → the stated error shows and the next step is unreachable until a valid value is entered.
- At step 1: Unrestricted is selected for Transferability Model → an error popup shows, Continue is disabled and Transfer Controls is unreachable until Whitelist Only is selected.

```mermaid
flowchart LR
  A[Termsheet] --> B[Jurisdictional Profile] --> C[Stakeholders] --> D[Transfer Controls] --> E[Complete]
```

#### UJ-52: Allocation and tamper resistance
scope: feature
feature: m2-f11-cross-step-journey-integrity-deal-calendar

**Actor:** Deal User · **Goal:** Complete Allocation and reach Review with the deal identifiers unchanged.

1. The user opens Allocation. Every Allocation record field is auto-generated, disabled and refuses input.
2. Pricing Date, Trade Date and Settlement Date carry the Termsheet dates and are disabled.
3. The user enters Final Issuance Amount and two complete valid investor rows that sum to the target.
4. No validation message shows. Total equals target with a MATCH badge and Continue is enabled.
5. The user continues to Review. Deal ID, Tranche ID and Correlation ID are carried unchanged.

**Alternate paths**
- At step 1: Allocation ID, Allocation Source or Settlement Date is tampered with → the system values are kept.

**Error paths**
- At step 3: a row has a malformed wallet → the wallet and 'Required field' errors show, Continue is disabled and Review is never displayed.
- At step 3: an Investor LEI is malformed → 'Invalid LEI format' shows with 'Fix invalid allocation row values' beside Continue.
- At step 4: the row is corrected but still under-allocated → Reconciliation ends on MISMATCH with the signed difference shown and Continue is disabled.

```mermaid
flowchart LR
  A[Allocation] --> B{Total = target?}
  B -- MATCH --> C[Continue] --> D[Review]
  B -- MISMATCH --> A
```

## 4. Functional requirements

#### FR-617: Stakeholder chain hand-off
The Deal User can take a deal created from Deal Calendar through Termsheet and the Jurisdictional Requirements Profile to a complete seven-card stakeholder set. Termsheet, Jurisdictional Profile and Stakeholders are each marked 'Complete' on hand-off to Transfer Controls. Realizes UJ-50. Planner ref FR-292 (M2-F11-SF01; AC01, AC02).

**Consequences (testable):**
- Termsheet values reach the Jurisdictional Requirements Profile, which shows the governing law.
- Stakeholders opens with exactly seven cards, including the derived registrar.
- The Issuer card is auto-fetched and disabled throughout.
- With seven unique format-valid wallets the counter reads 'Wallets captured: 7 / 7' and Continue is enabled.
- Termsheet, Jurisdictional Profile and Stakeholders each show 'Complete' at the hand-off.
- With either registrar type, the chosen registrar is the seventh card and the other never appears.

Rules: BR-297, VAL-70

#### FR-618: Register Type change invalidates Stakeholders
The Deal User sees Stakeholders lose its 'Complete' status when Register Type changes after Stakeholders is complete. Realizes UJ-50. Planner ref FR-293 (M2-F11-SF01; AC02).

**Consequences (testable):**
- The registrar card is replaced with an empty card.
- The counter drops to 'Wallets captured: 6 / 7'.
- Continue is disabled.
- The 'Complete' marking is removed.
- The other six cards keep their values.

Rules: BR-298

**Out of Scope:** Invalidation caused by upstream changes other than Register Type.

#### FR-619: Transfer Controls defaults and completion
The Deal User reaches Transfer Controls from a new deal with fixed defaults and can complete the step. Realizes UJ-51. Planner ref FR-294 (M2-F11-SF02; AC03).

**Consequences (testable):**
- Eligibility Policy is Professional Only and disabled.
- Lock-up Days is 0 and disabled.
- The settlement date is shown.
- After a transfer note is entered and all three compliance controls are on, the step is 'Complete'.
- Every step from Termsheet to Transfer Controls is 'Complete'.
- No validation error shows along the journey.

Rules: BR-297

#### FR-620: Invalid input holds the user on the step
The Deal User is held on Termsheet or Stakeholders when input is invalid. Realizes UJ-51. Planner ref FR-295 (M2-F11-SF02; AC04).

**Consequences (testable):**
- An invalid ISIN on Termsheet shows its stated field error and the user stays on Termsheet.
- An invalid wallet on Stakeholders shows its stated field error and the user stays on Stakeholders.
- The next step is unreachable until a valid value is entered.
- After correction the next step displays and the corrected step is 'Complete'.

Rules: BR-297, VAL-70

**Out of Scope:** The wording of the ISIN and wallet errors. M1 and M2-F04 own it.

#### FR-621: Unrestricted transferability blocks the journey
The Deal User cannot pass the Jurisdictional Requirements Profile while Transferability Model is Unrestricted. Realizes UJ-51. Planner ref FR-296 (M2-F11-SF02; AC04).

**Consequences (testable):**
- Selecting Unrestricted raises an error popup.
- Continue is disabled.
- Transfer Controls is unreachable.
- Selecting Whitelist Only removes the block.
- The popup text is the M1-F10 string (D-43).

Rules: BR-297, VAL-71

#### FR-622: Complete Allocation advances to Review
The Deal User can complete Allocation and advance to Review with the identifiers unchanged. Realizes UJ-52. Planner ref FR-297 (M2-F11-SF03; AC05).

**Consequences (testable):**
- Every Allocation record field is auto-generated, disabled and refuses input.
- Pricing Date, Trade Date and Settlement Date carry the Termsheet dates and are disabled.
- With Final Issuance Amount and two valid investor rows that sum to the target, no validation message shows.
- Total equals target and the MATCH badge shows.
- Continue is enabled and advances to Review.
- Deal ID, Tranche ID and Correlation ID are unchanged in Review.

Rules: BR-297, VAL-73

**Out of Scope:** Review step content (M3). Q-10 records where the M2 journey ends.

#### FR-623: Allocation tamper resistance and blocking
The system keeps system-generated Allocation values when they are tampered with, and no invalid or under-allocated row reaches Review. Realizes UJ-52. Planner ref FR-298 (M2-F11-SF03; AC06).

**Consequences (testable):**
- Tampering with Allocation ID, Allocation Source or Settlement Date leaves the system values.
- A row with a malformed wallet shows '0x + 40 hexadecimal characters' and 'Required field'.
- With such a row Continue is disabled, the user stays on Allocation and Review is never displayed.
- A malformed Investor LEI shows 'Invalid LEI format' with 'Fix invalid allocation row values' beside Continue.
- A corrected but under-allocated row ends on MISMATCH with the signed difference shown.
- A MISMATCH disables Continue.

Rules: BR-297, BR-299, VAL-72, VAL-73

## 5. Business rules this feature owns

- BR-297 A downstream step is reachable only when its upstream step is valid and Complete. (Planner BR-127)
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#BR-127
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-298 Changing an upstream value that affects a derived downstream value invalidates the downstream Complete status. (Planner BR-128)
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#BR-128
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-299 The server rejects tampering with system-generated Allocation fields (Allocation ID, Allocation Source, Settlement Date) and keeps the system values.
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC06
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-70 Stakeholders has exactly seven cards. Continue is enabled only when seven unique format-valid wallets are captured ('Wallets captured: 7 / 7').
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-71 Unrestricted for Transferability Model is refused with an error popup. Whitelist Only is the accepted value.
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-72 An Allocation row wallet must be 0x + 40 hexadecimal characters and Required. An Investor LEI must have a valid format ('Invalid LEI format').
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC06
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-73 Allocation reconciles to MATCH only when the investor total equals the target exactly. Otherwise it shows MISMATCH with the signed difference and Continue is disabled.
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-188 When a deal created from Deal Calendar passes Termsheet, the Jurisdictional Profile and a seven-card Stakeholders set with seven valid unique wallets → Continue is enabled and Transfer Controls opens with the three prior steps 'Complete'.
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-189 When the chain runs with each registrar type and each synthetic data set → the chosen registrar is the seventh card, the other never appears, the Issuer card stays auto-fetched and disabled, and the chain completes to Transfer Controls.
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-190 When Register Type changes after Stakeholders is complete → the registrar card is empty, the counter reads 'Wallets captured: 6 / 7', Continue is disabled, 'Complete' is removed and the other six cards keep their values.
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-191 When a new deal reaches Transfer Controls → Eligibility Policy is Professional Only (disabled), Lock-up Days is 0 (disabled) and the settlement date shows. A transfer note and three compliance controls on complete the step.
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-192 When Allocation has auto-generated disabled record fields and two valid investor rows summing to the target → MATCH shows, Continue is enabled and Review opens with Deal ID, Tranche ID and Correlation ID unchanged.
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-19 Stakeholders step: Complete → not Complete when Register Type changes after completion
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#BR-128
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-20 Allocation reconciliation: MISMATCH → MATCH when the investor total equals the target
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC06
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> Complete
  Complete --> NotComplete: Register Type changes
  NotComplete --> Complete: registrar card filled
```

## 9. Exceptions and error handling

- SC-193 When Termsheet has an invalid ISIN and the user tries to proceed → the stated field error shows, the user stays on Termsheet and the next step is unreachable until a valid value is entered.
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-194 When Stakeholders has an invalid wallet and the user tries to proceed → the stated field error shows, the user stays on Stakeholders and Transfer Controls is unreachable until a valid value is entered.
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-195 When Unrestricted is selected for Transferability Model → an error popup shows, Continue is disabled and Transfer Controls is unreachable until Whitelist Only is selected.
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-196 When Allocation ID, Allocation Source or Settlement Date is tampered with → the field keeps its system value.
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC06
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-197 When an Allocation row is incomplete with a malformed wallet → '0x + 40 hexadecimal characters' and 'Required field' show, Continue is disabled, the user stays on Allocation and Review is never displayed.
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC06
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-198 When an Investor LEI is malformed → 'Invalid LEI format' shows with 'Fix invalid allocation row values' beside Continue.
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC06
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-199 When a row is corrected but the allocation is still under the target → Reconciliation ends on MISMATCH with the signed difference shown and Continue is disabled.
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
  source: plan:02-master-prd/Master_PRD.md#M2-F11-AC06
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F10, M1-F01, M2-F05, M2-F07 and M2-F09. M3-F01 (Review step) depends on this feature.
- Field errors originate in the owning step features (M1, M2-F04, M2-F05, M2-F09). This feature verifies chaining only.
- The workflow rail shows 'Complete' status per step.
- Definition of Done: Global DoD (BR-161) plus automated journeys (Playwright in Java, BDD) on the QA environment covering TS-097 to TS-104, green on both synthetic data sets.
- Authorization: single POV user (BR-150). Tamper rejection of system-generated fields is server-side (BR-160).

**Open questions**
- Related open question: Q-10 (defined in prd/assumptions-log.md).

**Decisions**
- D-43 The Unrestricted-transferability popup text is governed by M1-F10: 'Unrestricted transferability is not permitted. Please select "Whitelist Only" to proceed.' Two other wordings exist (this workbook, Discussions log V2). Recorded as written (D-007).
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
- Resolved Q-104: The Master PRD wording applies: the settlement date is shown on Transfer Controls and a complete Allocation enables Continue (not Next) (product owner, via spec-m2-f11-cross-step-journey-integrity).
  feature: m2-f11-cross-step-journey-integrity-deal-calendar
