---
type: Feature
title: "UAT Wave 2: atomic settlement (T11-T14)"
slug: m4-f03-uat-wave-2-atomic-settlement-t11-t14
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M4-F03
release: M4
origin: snapct-intake
owner: needs-confirmation
---

# UAT Wave 2: atomic settlement (T11-T14)

## 1. Purpose and scope

S&P users run UAT scripts T11 to T14 to show atomic DvP, eligibility enforcement, failure reversion and retry, and end-to-end traceability. The feature depends on M4-F02, M3-F11 and M3-F14.

**In scope**
- T11 atomic DvP of eligible trades.
- T12 non-eligible trade reverted, notified and retried.
- T13 approval or funds failure.
- T14 traceability.
- Reconciliation validation.
- Seven failure scenarios.
- Volume targets and safety metrics.

**Out of scope**
- T1 to T10 (Wave 1, M4-F02).
- None other recorded.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Runs the deal under test. The PRD has one authenticated user and no roles (BR-150). |
| S&P UAT tester | Executes T11 to T14 and collects the evidence (M4-F03-US01). |
| Investor EOA (system actor) | Approves cash and accepts the trade through the scripted investor wallet script. |

## 3. Feature journeys

#### UJ-66: Run Wave 2 and collect evidence
scope: feature
feature: m4-f03-uat-wave-2-atomic-settlement-t11-t14

**Actor:** S&P UAT tester · **Goal:** Show that settlement succeeds and fails safely, with evidence for each test.

1. The tester runs the scripted investor wallet script once per investor wallet to approve and accept.
2. The tester runs T11 and the system settles eligible trades atomically. The tester records the settlement tx hashes.
3. The tester runs T12 and T13 and the failure scenarios. The tester records the reversion tx hashes and the retry record.
4. The tester runs T14 and records the trace API response and the reconciliation response.
5. The tester shows the safety metrics from the audit export, the failure records and the verify result.

**Alternate paths**
- At step 3: the investor-never-accepts scenario runs with the simulated clock of the M3 tests switched on for that scenario only.

**Error paths**
- At step 3: a failure scenario leaves a partial settlement → the safety metric for partial settlements is not zero and the scenario does not pass (SC-270).

```mermaid
flowchart LR
  A[Investor wallet script] --> B[T11 settle] --> C[T12 T13 failures] --> D[T14 trace] --> E[Reconcile and safety metrics]
```

## 4. Functional requirements

#### FR-668: Execute T11-T14 with evidence
S&P users can execute T11 to T14 and attach the required evidence to each. Realizes UJ-66. Covers M4-F03-SF01, FR-607, M4-F03-AC01.

**Consequences (testable):**
- Each of T11, T12, T13 and T14 passes with evidence attached.
- T11 and T12 evidence includes settlement and reversion tx hashes.
- T12 and T13 evidence includes the retry record.
- T14 evidence is the trace API response.
- The investor approval and acceptance are done by the scripted investor wallet script, once per investor wallet.

Rules: BR-347, BR-348, BR-349, BR-143

#### FR-669: Run the seven failure scenarios
S&P users can execute the seven failure scenarios, and each ends with both legs reverted or nothing sent. Realizes UJ-66. Covers M4-F03-SF01, FR-608, M4-F03-AC02.

**Consequences (testable):**
- All seven failure scenarios are executed (7/7).
- Zero partial settlements occur across all failure scenarios.
- The investor-never-accepts scenario uses the simulated clock, and the clock is off for every other scenario.

Rules: BR-143, BR-350, VAL-93

#### FR-670: Validate traceability and reconciliation
S&P users can validate traceability and reconciliation on the completed deal. Realizes UJ-66. Covers M4-F03-SF02, FR-607, M4-F03-AC01, M4-F03-AC03.

**Consequences (testable):**
- The trace API response for one off-chain obligation shows 'none (off-chain)' for the function and transaction, with a passing verify result.
- The reconciliation response shows 100% of ChainInstructions reconciled to an event.

Rules: BR-144, BR-349, VAL-94

#### FR-671: Meet the volume targets
The UAT run meets the volume targets. Realizes UJ-66. Covers M4-F03-SF01, FR-608.

**Consequences (testable):**
- At least 1 deal runs end to end, under German law only, with no rule engine.
- 5 to 10 investors are registered.
- At least 5 trades are settled.
- 7 of 7 failure scenarios and 14 of 14 tests are done.

Rules: VAL-92, BR-147

#### FR-672: Show the safety metrics
S&P users can show the safety metrics for the deal. Realizes UJ-66. Covers M4-F03-SF02, FR-609, M4-F03-AC02.

**Consequences (testable):**
- Each of these is zero: partial settlements, ineligible transfers, mints above cap, unapproved mints, off-policy signatures, duplicates.
- Each metric is shown from the audit export, the failure records and the verify result of the deal.

