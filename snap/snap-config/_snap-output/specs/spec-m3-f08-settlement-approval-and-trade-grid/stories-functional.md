# M3-F09 Settlement approval and trade grid — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M3-F09 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99247](https://teamipreo.atlassian.net/jira/browse/FIBB-99247)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** One Deal User acts for B&D. Every endpoint behind Steps 12 and 13 is deny-by-default and the acting user is recorded. An unauthenticated call returns nothing and changes nothing. (SPEC constraint; PRD BR-100, D-003.)
- **CC-2** The orchestrator never settles on behalf of the investor. The investor's cash approval and acceptance are on-chain actions from the investor's own wallet, driven in tests by a scripted wallet on Amoy. There is no investor UI, no 'Open investor portal', no 'Connect Wallet' and no 'Save Deal'. (SPEC CAP-3; PRD BR-215, D-020; user answers.)
- **CC-3** The eligible set is the registered wallets on the eligibility registry. B&D initiation is signed with the B&D key by the worker under the signing policy of M3-F15. (SPEC constraint; PRD BR-216, FR-443, D-018.)
- **CC-4** The token quantity of a trade is its Allocation Amount in wei (times 10^18), and the trade quantities sum to the minted supply. The cash due is the Allocation Amount at par (1:1 with the bond tokens, no price and no accrued interest), in EURD's smallest unit with decimals read from the token. (SPEC CAP-1, CAP-4; user answers.)
- **CC-5** The labels and status words 'AWAITING B&D APPROVAL', 'B&D APPROVED', 'READY', 'SETTLED', 'Awaiting acceptance', 'Bonds to deliver', 'Total Supply', 'Total Trades', 'Settled', 'Pending', 'Approve' and 'Initiate Settlement' are asserted verbatim. The wording of the expired status, of refusals and of the instructions is not asserted. (SPEC constraint.)
- **CC-6** An initiated trade not accepted within 3 days (72 hours) from the confirmed initiation is marked expired and can no longer be accepted; other trades are not affected; re-initiation belongs to M3-F11. The timeout is checked with a simulated clock in the test setup. (SPEC CAP-5; user answers.)
- **CC-7** The allocation-change approval reset (FR-446) is not built, because the allocation is locked from sign-off. The swap and Settled transition belong to M3-F10, and failure reason codes and retry to M3-F11. Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence. Test data is synthetic only. (SPEC constraint; PRD S-01.)

## Story 1: One trade per allocation, summing to the minted supply

**User Story**

As a Deal User, I want each allocation to become one trade, so that settlement matches what was allocated and minted.

**Context**

When Step 12 opens after the mint is confirmed and funding is complete, one trade exists per allocation row. Each trade's token quantity is its Allocation Amount in wei.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a confirmed mint, completed funding and an allocation of several investors
**WHEN** Step 12 is opened
**THEN** one trade exists for each allocation row
**AND** each trade's token quantity is its Allocation Amount in wei

_Scenario 2_
**GIVEN** the trades
**WHEN** their quantities are added
**THEN** the total equals the minted supply

_Scenario 3_
**GIVEN** the trades
**WHEN** they are compared with the allocation
**THEN** each trade matches one allocation row with the same investor and amount

_Scenario 4_
**GIVEN** the mint is not confirmed or funding is not complete
**WHEN** Step 12 is requested
**THEN** no trades are created

**Validations**

- One trade per allocation (CC-4).
- Trades come from the locked allocation (CC-7).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| An allocation has a single investor | One trade exists and equals the minted supply. |

**Out of Scope**

The approvals (story 3); the swap (M3-F10).

**Assumptions**

- Trades are created once.

**References & Dependencies**

CC-1, CC-4, CC-7. PRD M3-F09 SF01, FR-441. Depends on M3-F07, M3-F08.

**Traceability:** SF M3-F09-SF01, M3-F09-SF05; FR FR-14, FR-441; AC M3-F09-AC04; BR BR-216; Lake rules BR-339, BR-340, BR-342, VAL-90.

## Story 2: Step 12 shows each trade's details and approval status

**User Story**

As a Deal User acting for B&D, I want to see each investor's trade details and status, so that I know what I am approving.

**Context**

Step 12 (B&D Approval) shows per investor the allocation, token quantity, LEI, investor-approved time and the 'Bonds to deliver' quantity, with a status.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the trades
**WHEN** Step 12 is opened
**THEN** each investor row shows the allocation, the token quantity and the LEI
**AND** each row shows the 'Bonds to deliver' quantity

_Scenario 2_
**GIVEN** a trade not yet approved by B&D
**WHEN** Step 12 is opened
**THEN** its status is 'AWAITING B&D APPROVAL'

