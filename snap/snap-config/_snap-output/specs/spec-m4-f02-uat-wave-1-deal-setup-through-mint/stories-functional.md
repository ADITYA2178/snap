# M4-F02 UAT Wave 1: deal setup through mint (T1-T10) — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M4-F02 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99277](https://teamipreo.atlassian.net/jira/browse/FIBB-99277)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature adds no screen: it is UAT execution, evidence and defect work.

## Cross-cutting rules

- **CC-1** The acceptance-criteria scripts (05_AC and the M1 and M2 workbooks) are the only reference for the UAT scripts, and their detailed steps are not rewritten here. Wave 1 is T1 to T10. (SPEC constraints; PRD FR-605, D-030.)
- **CC-2** Severities: critical blocks a test with no workaround; high is a wrong result or data loss with a workaround; medium is cosmetic or minor wrong behaviour; low is anything else. A named fix date is a date agreed in triage. (SPEC constraints.)
- **CC-3** Testers use the reset of M4-F01 between scripted runs, and a test counts as passed only on a clean run. Fixes reach UAT only through the lift of the change freeze. No new scope enters during UAT. (SPEC constraints; PRD BR-300.)
- **CC-4** Evidence per test is a screenshot of the result screen and, for the on-chain tests, the Amoy transaction hash, attached to the test record. (SPEC CAP-1.)
- **CC-5** T11 to T14 are M4-F03, regression is M4-F04, and the closing demonstration is M4-F05. Test data is synthetic only. (SPEC non-goals.)

## Story 1: S&P users execute T1 to T10 from a clean deploy against the agreed scripts

**User Story**

As an S&P UAT tester, I want to run the tests myself, so that I can confirm the product meets the agreed criteria.

**Context**

The ten tests are deal creation, jurisdiction profile, override, non-overridable rule, allocation validation, investor registration, deployment validation, deployment, mint governance and quantity.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a clean UAT deploy and the agreed scripts
**WHEN** S&P users execute T1 to T10
**THEN** each test follows its script from the acceptance-criteria pack

_Scenario 2_
**GIVEN** a test run
**WHEN** it starts
**THEN** the environment is in the clean seeded state

_Scenario 3_
**GIVEN** a test run that did not start from a clean state
**WHEN** it ends
**THEN** it does not count as passed

_Scenario 4_
**GIVEN** a tester
**WHEN** runs a test unaided
**THEN** no step needs help from the delivery team

**Validations**

- The scripts are the only reference (CC-1).
- A pass counts only on a clean run (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A test depends on the result of an earlier test | The scripts' order is followed and the earlier result is on the same clean run. |

**Out of Scope**

Rewriting the scripts; T11 to T14 (M4-F03).

**Assumptions**

- The test names are those in the PRD.

**References & Dependencies**

CC-1, CC-3, CC-5. PRD M4-F02 SF01, FR-604, FR-605. Depends on M4-F01.

**Traceability:** SF M4-F02-SF01; FR FR-604, FR-605; Lake rules BR-171, BR-223.

## Story 2: Each test passes with evidence attached to its record

**User Story**

As an S&P UAT tester and a reviewer, I want proof for every result, so that acceptance can be audited.

**Context**

Evidence is a screenshot of the result screen and, for the on-chain tests, the Amoy transaction hash.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a passed test
**WHEN** its record is reviewed
**THEN** it holds a screenshot of the result screen

_Scenario 2_
**GIVEN** a passed on-chain test such as deployment, mint governance or quantity
**WHEN** its record is reviewed
**THEN** it also holds the Amoy transaction hash

_Scenario 3_
**GIVEN** a test with no evidence
**WHEN** the Wave 1 review is held
**THEN** it does not count as passed

_Scenario 4_
**GIVEN** the evidence
**WHEN** it is inspected
**THEN** it shows synthetic data only

**Validations**

- Every pass has evidence (CC-4).
- Hashes are those of confirmed transactions.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A transaction hash is for a failed transaction | The test is not passed on it. |

**Out of Scope**

Evidence for T11 to T14 (M4-F03).

**Assumptions**

- Evidence is stored with the test record.

**References & Dependencies**

CC-4, CC-5. PRD M4-F02 AC01. Depends on story 1.

**Traceability:** SF M4-F02-SF01; AC M4-F02-AC01; Lake rules VAL-28.

## Story 3: Defects are triaged daily with severities and a named fix date for mediums

**User Story**

As an S&P UAT tester, I want defects ranked and decided each day, so that blockers are cleared quickly.

**Context**

The S&P tester lead and the delivery team triage daily and record the defect list in Jira with a decision on each.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a defect found during a test
**WHEN** it is raised
**THEN** it is recorded in the Jira defect list with a severity from the agreed scale

_Scenario 2_
**GIVEN** the daily triage
**WHEN** it is held
**THEN** each open defect gets a decision recorded that day

_Scenario 3_
**GIVEN** a medium defect
**WHEN** it is triaged
**THEN** it gets a named fix date agreed in the triage

_Scenario 4_
**GIVEN** a critical defect
**WHEN** it is found
**THEN** it blocks the affected test until fixed

**Validations**

- The severity scale is that of CC-2.
- The daily decision is recorded.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A defect's severity is disputed | The triage meeting decides and records it. |

**Out of Scope**

Fixing the defects (story 4).

**Assumptions**

- The tester lead and the delivery team both attend.

**References & Dependencies**

CC-2, CC-3. PRD M4-F02 SF02, FR-606. Depends on story 1.

**Traceability:** SF M4-F02-SF02; FR FR-606; Lake rules BR-224, BR-225, BR-226.

## Story 4: Release candidate 2 carries the agreed fixes, failed tests are re-run, and the exit review is recorded

**User Story**

As an S&P UAT tester, I want fixes proven and the wave closed on the record, so that I can sign off Wave 1.

**Context**

Agreed fixes go into release candidate 2 and reach UAT through the lift of the freeze. After it, the failed tests are re-run, plus any test touching changed code.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** agreed Wave 1 fixes
**WHEN** release candidate 2 is built
**THEN** it contains the fixes and is promoted through CI/CD with the freeze lift recorded

_Scenario 2_
**GIVEN** release candidate 2 on UAT
**WHEN** the failed tests and tests touching changed code are re-run
**THEN** each is re-run from a clean state
**AND** the unaffected tests stay passed

_Scenario 3_
**GIVEN** the Wave 1 exit
**WHEN** the review with S&P is held
**THEN** each T1 to T10 result and the open defects are listed and recorded

_Scenario 4_
**GIVEN** the exit review
**WHEN** it ends
**THEN** no critical or high defect is open
**AND** each medium defect has a named fix date

**Validations**

- No new scope enters (CC-3).
- Exit is a recorded review.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A fix breaks another test | That test is re-run and the defect is raised. |

**Out of Scope**

Wave 2 and the S&P retest (M4-F03).

**Assumptions**

- Release candidate 2 is deployed through M4-F01's pipeline.

**References & Dependencies**

CC-3, CC-5. PRD M4-F02 AC02, FR-606. Depends on stories 2 and 3, M4-F01.

**Traceability:** SF M4-F02-SF02; FR FR-606; AC M4-F02-AC02; Lake rules BR-225, VAL-29.
