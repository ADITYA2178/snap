---
type: Feature
title: "Atomic DvP execution"
slug: m3-f10-atomic-dvp-execution
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M3-F10
release: M3
origin: snapct-intake
owner: needs-confirmation
---

# Atomic DvP execution

## 1. Purpose and scope

This feature proves that bond and cash move together or not at all, and only to eligible wallets. It serves the Deal User, who settles each trade after the investor accepts it. It depends on M3-F09.

**In scope**
- Swap execution: one DVD Transfer Manager transaction per trade (M3-F10-SF01).
- Eligibility enforcement by the token against the Identity Registry and compliance (M3-F10-SF02).
- Settled status after the swap is confirmed on finalized blocks (M3-F10-SF03).

**Out of scope**
- Automatic swap. The Deal User must click Settle.
- A custom DvP contract (BR-218 in the plan).
- Settlement failure handling and retry (M3-F11).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Clicks Settle on a trade after the investor's acceptance. |
| Investor EOA | Approves cash and accepts the trade from own wallet before settlement. |
| worker role | Signs and sends the swap, and indexes the confirmation. |

## 3. Feature journeys

#### UJ-23: Settle an accepted trade atomically
scope: feature
feature: m3-f10-atomic-dvp-execution

**Actor:** Deal User · **Goal:** Settle one accepted trade so bond and cash move in one transaction.

1. The Deal User opens a trade that has funded cash, an investor cash approval, B&D initiation and investor acceptance.
2. The Deal User clicks Settle.
3. The system runs one DVD Transfer Manager swap that moves bond and cash together.
4. The system marks the trade Settled once the swap is confirmed on finalized blocks.

**Alternate paths**
- At step 2: the Deal User clicks Settle on an already settled trade → the system rejects it, the trade stays Settled, and the repeat is counted as a failed attempt with reason 'already settled'.

**Error paths**
- At step 3: a wallet is not in the Identity Registry → both legs revert.
- At step 3: the cash leg fails → no bonds move.

```mermaid
flowchart LR
  A[Settle click] --> B[DVD swap, one tx]
  B -->|all checks pass| C[Settled on finalized block]
  B -->|any check fails| D[Both legs revert]
```

## 4. Functional requirements

#### FR-520: Settle a trade in one swap
The Deal User can settle a trade in one DVD Transfer Manager transaction by clicking Settle after the investor's acceptance. Any failed check reverts both legs. Realizes UJ-23. Plan: FR-448 (SCO-FR-11, T11), M3-F10-SF01.

**Consequences (testable):**
- With funded cash, an investor cash approval, B&D initiation, investor acceptance and the Settle click, bond and cash move in one transaction (M3-F10-AC01).
- A cash-leg failure leaves no bonds moved (M3-F10-AC03).
- No swap runs without the Settle click.

Rules: BR-227, BR-228, BR-229, BR-143

#### FR-521: Revert a transfer to an unregistered wallet
The token reverts a transfer to a wallet that is not in the Identity Registry, so both legs revert. Realizes UJ-23. Plan: FR-449 (T12, S-15), M3-F10-SF02.

**Consequences (testable):**
- A trade attempted with a wallet not in the Identity Registry reverts both legs (M3-F10-AC02).
- The Hardhat invariant "unregistered transfer reverts" passes (S-15).

Rules: BR-142

#### FR-522: Revert a free transfer by an outsider wallet
A free transfer of the bond by an outsider wallet reverts. Realizes UJ-23. Plan: FR-452 (05_AC SE-08), M3-F10-SF02.

**Consequences (testable):**
- A direct transfer from an outsider wallet reverts and the balances do not change.

Rules: BR-142

#### FR-523: Mark the trade Settled
The system marks a trade Settled once the swap is confirmed on finalized blocks. Realizes UJ-23. Plan: FR-450 (T11), M3-F10-SF03.

**Consequences (testable):**
- The trade shows Settled after, and not before, finalized-block confirmation of the swap (M3-F10-AC01).

Rules: BR-168