_Scenario 3_
**GIVEN** an investor's cash approval has not been seen
**WHEN** the investor-approved time is viewed
**THEN** it is empty

_Scenario 4_
**GIVEN** the investor's cash approval has been seen on chain
**WHEN** the investor-approved time is viewed
**THEN** it shows the time of the approval

**Validations**

- Status words are asserted verbatim (CC-5).
- Values equal the stored trade values.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| An investor has no LEI | The LEI is shown empty. |

**Out of Scope**

The Approve action (story 3); the detection (story 4).

**Assumptions**

- 'Bonds to deliver' equals the trade's token quantity.

**References & Dependencies**

CC-1, CC-4, CC-5, CC-7. PRD M3-F09 SF01. Depends on story 1.

**Traceability:** SF M3-F09-SF01; FR FR-441; Lake rules ST-32.

## Story 3: B&D approves delivery trade by trade

**User Story**

As a Deal User acting for B&D, I want to approve each trade, so that only trades I have checked can be started.

**Context**

Each trade has its own Approve action. Approve records the approver and the timestamp and is audited. Approve is allowed at any time, but initiation needs both approvals.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a trade with status 'AWAITING B&D APPROVAL'
**WHEN** Approve is used
**THEN** the approver and the timestamp are recorded
**AND** the status is 'B&D APPROVED'
**AND** the approval is audited

_Scenario 2_
**GIVEN** several trades
**WHEN** Approve is used on one of them
**THEN** only that trade changes

_Scenario 3_
**GIVEN** a trade that is already 'B&D APPROVED'
**WHEN** Approve is used again
**THEN** it is refused and the record is unchanged

_Scenario 4_
**GIVEN** an unauthenticated call
**WHEN** Approve is requested
**THEN** it is refused and returns nothing

**Validations**

- There is no approve-all (CC-5).
- Approve does not depend on the investor's approval.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The investor has not approved cash | B&D can still approve; initiation needs both. |

**Out of Scope**

The initiation (story 6).

**Assumptions**

- The approver is the single Deal User.

**References & Dependencies**

CC-1, CC-5, CC-7. PRD M3-F09 SF03, FR-444, AC03. Depends on story 2.

**Traceability:** SF M3-F09-SF03; FR FR-444; AC M3-F09-AC03; Lake rules ST-32, VAL-89.

## Story 4: The investor's cash approval is guided and detected from the chain

**User Story**

As a Deal User, I want to see what the investor must approve and when it has, so that I do not act for the investor.

**Context**

There is no investor UI. The screen shows per trade the instructions for a scripted investor wallet. The platform detects the investor's cash approval from finalized chain events.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a trade
**WHEN** its instructions are viewed
**THEN** they show the spender, the amount and the trade for the investor wallet

_Scenario 2_
**GIVEN** the scripted investor wallet approves the cash to the DVD Transfer Manager
**WHEN** the approval is finalized on chain
**THEN** the platform detects it
**AND** the investor-approved time is shown

_Scenario 3_
**GIVEN** an approval is made by a wallet that is not the trade's investor
**WHEN** it is detected
**THEN** it is not counted for the trade

_Scenario 4_
**GIVEN** the screen is viewed
**WHEN** the actions are checked
**THEN** there is no 'Open investor portal', 'Connect Wallet' or 'Save Deal'

**Validations**

- The platform never approves for the investor (CC-2).
- Only finalized events count.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The investor approves a different amount | The approval counts only if it covers the cash due. |

**Out of Scope**

The funds check (story 5).

**Assumptions**

- The scripted wallet is the investor's own account.

**References & Dependencies**

CC-1 to CC-4, CC-7. PRD M3-F09 SF04, BR-215, BR-216. Depends on story 2.

**Traceability:** SF M3-F09-SF04; BR BR-215, BR-216; Lake rules BR-338, BR-343.

## Story 5: The funds check refuses a trade the investor cannot pay for

**User Story**

As a Deal User acting for B&D, I want a short trade refused before it starts, so that no trade begins that cannot complete.

**Context**

Before initiation, a funds check requires the investor's EURD balance and approval to the DVD Transfer Manager to each be at least the cash due, which equals the Allocation Amount.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an investor whose EURD balance and approval are each at least the cash due
**WHEN** the funds check runs
**THEN** it passes

_Scenario 2_
**GIVEN** an investor whose EURD balance is below the cash due (short funds)
**WHEN** the funds check runs
**THEN** the trade is refused
**AND** the shortage is shown

_Scenario 3_
**GIVEN** an investor whose approval to the DVD Transfer Manager is below the cash due or missing
**WHEN** the funds check runs
**THEN** the trade is refused

