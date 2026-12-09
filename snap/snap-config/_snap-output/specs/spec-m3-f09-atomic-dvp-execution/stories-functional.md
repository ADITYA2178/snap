# M3-F10 Atomic DvP execution — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M3-F10 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99247](https://teamipreo.atlassian.net/jira/browse/FIBB-99247)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature adds a Settle action on Step 13 but no investor screen.

## Cross-cutting rules

- **CC-1** One Deal User acts for B&D. Every endpoint behind Settle is deny-by-default and the acting user is recorded. An unauthenticated call returns nothing and changes nothing. (SPEC constraint; PRD D-003.)
- **CC-2** The swap runs only on the Deal User's Settle click, per trade, after the investor's acceptance has been detected. There is no automatic swap and no settle-all. The swap is signed by the worker under the M3-F15 policy. The orchestrator never settles for the investor. (SPEC CAP-1, constraints; user answers.)
- **CC-3** The swap uses the existing DVD Transfer Manager. No custom DvP contract is written, and both tokens are on the same chain. The cash leg is EURD at par, 1:1 with the bond tokens. (SPEC constraints; PRD BR-217, BR-218.)
- **CC-4** Eligibility is the registered wallets on the Identity Registry, and the B&D wallet is registered. A trade is Settled only when the swap is confirmed on finalized blocks. (SPEC CAP-2, CAP-3; PRD D-018.)
- **CC-5** 'Settle' and 'SETTLED' are asserted verbatim. The wording of refusals is not asserted. (SPEC constraint.)
- **CC-6** Failure reason codes in full, notification and retry belong to M3-F11, and the audit trail to M3-F12. A repeat settlement is counted as a failed attempt with the reason 'already settled'. Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence. Test data is synthetic only. (SPEC non-goals; user answers.)

## Story 1: Settle swaps bonds and EURD in one transaction after the investor's acceptance

**User Story**

As a Deal User acting for B&D, I want to settle an accepted trade with one click, so that the bonds and the cash change hands together.

**Context**

Step 13 offers Settle per trade once the investor's acceptance is detected. The click makes the worker submit one DVD Transfer Manager transaction.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a trade funded, approved by both sides, initiated and accepted by the investor
**WHEN** the Deal User uses Settle
**THEN** one transaction moves the bonds to the investor and the EURD cash to B&D
**AND** the trade is then SETTLED

_Scenario 2_
**GIVEN** a trade that the investor has not accepted
**WHEN** Step 13 is viewed
**THEN** Settle is not available for it

_Scenario 3_
**GIVEN** an accepted trade
**WHEN** the Deal User has not clicked Settle
**THEN** no swap runs

_Scenario 4_
**GIVEN** an unauthenticated call
**WHEN** Settle is requested
**THEN** it is refused and nothing changes

**Validations**

- Settle is per trade; there is no settle-all (CC-2).
- The signing follows M3-F15.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Two trades are accepted | Each needs its own Settle click. |

**Out of Scope**

The failure paths (stories 2 and 3); the status and counters (story 4).

**Assumptions**

- Settle is shown only after acceptance is detected.

**References & Dependencies**

CC-1 to CC-5. PRD M3-F10 SF01, FR-448, AC01. Depends on M3-F09.

**Traceability:** SF M3-F10-SF01; FR FR-11, FR-448; AC M3-F10-AC01; BR BR-217, BR-218; Lake rules BR-143, BR-227, BR-228, BR-229.

## Story 2: A failed cash leg moves no bonds

**User Story**

As a Deal User, I want a failed payment to leave the bonds untouched, so that no half-settled trade exists.

**Context**

If the cash leg cannot complete at execution time, the whole transaction reverts.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an accepted trade whose investor spent the balance or approval after the funds check
**WHEN** Settle is used
**THEN** the transaction reverts
**AND** no bonds move and no cash moves
**AND** the trade is not SETTLED

_Scenario 2_
**GIVEN** the same trade
**WHEN** the balance is restored and Settle is used again
**THEN** the swap can complete

_Scenario 3_
**GIVEN** a reverted attempt
**WHEN** the bond holdings are read
**THEN** they equal those before the attempt

**Validations**

- Any failed check reverts both legs (CC-3).
- The failure is shown to the Deal User; its reason code and retry rules are M3-F11.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Cash is short by the smallest unit | The swap still reverts. |

**Out of Scope**

The reason codes, notification and retry (M3-F11).

**Assumptions**

- The shortfall is created in the test by spending the balance after the funds check.

**References & Dependencies**

CC-3, CC-6. PRD M3-F10 SF01, AC03, FR-448. Depends on story 1.

**Traceability:** SF M3-F10-SF01; FR FR-448; AC M3-F10-AC03; Lake rules BR-143.

