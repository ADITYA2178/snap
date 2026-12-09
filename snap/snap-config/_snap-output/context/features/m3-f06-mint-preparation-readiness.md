---
type: Feature
title: "Mint preparation and readiness"
slug: m3-f06-mint-preparation-readiness
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M3-F06
release: M3
origin: snapct-intake
owner: needs-confirmation
---

# Mint preparation and readiness

## 1. Purpose and scope

Mint preparation is Step 11 (preparation part). It makes sure minting happens only when the deal is signed, deployed and registered, for exactly the allocated supply. It serves the Deal User (user story M3-F06-US01).

**In scope**
- Readiness checks (M3-F06-SF01).
- Mint Instruction Snapshot (M3-F06-SF02).
- Supply reconciliation: supply = Final Issuance Amount x 10^18 wei (18 decimals), equal to the supply cap frozen at deployment (M3-F06-SF03).

**Out of scope**
- Minting itself (M3-F07).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | See the four readiness conditions and the READY state. Open the Mint Instruction Snapshot when READY. |
| The system (mint API) | Rejects mint requests for an unsigned deal or unmet conditions and audits the refusal. |

## 3. Feature journeys

#### UJ-8: Check readiness and review the mint snapshot
scope: feature
feature: m3-f06-mint-preparation-readiness

**Actor:** Deal User · **Goal:** Confirm the deal is ready to mint the correct supply once.

1. The Deal User opens the Mint page (Step 11).
2. The page shows each of the four readiness conditions as met or not met.
3. All four are met, so the state is READY and the Mint action is enabled.
4. The page shows the Mint Instruction Snapshot.

**Alternate paths**
- At step 3: one or more conditions are not met → the state is not READY and the Mint action stays disabled.

**Error paths**
- At step 3: the supply differs from the supply cap frozen at deployment → the deal is not ready.

```mermaid
flowchart LR
  A[Open Mint page] --> B[Four checks shown] --> C{All met?}
  C -- yes --> D[READY, snapshot shown]
  C -- no --> E[Not READY, Mint disabled]
```

#### UJ-9: Mint request refused by the API
scope: feature
feature: m3-f06-mint-preparation-readiness

**Actor:** Deal User · **Goal:** Learn why a mint request was refused.

1. A mint request reaches the mint API for a deal.
2. The API checks that the deal is signed and the four conditions are met.
3. The API rejects the request and names the failed conditions.
4. The system audits the refusal under the acting user.

**Alternate paths**
- None recorded.

**Error paths**
- At step 2: the deal is unsigned → the request is rejected.

```mermaid
flowchart LR
  A[Mint request] --> B{Signed and four met?}
  B -- no --> C[Reject, name failed conditions, audit]
  B -- yes --> D[Continue to M3-F07]
```

## 4. Functional requirements

#### FR-464: Show mint readiness
The Deal User can see mint readiness as four conditions: signed deal, deployed suite, completed investor registration and reconciled allocation. Realizes UJ-8. Planner ref: FR-428 (05_AC MI-01), sub-feature M3-F06-SF01.

**Consequences (testable):**
- Each of the four conditions shows met or not met.
- The state is READY only when all four are met.
- The Mint action is disabled until the state is READY (M3-F06-AC02).
- The page shows token supply, issuance amount, executed-at time and transaction hash after execution (M3-F07).

Rules: BR-177, BR-178, BR-184, VAL-2

**Out of Scope:** Executing the mint (M3-F07).

#### FR-465: Show the Mint Instruction Snapshot
The Deal User can see a Mint Instruction Snapshot when the state is READY. Realizes UJ-8. Planner ref: FR-429 (MI-07), sub-feature M3-F06-SF02.

**Consequences (testable):**
- The snapshot is visible when the state is READY (M3-F06-AC04).
- The snapshot is not shown when the state is not READY.
- The snapshot shows Deal ID, Tranche ID and Correlation ID.
- The snapshot shows the deployed token address and the B&D wallet that receives the tokens.
- The snapshot shows the supply in wei, the issuance amount and the 'Termsheet SHA'.

Rules: BR-181, BR-183

#### FR-466: Reconcile supply to the frozen cap
The system sets the supply to mint to the Final Issuance Amount from the Allocation screen multiplied by 10^18 wei, and compares it with the supply cap frozen at deployment. Realizes UJ-8. Planner ref: FR-430 (SCO-FR-13; T10), sub-feature M3-F06-SF03.

