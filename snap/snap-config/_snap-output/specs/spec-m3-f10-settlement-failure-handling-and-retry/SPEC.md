---
id: SPEC-m3-f10-settlement-failure-handling-and-retry
companions:
  - ../../context/features/m3-f11-settlement-failure-handling-retry.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m3-f11-settlement-failure-handling-retry
refs: [M3-F11-SF01, M3-F11-SF02, M3-F11-SF03, M3-F11-SF04]
covers: [FR-15, FR-454, FR-455, FR-456, FR-458, FR-459]
acceptance: [M3-F11-AC01, M3-F11-AC02, M3-F11-AC03]
planner_rules: [BR-219, BR-220]
epic: FIBB-99247
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99247
order: 40
depends_on_specs:
  - spec-m3-f09-atomic-dvp-execution
  - spec-m3-f08-settlement-approval-and-trade-grid
rules_touched: [BR-143, BR-167, BR-392, BR-393, BR-394, BR-395, ST-50, ST-51, ST-52, VAL-128, VAL-129]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M3-F11 Settlement failure handling and retry

## Why

Make every failed trade explainable and recoverable without creating duplicates or partial settlement. A failed trade shows a reason, the right people are told, infrastructure faults retry a few times on their own, and business failures are fixed and re-triggered by the Deal User on the same trade. M3 is derived from non-workbook sources (D-017), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** Every failed trade shows why it failed.
  - **success:** A failed trade gets a reason code shown on Step 12 and Step 13: not eligible, missing cash approval, insufficient cash, insufficient inventory, already settled, not accepted in time, or infrastructure. A revert raises a visible failure banner and a log entry, and an email to the Deal User (FR-454, BR-220, AC01).

- **CAP-2**
  - **intent:** An investor whose funds are short is told.
  - **success:** When a trade fails for insufficient cash, an email-like message is recorded in a notification log the tester can inspect, and the trade shows 'notified' (FR-458).

- **CAP-3**
  - **intent:** Infrastructure faults retry safely, and reverts never do.
  - **success:** A KMS or RPC failure while sending retries automatically up to 3 times, then shows failure. A reverted transaction is never retried automatically. Insufficient inventory is not retried automatically either (FR-455, AC02).

- **CAP-4**
  - **intent:** The Deal User recovers a failed business trade on the same trade.
  - **success:** A failed trade shows a per-trade Retry button on Step 13 that re-triggers the same trade ID after the cause is fixed (FR-456). An expired trade, and a trade already Settled, have no Retry.

- **CAP-5**
  - **intent:** A retry never creates a second transaction, and every scenario ends safely.
  - **success:** An idempotency key means at most one transaction exists per trade attempt (BR-219). Each of the seven failure scenarios ends with both legs reverted or nothing sent, and a path forward where one exists (FR-459, AC03).

## Constraints

- The same trade ID is kept across every retry. Retry signing is under the policy of M3-F15 (FR-443). One Deal User acts for B&D (D-003), authenticated, deny-by-default, with the acting user recorded.
- Product owner answers that settle the PRD: an investor who does not accept within 3 days gives a failed trade with the reason 'not accepted in time' and no re-initiate path; the stuck-transaction re-send of FR-457 is not built, so a stuck or dropped transaction shows as failed; there is no external pager; the investor notification is a recorded email-like message.
- Reason-code names are asserted by meaning, and 'Retry' and 'notified' verbatim; message wording is not asserted.

## Non-goals

- The swap (M3-F10), the hash-chained audit trail (M3-F12), reconciliation (M3-F13), the signing worker (M3-F15).
- An external pager or chat alert, an investor UI, a re-initiate path for expired trades, and the same-nonce re-send (FR-457).

## Success signal

- AC01 to AC03 pass on Amoy: a tester sees each reason code on a failed trade, an RPC outage retry 3 times then fail, a Retry on the same trade ID succeed after the cause is fixed, and each of the seven scenarios (with the RPC outage and the 3-day clock simulated, and the dropped transaction shown as failed) end with both legs reverted or nothing sent. No baseline or target measure is stated.

## Assumptions

- The operator email goes to the Deal User; the product owner's answer was cut off and is not confirmed.
- The investor's contact for the notification is the one recorded for the deal.
- 'Already settled' and 'not accepted in time' are reason codes of the failed attempt, and a Settled trade stays Settled.

## Open Questions

- Business impact and success measure for failure handling: TBD, deferred by the owner (D-037).
