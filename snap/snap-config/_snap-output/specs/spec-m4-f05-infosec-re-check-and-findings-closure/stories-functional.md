# M4-F05 InfoSec re-check and findings closure — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M4-F05 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99270](https://teamipreo.atlassian.net/jira/browse/FIBB-99270)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature has no screen or API: the pack, matrix and closure log are kept in the repository.

## Cross-cutting rules

- **CC-1** There is no InfoSec team, so the consolidated internal report replaces the client review report. Slither is not run in CI; the contract evidence is the manual audit record and the Hardhat tests. (SPEC constraints; user answers.)
- **CC-2** The pack, the matrix and the closure log are kept in the repository per milestone. The control texts S-01 to S-19 are those of the Scope Report. (SPEC constraints.)
- **CC-3** A finding is closed when it is fixed and the tool re-scan no longer shows it, or accepted with a reason by the product owner. High findings may not stay open; medium and low may with a reason. (SPEC CAP-2.)
- **CC-4** The delivery team's security owner prepares the closure log and the product owner signs it. (SPEC CAP-2.)
- **CC-5** New controls, a third-party penetration test, a client review report and the release freeze (M4-F04) are not built here. Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence. Test data is synthetic only. (SPEC non-goals.)

## Story 1: The control matrix extends to all 19 controls, each passing with evidence

**User Story**

As the product owner, I want every control shown to pass, so that I can approve the proof of value.

**Context**

The M2 matrix covered S-01 to S-14 and S-16. The M4 matrix has one row for each of S-01 to S-19.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the M4 re-check pack
**WHEN** the matrix is reviewed
**THEN** it has one row for each of S-01 to S-19
**AND** each row has the control, the verification method, the evidence reference and a status

_Scenario 2_
**GIVEN** each row
**WHEN** its status is read
**THEN** it passes with evidence

_Scenario 3_
**GIVEN** a row that would stay deferred
**WHEN** the re-check is held
**THEN** it is accepted only with the product owner's written agreement

_Scenario 4_
**GIVEN** S-14, shown as taken in M3 in M2-F17
**WHEN** it is read at M4
**THEN** it is evidenced by the manual audit record

**Validations**

- All 19 rows are present (CC-2).
- No row is deferred without written agreement.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A row has no evidence yet | The pack is not accepted until it has evidence. |

**Out of Scope**

New controls (CC-5).

**Assumptions**

- The M2-F17 matrix is the starting point.

**References & Dependencies**

CC-1, CC-2. PRD M4-F05 SF01, FR-613, AC01. Depends on M2-F17.

**Traceability:** SF M4-F05-SF01; FR FR-613; AC M4-F05-AC01; Lake rules BR-169, VAL-22.

## Story 2: Every finding has a closure entry, with no high finding open, signed by the product owner

**User Story**

As the product owner, I want every finding decided and recorded, so that nothing is left hanging.

**Context**

The closure log covers all findings from M2 and the later milestones.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the closure log
**WHEN** it is reviewed
**THEN** every finding from M2 and the later milestones has an entry

_Scenario 2_
**GIVEN** a fixed finding
**WHEN** the tool re-scan runs
**THEN** it no longer shows and the entry is closed

_Scenario 3_
**GIVEN** a medium or low finding that is not fixed
**WHEN** it is closed by acceptance
**THEN** the product owner's reason is recorded

_Scenario 4_
**GIVEN** a high finding
**WHEN** the re-check is held
**THEN** it is not open

_Scenario 5_
**GIVEN** the closure log
**WHEN** it is complete
**THEN** the security owner has prepared it and the product owner has signed it

**Validations**

- Closure follows CC-3.
- Preparer and signer are recorded (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A new high finding appears at the final release | It is fixed and re-scanned before the freeze. |

**Out of Scope**

Fixing the findings in code beyond what the log records.

**Assumptions**

- The security owner is named before the re-check.

**References & Dependencies**

CC-3, CC-4. PRD M4-F05 SF02, FR-613, AC01. Depends on M2-F17, story 1.

**Traceability:** SF M4-F05-SF02; FR FR-613; AC M4-F05-AC01; Lake rules BR-210, BR-211, BR-213, ST-6, ST-69.

## Story 3: The contract security evidence covers the four paths using the Hardhat tests and the manual audit record

**User Story**

As the product owner, I want the money-moving contracts shown safe, so that atomic settlement can be trusted.

**Context**

The evidence covers access control, the supply cap invariant, no partial DvP and unregistered transfer reverts for the mint and DvP paths.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Hardhat tests of M3-F10 and M3-F15
**WHEN** the pack is reviewed
**THEN** their results for access control, the supply cap invariant, no partial DvP and unregistered transfer reverts are included

_Scenario 2_
**GIVEN** a gap in those tests
**WHEN** it is found
**THEN** a new test is written for the gap and its result included

_Scenario 3_
**GIVEN** the contract code
**WHEN** the manual audit record is reviewed
**THEN** it shows no high vulnerability

_Scenario 4_
**GIVEN** the pack
**WHEN** it is reviewed
**THEN** it holds no Slither report

**Validations**

- Evidence is the Hardhat results and the manual audit (CC-1).
- New tests only for gaps.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A test fails | It is a high finding and must be fixed before closure. |

**Out of Scope**

Slither runs in CI.

**Assumptions**

- The Hardhat tests of M3-F10 and M3-F15 are available.

**References & Dependencies**

CC-1. PRD M4-F05 FR-614. Depends on M3-F07, M3-F15.

**Traceability:** SF M4-F05-SF01; FR FR-614; Lake rules BR-212, VAL-22.

## Story 4: The consolidated report is generated on the pull request to main, submitted with release candidate 1 and regenerated on the final release

**User Story**

As the product owner, I want the report to match the build that ships, so that approval is for the right thing.

**Context**

The report is consolidated from the CodeQL, Wiz, Checkmarx and Dependabot output when a pull request is created against the main branch.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a pull request against the main branch
**WHEN** it is created
**THEN** the consolidated report is generated from the four tools

_Scenario 2_
**GIVEN** the report
**WHEN** it is read
**THEN** zero high findings are open

_Scenario 3_
**GIVEN** release candidate 1
**WHEN** it is submitted
**THEN** the pack goes with it

_Scenario 4_
**GIVEN** the final release
**WHEN** it is built
**THEN** the report is regenerated so it matches the shipped build

**Validations**

- The four tools are CodeQL, Wiz, Checkmarx and Dependabot (CC-1).
- No screen or API (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A tool is unavailable | The report notes the gap and the re-check does not close until it is rerun. |

**Out of Scope**

A client review report.

**Assumptions**

- The tool output is aligned as in M2-F17.

**References & Dependencies**

CC-1, CC-2, CC-5. PRD M4-F05 FR-614. Depends on story 2, M4-F04.

**Traceability:** SF M4-F05-SF01; FR FR-614; Lake rules BR-211, BR-212.
