---
id: SPEC-m3-f07-mock-cash-funding-and-gas-top-up
companions:
  - ../../context/features/m3-f08-mock-cash-funding-gas-top-up.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m3-f08-mock-cash-funding-gas-top-up
refs: [M3-F08-SF01, M3-F08-SF02]
covers: [FR-438, FR-439, FR-440, FR-440a]
acceptance: [M3-F08-AC01, M3-F08-AC02]
planner_rules: [BR-213, BR-214]
epic: FIBB-99247
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99247
order: 37
depends_on_specs:
  - spec-m2-f15-allocated-investor-on-chain-registration
  - spec-m3-f06-mint-execution-under-b-and-d-approval
rules_touched: [BR-325, BR-326, BR-327, BR-328, BR-329, BR-330, BR-331, BR-332, VAL-84, VAL-85, ST-29, ST-30, ST-31]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M3-F08 Mock cash funding and gas top-up

## Why

A mandate to meet. Settlement is a swap of bonds for cash, so every registered investor wallet must hold the cash it will pay with, and enough gas to act on chain, before any trade is settled. The pilot runs on a testnet, so the cash is a test token (EURD) and must never be described as real cash. This feature funds the investor wallets automatically once the bond supply has been minted. M3 is derived from non-workbook sources (D-015, S-19), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The platform has one test cash token, clearly marked as test.
  - **success:** EURD is the cash token: one ERC-20 test token deployed once on Amoy with Hardhat tests, referenced by its configured address and mintable only by the platform minter. Its name or metadata states that it is a testnet token and not real cash (AC02).

- **CAP-2**
  - **intent:** Each investor can pay for its allocation.
  - **success:** When the mint is confirmed, funding starts automatically. Each registered investor wallet receives EURD equal to its Allocation Amount in EURD's smallest unit, with the decimals read from the token. Only registered wallets are funded, and a wallet already funded is not funded again (AC01).

- **CAP-3**
  - **intent:** Each investor wallet can pay the network fees it needs.
  - **success:** When funding runs, each registered investor wallet is topped up to 0.2 POL of testnet gas, and a wallet already holding at least 0.2 POL is not topped up again. The B&D wallet is not topped up (AC01).

- **CAP-4**
  - **intent:** Funding is safe, repeatable and visible to the later steps.
  - **success:** Funding runs as a ChainInstruction under the signing policy, with the database row as the source of truth. Each wallet keeps a funding status of pending, funded or failed, which the later steps read. A send error is retried at most 3 times, and a failed wallet stays failed until an operator acts (AC01).

## Constraints

- Only registered wallets are funded (BR-213). Funding runs as a ChainInstruction under the signing policy of M3-F15 (BR-214). Testnet only, and the cash is never real cash and is never described as real cash (S-19, A-01). Synthetic data only.
- The funded EURD amount is the Allocation Amount in the token's smallest unit, with the decimals read from the token contract. The gas top-up target is 0.2 POL. The wording of the testnet label is not asserted. There is no funding screen and no user retry button.
- Product owner answers that settle the PRD: EURD replaces the mock cash token and no separate mock cash contract is built; the label requirement is kept and applied to EURD as a testnet token; funding starts automatically on mint confirmation; the gas target is 0.2 POL; a wallet is funded once.

## Non-goals

- The DvP contract and settlement (M3-F10) and per-trade approval (M3-F09).
- The signing policy and queue mechanics (M3-F15), and the investor portal.
- Real cash, a separate mock cash contract, a funding screen and a user retry button.

## Success signal

- AC01 and AC02 pass on the dev environment: after a confirmed mint a tester finds each registered investor wallet holding EURD equal to its Allocation Amount and at least 0.2 POL, the B&D wallet not topped up, no wallet funded twice, a failed wallet marked failed, and the EURD token marked as a testnet token. No baseline or target measure is stated.

## Assumptions

- The EURD test token is deployed once on Amoy by the team, and its address is environment configuration.
- The platform minter key of EURD is the single POV worker key under the signing policy.

## Open Questions

- Business impact and success measure for funding: TBD, deferred by the owner (D-037).
