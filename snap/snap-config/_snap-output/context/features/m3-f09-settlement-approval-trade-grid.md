---
type: Feature
title: "Settlement approval & trade grid"
slug: m3-f09-settlement-approval-trade-grid
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M3-F09
release: M3
origin: snapct-intake
owner: needs-confirmation
---

# Settlement approval & trade grid

## 1. Purpose and scope

Presents one trade per allocation and captures the approvals that come before atomic settlement. It serves the Deal User acting for B&D (M3-F09-US01). Settlement itself is M3-F10.

**In scope**
- Investor eligibility view (whitelist / eligibility registry).
- Trade grid, one trade per allocation (Step 13 Initiate DVD Transaction): Total Supply, Total Trades, Settled and Pending counters, trade status READY / SETTLED, Initiate Settlement.
- Step 12 B&D Approval: per investor the allocation, token quantity, LEI, investor-approved time, "Bonds to deliver" quantity, an Approve action, status AWAITING B&D APPROVAL / B&D APPROVED.
- Pre-trade funds check.
- B&D initiation signed by the worker.
- Awaiting acceptance state, with a 3-day timeout.
- Per trade, instructions for a scripted investor wallet.

**Out of scope**
- Investor UI and Connect Wallet. The deck's Investor Portal page is a reference mock only (D-020).
- The deck's Open investor portal and Save Deal. Auto-save replaces Save Deal.
- Allocation-change approval reset (M3-F09-SF05, not built).
- Atomic DvP execution (M3-F10).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Views the trade grid and the pending-trades counter, approves for B&D (Step 12), runs the funds check, and initiates settlement (Step 13). |
| Investor EOA (system actor) | Approves cash and accepts the trade on chain from its own wallet. Not through the orchestrator. |
| Worker role (system actor) | Signs the B&D initiation with the B&D key and detects investor events from finalized chain blocks. |

## 3. Feature journeys

#### UJ-65: Approve and initiate a trade
scope: feature
feature: m3-f09-settlement-approval-trade-grid

**Actor:** Deal User · **Goal:** Initiate a trade for each allocation so that settlement starts only when funds and approvals exist.

1. Step 12 opens after the mint is confirmed and funding is complete. One trade exists per allocation.
2. The Deal User approves each investor row for B&D. Status moves from AWAITING B&D APPROVAL to B&D APPROVED.
3. The grid shows Total Supply, Total Trades, Settled and Pending counters and a status per trade.
4. The Deal User initiates a trade. The funds check passes.
5. The worker signs the initiation with the B&D key. The trade waits in Awaiting acceptance.
6. The investor accepts from the investor's own wallet. The platform detects it from finalized chain events.

**Alternate paths**
- At step 6: no acceptance → the trade stays in Awaiting acceptance and other trades continue. After 3 days from confirmed initiation it expires.

**Error paths**
- At step 4: the investor's EURD balance or approval is below the cash due → the initiation is refused.
- At step 3: required approvals are missing → Initiate Settlement is disabled.

```mermaid
flowchart LR
  A[Step 12 opens] --> B[B&D approves] --> C[Funds check] --> D[Worker signs initiation] --> E[Awaiting acceptance] --> F[Investor accepts on chain]
  C -- short --> X[Refused]
  E -- 3 days --> Y[Expired]
```

## 4. Functional requirements

#### FR-657: One trade per allocation
The system creates one trade per allocation when Step 12 opens, after the mint is confirmed and funding is complete. Realizes UJ-65. Planner ref FR-441, FR-14; M3-F09-SF01.

**Consequences (testable):**
- The grid has one trade per allocation row.
- Each trade token quantity equals its Allocation Amount in wei.
- The trade quantities sum to the minted supply.
- Step 12 does not create trades before the mint is confirmed and funding is complete.

Rules: BR-339, BR-340, VAL-90

#### FR-658: Pre-trade funds check
The Deal User cannot initiate a trade unless the funds check passes. Realizes UJ-65. Planner ref FR-442; M3-F09-SF02.

**Consequences (testable):**
- The check reads the investor's EURD balance and the approval to the DVD Transfer Manager.
- Each must be at least the cash due.
- A short balance refuses the trade.
- A missing or short approval refuses the trade.

Rules: BR-340, VAL-88

#### FR-659: B&D initiation
The Deal User initiates a trade for B&D. The worker signs the initiation with the B&D key. Realizes UJ-65. Planner ref FR-443, FR-18; M3-F09-SF03.

**Consequences (testable):**
- The initiation is signed with the B&D key by the worker, not by the api role.
- After initiation the trade is in Awaiting acceptance.
- Investor acceptance is detected from finalized chain events.
- No investor UI or Connect Wallet exists.
- The orchestrator does not settle for the investor.

Rules: BR-338, BR-343

#### FR-660: Initiate Settlement gating
The Deal User sees Initiate Settlement disabled until the required approvals exist. Realizes UJ-65. Planner ref FR-444; M3-F09-SF03.

**Consequences (testable):**
- With a missing approval the control is disabled.
- Investor approval without B&D approval leaves it disabled.

Rules: VAL-89

