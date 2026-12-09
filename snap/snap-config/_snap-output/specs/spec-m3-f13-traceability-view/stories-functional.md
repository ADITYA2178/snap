# M3-F14 Traceability view — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M3-F14 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99255](https://teamipreo.atlassian.net/jira/browse/FIBB-99255)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature has no screen: the trace is served by an API only.

## Cross-cutting rules

- **CC-1** The trace API is read-only, authenticated and deny-by-default under the one-Deal-User rule. An unauthenticated call returns nothing and changes nothing. There is no screen, panel, new step or Verify now action. (SPEC constraints; PRD D-003.)
- **CC-2** Obligations only mimic German law in the proof of value and have no on-chain interaction, so no obligation has a contract function or a transaction hash; these links are stated as 'none (off-chain)'. (SPEC constraints; user answers.)
- **CC-3** The rule and capability links come from the obligations of M3-F02 and the mapping of M2-F12. The audit verify job is that of M3-F12 and chain events are reconciled in M3-F13. (SPEC CAP-2, non-goals.)
- **CC-4** The request and response format is set in the build. Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence. Test data is synthetic only. (SPEC assumptions.)

## Story 1: The trace API returns the rule, capability, and none for function and transaction of an obligation

**User Story**

As a reviewer, I want to trace one obligation to everything that backs it, so that I can show the deal is explainable.

**Context**

For a selected obligation the API returns its links in order. Because obligations are off-chain, the contract function and transaction hash are stated as none.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an off-chain obligation with a rule and a capability
**WHEN** the trace API is called for it
**THEN** the response lists, in order, the rule and the capability
**AND** the contract function is 'none (off-chain)'
**AND** the transaction hash is 'none (off-chain)'

_Scenario 2_
**GIVEN** an obligation with no capability link
**WHEN** the trace API is called
**THEN** the capability link is returned as none

_Scenario 3_
**GIVEN** an obligation that does not exist
**WHEN** the trace API is called
**THEN** it is refused as not found

**Validations**

- Links are returned in the order rule, capability, function, transaction (CC-2).
- The values equal the stored records (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The obligation was resolved after being open | The latest resolution is traced. |

**Out of Scope**

A screen, panel or new step; linking obligations to chain transactions.

**Assumptions**

- The request names the deal and the obligation.

**References & Dependencies**

CC-1 to CC-4. PRD M3-F14 SF01, FR-469, AC01. Depends on M3-F02, M2-F12.

**Traceability:** SF M3-F14-SF01; FR FR-469; AC M3-F14-AC01; Lake rules BR-144, BR-149, BR-150, BR-185, BR-186.

## Story 2: An overridden obligation returns its rule and override status only

**User Story**

As a reviewer, I want an overridden obligation to trace without invented links, so that the record is truthful.

**Context**

An accepted override has no contract behaviour and no hash. The trace returns the rule and the override status and nothing past them.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an obligation with an accepted override
**WHEN** the trace API is called
**THEN** the response returns the rule and the override status

_Scenario 2_
**GIVEN** the same trace
**WHEN** its response is read
**THEN** it holds no evidence file, no contract function and no transaction hash

_Scenario 3_
**GIVEN** an obligation whose override is not accepted
**WHEN** the trace API is called
**THEN** it is traced as an ordinary off-chain obligation

**Validations**

- Override evidence is not shown in the trace (CC-2).
- The override status is that recorded in M3-F02.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| An override was accepted before the trace | The status shows accepted. |

**Out of Scope**

Editing or withdrawing an override (M3-F02).

**Assumptions**

- An accepted override is final, per M3-F02.

**References & Dependencies**

CC-2, CC-3. PRD M3-F14 FR-469; user answers. Depends on story 1, M3-F02.

**Traceability:** SF M3-F14-SF01; FR FR-469; Lake rules BR-187.

## Story 3: The trace carries the audit verify result, and unauthenticated calls are refused

**User Story**

As a reviewer, I want to know the record behind the trace has not been touched, so that I can rely on it.

**Context**

The response carries the audit verify result of M3-F12 for the traced deal.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal whose audit chain is untouched
**WHEN** the trace API is called
**THEN** the response shows the verify result as passed

_Scenario 2_
**GIVEN** a deal whose audit row was altered
**WHEN** the trace API is called
**THEN** the response shows the verify result as failed

_Scenario 3_
**GIVEN** the traced demonstration deal
**WHEN** the trace is demonstrated
**THEN** the verify job passes for the deal

_Scenario 4_
**GIVEN** an unauthenticated call
**WHEN** the trace API is called
**THEN** it is refused and returns nothing

**Validations**

- The verify result is that of the M3-F12 job (CC-3).
- The call changes nothing (CC-1).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The verify job has not run yet | The response states that no result exists. |

**Out of Scope**

A Verify now action or a verify screen.

**Assumptions**

- The trace reads the latest result rather than running a full verify itself, unless the build decides otherwise.

**References & Dependencies**

CC-1, CC-3. PRD M3-F14 FR-470, AC01. Depends on M3-F12.

**Traceability:** FR FR-470; AC M3-F14-AC01; Lake rules BR-144, VAL-5.
