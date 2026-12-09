---
type: Feature
title: "Settlement failure handling & retry"
slug: m3-f11-settlement-failure-handling-retry
status: proposed
source_commit: none
timestamp: 2026-12-09
owner: needs-confirmation
ref: M3-F11
release: M3
origin: snapct-intake
---

# Settlement failure handling & retry

## 1. Purpose and scope

Every failed trade is explainable and recoverable without a duplicate transaction or a partial settlement. The Deal User sees a reason code, an alert and, where one exists, a Retry path. Source: M3-F11 (`plan:02-master-prd/Master_PRD.md#M3-F11`). Depends on M3-F10 (atomic DvP) and M3-F15 (worker signing and ChainInstruction processing).

**In scope**
- Reason codes (SF01), operator notification (SF02), infrastructure retry (SF03), operator re-trigger (SF04).
- Investor notification when funds are short, recorded in a log.

**Out of scope**
- Same-nonce re-send of a stuck or dropped transaction. FR-457 is withdrawn by the product owner. Such a transaction shows as failed.
- An external pager.
- A re-initiate path for an expired or Settled trade.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Sees the reason code on Step 12 and Step 13. Clicks the per-trade Retry button on Step 13. Receives the failure email. |
| Investor EOA | Receives the funds-short message. Approves cash and accepts the trade from their own wallet. |
| worker role | Sends the ChainInstruction. Retries infrastructure send errors. |

## 3. Feature journeys

#### UJ-83: Fix a business failure and retry
scope: feature
feature: m3-f11-settlement-failure-handling-retry

**Actor:** Deal User · **Goal:** Resolve a failed trade and settle it with the same trade ID.

1. Settlement reverts for a business reason such as missing cash approval or insufficient cash.
2. The trade shows its reason code on Step 12 and Step 13. The Deal User gets a banner, a log entry and an email.
3. Where funds are short, the investor is notified and the trade shows 'notified'.
4. The Deal User or the investor corrects the cause.
5. The Deal User clicks Retry on Step 13. The same trade ID settles again.

**Alternate paths**
- At step 4: the cause is an unregistered wallet → the correction is made first, then Retry is clicked.

**Error paths**
- At step 5: the trade is Settled or expired → no Retry button is offered.

```mermaid
flowchart LR
  A[Revert] --> B[Reason code shown] --> C[Cause corrected] --> D[Retry same trade ID] --> E[Settled]
```

#### UJ-84: Infrastructure failure retries automatically
scope: feature
feature: m3-f11-settlement-failure-handling-retry

**Actor:** the system (worker role) · **Goal:** Recover from a KMS or RPC send error without a duplicate transaction.

1. A send fails because of a KMS or RPC error.
2. The ChainInstruction returns to Queued and is sent again, up to 3 times.
3. The send succeeds and settlement continues.

**Alternate paths**
- At step 3: all 3 retries fail → the failure is surfaced to the Deal User with reason code infrastructure.

**Error paths**
- At step 1: the transaction is mined and reverted → it is not retried automatically.

```mermaid
flowchart LR
  A[Send error] --> B[Queued] --> C{Retry less than 3?}
  C -- yes --> A
  C -- no --> D[Failure surfaced]
```

#### UJ-85: Investor never accepts
scope: feature
feature: m3-f11-settlement-failure-handling-retry

**Actor:** Deal User · **Goal:** Understand why a trade did not settle when the investor did not accept.

1. The investor does not accept within 3 days.
2. The trade fails with reason code 'not accepted in time'.
3. The Deal User sees the reason code and the alert.

**Alternate paths**
- None. There is no re-initiate path.

**Error paths**
- At step 3: the Deal User looks for Retry → none is offered.

```mermaid
flowchart LR
  A[Awaiting acceptance] --> B[3 days pass] --> C[Failed: not accepted in time]
```

## 4. Functional requirements

#### FR-724: Reason codes on failed trades
The system assigns a reason code to a failed trade. The Deal User sees it on Step 12 and Step 13. Realizes UJ-83. Covers M3-F11-SF01, planner FR-454, SCO-FR-15, AC01.

**Consequences (testable):**
- A reverted ineligible trade shows the reason code 'not eligible'. A retry path exists after correction (M3-F11-AC01).
- The code is one of: not eligible, missing cash approval, insufficient cash, insufficient inventory, already settled, not accepted in time, infrastructure.
- The code appears on Step 12 and on Step 13.

Rules: VAL-128

#### FR-725: Operator notification of a failure
The system alerts the Deal User when a settlement reverts. Realizes UJ-83. Covers M3-F11-SF02, planner BR-220.

**Consequences (testable):**
- A visible failure banner is shown.
- A log entry is written.
- An email is sent to the Deal User.
- No external pager is called.

Rules: BR-394

#### FR-726: Automatic retry of infrastructure failures
The worker role retries a KMS or RPC send error automatically, up to 3 times. Realizes UJ-84. Covers M3-F11-SF03, planner FR-455, AC02.