## Story 3: A transfer to a wallet outside the registry reverts

**User Story**

As a Deal User, I want the token to refuse ineligible wallets, so that bonds only reach registered holders.

**Context**

The token enforces eligibility itself against the Identity Registry, whoever initiates the transfer.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a trade whose receiving wallet is outside the Identity Registry
**WHEN** Settle is used
**THEN** both legs revert
**AND** nothing moves

_Scenario 2_
**GIVEN** a wallet that is not an eligible holder
**WHEN** it makes a free transfer of the bonds
**THEN** the transfer reverts

_Scenario 3_
**GIVEN** the investor and the B&D wallet, both registered
**WHEN** a swap runs
**THEN** eligibility passes for both

_Scenario 4_
**GIVEN** a revert for eligibility
**WHEN** the trade is viewed
**THEN** it is not SETTLED

**Validations**

- Eligibility is enforced on chain, not by the screen (CC-4).
- The wallet outside the registry is a real unregistered wallet in the test.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| An investor wallet was removed from the registry after registration | The swap reverts. |

**Out of Scope**

Registering wallets (M2-F15).

**Assumptions**

- The B&D wallet is registered, per M2-F15.

**References & Dependencies**

CC-3, CC-4. PRD M3-F10 SF02, FR-449, FR-452, AC02. Depends on M2-F15.

**Traceability:** SF M3-F10-SF02; FR FR-449, FR-452; AC M3-F10-AC02; Lake rules BR-142.

## Story 4: A trade becomes Settled on a finalized swap, and a repeat Settle is rejected

**User Story**

As a Deal User, I want Step 13 to show a trade as settled only when the swap is final, so that the counters can be trusted.

**Context**

The platform marks a trade SETTLED when the swap is confirmed on finalized blocks. A second settlement of the same trade is rejected.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a swap that is submitted but not finalized
**WHEN** Step 13 is viewed
**THEN** the trade is not yet SETTLED

_Scenario 2_
**GIVEN** the swap is confirmed on finalized blocks
**WHEN** Step 13 is viewed
**THEN** the trade is 'SETTLED'
**AND** the Settled counter rises and the Pending counter falls

_Scenario 3_
**GIVEN** a SETTLED trade
**WHEN** Settle is used again
**THEN** it is rejected
**AND** the trade stays SETTLED
**AND** the repeat is counted as a failed attempt with the reason 'already settled'
**AND** no tokens move

_Scenario 4_
**GIVEN** all trades settled
**WHEN** Step 13 is viewed
**THEN** Pending is 0 and Settled equals Total Trades

**Validations**

- Only finalized blocks count (CC-4).
- The repeat does not change balances (CC-6).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The page is refreshed during confirmation | The status is taken from the chain. |

**Out of Scope**

Failure reason codes, notification and retry (M3-F11); the audit trail (M3-F12).

**Assumptions**

- 'Already settled' is one of the reasons defined in M3-F11.

**References & Dependencies**

CC-4 to CC-6. PRD M3-F10 SF03, FR-450, FR-451, AC04. Depends on story 1.

**Traceability:** SF M3-F10-SF03; FR FR-450, FR-451; AC M3-F10-AC04; Lake rules BR-168, ST-7, VAL-30.

## Story 5: Contract invariants and the settlement time are proven and recorded

**User Story**

As a Deal User and the person who signs off the proof of value, I want evidence that no partial settlement is possible and that settlement is quick, so that the demonstration is credible.

**Context**

Hardhat invariant tests prove the guarantees, and the acceptance-to-Settled time is measured on Amoy.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Hardhat invariant tests
**WHEN** they run
**THEN** 'no partial DvP' and 'unregistered transfer reverts' pass

_Scenario 2_
**GIVEN** the test results
**WHEN** the InfoSec evidence pack of M2-F17 is viewed
**THEN** it includes the results

_Scenario 3_
**GIVEN** an accepted trade on Amoy
**WHEN** the time from the investor's acceptance being finalized to the Settled status shown is measured
**THEN** it is recorded against the target of under 60 seconds
**AND** a slower result is recorded and does not fail the test

**Validations**

- The 60 second figure is a target (SPEC CAP-4).
- Tests do not need a custom DvP contract (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The time is over 60 seconds | It is recorded with the measured value. |

**Out of Scope**

The wider audit trail and reconciliation (M3-F12, M3-F13).

**Assumptions**

- The time excludes the wait before the Deal User clicks Settle.

**References & Dependencies**

CC-3, CC-4. PRD M3-F10 FR-453, DoD. Depends on stories 1 to 4; feeds M2-F17.

**Traceability:** SF M3-F10-SF03; FR FR-453; Lake rules BR-146.
