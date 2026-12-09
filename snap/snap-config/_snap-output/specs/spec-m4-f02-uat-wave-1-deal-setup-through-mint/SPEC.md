---
id: SPEC-m4-f02-uat-wave-1-deal-setup-through-mint
companions:
  - ../../context/features/m4-f02-uat-wave-1-deal-setup-through-mint-t1-t10.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m4-f02-uat-wave-1-deal-setup-through-mint-t1-t10
refs: [M4-F02-SF01, M4-F02-SF02]
covers: [FR-604, FR-605, FR-606]
acceptance: [M4-F02-AC01, M4-F02-AC02]
planner_rules: []
epic: FIBB-99277
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99277
order: 46
depends_on_specs:
  - spec-m4-f01-uat-environment-readiness-and-build-freeze
rules_touched: [BR-171, BR-223, BR-224, BR-225, BR-226, VAL-28, VAL-29]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M4-F02 UAT Wave 1: deal setup through mint (T1-T10)

## Why

Demonstrate that an S&P business user can complete the flow from deal creation to mint unaided. S&P users run tests T1 to T10 against the agreed scripts, defects are triaged daily, and release candidate 2 carries the agreed fixes. M4 adds no new functionality. It is derived from non-workbook sources (WBS v3 Sprint 9, Scope Report, Success Factors), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** S&P users prove the journey from deal creation to mint themselves.
  - **success:** S&P users execute T1 to T10 from a clean deploy: deal creation, jurisdiction profile, override, non-overridable rule, allocation validation, investor registration, deployment validation, deployment, mint governance and quantity. Each passes with evidence: a screenshot of the result screen, and for the on-chain tests the Amoy transaction hash, attached to the test record (FR-604, FR-605, AC01).

- **CAP-2**
  - **intent:** Defects are found, ranked and closed in the open.
  - **success:** Defects are triaged daily by the S&P tester lead and the delivery team and recorded as a defect list in Jira with a daily decision on each. Agreed fixes go into release candidate 2. At exit no critical or high defect is open and each medium defect has a named fix date agreed in triage (FR-606, AC02).

## Constraints

- The acceptance-criteria scripts (05_AC and the M1 and M2 workbooks) are the only reference for the UAT scripts. The Scope Report mapping is superseded (D-030). Wave 1 is T1 to T10 (WBS v3). The detailed steps come from the scripts and are not rewritten here.
- Severities: critical blocks a test with no workaround; high is a wrong result or data loss with a workaround; medium is cosmetic or minor wrong behaviour; low is anything else.
- Testers use the reset of M4-F01 between scripted runs, and a test counts as passed only on a clean run. After release candidate 2 the failed tests are re-run, plus any test touching changed code; the rest stay passed.
- Fixes reach UAT only through the lift of the change freeze of M4-F01. No new scope enters during UAT (BR-300).
- Wave 1 exit is a recorded review with S&P listing each result of T1 to T10 and the open defects.

## Non-goals

- T11 to T14 and the S&P retest (M4-F03), hardening and regression (M4-F04), the closing demonstration and sign-off (M4-F05), and new functionality.
- Rewriting the scripts.

## Success signal

- AC01 and AC02 pass: S&P users complete T1 to T10 on UAT with a screenshot and, where on-chain, a transaction hash for each; at the Wave 1 review no critical or high defect is open and every medium defect has a named fix date. No baseline or target measure beyond these is stated.

## Assumptions

- The test names are those in the PRD; their steps are in the acceptance-criteria scripts.
- Defects are recorded in the Jira project of the delivery team.

## Open Questions

- Business impact and success measure for UAT Wave 1: TBD, deferred by the owner (D-037).