#### FR-661: Awaiting acceptance state and timeout
A trade without investor acceptance stays in Awaiting acceptance and does not block other trades. Realizes UJ-65. Planner ref FR-445; M3-F09-SF04.

**Consequences (testable):**
- An unaccepted trade stays in Awaiting acceptance.
- Other trades proceed while it waits.
- A trade not accepted 3 days (72 hours) after confirmed initiation is marked expired.
- An expiry does not change other trades.

Rules: BR-341

#### FR-662: Allocation-change approval reset (not built)
Not built. The allocation is locked from sign-off and cannot change once an approval exists, so no reset occurs. Realizes UJ-65. Planner ref FR-446 (withdrawn by the product owner); M3-F09-SF05.

**Consequences (testable):**
- The allocation cannot change after an approval exists.
- No allocation version increase or approval reset is built in this feature.

Rules: BR-342

**Out of Scope:** the allocation-version increase and approval reset.

#### FR-663: Pending-trades counter
The Deal User sees a pending-trades counter on the trade grid. Realizes UJ-65. Planner ref FR-447; M3-F09-SF01.

**Consequences (testable):**
- The grid shows a Pending counter next to Total Supply, Total Trades and Settled.

Rules: BR-340

## 5. Business rules this feature owns

- BR-338 The orchestrator never settles on behalf of the investor (planner BR-215).
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#M3-F09
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-339 The eligible set is the wallets on the whitelist (eligibility registry), that is, the registered wallets (planner BR-216, SE-10, D-018).
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#M3-F09
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-340 A trade token quantity is its Allocation Amount in wei. Cash due is the Allocation Amount at par, 1:1 with the bond tokens, in EURD's smallest unit.
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#M3-F09-sf01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-341 An initiated trade not accepted within 3 days (72 hours) of the confirmed initiation times out and is marked expired, without affecting other trades.
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#M3-F09-sf04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-342 The allocation is locked from sign-off and cannot change once an approval exists (SE-11).
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#M3-F09-sf05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

Product rules obeyed: BR-143, BR-153, BR-154, BR-158, BR-167.

## 6. Critical validations

- VAL-88 Before initiation, the investor's EURD balance and the approval to the DVD Transfer Manager must each be at least the cash due. A short trade or a missing approval is refused.
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#M3-F09-sf02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-89 Initiate Settlement is disabled until the required approvals exist. Investor approval alone is not enough without B&D approval (SE-01, SE-02).
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#M3-F09-sf03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-90 There is one trade per allocation row, and the trade quantities sum to the minted supply (trade-to-allocation reconciliation).
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#M3-F09-ac04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-253 When the trade grid is shown for the created trades → there is one trade per allocation row and the trade quantities sum to the minted supply (M3-F09-AC04).
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#M3-F09-ac04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-254 When approvals are missing and the user views Initiate Settlement → it is disabled (M3-F09-AC03).
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#M3-F09-ac03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-255 When the investor has approved but B&D has not → Initiate Settlement stays disabled (SE-01, SE-02).
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#M3-F09-ac03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-256 When there is no investor acceptance → the trade stays in Awaiting acceptance and other trades are not blocked (M3-F09-AC02).
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#M3-F09-ac02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-257 When 3 days pass after confirmed initiation with no acceptance → the trade expires without blocking other trades (M3-F09-AC02).
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#M3-F09-ac02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-32 Trade (Step 12): AWAITING B&D APPROVAL → B&D APPROVED when the Deal User uses the Approve action.
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#m3-f09
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-33 Trade: B&D APPROVED → Awaiting acceptance when the B&D initiation is confirmed on chain.
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#m3-f09-sf04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-34 Trade: Awaiting acceptance → expired when 3 days pass after confirmed initiation without investor acceptance.
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#m3-f09-sf04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> AwaitingBDApproval
  AwaitingBDApproval --> BDApproved
  BDApproved --> AwaitingAcceptance
  AwaitingAcceptance --> Expired
```

## 9. Exceptions and error handling

- SC-258 When the investor's EURD balance is below the cash due → the trade initiation is refused by the pre-trade check (M3-F09-AC01).
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#m3-f09-ac01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-259 When the approval to the DVD Transfer Manager is missing or below the cash due → the trade initiation is refused by the pre-trade check (M3-F09-AC01).
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#m3-f09-ac01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

- BR-343 The platform detects the investor's cash approval and acceptance from finalized chain events. It does not move investor cash or accept for the investor.
  feature: m3-f09-settlement-approval-trade-grid
  source: plan:02-master-prd/Master_PRD.md#m3-f09-sf04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M3-F07 (mint) and M3-F08 (mock cash funding and gas top-up).
- Module: M3-MOD-05 Settlement (DvP). Next feature: M3-F10.
- There is no investor UI in the POV (D-020). Investor acceptance is an on-chain action from a scripted EOA.
- The screen shows per trade the instructions for a scripted investor wallet.
- Failure and retry handling follows BR-167.

**Open questions**
- None.

**Decisions**

- Resolved Q-121: The allocation-change approval reset (FR-446) is not built because the allocation is locked from sign-off and cannot change once an approval exists (product owner, via spec-m3-f08-settlement-approval-and-trade-grid).
  feature: m3-f09-settlement-approval-trade-grid
