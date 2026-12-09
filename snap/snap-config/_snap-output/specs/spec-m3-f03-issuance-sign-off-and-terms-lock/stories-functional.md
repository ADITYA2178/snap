# M3-F04 Issuance sign-off and terms lock — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M3-F04 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99223](https://teamipreo.atlassian.net/jira/browse/FIBB-99223)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** One Deal User signs. There is no role model, no multi-party or role-based signers and no non-signer denial. Every endpoint behind the Sign-off step is deny-by-default, so an unauthorized call returns nothing and changes nothing. (SPEC constraint; PRD BR-100, D-003, D-024.)
- **CC-2** The signing, the hash and the lock are written in one commit with their audit row, and the acting user is recorded. If the commit fails nothing is recorded or locked. (SPEC constraint.)
- **CC-3** The hash is SHA-256 over the stored values of the five deal-setup steps (Termsheet, Jurisdictional Profile, Stakeholders, Transfer Controls and Allocation), including the Transfer Controls, serialized in a fixed order and shown as 64 hexadecimal characters. (SPEC CAP-2; user answers; PRD BR-206, BR-207.)
- **CC-4** The labels 'Sign and Lock' and 'Termsheet SHA' and the message 'This step is locked after the deal is signed off.' are asserted verbatim. The acknowledgement text, the refusal reason wording and the timestamp format are not asserted. (SPEC constraint; user answers.)
- **CC-5** There are no blocked, ready and completed screens. The Sign-off screen has the acknowledgement and 'Sign and Lock', and after signing it shows the recorded values read-only. (SPEC constraint; user answers.)
- **CC-6** A signed deal is final: it cannot be reopened or signed again, and a change requiring a new hash is not built. The Code Preview comes before Sign-off and its behaviour is M3-F05. The price-required-before-sign-off rule is withdrawn. (SPEC constraint; user answers; PRD FR-421, D-024.)
- **CC-7** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: the preview before sign-off, the label 'Termsheet SHA' and the hash scope. Test data is synthetic only. (SPEC constraint; PRD S-01.)

## Story 1: The acknowledgement enables Sign and Lock and the signer is the logged-in user

**User Story**

As a Deal User, I want signing to need a deliberate acknowledgement by me, so that I do not sign by accident.

**Context**

The Sign-off screen has a governance acknowledgement and 'Sign and Lock'. The signer name comes from the logged-in user.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Sign-off step is open and the acknowledgement is unchecked
**WHEN** the screen is viewed
**THEN** 'Sign and Lock' is disabled

_Scenario 2_
**GIVEN** the acknowledgement is checked
**WHEN** the screen is viewed
**THEN** 'Sign and Lock' is enabled

_Scenario 3_
**GIVEN** the acknowledgement is checked and then unchecked
**WHEN** the screen is viewed
**THEN** 'Sign and Lock' is disabled again

_Scenario 4_
**GIVEN** a logged-in user
**WHEN** the signer is viewed
**THEN** the signer name equals that user
**AND** it cannot be edited

**Validations**

- The acknowledgement text is not asserted (CC-4).
- There are no blocked, ready and completed screens (CC-5).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A sign request is sent without the acknowledgement | The server refuses it and nothing is recorded. |

**Out of Scope**

The recording (story 2) and the obligation block (story 4).

**Assumptions**

- The logged-in user is the Okta-authenticated user.

**References & Dependencies**

CC-1, CC-4, CC-5, CC-7. PRD M3-F04 SF01, FR-415, FR-416, AC01, AC02. Depends on M3-F01, M3-F02.

**Traceability:** SF M3-F04-SF01; FR FR-415, FR-416; AC M3-F04-AC01, M3-F04-AC02; Lake rules VAL-132, VAL-133, BR-410.

## Story 2: Signing records the signer, UTC timestamp and the Termsheet SHA

**User Story**

As a Deal User, I want my approval recorded with a hash of the terms, so that it can be proven later.

**Context**

Signing records the signer, the UTC timestamp and the SHA-256 terms hash, and the screen then shows them read-only. The hash is labelled 'Termsheet SHA'.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the acknowledgement is checked and no mandatory obligation is open
**WHEN** 'Sign and Lock' is used
**THEN** the signer, the UTC timestamp and the terms hash are recorded
**AND** the audit records the signing under the acting user

_Scenario 2_
**GIVEN** the deal is signed
**WHEN** the Sign-off screen is viewed
**THEN** the signer, the timestamp and the hash are shown read-only
**AND** the hash is labelled 'Termsheet SHA'

_Scenario 3_
**GIVEN** the commit fails
**WHEN** signing is attempted
**THEN** nothing is recorded and the deal is not locked

**Validations**

