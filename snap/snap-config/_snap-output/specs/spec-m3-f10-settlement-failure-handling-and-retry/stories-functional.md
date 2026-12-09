# M3-F11 Settlement failure handling and retry — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M3-F11 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99247](https://teamipreo.atlassian.net/jira/browse/FIBB-99247)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature adds a Retry action on Step 13 but no investor screen.

## Cross-cutting rules

- **CC-1** One Deal User acts for B&D. Every endpoint behind Retry is deny-by-default and the acting user is recorded. An unauthenticated call returns nothing and changes nothing. (SPEC constraint; PRD D-003.)
- **CC-2** The reason codes are: not eligible, missing cash approval, insufficient cash, insufficient inventory, already settled, not accepted in time, and infrastructure. They are asserted by meaning. 'Retry' and 'notified' are asserted verbatim. The wording of messages is not asserted. (SPEC CAP-1, constraints.)
- **CC-3** The same trade ID is kept across every retry, and an idempotency key allows at most one transaction per trade attempt. A Settled trade stays Settled. (SPEC CAP-5; PRD BR-219.)
- **CC-4** Alerts are a visible failure banner, a log entry and an email to the Deal User. There is no external pager or chat alert. The investor notification is an email-like message recorded in a log the tester can inspect. (SPEC CAP-1, CAP-2; user answers.)
- **CC-5** Retry signing is under the M3-F15 policy. The swap is M3-F10, the audit trail M3-F12 and reconciliation M3-F13. (SPEC non-goals.)
- **CC-6** The same-nonce re-send (FR-457) and a re-initiate path for expired trades are not built, so a stuck or dropped transaction shows as failed. The operator email recipient is the Deal User and is not confirmed. Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence. Test data is synthetic only. (SPEC constraints, assumptions.)

## Story 1: A failed trade shows its reason code, with a banner, a log entry and an operator email

**User Story**

As a Deal User acting for B&D, I want to see why a trade failed, so that I know what to fix.

**Context**

Every failed trade is given one reason code, shown on Step 12 and Step 13. A revert raises an alert.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a trade reverted because the receiving wallet is not registered
**WHEN** Step 13 is viewed
**THEN** it shows the reason 'not eligible'

_Scenario 2_
**GIVEN** a failed trade of each other kind
**WHEN** Step 13 and Step 12 are viewed
**THEN** each shows its code: missing cash approval, insufficient cash, insufficient inventory, already settled, not accepted in time or infrastructure

_Scenario 3_
**GIVEN** a revert
**WHEN** it is recorded
**THEN** a failure banner is shown
**AND** a log entry is written
**AND** an email is sent to the Deal User

_Scenario 4_
**GIVEN** a trade that is not failed
**WHEN** its row is viewed
**THEN** no reason code is shown

**Validations**

