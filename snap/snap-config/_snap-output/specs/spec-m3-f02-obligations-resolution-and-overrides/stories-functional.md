# M3-F02 Obligations resolution and overrides — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M3-F02 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99223](https://teamipreo.atlassian.net/jira/browse/FIBB-99223)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the Issuer, who is the single Deal User, writes overrides. There are no roles. Every endpoint behind the Obligations step applies a deny-by-default authorization check, so an unauthorized call returns nothing and changes nothing. (SPEC constraint; PRD BR-100, BR-201, D-003, D-023.)
- **CC-2** Every obligation may be overridden with commentary and an evidence file, and its mandatory or overridable status is still displayed. A mandatory obligation that is neither met nor overridden blocks deployment (M2-F13) and sign-off. (SPEC constraint; PRD BR-201, BR-202, D-023.)
- **CC-3** The evidence file is at most 2 MB and is a PDF, PNG or JPEG, parsed safely, with the limits held as configuration. The commentary is required and must not be empty, and there is no minimum length. No whitelist-override warning is shown. (SPEC constraint; user answers; PRD S-08, D-025.)
- **CC-4** Every override attempt, accepted or refused, is audited with the acting user, and each change is written in one commit with its pending audit row. (SPEC constraint; PRD BR-203.)
- **CC-5** Obligation wording (source rule, explanation, status) comes from the static extract of M1-F13 and is not asserted. The refusal reasons are shown and their wording is not asserted. Only 'Override Commentary Register' and 'Overrides logged' are asserted as labels; other labels on the step are not asserted. (SPEC constraint.)
- **CC-6** An accepted override cannot be edited or withdrawn. The evidence is stored in S3 Object Lock and the record holds its reference; the scenarios do not assert bucket names or storage internals. (SPEC constraint; user answers.)
- **CC-7** Obligations is Step 6 and Review is Step 7. Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: a met obligation requires its satisfying step to be Complete, the evidence limit is 2 MB, and accepted overrides are final. The Review step is M3-F01 and sign-off is M3-F04. Test data is synthetic only. (SPEC constraint; PRD S-01.)

## Story 1: The obligation list shows each obligation with its status and reason

**User Story**

As a Deal User, I want to see why each obligation exists and where it stands, so that I can explain it.

**Context**

The Obligations step lists the obligations derived for the deal's jurisdiction profile. Each shows its source rule, its explanation, its status and its mandatory or overridable status.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal with a complete Jurisdictional Profile
**WHEN** the Obligations step is opened
**THEN** the obligations of the profile are listed
**AND** each shows its source rule and its explanation

_Scenario 2_
**GIVEN** the list is viewed
**WHEN** each obligation is checked
**THEN** it shows a status of open, met or overridden
**AND** it shows its mandatory or overridable status from the extract

_Scenario 3_
**GIVEN** some obligations are neither met nor overridden
**WHEN** the step is viewed
**THEN** the 'Obligations open' count equals the number of those obligations

_Scenario 4_
**GIVEN** an obligation is overridden
**WHEN** the step is viewed
**THEN** it shows as overridden and is not counted as open

**Validations**