- The hash is 64 hexadecimal characters (CC-3).
- The timestamp is UTC; its format is not asserted (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| 'Sign and Lock' is used twice | The second request is refused and the record is unchanged. |

**Out of Scope**

The hash content (story 3); the lock (story 5).

**Assumptions**

- The signer name is the one shown in the header.

**References & Dependencies**

CC-1 to CC-5, CC-7. PRD M3-F04 SF02, FR-417, FR-420, AC02. Depends on M3-F01, M3-F02.

**Traceability:** SF M3-F04-SF02; FR FR-417, FR-420; AC M3-F04-AC02; Lake rules BR-409, VAL-134, VAL-136, ST-59.

## Story 3: The terms hash covers the five deal-setup steps and can be recomputed

**User Story**

As a reviewer, I want the hash to be reproducible from the stored terms, so that the approved terms can be verified.

**Context**

The hash covers the stored values of the Termsheet, Jurisdictional Profile, Stakeholders, Transfer Controls and Allocation in a fixed order.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a signed deal with the synthetic reference data
**WHEN** the hash is recomputed from the stored terms
**THEN** it equals the recorded 'Termsheet SHA'

_Scenario 2_
**GIVEN** a copy of the terms with one value changed in the Termsheet
**WHEN** the hash is computed
**THEN** it differs from the recorded hash

_Scenario 3_
**GIVEN** a copy of the terms with a Transfer Controls value changed
**WHEN** the hash is computed
**THEN** it differs from the recorded hash

_Scenario 4_
**GIVEN** a copy of the terms with one change in each of the Jurisdictional Profile, Stakeholders and Allocation
**WHEN** each hash is computed
**THEN** each differs from the recorded hash

**Validations**

- The order of the values is fixed (CC-3).
- Controls are included in the hash (CC-3).
- The signed deal itself is not changed; copies are used.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The same terms are hashed twice | The two hashes are identical. |

**Out of Scope**

The hash embedded in generated code (M3-F05).

**Assumptions**

- The reference deal is the synthetic one.

**References & Dependencies**

CC-3, CC-6, CC-7. PRD M3-F04 SF03, BR-206, BR-207, AC04. Depends on stories 1 and 2.

**Traceability:** SF M3-F04-SF03; FR FR-417; AC M3-F04-AC04; BR BR-206, BR-207; Lake rules BR-406, BR-407, VAL-134.

## Story 4: An open mandatory obligation blocks sign-off

**User Story**

As a Deal User, I want sign-off refused while a mandatory obligation is open, so that I never sign a deal with unmet obligations.

**Context**

The server refuses a sign attempt while any mandatory obligation is neither met nor overridden. The refusal reason is stated and its wording is not asserted.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a mandatory obligation is open
**WHEN** 'Sign and Lock' is used
**THEN** the server refuses it
**AND** a reason is stated
**AND** nothing is recorded and the deal is not locked

_Scenario 2_
**GIVEN** the refusal
**WHEN** the audit is read
**THEN** an entry exists with the acting user and the outcome

_Scenario 3_
**GIVEN** all mandatory obligations are met or overridden
**WHEN** 'Sign and Lock' is used
**THEN** the signing is accepted

**Validations**

- The block is applied on the server (CC-1).
- The reason wording is not asserted (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| An obligation is overridden after a refusal | The next attempt can be accepted. |

**Out of Scope**

The obligation actions (M3-F02).

**Assumptions**

- The obligation statuses are those of M3-F02.

**References & Dependencies**

CC-1, CC-2, CC-4, CC-7. PRD M3-F04 FR-419, BR-202. Depends on M3-F02.

**Traceability:** SF M3-F04-SF02; FR FR-419; BR BR-202; Lake rules BR-148.

## Story 5: A signed deal is locked and final

**User Story**

As a Deal User, I want a signed deal to be locked, so that nothing changes behind the approval.

**Context**

Signing sets the Status to SIGNED and locks the five deal-setup steps. The Edit links on Review are disabled and the server rejects writes.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal that is signed
**WHEN** its Status is viewed
**THEN** it is SIGNED

_Scenario 2_
**GIVEN** a signed deal
**WHEN** the Termsheet, Jurisdictional Profile, Stakeholders, Transfer Controls and Allocation steps are opened
**THEN** every field is read-only
**AND** 'This step is locked after the deal is signed off.' is shown

_Scenario 3_
**GIVEN** a signed deal
**WHEN** a write to each of those steps is sent to the server
**THEN** it is rejected
**AND** the stored values are unchanged

_Scenario 4_
**GIVEN** a signed deal
**WHEN** the Review step is viewed
**THEN** the Edit links are disabled

_Scenario 5_
**GIVEN** a signed deal
**WHEN** it is reopened or signed again
**THEN** it is refused
**AND** the record is unchanged

**Validations**

- One scenario per step type checks the message and the server refusal (CC-6).
- A signed deal is final (CC-6).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A client sends a write using an old draft version | The server rejects it. |

**Out of Scope**

The step rules themselves (earlier specs); the Code Preview (M3-F05).

**Assumptions**

- The Allocation is final at sign-off (M2-F15).

**References & Dependencies**

CC-1, CC-2, CC-4, CC-6, CC-7. PRD M3-F04 SF02, FR-418, AC03. Depends on stories 2 and 4.

**Traceability:** SF M3-F04-SF02; FR FR-418; AC M3-F04-AC03; Lake rules BR-409, VAL-135, ST-59.
