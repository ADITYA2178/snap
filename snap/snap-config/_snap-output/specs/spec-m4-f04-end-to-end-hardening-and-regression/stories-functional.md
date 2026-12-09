# M4-F04 End-to-end hardening and regression — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M4-F04 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99277](https://teamipreo.atlassian.net/jira/browse/FIBB-99277)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature adds no screen: it is automated testing, measurement and release work.

## Cross-cutting rules

- **CC-1** Automated end-to-end tests use Playwright Java with BDD. A clean deploy means the reset of M4-F01. The UAT scripts remain those of M4-F02 and M4-F03. (SPEC constraints.)
- **CC-2** Investor actions in the suite use the scripted investor wallet, and the 3-day timeout uses the simulated clock. On-chain steps run on Polygon Amoy with synthetic data only. (SPEC CAP-1, constraints.)
- **CC-3** A night is stable if the whole suite passes on its first attempt. No re-run counts as a pass. (SPEC CAP-2.)
- **CC-4** The release freeze is a release tag plus the pipeline block of M4-F01, with every lift recorded. (SPEC CAP-4.)
- **CC-5** Security remediation and the InfoSec re-check are M4-F05, the UAT waves are M4-F02 and M4-F03, and the closing demonstration for S&P is later. Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence. (SPEC non-goals.)

## Story 1: T1 to T14 run as automated regression from a clean deploy, nightly on QA and once on UAT

**User Story**

As a QA lead, I want the full flow tested automatically, so that releases do not regress behaviour.

**Context**

The regression suite covers T1 to T14, including settlement failure, reversion and retry.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a clean deploy of QA
**WHEN** the nightly run starts
**THEN** T1 to T14 run as automated tests from the reset state

_Scenario 2_
**GIVEN** the settlement tests
**WHEN** they run
**THEN** the investor actions use the scripted wallet
**AND** the 3-day timeout uses the simulated clock

_Scenario 3_
**GIVEN** the UAT build after the freeze
**WHEN** the regression is run once
**THEN** T1 to T14 run with test accounts that sign in through Okta

_Scenario 4_
**GIVEN** a test that fails
**WHEN** the run ends
**THEN** the failure is reported with the test name and the step

**Validations**

- The suite runs from a clean deploy (CC-1).
- The settlement steps follow CC-2.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| An earlier test leaves state that affects a later one | The suite runs from the reset state and fails the dependent test with its cause. |

**Out of Scope**

Security tests (M4-F05).

**Assumptions**

- Okta test accounts exist from M4-F01.

**References & Dependencies**

CC-1, CC-2, CC-5. PRD M4-F04 SF01, FR-610. Depends on M4-F01, M4-F02, M4-F03.

**Traceability:** SF M4-F04-SF01; FR FR-610; Lake rules BR-216, BR-217.

## Story 2: The nightly stability is measured at above 90% over the final two sprints

**User Story**

As a QA lead, I want to know the automation can be trusted, so that a failure means something.

**Context**

Stability is stable nights divided by nights run in Sprints 9 and 10.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the nightly runs of the final two sprints
**WHEN** they are summarised
**THEN** stability is stable nights divided by nights run
**AND** a night counts as stable only if the whole suite passed on its first attempt

_Scenario 2_
**GIVEN** a night passed only after a re-run
**WHEN** it is counted
**THEN** it is not counted as stable

_Scenario 3_
**GIVEN** the summary
**WHEN** stability is read
**THEN** it is above 90%

_Scenario 4_
**GIVEN** stability at or below 90%
**WHEN** the summary is read
**THEN** the failing causes are listed for fixing

**Validations**

- The definition is that of CC-3.
- The period is Sprints 9 and 10 of the WBS.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A night is skipped because QA was down | It counts as a night run and not stable. |

**Out of Scope**

Fixing the application defects found (M4-F02, M4-F03).

**Assumptions**

- The nightly runs start early enough for the period.

**References & Dependencies**

CC-3. PRD M4-F04 SF02, FR-611, AC01. Depends on story 1.

**Traceability:** SF M4-F04-SF02; FR FR-611; AC M4-F04-AC01; Lake rules BR-214, BR-215, VAL-23.

## Story 3: The 15-minute demonstration run completes cleanly on the release candidate

**User Story**

As a QA lead, I want the demo to run unattended and quickly, so that it can be shown live without failure.

**Context**

The demonstration run uses the seeded synthetic demo deal from deal creation through settlement. Investor actions are scripted, and the timeout scenario is excluded.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the release candidate and the seeded demo deal data
**WHEN** the demonstration run starts
**THEN** it runs from deal creation through settlement

_Scenario 2_
**GIVEN** the run
**WHEN** it ends
**THEN** it completes without failure
**AND** it takes 15 minutes or less

_Scenario 3_
**GIVEN** the run
**WHEN** it uses investor actions
**THEN** they are performed by the scripted wallet

_Scenario 4_
**GIVEN** a run that fails or takes longer
**WHEN** it ends
**THEN** the failing step or the time overrun is reported

**Validations**

- 15 minutes is the limit (SPEC CAP-3).
- The timeout scenario is excluded (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The chain is slow | The overrun is reported with the slow step. |

**Out of Scope**

The closing demonstration for S&P.

**Assumptions**

- The demo deal data is that seeded by M4-F01.

**References & Dependencies**

CC-2, CC-5. PRD M4-F04 FR-612, AC02. Depends on story 1, M4-F01.

**Traceability:** FR FR-612; AC M4-F04-AC02; Lake rules VAL-24.

## Story 4: The final regression gates the release freeze, and the release is tagged with a recorded pipeline block

**User Story**

As a QA lead, I want the shipped release to be the proven one and to stay still, so that acceptance holds.

**Context**

The final regression runs before the freeze. A failed test blocks the freeze unless a named approver accepts it with a reason.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the release candidate
**WHEN** the final regression passes
**THEN** the final release is deployed
**AND** a release tag is applied
**AND** the pipeline blocks promotion

_Scenario 2_
**GIVEN** a failed test in the final regression
**WHEN** the freeze is requested
**THEN** it is blocked until the test is fixed or accepted by a named approver
**AND** an acceptance records the approver and the reason

_Scenario 3_
**GIVEN** the freeze
**WHEN** a promotion is attempted
**THEN** it is blocked

_Scenario 4_
**GIVEN** a named approver lifting the freeze
**WHEN** they lift it
**THEN** the promotion can proceed
**AND** the lift is recorded with the approver and the time

**Validations**

- The freeze is the tag plus the pipeline block (CC-4).
- Every lift is recorded.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A hotfix is needed after the freeze | It needs a recorded lift and a new regression. |

**Out of Scope**

Security remediation (M4-F05).

**Assumptions**

- The named approvers are listed in the release runbook.

**References & Dependencies**

CC-4, CC-5. PRD M4-F04 SF03. Depends on stories 1 to 3, M4-F01.

**Traceability:** SF M4-F04-SF03; Lake rules BR-216.