**Consequences (testable):**
- Given an RPC failure, the send is attempted again, up to 3 times (M3-F11-AC02).
- After the third failed retry the failure is surfaced.
- A reverted transaction is never retried automatically.
- A retry does not create a second transaction.

Rules: BR-167, BR-392

**Out of Scope:** Same-nonce re-send of a stuck or dropped transaction (planner FR-457, withdrawn). That transaction shows as failed.

#### FR-727: Operator re-trigger of a business failure
The Deal User can re-trigger the same trade ID with a per-trade Retry button on Step 13, after correcting a business failure. Realizes UJ-83. Covers M3-F11-SF04, planner FR-456.

**Consequences (testable):**
- Retry settles the same trade ID. No new trade is created.
- A retry does not create a second transaction.
- An expired trade ('not accepted in time') shows no Retry button.
- A Settled trade shows no Retry button.

Rules: BR-392, BR-393, VAL-129

#### FR-728: Investor notification when funds are short
The system notifies the investor when funds are short. Realizes UJ-83. Covers planner FR-458.

**Consequences (testable):**
- An email-like message is recorded in a notification log that the tester can inspect.
- The trade shows 'notified'.

Rules: BR-395

#### FR-729: Seven failure scenarios end safely
Each of the seven failure scenarios ends with both legs reverted or nothing sent, and with a path forward where one exists. Realizes UJ-83, UJ-84 and UJ-85. Covers planner FR-459, AC03.

**Consequences (testable):**
- Each of SC-347 to SC-353 ends with no bond and no cash moved.
- Where a path forward exists, it is shown to the Deal User (M3-F11-AC03).

Rules: BR-143, BR-167, BR-392

## 5. Business rules this feature owns

- BR-392 A retry never creates a second transaction. The ChainInstruction idempotency key prevents it (planner BR-219).
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#M3-F11
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-393 An expired trade ('not accepted in time') and a Settled trade have no Retry. There is no re-initiate path.
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#M3-F11-FR-456
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-128 A failed trade carries exactly one reason code from: not eligible, missing cash approval, insufficient cash, insufficient inventory, already settled, not accepted in time, infrastructure.
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#FR-454
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-129 Retry re-triggers the same trade ID.
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#FR-456
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-347 When a trade is attempted with a wallet not in the eligibility registry → both legs revert, reason code 'not eligible' is shown, and a retry path exists after correction.
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#M3-F11-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-348 When the investor cash approval is missing at settlement → both legs revert and reason code 'missing cash approval' is shown.
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#FR-459
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-349 When cash is insufficient at settlement → both legs revert, reason code 'insufficient cash' is shown, and the investor is notified.
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#FR-459
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-350 When the investor never accepts within 3 days → nothing is sent, the trade fails with 'not accepted in time', and no Retry is offered.
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#M3-F11
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-351 When an RPC outage occurs during settlement → nothing is sent or a send is retried up to 3 times, with no partial settlement.
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#FR-459
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-352 When settlement is re-triggered for a trade → no second transaction is created.
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#FR-459
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-353 When a transaction is dropped → the trade shows as failed and no same-nonce re-send is made.
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#FR-457
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-50 Trade: awaiting investor acceptance → Failed (not accepted in time) when 3 days pass without acceptance.
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#M3-F11
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-51 Trade: Failed (funds short) → shows 'notified' when the investor is notified.
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#FR-458
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-52 Trade: Failed (business reason) → settlement re-triggered when the Deal User clicks Retry on the same trade ID.
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#FR-456
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> AwaitingAcceptance
  AwaitingAcceptance --> FailedExpired: 3 days
  [*] --> FailedBusiness
  FailedBusiness --> Notified: funds short
  FailedBusiness --> Retried: Retry
```

## 9. Exceptions and error handling

- SC-354 When all 3 automatic retries of a KMS or RPC send fail → the failure is surfaced to the Deal User with reason code 'infrastructure'.
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#M3-F11-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-355 When a transaction is mined and reverted (status 0) → it is not retried automatically.
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#FR-455
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

- BR-394 A revert raises a visible failure banner, a log entry and an email to the Deal User. There is no external pager (planner BR-220).
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#M3-F11
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-395 The investor funds-short notification is an email-like message recorded in a notification log. It is not sent by an external channel.
  feature: m3-f11-settlement-failure-handling-retry
  source: plan:02-master-prd/Master_PRD.md#FR-458
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M3-F10 (atomic DvP execution) and M3-F15 (worker signing policy and ChainInstruction processing).
- Cross-feature rules apply: BR-143 (atomic delivery and payment), BR-156 (idempotency key), BR-167 (retry limits), BR-144 (traceability).

**Open questions**
- None.

**Decisions**
- Resolved Q-149: The same-nonce re-send of a stuck transaction (FR-457) is not built; a stuck or dropped transaction shows as failed (product owner, via spec-m3-f10-settlement-failure-handling-and-retry).
  feature: m3-f11-settlement-failure-handling-retry

## Retired

None.