Rules: VAL-93, BR-146

## 5. Business rules this feature owns

- BR-347 T11 to T14 evidence is: settlement and reversion tx hashes, the retry record, the trace API response and the reconciliation response.
  feature: m4-f03-uat-wave-2-atomic-settlement-t11-t14
  source: plan:02-master-prd/Master_PRD.md#FR-607
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-348 The investor approval and acceptance use the provided scripted investor wallet script, run once per investor wallet.
  feature: m4-f03-uat-wave-2-atomic-settlement-t11-t14
  source: plan:02-master-prd/Master_PRD.md#FR-607
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-349 The T14 trace evidence is the API response for one off-chain obligation ('none (off-chain)' for the function and transaction, with a passing verify result), not a transaction hash link.
  feature: m4-f03-uat-wave-2-atomic-settlement-t11-t14
  source: plan:02-master-prd/Master_PRD.md#FR-607
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-350 The simulated clock of the M3 tests is switched on only for the investor-never-accepts scenario.
  feature: m4-f03-uat-wave-2-atomic-settlement-t11-t14
  source: plan:02-master-prd/Master_PRD.md#M4-F03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-92 Volume targets: at least 1 deal end to end, German law only, 5 to 10 investors registered, at least 5 trades settled, 7/7 failure scenarios, 14/14 tests.
  feature: m4-f03-uat-wave-2-atomic-settlement-t11-t14
  source: plan:02-master-prd/Master_PRD.md#FR-608
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-93 Safety metrics are zero for partial settlements, ineligible transfers, mints above cap, unapproved mints, off-policy signatures and duplicates, each shown from the audit export, the failure records and the verify result.
  feature: m4-f03-uat-wave-2-atomic-settlement-t11-t14
  source: plan:02-master-prd/Master_PRD.md#FR-609
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-94 When reconciliation runs on the completed deal, 100% of ChainInstructions reconcile to an event.
  feature: m4-f03-uat-wave-2-atomic-settlement-t11-t14
  source: plan:02-master-prd/Master_PRD.md#M4-F03-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-266 When T11 runs on eligible trades → both legs settle atomically and the settlement tx hashes are recorded.
  feature: m4-f03-uat-wave-2-atomic-settlement-t11-t14
  source: plan:02-master-prd/Master_PRD.md#M4-F03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-267 When T12 runs a non-eligible trade → the trade is reverted, the user is notified and the trade is retried; the reversion tx hash and the retry record are recorded.
  feature: m4-f03-uat-wave-2-atomic-settlement-t11-t14
  source: plan:02-master-prd/Master_PRD.md#M4-F03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-268 When T13 runs an approval or funds failure → the failure is handled by reversion and retry, and the evidence is recorded.
  feature: m4-f03-uat-wave-2-atomic-settlement-t11-t14
  source: plan:02-master-prd/Master_PRD.md#M4-F03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-269 When T14 runs → the trace API response for one off-chain obligation passes verify.
  feature: m4-f03-uat-wave-2-atomic-settlement-t11-t14
  source: plan:02-master-prd/Master_PRD.md#FR-607
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-270 When any of the seven failure scenarios runs → both legs are reverted or nothing is sent, and zero partial settlements occur.
  feature: m4-f03-uat-wave-2-atomic-settlement-t11-t14
  source: plan:02-master-prd/Master_PRD.md#M4-F03-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-271 When reconciliation runs on the completed deal → the reconciliation response is recorded as evidence (see VAL-94).
  feature: m4-f03-uat-wave-2-atomic-settlement-t11-t14
  source: plan:02-master-prd/Master_PRD.md#M4-F03-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 9. Exceptions and error handling

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M4-F02 (Wave 1), M3-F11 (settlement failure handling and retry) and M3-F14 (traceability view).
- The seven failure scenarios are those of M3-F11 (FR-459): unregistered wallet, missing cash approval, insufficient cash, investor never accepts, RPC outage mid-settlement, duplicate retry, dropped tx shown as failed.
- Wave 2 exit is part of the milestone exit: no critical or high defect open and a fix date for each medium defect (plan:03-milestones/M4_Hardening_UAT_and_Acceptance.md#6-exit-criteria).
- Product rules that apply: BR-143, BR-144, BR-146, BR-147, BR-150, BR-171.

**Open questions**
- None.

**Decisions**
- Resolved Q-126: The evidence is the trace API response and the reconciliation response, as in the Master PRD (product owner, via spec-m4-f03-uat-wave-2-atomic-settlement).
  feature: m4-f03-uat-wave-2-atomic-settlement-t11-t14
- Resolved Q-127: The reconciliation report is the API or command response for the completed deal, saved with the evidence (product owner, via spec-m4-f03-uat-wave-2-atomic-settlement).
  feature: m4-f03-uat-wave-2-atomic-settlement-t11-t14
