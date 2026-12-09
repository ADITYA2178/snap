---
id: SPEC-m4-f03-uat-wave-2-atomic-settlement
companions:
  - ../../context/features/m4-f03-uat-wave-2-atomic-settlement-t11-t14.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m4-f03-uat-wave-2-atomic-settlement-t11-t14
refs: [M4-F03-SF01, M4-F03-SF02]
covers: [FR-607, FR-608, FR-609]
acceptance: [M4-F03-AC01, M4-F03-AC02, M4-F03-AC03]
planner_rules: []
epic: FIBB-99277
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99277
order: 47
depends_on_specs:
  - spec-m4-f02-uat-wave-1-deal-setup-through-mint
  - spec-m3-f10-settlement-failure-handling-and-retry
  - spec-m3-f13-traceability-view
rules_touched: [BR-143, BR-144, BR-146, BR-147, BR-347, BR-348, BR-349, BR-350, VAL-92, VAL-93, VAL-94]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M4-F03 UAT Wave 2: atomic settlement (T11-T14)

## Why

Demonstrate atomic DvP, eligibility enforcement, failure reversion and retry, and end-to-end traceability to S&P. S&P users see settlement succeed and fail safely, so they can trust atomicity. M4 adds no new functionality. It is derived from non-workbook sources (WBS v3 Sprint 10, Scope Report, Success Factors), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** S&P users prove settlement themselves.
  - **success:** S&P users execute T11 (atomic DvP of eligible trades), T12 (non-eligible trade reverted, notified and retried), T13 (approval or funds failure) and T14 (traceability) on UAT, with evidence: the settlement and reversion transaction hashes, the retry record, the trace response and the reconciliation response (FR-607, AC01). The investor's approval and acceptance are done with the provided scripted investor wallet script, run once per investor wallet.

- **CAP-2**
  - **intent:** Every failure ends safely.
  - **success:** All seven failure scenarios are executed. Each ends with both legs reverted or nothing sent, and there are zero partial settlements (AC02). The investor-never-accepts scenario uses the simulated clock of the M3 tests, switched on only for that scenario, and ends failed with 'not accepted in time' and no Retry.

- **CAP-3**
  - **intent:** The run is big enough to mean something.
  - **success:** The volume targets are met: at least one deal end to end, German law only (no rule engine), 5 to 10 investors registered, at least 5 trades settled, 7 of 7 failure scenarios and 14 of 14 tests (FR-608).

- **CAP-4**
  - **intent:** The safety claims are shown from the system's own records.
  - **success:** Zero partial settlements, zero ineligible transfers, zero mints above the cap, zero unapproved mints, zero off-policy signatures and zero duplicates are each shown from the audit export and failure records of the deal and the verify result, not from testers' notes (FR-609).

- **CAP-5**
  - **intent:** The deal can be traced and reconciled on the build that will be signed off.
  - **success:** On the UAT build the trace API response for one off-chain obligation, with a passing verify result, and the reconciliation response for the completed deal are saved with the evidence, and 100% of ChainInstructions match an event (AC03).

## Constraints

- The acceptance-criteria scripts are the only reference for the UAT scripts (D-030). Wave 2 is T11 to T14. The environment, reset and freeze are those of M4-F01, and the severities, triage, re-run and exit rules follow M4-F02.
- The T11 script includes the Deal User's Settle click. The settlement time (under 60 seconds from the investor's acceptance being final) is recorded as a measurement, not a pass condition. T12's 'notified' is the failure alert and email to the Deal User; the investor notification is checked in T13 (short funds).
- The trace evidence (T14) is the API response for one off-chain obligation, with 'none (off-chain)' for the function and transaction; it is not a transaction hash link. The settlement hashes come from the reconciliation.
- The S&P retest re-runs the failed tests and any test touching changed code, from a clean state. No new scope enters during UAT (BR-300).

## Non-goals

- T1 to T10 (M4-F02), hardening and regression (M4-F04), the closing demonstration and sign-off (M4-F05), and new functionality.
- An investor interface, and a transaction-hash trace of obligations.

## Success signal

- AC01 to AC03 pass on UAT: each of T11 to T14 passes with its evidence; all seven failure scenarios end safely with zero partial settlements; and the completed deal reconciles to 100%. The volume targets are met, and each safety metric is zero from system records. No baseline or target measure beyond these is stated.

## Assumptions

- The scripted investor wallet script is supplied with the UAT environment, and the wallets are generated per run (M4-F01).
- The audit export, the failure records and the verify result are available for the deal on UAT.

## Open Questions

- Business impact and success measure for UAT Wave 2: TBD, deferred by the owner (D-037).
