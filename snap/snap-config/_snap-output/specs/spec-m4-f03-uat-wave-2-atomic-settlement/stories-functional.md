# M4-F03 UAT Wave 2: atomic settlement (T11-T14) — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M4-F03 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99277](https://teamipreo.atlassian.net/jira/browse/FIBB-99277)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature adds no screen: it is UAT execution, evidence and defect work.

## Cross-cutting rules

- **CC-1** The acceptance-criteria scripts are the only reference for the UAT scripts, and Wave 2 is T11 to T14. The environment, reset and freeze are those of M4-F01, and the severities, triage, re-run and exit rules follow M4-F02. (SPEC constraints; PRD D-030.)
- **CC-2** There is no investor interface. The investor's cash approval and acceptance are done with the provided scripted investor wallet script, run once per investor wallet, with wallets generated per run. (SPEC CAP-1, assumptions.)
- **CC-3** The T11 script includes the Deal User's Settle click. The settlement time (under 60 seconds from the investor's acceptance being final) is recorded as a measurement, not a pass condition. (SPEC constraints.)
- **CC-4** T12's 'notified' is the failure alert and email to the Deal User. The investor notification is checked in T13 (short funds). (SPEC constraints.)
- **CC-5** Evidence comes from system records: the audit export, the failure records and the verify result of the deal. The trace evidence is the API response for one off-chain obligation with 'none (off-chain)' for the function and transaction; settlement hashes come from the reconciliation. (SPEC CAP-4, CAP-5, constraints.)
- **CC-6** T1 to T10 are M4-F02, regression M4-F04 and the closing demonstration M4-F05. Test data is synthetic only. (SPEC non-goals.)

## Story 1: S&P users settle eligible trades atomically (T11)

**User Story**

As an S&P UAT tester, I want to see bonds and cash move together, so that I can trust atomicity.

**Context**

T11 settles eligible trades. Investors act through the scripted investor wallet script, and the Deal User clicks Settle after each acceptance.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** eligible trades with funded investors
**WHEN** the testers run the investor wallet script for each investor wallet
**THEN** each investor's cash approval and acceptance are made on chain

_Scenario 2_
**GIVEN** an accepted trade
**WHEN** the Deal User clicks Settle
**THEN** bonds and cash move in one transaction
**AND** the trade is SETTLED

_Scenario 3_
**GIVEN** T11
**WHEN** it passes
**THEN** its record holds the settlement transaction hashes

_Scenario 4_
**GIVEN** the settlement time
**WHEN** it is measured
**THEN** it is recorded against the 60 second target and does not decide the pass

**Validations**

