# M4-F01 UAT environment readiness and build freeze — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M4-F01 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99277](https://teamipreo.atlassian.net/jira/browse/FIBB-99277)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature adds no screen: it is environment, pipeline and runbook work.

## Cross-cutting rules

- **CC-1** Promotion is dev, QA, UAT through CI/CD only, and the image is built once per commit and promoted unchanged. Hosting and tooling are those of M1-F14. (SPEC constraints; PRD FR-600.)
- **CC-2** UAT data is synthetic only. Testers sign in through Okta (S&P tenant). (SPEC constraints; PRD S-01.)
- **CC-3** Code freeze is from 04-Jan-2027 and the milestone is 22-Jan-2027. No new scope enters during UAT; changes follow change-request governance. (SPEC constraints; PRD D-029, BR-300.)
- **CC-4** The reset and freeze runbooks are written and documented before UAT starts. (SPEC constraints.)
- **CC-5** The UAT scripts and defect triage are M4-F02 and M4-F03, and the closing demonstration is M4-F05. The chain is never reset. Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence. (SPEC non-goals.)

## Story 1: The unchanged build is promoted to UAT through CI/CD only, and the smoke test passes

**User Story**

As an S&P UAT tester, I want to test the very build that was verified, so that what I accept is what ships.

**Context**

The frozen build is promoted from QA to UAT by the pipeline, and a smoke test runs before UAT starts.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the frozen build
**WHEN** it is deployed to UAT
**THEN** it is the image built once for the commit, unchanged
**AND** the smoke test passes

_Scenario 2_
**GIVEN** the smoke test
**WHEN** it runs
**THEN** it checks the app opens, Okta sign-in works and the Deal Calendar loads
**AND** it checks the api, worker, database, queue and KMS answer
**AND** it checks the Amoy RPC is reachable and the DVD Transfer Manager and EURD are present on Amoy

_Scenario 3_
**GIVEN** the smoke test
**WHEN** it runs
**THEN** it does not create a full deal

_Scenario 4_
**GIVEN** a failing smoke check
**WHEN** the test runs
**THEN** UAT is not opened to testers

_Scenario 5_
**GIVEN** a build changed by hand outside the pipeline
**WHEN** a promotion is attempted
**THEN** it is refused

**Validations**

- Promotion by CI/CD only (CC-1).
- The smoke test is a short scripted check.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The Amoy RPC is down at deploy time | The smoke test fails and UAT is not opened. |

**Out of Scope**

Executing the UAT scripts (M4-F02).

**Assumptions**

- The QA build was verified before promotion.

**References & Dependencies**

CC-1, CC-5. PRD M4-F01 SF01, FR-600, AC01. Depends on M1-F14.

**Traceability:** SF M4-F01-SF01; FR FR-600; AC M4-F01-AC01; Lake rules BR-262, VAL-53.

## Story 2: UAT is seeded with synthetic data and the demo deal data, and the base wallets are funded

**User Story**

As an S&P UAT tester, I want a stocked environment, so that I can start at deal creation and run unaided.

**Context**

The seeded state holds the rule content, templates, allocation file and the single synthetic demo deal data, with no pre-created deal.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a freshly seeded UAT
**WHEN** a tester opens it
**THEN** the rule content, templates, allocation file and demo deal data are present
**AND** no deal is pre-created

_Scenario 2_
**GIVEN** the seeded data
**WHEN** it is inspected
**THEN** it is synthetic only

_Scenario 3_
**GIVEN** the deployer wallet, the B&D wallet and the EURD holder
**WHEN** the setup runs
**THEN** each is funded with POL, and the EURD holder holds EURD

_Scenario 4_
**GIVEN** a run's investor wallets
**WHEN** the deal reaches funding
**THEN** they are generated and funded by the normal flow of M3-F08

**Validations**

- Synthetic data only (CC-2).
- No pre-created deal.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A wallet runs low on POL | The entry check reports it before testing starts. |

**Out of Scope**

Building the demo deal logic itself.

**Assumptions**

- The EURD holder is as set in M3-F08.

**References & Dependencies**

CC-2, CC-5. PRD M4-F01 SF02, FR-601. Depends on M3-F08.

