# M3-F08 Mock cash funding and gas top-up — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M3-F08 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99247](https://teamipreo.atlassian.net/jira/browse/FIBB-99247)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature has no screen. Every scenario is checked at the API and chain level.

## Cross-cutting rules

- **CC-1** Only registered wallets are funded. Funding runs as a ChainInstruction under the signing policy of M3-F15, with the database row as the source of truth. An unauthenticated call returns nothing and changes nothing. (SPEC constraint; PRD BR-213, BR-214, D-003.)
- **CC-2** The cash token is EURD, a test token deployed once on Amoy and referenced by its configured address. No separate mock cash contract is built. Its name or metadata states it is a testnet token and not real cash; the wording is not asserted. (SPEC CAP-1; user answers; PRD S-19.)
- **CC-3** Funding starts automatically when the mint is confirmed (M3-F07), with no user action and no screen. (SPEC CAP-2; user answers.)
- **CC-4** The funded EURD amount is the investor's Allocation Amount in EURD's smallest unit, with the decimals read from the token contract. The gas target is 0.2 POL, and the B&D wallet is not topped up. (SPEC CAP-2, CAP-3; user answers.)
- **CC-5** A wallet already funded is not funded again (one funding per wallet through an idempotency key). A send error is retried at most 3 times by M3-F15, and a failed wallet stays failed until an operator acts, with no user retry button. A wallet shows funded only when both EURD and POL are confirmed. (SPEC CAP-4; user answers.)
- **CC-6** The token rules are Hardhat tests in CI, and the funding and balance checks are QA scenarios on Amoy. A short-funds wallet and a send failure are simulated in the test setup. (SPEC constraint; user answers.)
- **CC-7** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: EURD replaces the mock cash token and the gas target is 0.2 POL. The DvP contract and settlement belong to M3-F10 and per-trade approval to M3-F09. Test data is synthetic only. (SPEC constraint; PRD S-01.)

## Story 1: EURD is a test token marked as testnet and not real cash

**User Story**

As a reviewer, I want the cash token to be clearly a test token under platform control, so that nothing is mistaken for real cash.

**Context**

EURD is one ERC-20 test token deployed once on Amoy and referenced by its configured address. Only the platform minter can mint it.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the EURD token on Amoy
**WHEN** its configured address is read
**THEN** the environment configuration points to the one deployed token

_Scenario 2_
**GIVEN** an account that is not the platform minter
**WHEN** it tries to mint EURD
**THEN** the transaction reverts

_Scenario 3_
**GIVEN** the token's name and metadata are read
**WHEN** they are checked
**THEN** they state that it is a testnet token and not real cash

_Scenario 4_
**GIVEN** the contract tests are run
**WHEN** they complete
**THEN** the minter-only and the label checks pass

**Validations**

