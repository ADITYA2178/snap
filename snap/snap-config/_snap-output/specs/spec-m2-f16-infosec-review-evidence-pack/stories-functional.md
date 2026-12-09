# M2-F17 InfoSec review evidence pack — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M2-F17 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99270](https://teamipreo.atlassian.net/jira/browse/FIBB-99270)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature has no application screen or API. Every scenario is a check on the pack: the report and the documents kept per milestone.

## Cross-cutting rules

- **CC-1** There is no InfoSec team. The team consolidates its own tool reports into one internal report, and the tools are aligned with the offline team. The client review report of the PRD is dropped. (SPEC constraint; user answers.)
- **CC-2** The report is generated for each pull request created against the main branch and lists the CodeQL, Dependabot, Wiz and Checkmarx results. A tool with no result is listed as 'not run' with its reason, and the pack does not meet the gate until it has a result. (SPEC CAP-1; user answers.)
- **CC-3** The M2 gate entry condition is every control S-01 to S-14 and S-16 passing or deferred by agreement, the deploy flow working, and zero open high findings from CodeQL. A control row passes only with evidence or an agreed deferral. (SPEC constraint; PRD BR-143, BR-145.)
- **CC-4** Slither and S-14 are taken in M3, so the M2 pack has no Slither report and S-14 is shown as 'taken in M3'. S-06 points to the Okta configuration and the client's attestation. (SPEC constraint; user answers.)
- **CC-5** The pack holds only synthetic or masked data and no secrets, tokens or key material. (SPEC constraint; PRD BR-144, S-01, S-12.)
- **CC-6** The pack is kept per milestone in the repository with links to the CI reports. A pack is also produced at M3 and M4. Third-party audit and penetration testing are out of scope. (SPEC constraint; PRD D-035.)
- **CC-7** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: the consolidated internal report replaces the client review report, and Slither moves to M3. (SPEC constraint.)

## Story 1: A pull request to main produces one consolidated security report

**User Story**

As a team member, I want one internal security report for each pull request to main, so that all scan results are in one place.

**Context**

The tools run when a pull request is created against the main branch. The consolidated report lists the CodeQL, Dependabot, Wiz and Checkmarx results.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a pull request created against the main branch
**WHEN** the pipeline completes
**THEN** one consolidated report exists
**AND** it lists the CodeQL, Dependabot, Wiz and Checkmarx results

_Scenario 2_
**GIVEN** the report is read
**WHEN** each tool entry is checked
**THEN** it shows the tool, the commit, the date, the count by severity and a link to the full report

_Scenario 3_
**GIVEN** a tool has no result for the pull request
**WHEN** the report is read
**THEN** that tool is listed as 'not run' with its reason
**AND** the pack does not meet the gate until it has a result

_Scenario 4_
**GIVEN** the report is read
**WHEN** the Slither entry is looked for
**THEN** there is no Slither entry in the M2 report

**Validations**