**Traceability:** SF M4-F01-SF02; FR FR-601; Lake rules BR-263.

## Story 3: Tester accounts exist in Okta and the entry check confirms each tester can sign in

**User Story**

As an S&P UAT tester, I want my account ready before UAT, so that I can start on day one.

**Context**

The S&P Okta administrator creates the tester accounts. The entry check confirms each listed tester can sign in.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a list of testers
**WHEN** the S&P Okta administrator has created their accounts
**THEN** each tester has an account in the S&P tenant

_Scenario 2_
**GIVEN** the entry check
**WHEN** it runs on the deployed build
**THEN** each listed tester signs in and reaches the Deal Calendar

_Scenario 3_
**GIVEN** a tester who cannot sign in
**WHEN** the entry check runs
**THEN** the failure is reported by name before UAT starts

_Scenario 4_
**GIVEN** an account not on the list
**WHEN** it tries to sign in
**THEN** it is refused

**Validations**

- Okta is the authentication (CC-2).
- The check names each tester.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A tester is added after the entry check | The check is run for that tester before they start. |

**Out of Scope**

Creating the accounts (done by S&P's Okta administrator).

**Assumptions**

- The Okta administrator is available before the entry check.

**References & Dependencies**

CC-2. PRD M4-F01 SF02. Depends on M2-F01.

**Traceability:** SF M4-F01-SF02.

## Story 4: The reset runbook returns the environment to the seeded state with new wallets

**User Story**

As an S&P UAT tester, I want a used environment put back, so that I can repeat a test from a clean state.

**Context**

A runbook restores the database to the seeded state, leaves the on-chain contracts alone, and generates new test wallets.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a used UAT environment
**WHEN** the reset runbook is executed
**THEN** the database returns to the clean seeded state
**AND** no deal from the earlier run remains

_Scenario 2_
**GIVEN** the on-chain contracts
**WHEN** the reset runs
**THEN** they are not changed

_Scenario 3_
**GIVEN** the reset
**WHEN** it completes
**THEN** new test wallets are generated for the next run

_Scenario 4_
**GIVEN** the runbook
**WHEN** it is reviewed
**THEN** it is documented before UAT starts

**Validations**

- The chain is never reset (CC-5).
- The runbook is written (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The reset is run during the change freeze | It is allowed, since it is a data reset, not a code change. |

**Out of Scope**

Resetting on-chain state.

**Assumptions**

- Old wallets are retired, not reused.

**References & Dependencies**

CC-4, CC-5. PRD M4-F01 SF03, FR-602, AC02. Depends on story 2.

**Traceability:** SF M4-F01-SF03; FR FR-602; AC M4-F01-AC02; Lake rules BR-264.

## Story 5: The change freeze blocks promotion during sign-off, and every lift is recorded

**User Story**

As an S&P UAT tester, I want the build to stay still during sign-off, so that my results stay valid.

**Context**

The CI/CD pipeline blocks promotion to UAT during the change freeze unless a named approver lifts it.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the change freeze
**WHEN** a promotion to UAT is attempted
**THEN** it is blocked by the pipeline

_Scenario 2_
**GIVEN** a named approver
**WHEN** lifts the freeze
**THEN** the promotion can proceed
**AND** the lift is recorded with the approver and the time

_Scenario 3_
**GIVEN** a new scope item raised during UAT
**WHEN** it is received
**THEN** it follows change-request governance and is not built into the frozen build

_Scenario 4_
**GIVEN** the freeze procedure
**WHEN** it is reviewed
**THEN** it is documented before UAT starts

**Validations**

- The freeze is enforced by the pipeline, not by agreement (CC-1).
- Every lift is recorded (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A critical fix is needed | It needs a named approver's lift, which is recorded. |

**Out of Scope**

Deciding which changes are approved.

**Assumptions**

- The named approvers are listed in the runbook.

**References & Dependencies**

CC-1, CC-3, CC-4. PRD M4-F01 FR-603, BR-300. Depends on story 1.

**Traceability:** SF M4-F01-SF03; FR FR-603; BR BR-300; Lake rules BR-265, BR-266, VAL-54, ST-9.