- The wording of the label is not asserted (CC-2).
- No separate mock cash contract exists (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A second token with the same name is deployed | The configured address still points to the first one. |

**Out of Scope**

Funding the wallets (stories 2 to 4); the UI label in the settlement steps (M3-F09, M3-F10).

**Assumptions**

- The token is deployed once by the team.

**References & Dependencies**

CC-1, CC-2, CC-6, CC-7. PRD M3-F08 SF01, FR-440, AC02. Depends on M2-F15.

**Traceability:** SF M3-F08-SF01; FR FR-440; AC M3-F08-AC02; Lake rules BR-328, BR-331.

## Story 2: Funding starts automatically and covers only registered investor wallets

**User Story**

As a Deal User, I want the investors funded without acting, so that trades can settle.

**Context**

When the mint is confirmed, funding starts automatically for every registered investor wallet. It does not run for the B&D wallet or for wallets that are not registered.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a confirmed mint and registered investor wallets
**WHEN** the mint is confirmed
**THEN** funding starts automatically
**AND** no user action is needed
**AND** each registered investor wallet has a funding status of pending

_Scenario 2_
**GIVEN** the B&D wallet
**WHEN** funding runs
**THEN** it is not funded with EURD and not topped up with POL

_Scenario 3_
**GIVEN** a wallet that is not registered
**WHEN** funding runs
**THEN** it is not funded

_Scenario 4_
**GIVEN** the mint is not confirmed
**WHEN** funding is requested
**THEN** it does not start

**Validations**

- Only registered wallets are funded (CC-1).
- Funding starts on mint confirmation (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The mint is confirmed twice by the indexer | Funding starts once. |

**Out of Scope**

The amounts (stories 3 and 4).

**Assumptions**

- The registered list is that of M2-F15.

**References & Dependencies**

CC-1, CC-3, CC-7. PRD M3-F08 SF01, FR-438, BR-213, AC01. Depends on M2-F15, M3-F07.

**Traceability:** SF M3-F08-SF01; FR FR-438; AC M3-F08-AC01; BR BR-213; Lake rules BR-325, BR-327.

## Story 3: Each investor wallet receives EURD equal to its Allocation Amount

**User Story**

As a Deal User, I want each investor funded with the cash it needs for its allocation, so that it can pay.

**Context**

Each registered investor wallet receives EURD equal to its Allocation Amount, in EURD's smallest unit, with the decimals read from the token.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an investor with an Allocation Amount
**WHEN** funding runs
**THEN** its wallet receives EURD equal to the Allocation Amount in the token's smallest unit

_Scenario 2_
**GIVEN** the token's decimals
**WHEN** the amount is computed
**THEN** the decimals are read from the token contract and not assumed

_Scenario 3_
**GIVEN** a wallet that is already funded
**WHEN** funding runs again
**THEN** it is not funded again
**AND** its balance is unchanged

_Scenario 4_
**GIVEN** a wallet funded below its allocation in the test setup
**WHEN** its balance is read
**THEN** it is lower than the Allocation Amount (the short-funds case)

**Validations**

- One funding per wallet by idempotency key (CC-5).
- The amount is that of CC-4.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| An Allocation Amount has decimals | The amount is converted exactly to the token's smallest unit. |

**Out of Scope**

The exact settlement amount (M3-F10).

**Assumptions**

- The balance is checked on Amoy.

**References & Dependencies**

CC-1, CC-4 to CC-7. PRD M3-F08 SF01, FR-438, BR-213, AC01. Depends on story 2.

**Traceability:** SF M3-F08-SF01; FR FR-438; AC M3-F08-AC01; BR BR-213; Lake rules BR-325, BR-326, VAL-84.

## Story 4: Each registered investor wallet is topped up to 0.2 POL

**User Story**

As a Deal User, I want each investor wallet to hold gas, so that it can act on chain.

**Context**

When funding runs, each registered investor wallet is topped up to 0.2 POL. A wallet already holding at least 0.2 POL is not topped up again.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a registered investor wallet below 0.2 POL
**WHEN** funding runs
**THEN** it is topped up to 0.2 POL

_Scenario 2_
**GIVEN** a registered investor wallet already holding at least 0.2 POL
**WHEN** funding runs
**THEN** it is not topped up again

_Scenario 3_
**GIVEN** the B&D wallet
**WHEN** funding runs
**THEN** it is not topped up

_Scenario 4_
**GIVEN** the gas top-up is done
**WHEN** the balance is read
**THEN** each registered investor wallet holds at least 0.2 POL

**Validations**

- The target is 0.2 POL (CC-4).
- The B&D wallet is excluded (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A wallet holds exactly 0.2 POL | It is not topped up. |

**Out of Scope**

Gas for the worker's own signing.

**Assumptions**

- The funds come from the platform's testnet treasury.

**References & Dependencies**

CC-1, CC-4, CC-6, CC-7. PRD M3-F08 SF02, FR-439, AC01. Depends on story 2.

**Traceability:** SF M3-F08-SF02; FR FR-439; AC M3-F08-AC01; Lake rules BR-325, BR-327, VAL-85.

## Story 5: Each wallet has a funding status and failures are bounded

**User Story**

As a Deal User, I want to know which wallets are funded, so that later steps do not settle for an unfunded investor.

**Context**

Each wallet keeps a funding status of pending, funded or failed. A wallet is funded only when both EURD and POL are confirmed.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a wallet whose EURD and POL are both confirmed
**WHEN** its status is read
**THEN** it is funded

_Scenario 2_
**GIVEN** a wallet with only one of the two confirmed
**WHEN** its status is read
**THEN** it is pending

_Scenario 3_
**GIVEN** a send error (simulated)
**WHEN** funding is processed
**THEN** it is retried at most 3 times by M3-F15

_Scenario 4_
**GIVEN** the retries are exhausted
**WHEN** its status is read
**THEN** it is failed
**AND** it stays failed until an operator acts
**AND** there is no user retry button

_Scenario 5_
**GIVEN** a wallet that is not funded
**WHEN** settlement is attempted in a later step
**THEN** the later step does not let it settle

**Validations**

- Funded needs both EURD and POL (CC-5).
- The funding is a ChainInstruction under the signing policy (CC-1).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| An operator re-sends a stuck transaction | The same nonce is used and no second funding occurs. |

**Out of Scope**

The retry mechanics (M3-F15); the settlement checks (M3-F10).

**Assumptions**

- The later steps read the funding status.

**References & Dependencies**

CC-1, CC-5 to CC-7. PRD M3-F08 SF01, SF02, FR-440a, BR-214, AC01. Depends on M3-F15.

**Traceability:** SF M3-F08-SF01, M3-F08-SF02; FR FR-440a; AC M3-F08-AC01; BR BR-214; Lake rules BR-329, BR-330, BR-332, ST-29, ST-30, ST-31.
