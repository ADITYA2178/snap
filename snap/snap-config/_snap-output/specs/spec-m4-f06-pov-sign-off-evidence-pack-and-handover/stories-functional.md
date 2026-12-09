# M4-F06 PoV sign-off, evidence pack and handover — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M4-F06 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99277](https://teamipreo.atlassian.net/jira/browse/FIBB-99277)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature has no screen: the pack, runbooks, documents and sign-off are delivered outside the application.

## Cross-cutting rules

- **CC-1** The evidence pack, runbooks and handover documents are kept in the repository and the delivery folder. Nothing is signed inside the application. (SPEC constraints.)
- **CC-2** Evidence uses synthetic data only. ROI is out of scope. (SPEC constraints; PRD D-034.)
- **CC-3** The recorded demonstration is a screen recording of the closing demonstration on UAT, running the synthetic demo deal from creation through settlement with scripted investor actions and a short walk-through. (SPEC CAP-1.)
- **CC-4** The licence gate (M4-F07) and the InfoSec closure (M4-F05) are not rebuilt here; the pack includes their evidence by reference. (SPEC non-goals.)
- **CC-5** The sign-off is a signed document executed by the S&P sponsor and the NTT DATA delivery lead, listing the UAT results, open defects, InfoSec closure and licence evidence. (SPEC CAP-4.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence. (SPEC constraints.)

## Story 1: The evidence pack holds the recorded demonstration, hashes, test results and audit anchor evidence

**User Story**

As an S&P sponsor, I want a complete evidence pack, so that I can approve the proof of value from proof, not promises.

**Context**

The pack is built for the closing review from the UAT and release evidence.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the closing demonstration on UAT
**WHEN** it is run and recorded
**THEN** the screen recording shows the synthetic demo deal from creation through settlement
**AND** investor actions are scripted
**AND** a short walk-through accompanies it

_Scenario 2_
**GIVEN** the evidence pack
**WHEN** it is reviewed
**THEN** it holds the recording, the transaction hashes and the test results of T1 to T14

_Scenario 3_
**GIVEN** the audit anchor evidence
**WHEN** it is reviewed
**THEN** it holds the S3 anchor hashes per step, the passing verify result and the audit export of the demo deal

_Scenario 4_
**GIVEN** the pack
**WHEN** it is reviewed
**THEN** it includes the SBOM and licence scan results of M4-F07 by reference

**Validations**

- Every item is present (CC-1).
- Data is synthetic only (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| An item is missing | The pack is not accepted until it is added. |

**Out of Scope**

Producing the SBOM itself (M4-F07).

**Assumptions**

- The recording is made on the final release candidate.

**References & Dependencies**

CC-1 to CC-4. PRD M4-F06 SF01, FR-615. Depends on M4-F03, M4-F05, M4-F07.

**Traceability:** SF M4-F06-SF01; FR FR-615; Lake rules BR-144, VAL-48.

## Story 2: The seven runbooks are delivered

**User Story**

As an operator taking over the platform, I want runbooks for the common tasks, so that I can run it without the build team.

**Context**

The runbooks cover reset environment, redeploy suite, recover stuck transaction, rotate secret or KMS key, restart worker, re-drive instructions and switch chain adapter.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the handover
**WHEN** it is reviewed
**THEN** all seven runbooks are delivered

_Scenario 2_
**GIVEN** the recover-stuck-transaction runbook
**WHEN** it is read
**THEN** it describes the failed-and-retry behaviour as built, with no same-nonce re-send

_Scenario 3_
**GIVEN** the switch-chain-adapter runbook
**WHEN** it is read
**THEN** it explains pointing the platform at a different RPC provider or chain configuration, with no new adapter

_Scenario 4_
**GIVEN** a runbook
**WHEN** an operator follows it in a dry run
**THEN** the task completes as described

**Validations**

- Seven runbooks are present (CC-1).
- Each follows the behaviour as built (CC-6).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A runbook step no longer matches the final release | It is corrected before delivery. |

**Out of Scope**

Building new tooling for the runbooks.

**Assumptions**

- The reset runbook is that of M4-F01.

**References & Dependencies**

CC-1, CC-6. PRD M4-F06 SF02, FR-616. Depends on M4-F01, M3-F15.

**Traceability:** SF M4-F06-SF02; FR FR-616; Lake rules VAL-49.

## Story 3: The handover documents are delivered, and the external wording is approved by S&P

**User Story**

As an S&P sponsor, I want the platform documented and the claims about it accurate, so that nothing said outside overstates what was built.

**Context**

The handover documents describe the platform as built. A wording review sheet checks each external claim.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the handover
**WHEN** it is reviewed
**THEN** it holds the as-built architecture, the deployment and operations guide and the security pack reference

_Scenario 2_
**GIVEN** the known limitations document
**WHEN** it is read
**THEN** it states testnet only, both tokens on the same chain and GPL-3.0 T-REX for the proof of value

_Scenario 3_
**GIVEN** the list of decisions that differ from the original requirements
**WHEN** it is read
**THEN** it is part of the handover

_Scenario 4_
**GIVEN** each external claim in demo material and summary
**WHEN** the wording sheet is reviewed
**THEN** it lists the claim with the evidence it matches
**AND** S&P approves it in writing before release

**Validations**

- The documents match the build (CC-6).
- Wording is approved before release.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| S&P rejects a claim | It is reworded or removed before release. |

**Out of Scope**

ROI claims (out of scope).

**Assumptions**

- The list of differing decisions is compiled from the recorded decisions.

**References & Dependencies**

CC-1, CC-2, CC-6. PRD M4-F06 SF02, FR-617. Depends on story 1.

**Traceability:** SF M4-F06-SF02, M4-F06-SF03; FR FR-617; Lake rules BR-145, BR-256, VAL-50.

## Story 4: UAT exit is reviewed and the sign-off block is executed by both parties

**User Story**

As an S&P sponsor, I want the proof of value closed on the record, so that it can be approved.

**Context**

The closing review checks the exit conditions and executes the sign-off.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the closing review
**WHEN** it is held
**THEN** T1 to T14 pass
**AND** no critical or high defect is open

_Scenario 2_
**GIVEN** the InfoSec re-check
**WHEN** it is reviewed
**THEN** it is closed

_Scenario 3_
**GIVEN** the evidence pack, runbooks and handover documents
**WHEN** they are reviewed
**THEN** all are delivered

_Scenario 4_
**GIVEN** the exit conditions
**WHEN** they are met
**THEN** the sign-off block is executed by the S&P sponsor and the NTT DATA delivery lead
**AND** it lists the UAT results, the open defects, the InfoSec closure and the licence evidence

_Scenario 5_
**GIVEN** an exit condition that is not met
**WHEN** the review is held
**THEN** the sign-off is not executed

**Validations**

- The sign-off is a signed document (CC-5).
- Nothing is signed in the application (CC-1).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A medium defect is open | It must have a named fix date from M4-F02 triage. |

**Out of Scope**

The closing regression and release freeze (M4-F04).

**Assumptions**

- The signatories are named before the review.

**References & Dependencies**

CC-1, CC-5. PRD M4-F06 SF03, AC01. Depends on stories 1 to 3.

**Traceability:** SF M4-F06-SF03; AC M4-F06-AC01; Lake rules BR-153, BR-255, BR-257.
