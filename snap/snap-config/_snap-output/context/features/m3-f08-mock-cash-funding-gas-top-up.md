---
type: Feature
title: "Mock cash funding & gas top-up"
slug: m3-f08-mock-cash-funding-gas-top-up
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M3-F08
release: M3
origin: snapct-intake
owner: needs-confirmation
---

# Mock cash funding & gas top-up

## 1. Purpose and scope

The feature gives registered investor wallets settlement liquidity (EURD test cash token) and testnet gas (POL). Settlement needs both. The Deal User does nothing: funding starts when the mint is confirmed.

**In scope**
- EURD funding: mint EURD to each registered investor wallet, equal to its Allocation Amount (M3-F08-SF01).
- Gas top-up: raise each registered investor wallet to 0.2 POL (M3-F08-SF02).
- Funding as a ChainInstruction with a per-wallet funding status.
- Labelling EURD as a testnet token, not real cash.
- The api-to-worker SNS + SQS signal for chain instructions (FR-440a).

**Out of scope**
- A separate mock cash contract. EURD is one ERC-20 test token deployed once on Amoy and referenced by its configured address.
- A funding screen and a user retry button.
- Topping up the B&D wallet.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Sees funding result and the testnet label. Cannot start or retry funding. |
| Platform minter (system) | The only account that can mint EURD. |
| Worker role (system) | Signs and sends the funding ChainInstructions under signing policy. |
| api role (system) | Records funding intent and signals the worker through SNS + SQS. |

## 3. Feature journeys

#### UJ-62: Fund investor wallets after mint
scope: feature
feature: m3-f08-mock-cash-funding-gas-top-up

**Actor:** Deal User · **Goal:** Registered investor wallets hold EURD and gas so trades can settle.

1. The mint is confirmed.
2. The system starts funding automatically for each registered investor wallet.
3. The system mints EURD to the wallet, equal to its Allocation Amount.
4. The system tops the wallet up to 0.2 POL.
5. The wallet funding status becomes funded.

**Alternate paths**
- At step 2: a wallet is already funded → it is not funded again.
- At step 4: a wallet already holds at least 0.2 POL → it is not topped up again.
- At step 2: the wallet is the B&D wallet → it is not topped up.

**Error paths**
- At step 3: a send error occurs → the instruction is retried, at most 3 times.
- At step 3: retries are exhausted → the wallet funding status becomes failed and stays failed until an operator acts.

```mermaid
flowchart LR
  A[Mint confirmed] --> B[Funding starts] --> C[EURD minted + POL top-up] --> D[Wallet funded]
  C --> E[Send error] --> F[Retry max 3] --> G[Failed until operator acts]
```

## 4. Functional requirements

#### FR-648: Fund investor wallets with EURD
The system mints EURD to each registered investor wallet automatically when the mint is confirmed, before settlement. Realizes UJ-62. Planner ref FR-438 (SCO-FR-10), M3-F08-SF01.

**Consequences (testable):**
- After funding, each registered investor wallet holds EURD equal to its Allocation Amount.
- The amount is in EURD's smallest unit, with decimals read from the token contract.
- A wallet already funded is not funded again.
- EURD is minted only by the platform minter.

Rules: BR-325, BR-326, BR-328, VAL-84

#### FR-649: Run funding as a ChainInstruction with per-wallet status
The system runs each funding as a ChainInstruction under signing policy and keeps a funding status per wallet. Realizes UJ-62. Planner ref BR-214, M3-F08-SF01.

**Consequences (testable):**
- Each wallet has one funding status: pending, funded or failed.
- A send error is retried at most 3 times.
- A failed wallet stays failed until an operator acts.
- The user has no retry button.

Rules: BR-329, BR-330, BR-167, BR-156

#### FR-650: Top up investor wallets with gas
The system tops up each registered investor wallet to 0.2 POL of testnet gas when funding cash. Realizes UJ-62. Planner ref FR-439 (Arch §4.3), M3-F08-SF02.

**Consequences (testable):**
- After funding, each registered investor wallet holds at least 0.2 POL.
- A wallet already holding at least 0.2 POL is not topped up again.
- The B&D wallet is not topped up.

Rules: BR-325, BR-327, VAL-85

#### FR-651: Label EURD as a testnet token
The system labels EURD as a testnet token, not real cash, in the UI and in the contract name or metadata. Realizes UJ-62. Planner ref FR-440 (S-19), M3-F08-AC02.

