---
id: SPEC-m3-f08-settlement-approval-and-trade-grid
companions:
  - ../../context/features/m3-f09-settlement-approval-trade-grid.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m3-f09-settlement-approval-trade-grid
refs: [M3-F09-SF01, M3-F09-SF02, M3-F09-SF03, M3-F09-SF04, M3-F09-SF05]
covers: [FR-14, FR-18, FR-441, FR-442, FR-443, FR-444, FR-445, FR-447]
acceptance: [M3-F09-AC01, M3-F09-AC02, M3-F09-AC03, M3-F09-AC04]
planner_rules: [BR-215, BR-216]
epic: FIBB-99247
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99247
order: 38
depends_on_specs:
  - spec-m3-f06-mint-execution-under-b-and-d-approval
  - spec-m3-f07-mock-cash-funding-and-gas-top-up
rules_touched: [BR-338, BR-339, BR-340, BR-341, BR-342, BR-343, ST-32, ST-33, ST-34, VAL-88, VAL-89, VAL-90]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M3-F09 Settlement approval and trade grid

## Why

A mandate to meet. Settlement swaps bonds for cash, and it must start only when the right people have agreed and the money is really there. This feature turns each allocation into a trade, captures the approvals that precede the swap, checks that the investor can pay, and lets B&D start the settlement. The investors act from their own wallets, so the platform never settles on their behalf. The swap itself is M3-F10. M3 is derived from non-workbook sources (D-016, D-018, D-020), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** Each allocation becomes one trade, and the trades add up to what was minted.
  - **success:** One trade exists per allocation row, created when Step 12 opens after the mint is confirmed and funding is complete. Each trade's token quantity is its Allocation Amount in wei, and the trade quantities sum to the minted supply, so the trade grid reconciles to the allocation and the minted supply.

- **CAP-2**
  - **intent:** B&D approves delivery trade by trade.
  - **success:** Step 12 (B&D Approval) shows per investor the allocation, token quantity, LEI, investor-approved time, the 'Bonds to deliver' quantity, an Approve action per trade, and the status 'AWAITING B&D APPROVAL' or 'B&D APPROVED'. The investor-approved time is empty until the investor's cash approval is seen. Approve records the approver and timestamp and is audited (AC03).

- **CAP-3**
  - **intent:** Investors act themselves and only eligible wallets trade.
  - **success:** There is no investor UI. The screen shows per trade the instructions for a scripted investor wallet, and the platform detects the investor's cash approval and acceptance from finalized chain events. The orchestrator never settles on the investor's behalf, and only registered wallets are eligible.

- **CAP-4**
  - **intent:** A trade the investor cannot pay for is stopped before it starts.
  - **success:** Before initiation a funds check requires the investor's EURD balance and approval to the DVD Transfer Manager to each be at least the cash due. The cash due equals the Allocation Amount, 1:1 with the bond tokens. A short trade or a missing approval is refused (AC01).

- **CAP-5**
  - **intent:** B&D starts settlement for the trades that are ready, and waiting trades do not block the rest.
  - **success:** Step 13 (Initiate DVD Transaction) shows the Total Supply, Total Trades, Settled and Pending counters and a trade grid (READY or SETTLED). Initiate Settlement is disabled until B&D approval and the investor's cash approval exist, and it starts every trade that passes the funds check, signed with the B&D key by the worker. An initiated trade waits in 'Awaiting acceptance' without blocking other trades, and times out after 3 days (AC02, AC03).

## Constraints

- The orchestrator never settles on behalf of the investor (BR-215). The eligible set is the registered wallets on the eligibility registry (BR-216, D-018). B&D initiation is signed with the B&D key by the worker under the signing policy of M3-F15 (FR-443). One Deal User acts for B&D (D-003), authenticated, deny-by-default, with the acting user recorded.
- 'AWAITING B&D APPROVAL', 'B&D APPROVED', 'READY', 'SETTLED', 'Awaiting acceptance', 'Bonds to deliver', 'Total Supply', 'Total Trades', 'Settled', 'Pending', 'Approve' and 'Initiate Settlement' are asserted verbatim. The wording of the expired status, of refusals and of the instructions is not asserted. 'Open investor portal', 'Connect Wallet', 'Save Deal' and the allocation-change reset (FR-446) are not built.
- Product owner answers that settle the PRD: the cash due is 1:1 with the bond tokens for now; there is no investor UI; FR-446 is not built because the allocation is locked from sign-off; an initiated trade that is not accepted times out after 3 days.

## Non-goals

- The DvP swap and the Settled transition (M3-F10), and failure reason codes, notification and retry (M3-F11).
- The signing worker (M3-F15), an investor UI or portal, price-based cash due, approve-all, and the allocation-change approval reset.

## Success signal

- AC01 to AC03 pass on the dev environment, with the trade-to-allocation reconciliation replacing AC04: a tester sees one trade per allocation summing to the minted supply, approves trades one by one, sees a short trade refused, sees Initiate Settlement disabled until both approvals exist, and sees an initiated trade wait in 'Awaiting acceptance' and expire after 3 days without blocking the others. No baseline or target measure is stated.

## Assumptions

- The 3-day timeout is measured from the confirmed initiation and applied by the platform.
- Trades are derived from the signed, locked allocation and from the minted supply of M3-F07.

## Open Questions

- Business impact and success measure for settlement approval: TBD, deferred by the owner (D-037).
