---
id: SPEC-m3-f09-atomic-dvp-execution
companions:
  - ../../context/features/m3-f10-atomic-dvp-execution.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m3-f10-atomic-dvp-execution
refs: [M3-F10-SF01, M3-F10-SF02, M3-F10-SF03]
covers: [FR-11, FR-448, FR-449, FR-450, FR-451, FR-452, FR-453]
acceptance: [M3-F10-AC01, M3-F10-AC02, M3-F10-AC03, M3-F10-AC04]
planner_rules: [BR-217, BR-218]
epic: FIBB-99247
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99247
order: 39
depends_on_specs:
  - spec-m3-f08-settlement-approval-and-trade-grid
  - spec-m3-f07-mock-cash-funding-and-gas-top-up
  - spec-m3-f06-mint-execution-under-b-and-d-approval
rules_touched: [BR-142, BR-143, BR-146, BR-168, BR-227, BR-228, BR-229, ST-7, VAL-30]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M3-F10 Atomic DvP execution

## Why

Prove that bond and cash move together or not at all, and only to eligible wallets. After the investor has accepted a trade, the Deal User settles it, and the existing DVD Transfer Manager swaps the bonds and the EURD cash in one transaction. No custom DvP contract is written. M3 is derived from non-workbook sources (D-016, D-018, D-021), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** Each accepted trade settles in one transaction, or not at all.
  - **success:** After the investor's acceptance, the Deal User clicks Settle on the trade and the worker submits one DVD Transfer Manager transaction that moves the bonds and the EURD cash. Any failed check reverts both legs, and a cash-leg failure moves no bonds (FR-448, AC01, AC03). Without the Settle click no swap runs.

- **CAP-2**
  - **intent:** Only eligible wallets can receive or move the tokens.
  - **success:** The token enforces eligibility against the Identity Registry and compliance. A transfer to a wallet outside the registry reverts both legs, and a free transfer by an outsider wallet reverts (FR-449, FR-452, AC02). Both the investor and the B&D wallet are registered wallets.

- **CAP-3**
  - **intent:** A trade is Settled only when the swap is final, and cannot be settled twice.
  - **success:** A trade is marked Settled once the swap is confirmed on finalized blocks (FR-450), and the Step 13 counters and grid follow. A repeat settlement of a settled trade is rejected, the trade stays Settled, and the repeat is counted as a failed attempt with the reason 'already settled' (FR-451, AC04).

- **CAP-4**
  - **intent:** Settlement is fast enough to demonstrate.
  - **success:** The time from the investor's acceptance being finalized to the Settled status being shown is measured on Amoy and recorded against the target of under 60 seconds (FR-453). It is a target to record, not a failure condition of the test.

- **CAP-5**
  - **intent:** The no-partial-settlement guarantee is proven by tests.
  - **success:** Hardhat invariant tests for 'no partial DvP' and 'unregistered transfer reverts' pass, and their results appear in the InfoSec evidence pack of M2-F17.

## Constraints

- The swap uses the DVD Transfer Manager already deployed; no custom DvP contract is written (BR-218). Bond and cash tokens are on the same chain (BR-217, a known limitation).
- The swap is signed by the worker under the signing policy of M3-F15, after the Deal User's Settle click. One Deal User acts for B&D (D-003), authenticated, deny-by-default, with the acting user recorded. The orchestrator never settles for the investor (BR-215); the investor's approval and acceptance are on-chain actions from their own wallet.
- The cash leg is EURD at par, 1:1 with the bond tokens (M3-F08, M3-F09). Eligibility is the registered wallets on the Identity Registry (D-018); the B&D wallet is registered (M2-F15).
- 'Settle' and 'SETTLED' are asserted verbatim; refusal wording is not asserted.
- Product owner answers that settle the PRD: the swap runs on the Deal User's Settle click after acceptance, not automatically; a repeat settlement counts as failed.

## Non-goals

- Failure reason codes in full, notification and retry (M3-F11), the hash-chained audit trail (M3-F12), reconciliation (M3-F13), the traceability view (M3-F14), the signing worker (M3-F15).
- A custom DvP contract, an investor UI, and price-based cash due.

## Success signal

- AC01 to AC04 pass on Amoy: a tester accepts a trade with the scripted investor wallet, clicks Settle and sees bonds and EURD move together and the trade Settled; sees a wallet outside the registry revert both legs; sees a spent-balance cash failure move no bonds; sees a repeat Settle rejected and counted as failed. The Hardhat invariants pass, and the acceptance-to-Settled time is recorded against 60 seconds. No baseline or target measure of business impact is stated.

## Assumptions

- The Settle action is per trade and is available only after the investor's acceptance is detected.
- 'Already settled' is one of the failure reasons that M3-F11 defines.

## Open Questions

- Business impact and success measure for atomic settlement: TBD, deferred by the owner (D-037).