- Wording comes from the extract and is not asserted (CC-5).
- The mandatory or overridable status is always shown (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The profile changes and an obligation is no longer derived | It leaves the list and any override stays in the register and the audit trail. |

**Out of Scope**

Authoring obligations (M3-F03, withdrawn); the Review tiles (M3-F01).

**Assumptions**

- The list is the obligation set of M1-F13.

**References & Dependencies**

CC-1, CC-2, CC-5, CC-7. PRD M3-F02 SF01, FR-405, FR-411, AC04. Depends on M1-F13, M1-F10.

**Traceability:** SF M3-F02-SF01; FR FR-405, FR-411; AC M3-F02-AC04; BR BR-201, BR-202.

## Story 2: An obligation is marked complete only while its step is Complete

**User Story**

As a Deal User, I want to mark an obligation complete once it is really met, so that it no longer blocks the deal.

**Context**

The user marks an obligation complete. It is accepted only while the step that satisfies it is Complete: Stakeholders for the Register Type obligation and Transfer Controls for the Whitelist Only obligation.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Stakeholders step is Complete
**WHEN** the Register Type obligation is marked complete
**THEN** it is accepted
**AND** its status is met

_Scenario 2_
**GIVEN** the Transfer Controls step is Complete
**WHEN** the Whitelist Only obligation is marked complete
**THEN** it is accepted
**AND** its status is met

_Scenario 3_
**GIVEN** the satisfying step is not Complete
**WHEN** the obligation is marked complete
**THEN** it is refused
**AND** its status stays open

_Scenario 4_
**GIVEN** an obligation is met
**WHEN** the M2-F13 deploy gate is checked
**THEN** the obligation no longer blocks it

_Scenario 5_
**GIVEN** a met obligation's satisfying step stops being Complete
**WHEN** the obligations are viewed
**THEN** the obligation returns to open

**Validations**

- A met value requires the satisfying step to be Complete (CC-2, SPEC CAP-2).
- Marking complete is an explicit user action.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| An obligation is already overridden | Marking it complete is not needed and its status stays overridden. |

**Out of Scope**

The deploy gate itself (M2-F13).

**Assumptions**

- The mapping of obligation to satisfying step is that of the extract.

**References & Dependencies**

CC-1, CC-2, CC-4, CC-7. PRD M3-F02 SF02, FR-406, BR-202, AC05. Depends on M1-F13, M2-F12.

**Traceability:** SF M3-F02-SF02; FR FR-406; AC M3-F02-AC05; BR BR-202; Lake rules BR-148, BR-367, ST-43, ST-45.

## Story 3: An override with commentary and evidence is accepted and recorded

**User Story**

As a Deal User, I want to override an obligation with commentary and evidence, so that an exception is justified.

**Context**

The user overrides an obligation by writing commentary and attaching an evidence file of at most 2 MB. The accepted override records the commentary, the evidence reference, the acting user and the timestamp.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an obligation that is open
**WHEN** the user supplies commentary and a PDF of 1 MB and overrides
**THEN** the override is accepted
**AND** the commentary, the evidence reference, the acting user and the timestamp are recorded

_Scenario 2_
**GIVEN** an accepted override
**WHEN** the obligation is viewed
**THEN** its status is overridden
**AND** it no longer blocks the deploy gate

_Scenario 3_
**GIVEN** an obligation marked mandatory
**WHEN** it is overridden with commentary and evidence
**THEN** the override is accepted

_Scenario 4_
**GIVEN** a PNG or JPEG of exactly 2 MB
**WHEN** it is supplied as evidence
**THEN** it is accepted

**Validations**

- Commentary is required and must not be empty (CC-3).
- The evidence is a PDF, PNG or JPEG of at most 2 MB (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The commentary is very long | It is accepted and recorded in full; there is no minimum length. |

**Out of Scope**

The refusals (story 4); the audit (story 5); the register (story 6).

**Assumptions**

- The Issuer is the single Deal User.

**References & Dependencies**

CC-1 to CC-3, CC-6, CC-7. PRD M3-F02 SF03, FR-407, FR-409, AC01, AC02. Depends on M1-F13.

**Traceability:** SF M3-F02-SF03; FR FR-407, FR-409, FR-410; AC M3-F02-AC01, M3-F02-AC02; BR BR-201, BR-202, BR-204; Lake rules BR-148, BR-366, BR-369, VAL-112, VAL-113, VAL-114, VAL-115, ST-44.

## Story 4: An incomplete or invalid override is refused with a specific reason

**User Story**

As a Deal User, I want an incomplete override refused with a reason, so that no exception goes unjustified.

**Context**

The server refuses an override that lacks commentary or evidence, or whose file is too large or of the wrong type, and shows the reason.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an open obligation
**WHEN** an override is made without commentary
**THEN** it is refused
**AND** a specific reason is shown

_Scenario 2_
**GIVEN** an open obligation
**WHEN** an override is made without an evidence file
**THEN** it is refused
**AND** a specific reason is shown

_Scenario 3_
**GIVEN** an evidence file larger than 2 MB
**WHEN** it is supplied
**THEN** the override is refused
**AND** a specific reason is shown

_Scenario 4_
**GIVEN** a file that is not a PDF, PNG or JPEG
**WHEN** it is supplied
**THEN** the override is refused
**AND** a specific reason is shown

_Scenario 5_
**GIVEN** a refused override
**WHEN** the obligation is viewed
**THEN** its status is unchanged

**Validations**

- The refusal is made on the server (CC-1).
- The reason wording is not asserted (CC-5).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The commentary is only spaces | It counts as empty and is refused. |

**Out of Scope**

The audit of the attempt (story 5).

**Assumptions**

- The evidence limits are configuration.

**References & Dependencies**

CC-1, CC-3, CC-5, CC-7. PRD M3-F02 SF04, FR-407, FR-410, AC01, AC02. Depends on story 3.

**Traceability:** SF M3-F02-SF04; FR FR-407, FR-408, FR-410; AC M3-F02-AC01, M3-F02-AC02; BR BR-201; Lake rules VAL-112, VAL-113, VAL-114, VAL-115.

## Story 5: Every override attempt is audited

**User Story**

As a reviewer, I want every override attempt on record, so that exceptions are traceable.

**Context**

Accepted and refused attempts are both audited with the acting user, in the same commit as the change.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an accepted override
**WHEN** the audit is read
**THEN** an entry exists with the acting user, the obligation and the outcome

_Scenario 2_
**GIVEN** a refused override
**WHEN** the audit is read
**THEN** an entry exists with the acting user, the obligation and the refusal

_Scenario 3_
**GIVEN** an unauthenticated call to override
**WHEN** the call is made
**THEN** it is refused
**AND** no change is made

_Scenario 4_
**GIVEN** a change that fails part way
**WHEN** the audit and the data are read
**THEN** neither the change nor a pending audit row is kept

**Validations**

- Every attempt is audited (CC-4).
- The change and its audit row are in one commit.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The same override is attempted twice | Each attempt has its own entry. |

**Out of Scope**

The audit trail view (M3-F12).

**Assumptions**

- The audit trail is the one used by the other features.

**References & Dependencies**

CC-1, CC-4, CC-7. PRD M3-F02 FR-408, BR-203, AC02. Depends on story 3.

**Traceability:** SF M3-F02-SF03, M3-F02-SF04; FR FR-408; AC M3-F02-AC02; BR BR-201, BR-203; Lake rules BR-365.

## Story 6: The register shows accepted overrides, which are final

**User Story**

As a Deal User, I want a register of the overrides with a count, and overrides that cannot be altered, so that the record is trustworthy.

**Context**

The 'Override Commentary Register' on the Obligations step lists each accepted override with its 'Overrides logged' count. Review reads the same records. The evidence is stored in S3 Object Lock.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an accepted override
**WHEN** the 'Override Commentary Register' is opened
**THEN** it shows the override
**AND** 'Overrides logged' shows 1

_Scenario 2_
**GIVEN** several accepted overrides
**WHEN** the register is viewed
**THEN** each is listed
**AND** the count equals the number of overrides

_Scenario 3_
**GIVEN** an accepted override
**WHEN** an edit or a withdrawal is attempted
**THEN** it is refused
**AND** the record is unchanged

_Scenario 4_
**GIVEN** an accepted override
**WHEN** its evidence is read
**THEN** the record holds the evidence reference
**AND** the stored file cannot be changed

_Scenario 5_
**GIVEN** the Review step is opened
**WHEN** its register is compared
**THEN** it shows the same overrides and count as this step

**Validations**

- The register and Review read the same records (CC-6).
- Accepted overrides are final (CC-6).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| No override exists | 'Overrides logged' shows 0. |

**Out of Scope**

The Review step display (M3-F01).

**Assumptions**

- The Object Lock bucket is part of the environment (M1-F14).

**References & Dependencies**

CC-1, CC-5 to CC-7. PRD M3-F02 SF05, FR-409, AC03. Depends on story 3.

**Traceability:** SF M3-F02-SF05; FR FR-409; AC M3-F02-AC03; BR BR-201; Lake rules BR-368, BR-369, BR-370.