#### FR-524: Reject a second settlement
The system rejects a second settlement of the same trade. The trade stays Settled and the repeat is counted as a failed attempt with reason 'already settled'. Realizes UJ-23. Plan: FR-451 (05_AC SE-03), M3-F10-SF03.

**Consequences (testable):**
- Re-triggering settlement on a Settled trade is rejected (M3-F10-AC04).
- The trade status remains Settled.
- The failed-attempt count increases by one with reason 'already settled'.

Rules: VAL-30

#### FR-525: Record settlement time on Amoy
The system records the time from finalized investor acceptance to the Settled status being shown, measured on Amoy, against a target of under 60 s. Realizes UJ-23. Plan: FR-453 (D-021), M3-F10-SF03.

**Consequences (testable):**
- A measured duration is recorded for the settlement run.
- A result over 60 s does not fail the run: the target is recorded, not a pass condition.

Rules: BR-146

## 5. Business rules this feature owns

- BR-227 The swap is never automatic. It runs only on the Deal User's Settle click after investor acceptance. The cash leg is EURD at par, 1:1 with the bond tokens.
  feature: m3-f10-atomic-dvp-execution
  source: plan:02-master-prd/Master_PRD.md#M3-F10-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-228 Both tokens must be on the same chain. This is a known limitation. (Plan: BR-217)
  feature: m3-f10-atomic-dvp-execution
  source: plan:02-master-prd/Master_PRD.md#M3-F10
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-229 No custom DvP contract is written. The DVD Transfer Manager is used. (Plan: BR-218)
  feature: m3-f10-atomic-dvp-execution
  source: plan:02-master-prd/Master_PRD.md#M3-F10
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-30 A settlement request for a trade that is already Settled is rejected with reason 'already settled'.
  feature: m3-f10-atomic-dvp-execution
  source: plan:02-master-prd/Master_PRD.md#M3-F10-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-77 When funded cash, an investor cash approval, B&D initiation, investor acceptance and the Settle click are all present → bond and cash move in one transaction and the trade is Settled.
  feature: m3-f10-atomic-dvp-execution
  source: plan:02-master-prd/Master_PRD.md#M3-F10-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-78 When a wallet in the trade is not in the Identity Registry → both legs revert.
  feature: m3-f10-atomic-dvp-execution
  source: plan:02-master-prd/Master_PRD.md#M3-F10-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-79 When the cash leg fails during settlement → no bonds move.
  feature: m3-f10-atomic-dvp-execution
  source: plan:02-master-prd/Master_PRD.md#M3-F10-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-80 When an outsider wallet makes a free transfer of the bond → the transfer reverts.
  feature: m3-f10-atomic-dvp-execution
  source: plan:02-master-prd/Master_PRD.md#M3-F10-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-81 When a trade settles on Amoy → the time from finalized acceptance to Settled is recorded against the 60 s target, and a miss does not fail the run.
  feature: m3-f10-atomic-dvp-execution
  source: plan:02-master-prd/Master_PRD.md#M3-F10-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-7 Trade: Accepted → Settled when the swap is confirmed on finalized blocks.
  feature: m3-f10-atomic-dvp-execution
  source: plan:02-master-prd/Master_PRD.md#M3-F10-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> Accepted
  Accepted --> Settled: swap confirmed on finalized blocks
  Settled --> Settled: repeat settle rejected
```

## 9. Exceptions and error handling

- SC-82 When settlement is re-triggered for a Settled trade → it is rejected, the trade stays Settled, and the repeat is counted as a failed attempt.
  feature: m3-f10-atomic-dvp-execution
  source: plan:02-master-prd/Master_PRD.md#M3-F10-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M3-F09 (settlement approval and trade grid). M3-F11 depends on this feature.
- Module: M3-MOD-05 Settlement (DvP). Priority Must. Confirmed by D-021.
- Definition of Done adds Hardhat invariants "no partial DvP" and "unregistered transfer reverts" (S-15), with results in the InfoSec evidence pack.

**Open questions**
None recorded.

**Decisions**
None recorded.