- The Settle click is part of the script (CC-3).
- Investor actions come from the wallet script (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| An investor wallet script run fails | It is re-run for that wallet from the same state. |

**Out of Scope**

The failure tests (stories 2 and 3).

**Assumptions**

- The script is supplied with the UAT environment.

**References & Dependencies**

CC-1 to CC-3, CC-6. PRD M4-F03 SF01, FR-607, AC01. Depends on M4-F02, M3-F10.

**Traceability:** SF M4-F03-SF01; FR FR-607; AC M4-F03-AC01; Lake rules BR-143, BR-347, BR-348.

## Story 2: A non-eligible trade is reverted, alerted and retried (T12), and approval or funds failures are handled (T13)

**User Story**

As an S&P UAT tester, I want to see failures stopped and recoverable, so that I can trust the safeguards.

**Context**

T12 uses a wallet outside the registry. T13 uses a missing cash approval or short funds.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a trade to a wallet outside the registry
**WHEN** Settle is used
**THEN** both legs revert
**AND** a reason code is shown
**AND** the failure alert and email reach the Deal User

_Scenario 2_
**GIVEN** that wallet registered afterwards
**WHEN** Retry is used on the same trade ID
**THEN** the trade can settle

_Scenario 3_
**GIVEN** a trade with a missing approval or short funds
**WHEN** it is attempted
**THEN** it is refused before sending or reverted with no bonds moved
**AND** for short funds the investor notification is recorded

_Scenario 4_
**GIVEN** T12 and T13
**WHEN** they pass
**THEN** their records hold the reversion transaction hashes where sent and the retry record

**Validations**

- T12's notified is the alert to the Deal User (CC-4).
- The investor notification is checked in T13.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The retry is clicked twice | Only one transaction results. |

**Out of Scope**

The seven-scenario sweep (story 3).

**Assumptions**

- T12 and T13 follow the acceptance-criteria scripts.

**References & Dependencies**

CC-1, CC-4, CC-6. PRD M4-F03 SF01, FR-607, AC01. Depends on story 1, M3-F11.

**Traceability:** SF M4-F03-SF01; FR FR-607; AC M4-F03-AC01; Lake rules BR-143, BR-347.

## Story 3: All seven failure scenarios end safely, including the simulated-clock timeout

**User Story**

As an S&P UAT tester and a reviewer, I want every failure path shown, so that no partial settlement is possible.

**Context**

The seven scenarios are an unregistered wallet, a missing cash approval, insufficient cash, an investor who never accepts, an RPC outage, a duplicate retry and a dropped transaction.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** each of the seven scenarios
**WHEN** it is executed
**THEN** it ends with both legs reverted or nothing sent

_Scenario 2_
**GIVEN** the investor never accepts
**WHEN** the simulated clock, switched on only for this scenario, passes 3 days
**THEN** the trade is failed with 'not accepted in time'
**AND** there is no Retry

_Scenario 3_
**GIVEN** all scenarios
**WHEN** they have been executed
**THEN** there are zero partial settlements

_Scenario 4_
**GIVEN** the simulated clock
**WHEN** UAT is used for other tests
**THEN** it is off

**Validations**

- The simulated clock is used for this scenario only (CC-1).
- 7 of 7 scenarios are executed.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A scenario is blocked by an earlier failure | The environment is reset and the scenario re-run. |

**Out of Scope**

The volume targets (story 4).

**Assumptions**

- The simulated clock is the one used in the M3 tests.

**References & Dependencies**

CC-1, CC-5. PRD M4-F03 FR-607, AC02. Depends on M3-F11.

**Traceability:** SF M4-F03-SF01; FR FR-607, FR-608; AC M4-F03-AC02; Lake rules BR-143, BR-350, VAL-93.

## Story 4: The volume targets and the safety metrics are shown from system records

**User Story**

As a reviewer, I want the targets and the zeros proven from the system's own records, so that acceptance rests on facts.

**Context**

The deal reaches the volume targets and the safety metrics are zero.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the completed deal
**WHEN** its volumes are counted
**THEN** at least one deal ran end to end under German law only, with 5 to 10 investors registered and at least 5 trades settled
**AND** 7 of 7 failure scenarios and 14 of 14 tests are done

_Scenario 2_
**GIVEN** the audit export and failure records of the deal
**WHEN** they are read
**THEN** partial settlements, ineligible transfers, mints above the cap, unapproved mints, off-policy signatures and duplicates are each zero

_Scenario 3_
**GIVEN** the verify result of the audit chain
**WHEN** it is read
**THEN** it passes

_Scenario 4_
**GIVEN** a metric shown only in a tester's note
**WHEN** the review is held
**THEN** it is not accepted as evidence

**Validations**

- Evidence is from system records (CC-5).
- Six safety metrics are each zero.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A metric is not zero | The cause is raised as a critical defect. |

**Out of Scope**

Production metrics.

**Assumptions**

- The audit export of M3-F12 is available on UAT.

**References & Dependencies**

CC-5. PRD M4-F03 FR-608, FR-609, AC02. Depends on stories 1 to 3, M3-F12.

**Traceability:** SF M4-F03-SF02; FR FR-608, FR-609; AC M4-F03-AC02; Lake rules BR-146, BR-147, VAL-92, VAL-93.

## Story 5: Traceability and reconciliation (T14) pass on the UAT build, with the retest rule applied to fixes

**User Story**

As an S&P UAT tester, I want the trace and the reconciliation proven on the build to be signed off, so that the deal is explainable.

**Context**

T14 saves the trace API response for one off-chain obligation, with a passing verify result, and the reconciliation response for the completed deal.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** one off-chain obligation
**WHEN** the trace API is called
**THEN** the response shows the rule, the capability and 'none (off-chain)' for the function and transaction
**AND** the verify result passes

_Scenario 2_
**GIVEN** the completed deal
**WHEN** reconciliation runs
**THEN** 100% of ChainInstructions match an event
**AND** the response is saved with the evidence, including the settlement hashes

_Scenario 3_
**GIVEN** a defect fixed after Wave 2 starts
**WHEN** the S&P retest runs
**THEN** the failed tests and any test touching changed code are re-run from a clean state

_Scenario 4_
**GIVEN** the Wave 2 exit review
**WHEN** it is held
**THEN** each T11 to T14 result and the open defects are listed and recorded
**AND** no critical or high defect is open

**Validations**

- The trace evidence is the API response (CC-5).
- The retest follows the M4-F02 rule (CC-1).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Reconciliation shows a missing event | It is raised as a critical defect. |

**Out of Scope**

A transaction-hash trace of obligations.

**Assumptions**

- The trace and reconciliation APIs are those of M3-F13 and M3-F14.

**References & Dependencies**

CC-1, CC-5. PRD M4-F03 SF02, FR-607, AC03. Depends on story 4, M3-F13, M3-F14.

**Traceability:** SF M4-F03-SF02; FR FR-607; AC M4-F03-AC03; Lake rules BR-144, BR-349, VAL-94.