_Scenario 4_
**GIVEN** a refused trade
**WHEN** its status is viewed
**THEN** it stays 'READY' with the refusal shown

**Validations**

- The cash due is the Allocation Amount at par (CC-4).
- The refusal wording is not asserted (CC-5).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The investor tops up the balance after a refusal | The next check can pass. |

**Out of Scope**

The failure reason codes and notification (M3-F11).

**Assumptions**

- The balance and approval are read from the chain.

**References & Dependencies**

CC-1, CC-4, CC-5, CC-7. PRD M3-F09 SF02, FR-442, AC01. Depends on M3-F08.

**Traceability:** SF M3-F09-SF02; FR FR-442; AC M3-F09-AC01; Lake rules BR-340, VAL-88.

## Story 6: Step 13 shows the counters and grid and initiates the trades that are ready

**User Story**

As a Deal User acting for B&D, I want to start settlement for every trade that is ready, so that the swaps can proceed.

**Context**

Step 13 (Initiate DVD Transaction) shows the Total Supply, Total Trades, Settled and Pending counters and a trade grid. Initiate Settlement is disabled until the approvals exist.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the trades
**WHEN** Step 13 is opened
**THEN** it shows Total Supply, Total Trades, Settled and Pending
**AND** the grid shows each trade as 'READY' or 'SETTLED'

_Scenario 2_
**GIVEN** no trade has both B&D approval and the investor's cash approval
**WHEN** Step 13 is viewed
**THEN** 'Initiate Settlement' is disabled

_Scenario 3_
**GIVEN** some trades have both approvals and pass the funds check, and one fails the check
**WHEN** 'Initiate Settlement' is used
**THEN** the passing trades are initiated and signed with the B&D key by the worker
**AND** the failing trade stays 'READY' with its refusal shown
**AND** each trade is independent

_Scenario 4_
**GIVEN** only the investor's approval exists for a trade
**WHEN** 'Initiate Settlement' is requested
**THEN** that trade is not initiated

_Scenario 5_
**GIVEN** trades are not yet settled
**WHEN** the Pending counter is viewed
**THEN** it equals the trades not yet settled

**Validations**

- Initiation needs both approvals and a passing funds check (CC-3).
- Counters follow the trade statuses.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| All trades are settled | Pending is 0 and Settled equals Total Trades. |

**Out of Scope**

The swap and the Settled transition (M3-F10).

**Assumptions**

- The signing is under M3-F15.

**References & Dependencies**

CC-1 to CC-5, CC-7. PRD M3-F09 SF03, SF04, FR-443, FR-444, FR-447, AC03. Depends on stories 3 to 5.

**Traceability:** SF M3-F09-SF03, M3-F09-SF04; FR FR-18, FR-443, FR-444, FR-447; AC M3-F09-AC03; BR BR-215; Lake rules BR-338, BR-340, BR-343, ST-33, VAL-88, VAL-89.

## Story 7: An initiated trade waits for the investor's acceptance and times out after 3 days

**User Story**

As a Deal User acting for B&D, I want an initiated trade to wait for the investor without blocking others, so that one slow investor does not stop the deal.

**Context**

After initiation, a trade is in 'Awaiting acceptance' until the investor accepts from their own wallet. It times out after 3 days.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an initiated trade
**WHEN** its status is viewed
**THEN** it is 'Awaiting acceptance'

_Scenario 2_
**GIVEN** the scripted investor wallet accepts the trade on chain
**WHEN** the acceptance is finalized
**THEN** the platform detects it
**AND** the trade is ready for the swap of M3-F10

_Scenario 3_
**GIVEN** one trade is waiting for acceptance
**WHEN** other trades are initiated
**THEN** the other trades are not blocked

_Scenario 4_
**GIVEN** an initiated trade not accepted within 3 days (simulated clock)
**WHEN** the time passes
**THEN** it is marked expired
**AND** it can no longer be accepted
**AND** other trades are not affected

_Scenario 5_
**GIVEN** an expired trade
**WHEN** its status is viewed
**THEN** the re-initiation path is that of M3-F11

**Validations**

- The timeout is 3 days from the confirmed initiation (CC-6).
- The expired status wording is not asserted (CC-5).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The investor accepts just before the timeout | The acceptance is taken. |

**Out of Scope**

The swap (M3-F10); the retry (M3-F11).

**Assumptions**

- The timeout is applied by the platform.

**References & Dependencies**

CC-1 to CC-3, CC-5 to CC-7. PRD M3-F09 SF04, FR-445, AC02. Depends on story 6.

**Traceability:** SF M3-F09-SF04; FR FR-445; AC M3-F09-AC02; Lake rules BR-341, BR-343, ST-34.