**Consequences (testable):**
- Supply in wei = Final Issuance Amount x 10^18.
- Supply equals the supply cap frozen at deployment (M3-F06-AC01).
- A supply that differs from the cap is not ready.
- A mint above the cap is impossible.

Rules: BR-179, BR-180, VAL-3

#### FR-467: Reject unready mint requests
The mint API rejects a mint request for an unsigned deal or for a deal whose four readiness conditions are not all met. Realizes UJ-9. Planner ref: FR-431 (MI-08), sub-feature M3-F06-SF01.

**Consequences (testable):**
- A request for an unsigned deal is rejected (M3-F06-AC03).
- A request with any unmet condition is rejected.
- The rejection names the failed conditions.
- The refusal is audited under the acting user.

Rules: BR-182, VAL-4, BR-151, BR-153

## 5. Business rules this feature owns

- BR-177 Mint readiness is the four conditions only: signed deal, deployed suite, completed investor registration and reconciled allocation. (FR-428, 05_AC MI-01)
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-178 The state is READY only when all four conditions are met, and the Mint action stays disabled until then. (FR-428, M3-F06-AC02)
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-179 The supply to mint is the Final Issuance Amount from the Allocation screen multiplied by 10^18 wei (18 decimals). (FR-430)
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-180 Supply is fixed at deployment as the Final Issuance Amount x 10^18 wei, and a mint above the cap is impossible. (BR-210)
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-181 The Mint Instruction Snapshot is shown only when the state is READY. (FR-429)
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-182 A refused mint request is audited under the acting user. (FR-431, MI-08)
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-183 The snapshot names the B&D wallet as the receiver of the minted tokens. (FR-429)
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-184 The seven UI-deck checks of Step 11 are test data fields and are not readiness conditions. (FR-428 as amended)
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-2 Each of the four readiness conditions is evaluated and shown as met or not met. (FR-428)
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-3 A supply that differs from the supply cap frozen at deployment is not ready. (FR-430)
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-4 The mint API rejects a request for an unsigned deal or with any readiness condition not met, and names the failed conditions. (FR-431)
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-7 When all four readiness conditions are met → the state is READY and the Mint action is enabled.
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-8 When any readiness condition is not met and the user opens Mint → the state is not READY and the Mint action is disabled.
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-9 When the state is READY and the page is opened → the Mint Instruction Snapshot is visible.
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-10 When the state is not READY → the Mint Instruction Snapshot is not shown.
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-11 When a deployed suite is checked → supply equals the Final Issuance Amount x 10^18 wei and the supply cap frozen at deployment.
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-1 Mint readiness: not READY → READY when all four readiness conditions are met.
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-2 Mint readiness: READY → not READY when a condition is not met, including a supply that differs from the frozen cap.
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> NotReady
  NotReady --> READY: four conditions met
  READY --> NotReady: a condition not met
```

## 9. Exceptions and error handling

- SC-12 When the mint API is called for an unsigned deal → the request is rejected.
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-13 When the mint API is called and any of the four conditions is not met → the request is rejected and the failed conditions are named.
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-14 When the mint API refuses a request → the refusal is audited under the acting user.
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-15 When the supply differs from the supply cap frozen at deployment → readiness reports not ready.
  feature: m3-f06-mint-preparation-readiness
  source: plan:02-master-prd/Master_PRD.md#M3-F06-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M3-F05 (signed deal and code preview), M2-F14 (suite deployment, supply cap) and M2-F15 (investor registration).
- Module: M3-MOD-04 Mint. Priority: Must. Status: Derived, confirmed (D-005).
- Product rules that apply: BR-153 (mint refused without approval), BR-151 (deny-by-default, acting user recorded), BR-158 (long-running actions return 202).

**Open questions**
- None.

**Decisions**
- Resolved Q-45: Mint readiness is the four conditions only (signed deal, deployed suite, completed investor registration, reconciled allocation); the seven UI-deck checks are test data fields and are not used (product owner, via spec-m3-f05-mint-preparation-and-readiness).
  feature: m3-f06-mint-preparation-readiness
- Resolved Q-46: The supply to mint and the frozen cap are the Final Issuance Amount multiplied by 10^18 wei; the notional divided by denomination rule is dropped (product owner, via spec-m3-f05-mint-preparation-and-readiness).
  feature: m3-f06-mint-preparation-readiness
- Resolved Q-47: An allocation counts as reconciled when the saved rows total equals the saved Final Issuance Amount, as in M2-F13 (product owner, via spec-m3-f05-mint-preparation-and-readiness).
  feature: m3-f06-mint-preparation-readiness

## Retired

None.
