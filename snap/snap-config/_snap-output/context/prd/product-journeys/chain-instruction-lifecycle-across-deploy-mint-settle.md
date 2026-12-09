---
type: Product Journey
title: "ChainInstruction from intent to confirmed event"
slug: chain-instruction-lifecycle-across-deploy-mint-settle
status: proposed
source_commit: "planned by snapct-intake"
timestamp: 2026-12-09
---

# UJ-100: ChainInstruction from intent to confirmed event
scope: product

**Entity:** ChainInstruction · **Goal:** Follow one on-chain action (deploy, register, mint, fund, settle) from the api role's recorded intent to a confirmed event.
source: plan:02-master-prd/Master_PRD.md#34-user-journeys (UJ-3, UJ-4); lifecycle across M2-F14, M2-F15, M3-F07, M3-F08, M3-F10, M3-F15 · planner ID: none (derived from status lifecycles)
lifecycle source: ST-53, ST-54, ST-55, ST-56, ST-57, ST-58; deployment ST-47 to ST-49
verified: planned by snapct-intake · confirmed: needs-confirmation

## Swimlane

| Step | Persona | Feature | What happens | Status after | Handoff to |
|---|---|---|---|---|---|
| 1 | Deal User | m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via | Requests an action (deploy, mint or settle); registration and funding start automatically | request accepted, 202 with operation id | api role |
| 2 | api role | m3-f15-worker-signing-policy-chaininstruction-processing | Writes the business change, the Queued ChainInstruction and the pending audit row in one commit | Queued (BR-155) | worker role |
| 3 | worker role | m3-f15-worker-signing-policy-chaininstruction-processing | Checks the signing policy, sets the nonce and signs with KMS | Signed (ST-53) | worker role |
| 4 | worker role | m3-f15-worker-signing-policy-chaininstruction-processing | Saves the tx hash, sends, then waits for the receipt | Broadcast, then Pending (ST-54, ST-55) | Token agent role |
| 5 | Token agent role | m2-f15-allocated-investor-on-chain-registration | Acts on chain as the only writer to the Identity Registry and the minter (registration and mint instructions) | on-chain effect applied | worker role |
| 6 | worker role | m3-f13-chain-orchestrator-reconciliation | Indexes the finalized event and matches it to the instruction | Confirmed (ST-56) | Deal User |
| 7 | Deal User | m3-f07-mint-execution-under-b-d-approval | Reads progress and the outcome; retries a failed mint manually | confirmed, or failed (ST-72) | none |

```mermaid
sequenceDiagram
  participant P0 as Deal User
  participant P1 as api role
  participant P2 as worker role
  participant P3 as Token agent role
  P0->>P1: 1. request accepted, 202 with operation id
  P1->>P2: 2. Queued (BR-155)
  P2->>P2: 3. Signed (ST-53)
  P2->>P3: 4. Broadcast, then Pending (ST-54, ST-55)
  P3->>P2: 5. on-chain effect applied
  P2->>P0: 6. Confirmed (ST-56)
  P0->>P0: 7. confirmed, or failed (ST-72)
```

## Alternate paths

- At step 3 or 4: a KMS or RPC call fails → back to Queued, at most 3 retries (ST-57, BR-167).

## Error paths

- At step 3: the request is off-policy → refused, alert and email to the Deal User (UJ-87).
- At step 6: the transaction reverts → no retry, alert raised (BR-167).
- At step 6: the transaction times out → shown as failed, not re-sent (ST-58).

## Rules applied

Cited from the feature pages and prd/product-rules.md: BR-154, BR-155, BR-156, BR-158, BR-167, BR-168, BR-392, BR-401.
