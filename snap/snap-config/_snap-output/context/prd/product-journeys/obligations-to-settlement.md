---
type: Product Journey
title: "Obligations resolved to trades settled"
slug: obligations-to-settlement
status: proposed
source_commit: "planned by snapct-intake"
timestamp: 2026-12-09
---

# UJ-97: Obligations resolved to trades settled
scope: product

**Entity:** Deal · **Goal:** Resolve obligations, sign off, deploy and mint, fund cash, initiate trades, and settle or retry them.
source: plan:02-master-prd/Master_PRD.md#34-user-journeys (UJ-3) · planner ID: UJ-3
lifecycle source: plan:02-master-prd/Master_PRD.md#34-user-journeys (UJ-3); BR-250 (DRAFT, SIGNED), ST-59, ST-1, ST-2, ST-70 to ST-73
verified: planned by snapct-intake · confirmed: needs-confirmation

## Swimlane

| Step | Persona | Feature | What happens | Status after | Handoff to |
|---|---|---|---|---|---|
| 1 | Deal User | m3-f02-obligations-resolution-overrides | Resolves or overrides each obligation at Step 6 | obligations met or overridden (ST-43, ST-44) | none |
| 2 | Deal User | m3-f01-review-step | Reads the read-only Review (Step 7) and continues | Review Complete (ST-27) | none |
| 3 | Deal User | m3-f05-smart-contract-code-preview-export | Previews the generated code at Step 8 (built by M2-F12) | preview version without terms hash | none |
| 4 | Deal User | m3-f04-issuance-sign-off-terms-lock | Selects Sign and Lock at Step 9 | SIGNED, terms locked (ST-59, ST-46) | api role |
| 5 | api role | m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via | Records the deployment request after the M2-F13 gate opens; the worker role deploys (UJ-100) | suite deployed, supply cap frozen | Claim issuer role |
| 6 | Claim issuer role | m2-f15-allocated-investor-on-chain-registration | Signs eligibility claims; the worker role registers each wallet (Token agent role writes the registry) | wallets registered (ST-17) | Deal User |
| 7 | Deal User | m3-f06-mint-preparation-readiness | Checks the four readiness conditions at Step 11 | mint READY (ST-1) | none |
| 8 | Deal User | m3-f07-mint-execution-under-b-d-approval | Approves the mint, then starts it; the Token agent role mints to the B&D wallet | mint confirmed (ST-71) | Investor |
| 9 | Investor | m3-f08-mock-cash-funding-gas-top-up | Receives EURD and gas funding from the platform (worker role) per registered wallet | wallet funded (ST-29) | Deal User |
| 10 | Deal User | m3-f09-settlement-approval-trade-grid | Approves each trade for B&D and initiates it; worker role signs the initiation | Awaiting acceptance (ST-32, ST-33) | Investor |
| 11 | Investor | m3-f09-settlement-approval-trade-grid | Approves cash and accepts the trade from its own wallet | Accepted | Deal User |
| 12 | Deal User | m3-f10-atomic-dvp-execution | Clicks Settle; one DVD Transfer Manager swap runs | Settled (ST-7) | none |
| 13 | Deal User | m3-f11-settlement-failure-handling-retry | On a reverted trade, reads the reason code and retries the same trade ID | settlement re-triggered (ST-52) | Investor |

```mermaid
sequenceDiagram
  participant P0 as Deal User
  participant P1 as api role
  participant P2 as Claim issuer role
  participant P3 as Investor
  P0->>P0: 1. obligations met or overridden (ST-43, ST-44)
  P0->>P0: 2. Review Complete (ST-27)
  P0->>P0: 3. preview version without terms hash
  P0->>P1: 4. SIGNED, terms locked (ST-59, ST-46)
  P1->>P2: 5. suite deployed, supply cap frozen
  P2->>P0: 6. wallets registered (ST-17)
  P0->>P0: 7. mint READY (ST-1)
  P0->>P3: 8. mint confirmed (ST-71)
  P3->>P0: 9. wallet funded (ST-29)
  P0->>P3: 10. Awaiting acceptance (ST-32, ST-33)
  P3->>P0: 11. Accepted
  P0->>P0: 12. Settled (ST-7)
  P0->>P3: 13. settlement re-triggered (ST-52)
```

## Alternate paths

- At step 1: an obligation is overridden with commentary and evidence → it no longer blocks sign-off (BR-368).
- At step 13: the trade is a retry after a business failure → the Deal User or the Investor fixes the cause first (UJ-83).

## Error paths

- At step 4: a mandatory obligation is open → sign-off is blocked.
- At step 7: a condition is unmet or the deal is unsigned → the mint API refuses and audits it (BR-182).
- At step 12: a wallet is not registered, or the cash leg fails → both legs revert (BR-143, BR-142).
- At step 11: no acceptance within 3 days → the trade expires with no Retry (BR-341, BR-393).

## Rules applied

Cited from the feature pages and prd/product-rules.md: BR-367, BR-406, BR-409, BR-177, BR-423, BR-425, BR-326, BR-338, BR-341, BR-143, BR-142, BR-392, BR-154.