**Consequences (testable):**
- The UI shows EURD as a testnet token, not real cash.
- The token name or metadata says testnet.
- No UI text or metadata describes EURD as real cash.

Rules: BR-331, BR-145

#### FR-652: Signal chain instructions through SNS + SQS
The system signals chain instructions (funding, mint, settlement) from the api to the worker through an SNS + SQS queue. Realizes UJ-62. Planner ref FR-440a (D-015).

**Consequences (testable):**
- The api writes the instruction row and signals the worker through the queue.
- The database row stays the source of truth; the queue only signals.
- The database-row hand-off and the queue are both delivered in M3.

Rules: BR-332, BR-155

## 5. Business rules this feature owns

- BR-325 Only registered wallets are funded (BR-213).
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-326 A wallet is funded once.
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08-FR-438
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-327 The B&D wallet is not topped up.
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08-FR-439
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-328 EURD is one ERC-20 test token deployed once on Amoy, referenced by its configured address and mintable only by the platform minter. No separate mock cash contract is built.
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-329 Funding runs as a ChainInstruction under signing policy (BR-214).
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-330 Each wallet keeps a funding status (pending, funded or failed). A failed wallet stays failed until an operator acts. The send-error retry limit is in BR-167.
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-331 EURD is never described as real cash. It is labelled a testnet token in UI and in contract name or metadata.
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08-FR-440
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-84 The EURD amount minted to a wallet equals its Allocation Amount in EURD's smallest unit, with decimals read from the token contract.
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08-FR-438
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-85 The gas top-up target is 0.2 POL per registered investor wallet. A wallet already holding at least 0.2 POL is not topped up.
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08-FR-439
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-240 When funding is run for registered wallets → each registered investor wallet holds EURD equal to its Allocation Amount and at least 0.2 POL, the B&D wallet is not topped up and no wallet is funded twice.
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-241 When a wallet is already funded and funding runs again → it is not funded again.
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08-FR-438
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-242 When a wallet already holds at least 0.2 POL → it is not topped up again.
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08-FR-439
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-243 When the wallet is the B&D wallet → it receives no gas top-up.
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08-FR-439
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-244 When the UI and the token metadata are viewed → EURD is labelled as a testnet token, not real cash.
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-245 When a wallet is not registered → it is not funded.
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-29 Wallet funding status: pending → funded when the funding ChainInstruction succeeds
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-30 Wallet funding status: pending → failed when send errors exhaust the retries
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-31 Wallet funding status: failed → failed when no operator acts
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> pending
  pending --> funded
  pending --> failed
  failed --> failed: no operator action
```

## 9. Exceptions and error handling

- SC-246 When a funding send fails with an error → the instruction is retried, at most 3 times (BR-167).
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-247 When retries are exhausted → the wallet funding status is failed and stays failed until an operator acts.
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

- BR-332 Chain instructions (funding, mint, settlement) are signalled from the api to the worker through an SNS + SQS queue (D-015; Kafka/MSK dropped). The database row is the source of truth; the queue only signals.
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08-FR-440a
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M2-F15 (allocated-investor on-chain registration) and M3-F15 (worker signing policy and ChainInstruction processing).
- Module: M3-MOD-05 Settlement (DvP). Priority Must.
- Funding starts automatically when the mint is confirmed (M3-F07).
- The B&D wallet is the settlement-party signer and is not funded here.

**Open questions**
- Q-116 [NEEDS HUMAN INPUT] What does an operator do to clear a failed wallet, given there is no funding screen and no user retry button?
  feature: m3-f08-mock-cash-funding-gas-top-up
  source: plan:02-master-prd/Master_PRD.md#M3-F08
- Related open question: Q-12 (defined in prd/assumptions-log.md).

**Decisions**
- Resolved Q-117: Each wallet keeps one funding status (pending, funded or failed); a wallet is funded only when both EURD and POL are confirmed (product owner, via spec-m3-f07-mock-cash-funding-and-gas-top-up).
  feature: m3-f08-mock-cash-funding-gas-top-up
- Resolved Q-118: The token is EURD, labelled a testnet token and never real cash; "mock cash" is not used (product owner, via spec-m3-f07-mock-cash-funding-and-gas-top-up).
  feature: m3-f08-mock-cash-funding-gas-top-up