- One code per failed attempt (CC-2).
- No external pager (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A trade has two failures in turn | The latest code is shown and the earlier one stays in the log. |

**Out of Scope**

The retry (story 4); the audit trail (M3-F12).

**Assumptions**

- The email goes to the Deal User (CC-6).

**References & Dependencies**

CC-1, CC-2, CC-4. PRD M3-F11 SF01, SF02, FR-454, BR-220, AC01. Depends on M3-F10.

**Traceability:** SF M3-F11-SF01, M3-F11-SF02; FR FR-15, FR-454; AC M3-F11-AC01; BR BR-220; Lake rules BR-394, VAL-128.

## Story 2: An investor with short funds is notified, and the trade shows notified

**User Story**

As a Deal User, I want the investor told when their cash is short, so that they can top up.

**Context**

When a trade fails for insufficient cash, an email-like message to the investor is recorded in a notification log. There is no investor UI.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a trade that fails for insufficient cash
**WHEN** the failure is recorded
**THEN** a message to the investor is written to the notification log
**AND** the trade shows 'notified'

_Scenario 2_
**GIVEN** a trade that fails for insufficient inventory
**WHEN** the failure is recorded
**THEN** no investor message is sent

_Scenario 3_
**GIVEN** a trade that fails for another reason
**WHEN** the failure is recorded
**THEN** no cash-shortage message is sent

_Scenario 4_
**GIVEN** the notification log
**WHEN** it is inspected
**THEN** it lists the trade, the investor and the time

**Validations**

- Only the cash-short code notifies the investor (CC-4).
- The wording is not asserted (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The investor has no contact on the deal | The log shows the notification as not sent. |

**Out of Scope**

Sending to a real mailbox beyond the recorded log.

**Assumptions**

- The investor's contact is the one recorded for the deal.

**References & Dependencies**

CC-2, CC-4, CC-6. PRD M3-F11 SF02, FR-458. Depends on story 1.

**Traceability:** SF M3-F11-SF02; FR FR-458; Lake rules BR-395, ST-51.

## Story 3: Infrastructure failures retry 3 times and then fail; reverts and inventory failures are not retried

**User Story**

As a Deal User, I want brief infrastructure faults to recover by themselves, so that I am only asked to act on real failures.

**Context**

A KMS or RPC failure while sending is retried automatically up to 3 times. A reverted transaction is never retried automatically.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an RPC failure while sending
**WHEN** the worker retries
**THEN** it retries up to 3 times
**AND** if all fail the trade shows 'infrastructure' failure

_Scenario 2_
**GIVEN** an RPC failure that clears on the second attempt
**WHEN** the worker retries
**THEN** the transaction is sent once and the trade continues

_Scenario 3_
**GIVEN** a reverted transaction
**WHEN** it is recorded
**THEN** it is not retried automatically

_Scenario 4_
**GIVEN** a trade that fails for insufficient inventory
**WHEN** it is recorded
**THEN** it is not retried automatically

**Validations**

- The limit is 3 automatic retries (CC-3).
- Only one transaction exists per attempt (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The outage lasts through all 3 | The failure is shown and the trade can be re-triggered under story 4. |

**Out of Scope**

A stuck or dropped transaction re-send (CC-6).

**Assumptions**

- The outage is simulated in the test setup.

**References & Dependencies**

CC-2, CC-3, CC-5. PRD M3-F11 SF03, FR-455, AC02. Depends on M3-F10.

**Traceability:** SF M3-F11-SF03; FR FR-455; AC M3-F11-AC02; Lake rules BR-167, BR-392.

## Story 4: The Deal User retries a failed trade on the same trade ID

**User Story**

As a Deal User acting for B&D, I want to re-trigger a failed trade once I have fixed the cause, so that the deal can finish.

**Context**

A failed trade shows a per-trade Retry on Step 13. It re-triggers the same trade ID. An expired trade has no Retry.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a trade that failed because the wallet was not registered, now registered
**WHEN** Retry is used
**THEN** the same trade ID is re-triggered
**AND** a swap can complete and the trade can become SETTLED

_Scenario 2_
**GIVEN** a trade that failed for insufficient cash, now funded
**WHEN** Retry is used
**THEN** the same trade ID is re-triggered

_Scenario 3_
**GIVEN** a trade that failed as 'not accepted in time'
**WHEN** Step 13 is viewed
**THEN** it stays failed
**AND** no Retry or re-initiate is offered

_Scenario 4_
**GIVEN** a SETTLED trade
**WHEN** Step 13 is viewed
**THEN** no Retry is offered

_Scenario 5_
**GIVEN** an unauthenticated call
**WHEN** Retry is requested
**THEN** it is refused and nothing changes

**Validations**

- Retry creates no new trade ID (CC-3).
- Retry is shown only for failed trades (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Retry is clicked twice | Only one transaction results. |

**Out of Scope**

Re-initiating an expired trade (CC-6).

**Assumptions**

- Retry follows the same Settle click rule as M3-F10.

**References & Dependencies**

CC-1, CC-3, CC-6. PRD M3-F11 SF04, FR-456. Depends on story 1.

**Traceability:** SF M3-F11-SF04; FR FR-456; AC M3-F11-AC01; Lake rules BR-392, BR-393, ST-52, VAL-129.

## Story 5: A retry never creates a second transaction, and all seven failure scenarios end safely

**User Story**

As a Deal User and the person who signs off the proof of value, I want every failure to end with nothing half-done and a way forward where one exists, so that the money is safe.

**Context**

Each of the seven scenarios is a scripted Amoy test: not-registered wallet, missing cash approval, insufficient cash, investor never accepts, RPC outage mid-settlement, duplicate retry, and a dropped transaction. The RPC outage and the 3-day clock are simulated.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the not-registered, missing-approval and insufficient-cash scenarios
**WHEN** each is run
**THEN** both legs are reverted or nothing is sent
**AND** a Retry is possible after the cause is fixed

_Scenario 2_
**GIVEN** the investor never accepts and the simulated clock passes 3 days
**WHEN** the trade is viewed
**THEN** it is failed with 'not accepted in time'
**AND** nothing moved
**AND** there is no Retry

_Scenario 3_
**GIVEN** an RPC outage mid-settlement
**WHEN** it is run
**THEN** either one transaction or none is sent
**AND** the trade can be retried after 3 failed automatic attempts

_Scenario 4_
**GIVEN** Retry clicked twice, or an old transaction replayed
**WHEN** it is run
**THEN** the idempotency key allows only one transaction

_Scenario 5_
**GIVEN** a transaction that is dropped
**WHEN** it is run
**THEN** the trade shows as failed
**AND** no second transaction settles in addition

**Validations**

- At most one transaction per attempt (CC-3).
- Each scenario ends with both legs reverted or nothing sent.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Two retries race | One transaction results. |

**Out of Scope**

Re-sending with the same nonce and more gas (CC-6).

**Assumptions**

- The dropped transaction is simulated in the test setup.

**References & Dependencies**

CC-2, CC-3, CC-6. PRD M3-F11 FR-459, BR-219, AC03. Depends on stories 1 to 4.

**Traceability:** FR FR-459; AC M3-F11-AC03; BR BR-219; Lake rules BR-143, BR-167, BR-392, BR-393, ST-50.
