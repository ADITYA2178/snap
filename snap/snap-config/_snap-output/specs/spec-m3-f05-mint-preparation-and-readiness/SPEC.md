---
id: SPEC-m3-f05-mint-preparation-and-readiness
companions:
  - ../../context/features/m3-f06-mint-preparation-readiness.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m3-f06-mint-preparation-readiness
refs: [M3-F06-SF01, M3-F06-SF02, M3-F06-SF03]
covers: [FR-428, FR-429, FR-430, FR-431]
acceptance: [M3-F06-AC01, M3-F06-AC02, M3-F06-AC03, M3-F06-AC04]
planner_rules: [BR-210]
epic: FIBB-99238
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99238
order: 35
depends_on_specs:
  - spec-m3-f04-smart-contract-code-preview-and-export
  - spec-m2-f14-erc-3643-suite-deployment-to-polygon-amoy
  - spec-m2-f15-allocated-investor-on-chain-registration
rules_touched: [BR-177, BR-178, BR-179, BR-180, BR-181, BR-182, BR-183, BR-184, VAL-2, VAL-3, VAL-4, ST-1, ST-2]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M3-F06 Mint preparation and readiness

## Why

A mandate to meet. Tokens can be minted once and cannot be taken back, so minting must happen only when the deal is signed, deployed and registered, and only for exactly the supply that was allocated. The preparation part of Step 11 therefore shows whether the deal is ready, shows what the mint will do before it is done, and makes sure the server refuses anything that is not ready. The approval and the mint itself are M3-F07. M3 is derived from non-workbook sources (D-014, D-005), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The user sees at once whether the deal can mint.
  - **success:** The Step 11 preparation shows four readiness conditions, each met or not met: signed deal, deployed suite, completed investor registration and reconciled allocation. The overall state is READY only when all four are met, and the Mint action stays disabled until then (AC02).

- **CAP-2**
  - **intent:** The user sees exactly what the mint will do before it is done.
  - **success:** When READY, a Mint Instruction Snapshot shows the Deal ID, Tranche ID and Correlation ID, the deployed token address, the B&D wallet that receives the tokens, the supply in wei, the issuance amount and the 'Termsheet SHA'. It is not shown before READY (AC04).

- **CAP-3**
  - **intent:** The minted supply is exactly the issuance amount and matches the cap.
  - **success:** The supply to mint is the Final Issuance Amount from the Allocation screen converted to wei, which is the amount multiplied by 10^18. It equals the supply cap frozen at deployment. A supply that differs from the cap is not ready (AC01).

- **CAP-4**
  - **intent:** The server, not the screen, decides whether minting may start.
  - **success:** The server evaluates readiness on every mint request. It refuses a request for an unsigned deal or a deal whose four conditions are not all met, names the failed conditions, and audits the refusal under the acting user. An unauthenticated call returns nothing (AC02, AC03).

## Constraints

- Supply is fixed at deployment and a mint above the cap is impossible (BR-210). The supply and the cap are the Final Issuance Amount multiplied by 10^18, with 18 decimals, which replaces the PRD's "notional divided by denomination in whole units" rule (product owner answer). Readiness is evaluated on the server and never on client state alone.
- One Deal User, deny-by-default, acting user recorded (D-003). The names of the readiness conditions and the refusal wording are not asserted. The B&D approval, the mint transaction, its progress and event indexing are M3-F07, and the signing worker is M3-F15.
- Product owner answers that settle the PRD: readiness is the four conditions of FR-428 and not the seven checks of the UI deck, which are test data fields; the snapshot contents above; the supply conversion to wei.

## Non-goals

- The B&D approval, the mint transaction, its progress and event indexing (M3-F07), and the signing worker (M3-F15).
- The seven UI-deck readiness checks and the notional divided by denomination rule.
- The post-execution display of supply, executed-at time and tx hash (M3-F07).

## Success signal

- AC01 to AC04 pass on the dev environment: a tester sees the four conditions, sees READY only when all are met and Mint disabled otherwise, sees the snapshot only at READY, finds the supply equal to the Final Issuance Amount times 10^18 and to the frozen cap, and finds a mint request for an unsigned or not-ready deal refused with the failed conditions named and audited. No baseline or target measure is stated.

## Assumptions

- The Final Issuance Amount has at most 18 decimal places, so the conversion to wei is exact.
- The B&D wallet is the Wallet Address on the Bill & Deliver Agent card of M2-F03, and it is registered by M2-F15.

## Open Questions

- Business impact and success measure for mint preparation: TBD, deferred by the owner (D-037).