- The report is generated from the tools' own output (CC-1).
- Four tools are listed, and Slither is not (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Two pull requests to main are open | Each has its own report. |

**Out of Scope**

Fixing findings; the report for M3 and M4 (CC-6).

**Assumptions**

- The CI scans are those of M1-F14.

**References & Dependencies**

CC-1, CC-2, CC-4, CC-6, CC-7. PRD M2-F17 SF02, FR-331, AC02, D-035. Depends on M1-F14.

**Traceability:** SF M2-F17-SF02; FR FR-331; AC M2-F17-AC02; Lake rules BR-335, BR-336.

## Story 2: The control evidence matrix has a row for every control

**User Story**

As a team member, I want a matrix showing how each security control is verified, so that I can see which controls pass.

**Context**

The matrix has one row for each of S-01 to S-14 and S-16, with the control, its verification method, the evidence reference and a status.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the pack
**WHEN** the matrix is read
**THEN** there is one row for each of S-01 to S-14 and S-16
**AND** each row has the control, its verification method, the evidence reference and a status

_Scenario 2_
**GIVEN** a control's evidence belongs to a later milestone
**WHEN** its row is read
**THEN** it shows 'taken in M3' with the reason

_Scenario 3_
**GIVEN** the S-14 row
**WHEN** it is read
**THEN** it shows 'taken in M3'

_Scenario 4_
**GIVEN** the S-06 row
**WHEN** it is read
**THEN** it points to the Okta configuration and the client's attestation

_Scenario 5_
**GIVEN** a row has no evidence and no agreed deferral
**WHEN** the matrix is checked against the gate
**THEN** it does not pass

**Validations**

- Every control has a row (CC-3).
- A row passes only with evidence or an agreed deferral (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A control has evidence from several features | The row lists each evidence reference. |

**Out of Scope**

The evidence itself, produced by the owning features.

**Assumptions**

- The control texts are those of the Scope Report.

**References & Dependencies**

CC-3, CC-4, CC-7. PRD M2-F17 SF01, FR-330, BR-143, AC01. Depends on M1-F14.

**Traceability:** SF M2-F17-SF01; FR FR-330; AC M2-F17-AC01; BR BR-143; Lake rules BR-333, BR-337, VAL-86.

## Story 3: The pack includes the architecture and operations documents

**User Story**

As a team member, I want the documents that describe the system in the pack, so that the controls can be understood.

**Context**

The pack includes the descriptions that show where the controls apply.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the pack
**WHEN** its contents are checked
**THEN** it includes the architecture specification
**AND** it includes a data-flow description
**AND** it includes an architecture and network diagram

_Scenario 2_
**GIVEN** the pack
**WHEN** its contents are checked
**THEN** it includes an IAM/KMS key matrix
**AND** it includes a secrets and encryption inventory with a data posture statement
**AND** it includes CI/CD controls and logging evidence

_Scenario 3_
**GIVEN** a document is missing
**WHEN** the pack is checked against the gate
**THEN** the pack does not meet the gate and the missing document is named

**Validations**

- All six items are present (SPEC CAP-3).
- The documents contain no secrets (CC-5).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A document is out of date with the system | It is updated before the gate is met. |

**Out of Scope**

Writing the system architecture itself.

**Assumptions**

- The documents are kept with the pack in the repository.

**References & Dependencies**

CC-3, CC-5, CC-6. PRD M2-F17 SF03, FR-332, AC02. Depends on M2-F14.

**Traceability:** SF M2-F17-SF03; FR FR-332; AC M2-F17-AC02; Lake rules VAL-87.

## Story 4: Findings are logged and the pack meets the gate without secrets

**User Story**

As a team member, I want findings logged and the pack checked against the gate, so that the milestone can close with no open high findings.

**Context**

Every finding in the consolidated report is logged for closure. The gate entry condition and the safety of the pack are checked.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the consolidated report lists findings
**WHEN** the finding log is read
**THEN** each finding has an id, a description, an owner and a status

_Scenario 2_
**GIVEN** CodeQL has an open high finding
**WHEN** the gate is checked
**THEN** the gate is not met

_Scenario 3_
**GIVEN** every control row passes or is deferred, the deploy flow works and CodeQL has zero open high findings
**WHEN** the gate is checked
**THEN** the M2 gate entry condition is met

_Scenario 4_
**GIVEN** the pack is scanned
**WHEN** its contents are checked
**THEN** it holds no secrets, tokens or key material
**AND** it holds only synthetic or masked data

**Validations**

- No deadline is asserted for closing findings (CC-3).
- Only CodeQL's high findings are gated at M2 (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A finding is closed after the pack is delivered | The log status is updated for the re-check. |

**Out of Scope**

Fixing findings; the re-check.

**Assumptions**

- The deploy flow is that of M2-F14.

**References & Dependencies**

CC-3 to CC-7. PRD M2-F17 SF04, FR-333 as amended, BR-143 to BR-145, AC01. Depends on M2-F14.

**Traceability:** SF M2-F17-SF04; FR FR-333; AC M2-F17-AC01, M2-F17-AC02; BR BR-143, BR-144, BR-145; Lake rules BR-333, BR-334, BR-335, VAL-87.
