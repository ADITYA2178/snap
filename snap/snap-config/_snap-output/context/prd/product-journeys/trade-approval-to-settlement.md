---
type: Product Journey
title: "Trade from B&D approval to settled or failed"
slug: trade-approval-to-settlement
status: proposed
source_commit: "planned by snapct-intake"
timestamp: 2026-12-09
---

# UJ-99: Trade from B&D approval to settled or failed
scope: product

**Entity:** Trade · **Goal:** Move one trade from B&D approval through investor acceptance to Settled, or to a failed state with retry.
source: plan:02-master-prd/Master_PRD.md#34-user-journeys (UJ-3, T11-T13); lifecycle across M3-F09, M3-F10, M3-F11 · planner ID: none (derived from status lifecycles)
lifecycle source: ST-32, ST-33, ST-34, ST-7, ST-50, ST-51, ST-52
verified: planned by snapct-intake · confirmed: needs-confirmation

## Swimlane

| Step | Persona | Feature | What happens | Status after | Handoff to |
|---|---|---|---|---|---|
| 1 | Deal User | m3-f09-settlement-approval-trade-grid | Approves the trade for B&D at Step 12 | B&D APPROVED (ST-32) | worker role |
| 2 | Deal User | m3-f09-settlement-approval-trade-grid | Initiates the trade; the funds check must pass | initiation requested | worker role |
| 3 | worker role | m3-f09-settlement-approval-trade-grid | Signs the initiation with the B&D key; the event is confirmed on chain | Awaiting acceptance (ST-33) | Investor |
| 4 | Investor | m3-f09-settlement-approval-trade-grid | Approves cash and accepts the trade from its own wallet | Accepted | Deal User |
| 5 | Deal User | m3-f10-atomic-dvp-execution | Clicks Settle on the accepted trade | settlement requested | worker role |
| 6 | worker role | m3-f10-atomic-dvp-execution | Sends the swap and indexes the confirmation on finalized blocks | Settled (ST-7) | none |

```mermaid
sequenceDiagram
  participant P0 as Deal User
  participant P1 as worker role
  participant P2 as Investor
  P0->>P1: 1. B&D APPROVED (ST-32)
  P0->>P1: 2. initiation requested
  P1->>P2: 3. Awaiting acceptance (ST-33)
  P2->>P0: 4. Accepted
  P0->>P1: 5. settlement requested
  P1->>P1: 6. Settled (ST-7)
```

## Alternate paths

- At step 3: no acceptance within 3 days → the trade expires (ST-34, ST-50) and the other trades continue.
- At step 6: the swap reverts for a business reason → the Deal User retries the same trade ID (ST-52).

## Error paths

- At step 2: investor EURD balance or approval is below the cash due → the initiation is refused (BR-340).
- At step 6: funds short → the investor is notified and the trade shows 'notified' (ST-51).
- At step 6: KMS or RPC error → the ChainInstruction returns to Queued, up to 3 times (BR-167).

## Rules applied

Cited from the feature pages and prd/product-rules.md: BR-338, BR-341, BR-342, BR-227, BR-143, BR-142, BR-167, BR-392, BR-393.
