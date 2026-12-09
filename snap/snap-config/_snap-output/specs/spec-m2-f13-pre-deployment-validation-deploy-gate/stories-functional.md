# M2-F13 Pre-deployment validation (deploy gate) — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M2-F13 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99215](https://teamipreo.atlassian.net/jira/browse/FIBB-99215)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature has no screen. Every scenario is checked at the API and server level.

## Cross-cutting rules

- **CC-1** The gate is evaluated on the server and never on client state alone. It opens only when the saved allocation reconciles and all mandatory obligations are met, and no other condition is checked. (SPEC constraint; PRD BR-132, BR-133.)
- **CC-2** Every endpoint is deny-by-default and the acting user is recorded. There is one Deal User and no roles. An unauthenticated call returns nothing and changes nothing. (SPEC constraint; PRD BR-100, D-003.)
- **CC-3** In M2 a mandatory obligation is met when the step that satisfies it is Complete: the Register Type obligation when Stakeholders is Complete with its registrar card, and the Whitelist Only obligation when Transfer Controls is Complete. The user marking an obligation complete is the M3 Obligations feature. (SPEC CAP-1; user answers.)
- **CC-4** Reconciled means the total of the saved allocation rows equals the saved Final Issuance Amount, recomputed on the server. A deal with no rows or no target is not reconciled. (SPEC CAP-2; PRD M2-F09, user answers.)
- **CC-5** The decision names every failed check. The blocking reason text, its display and its ordering are M3 and are not asserted here. Only a blocked attempt is audited in this feature; an allowed attempt is audited by M2-F14. (SPEC constraint; user answers.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: obligations are met by step completion with the mark-complete action in M3, and the reason display moves to M3. The deployment itself is M2-F14. (SPEC constraint.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: Deployment is blocked while a mandatory obligation is open

**User Story**

As a Deal User, I want deployment blocked while a mandatory obligation is open, so that no token goes on chain with an unmet obligation.

**Context**

In M2 an obligation is met when the step that satisfies it is Complete (CC-3). The gate checks every mandatory obligation of the deal.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal whose Stakeholders step is not Complete
**WHEN** a deploy request is made
**THEN** it is blocked
**AND** the open Register Type obligation is named as a failed check

_Scenario 2_
**GIVEN** a deal whose Transfer Controls step is not Complete
**WHEN** a deploy request is made
**THEN** it is blocked
**AND** the open Whitelist Only obligation is named as a failed check

_Scenario 3_
**GIVEN** Stakeholders and Transfer Controls are Complete and the allocation reconciles
**WHEN** a deploy request is made
**THEN** the gate opens

_Scenario 4_
**GIVEN** an obligation was met and its step is changed so it is no longer Complete
**WHEN** a deploy request is made
**THEN** it is blocked again

**Validations**

- Every mandatory obligation must be met (CC-1).
- Only step completion meets an obligation in M2 (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The deal has no obligations to meet | The obligation check passes. |

**Out of Scope**

The mark-complete action and the Obligations screen (M3).

**Assumptions**

- The obligations are those of M1-F13.

**References & Dependencies**

CC-1 to CC-3, CC-6, CC-7. PRD M2-F13 SF01, FR-305, BR-133, AC01. Depends on M1-F13.

**Traceability:** SF M2-F13-SF01; FR FR-305; AC M2-F13-AC01; BR BR-133; Lake rules BR-259, BR-260.

## Story 2: Deployment is blocked until the saved allocation reconciles

**User Story**

As a Deal User, I want deployment blocked until my saved allocation reconciles, so that the wrong amounts or investors never reach the chain.

**Context**

Reconciliation is recomputed on the server from the saved rows and the saved Final Issuance Amount (CC-4).

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a saved allocation whose rows total less than the Final Issuance Amount
**WHEN** a deploy request is made
**THEN** it is blocked
**AND** the allocation not reconciled is named as a failed check

_Scenario 2_
**GIVEN** a saved allocation whose rows total more than the Final Issuance Amount
**WHEN** a deploy request is made
**THEN** it is blocked

_Scenario 3_
**GIVEN** a deal with no saved allocation rows or no Final Issuance Amount
**WHEN** a deploy request is made
**THEN** it is blocked as not reconciled

_Scenario 4_
**GIVEN** a saved allocation whose rows total exactly the Final Issuance Amount and all obligations are met
**WHEN** a deploy request is made
**THEN** the gate opens

**Validations**

- The server recomputes the total; the client's MATCH badge is not trusted (CC-4).
- Decimal amounts are compared exactly.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The allocation is changed after reconciling | The next request recomputes and blocks if it no longer reconciles. |

**Out of Scope**

Editing and validating the rows (M2-F09).

**Assumptions**

- The saved allocation is that stored by M2-F08 to M2-F10.

**References & Dependencies**

CC-1, CC-2, CC-4, CC-6, CC-7. PRD M2-F13 SF02, FR-306, BR-133, AC02. Depends on M2-F09.

**Traceability:** SF M2-F13-SF02; FR FR-306; AC M2-F13-AC02; BR BR-133; Lake rules BR-259, VAL-51, VAL-52.

## Story 3: The gate is evaluated on the server and names every failed check

**User Story**

As a reviewer, I want the deploy decision made on the server and naming everything that blocks it, so that a client cannot bypass it and the user can be told what to fix.

**Context**

The gate runs on every deploy request. A read-only readiness check runs the same checks for the later user interface. The decision lists every failed check.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an obligation is open and the allocation does not reconcile
**WHEN** a deploy request is made
**THEN** it is blocked
**AND** both failed checks are named

_Scenario 2_
**GIVEN** a deal is not ready
**WHEN** the read-only readiness check is requested
**THEN** it returns the same decision and failed checks as a deploy request
**AND** nothing is audited and nothing is deployed

_Scenario 3_
**GIVEN** a client request claims MATCH or that obligations are complete
**WHEN** a deploy request is made on a deal that is not ready
**THEN** it is blocked
**AND** the claim is ignored

_Scenario 4_
**GIVEN** a deal is ready
**WHEN** a deploy request is made
**THEN** the gate opens and the deployment proceeds under M2-F14

**Validations**

- Evaluation never depends on client state (CC-1).
- The reason wording and ordering are not asserted (CC-5).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Two requests are made at the same time | Each is evaluated on the saved state and gets the same decision. |

**Out of Scope**

The reason display and wording (M3); the deployment (M2-F14).

**Assumptions**

- The readiness check is read-only and is mirrored by the M3 screen.

**References & Dependencies**

CC-1, CC-2, CC-5 to CC-7. PRD M2-F13 SF03, FR-307 in part, BR-132, AC01, AC02. Depends on stories 1 and 2.

**Traceability:** SF M2-F13-SF03; FR FR-307; AC M2-F13-AC01, M2-F13-AC02; BR BR-132; Lake rules BR-258, BR-259.

## Story 4: A blocked attempt is audited and an unauthenticated call is refused

**User Story**

As a reviewer, I want every blocked deployment attempt on record and unauthenticated calls refused, so that refusals are traceable and the gate cannot be probed.

**Context**

A blocked deploy attempt writes an audit record under the acting user. An allowed attempt is audited by M2-F14, and a readiness check writes nothing.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deploy request is blocked
**WHEN** the audit is read
**THEN** a record exists with the acting user, the failed checks and a timestamp

_Scenario 2_
**GIVEN** a deploy request is allowed
**WHEN** the audit is read
**THEN** no gate record is written here

_Scenario 3_
**GIVEN** an unauthenticated call to the gate or the readiness check is made
**WHEN** the call is made
**THEN** it is refused and returns no deal data
**AND** nothing is changed or audited

**Validations**

- Deny-by-default (CC-2).
- The acting user is recorded (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A blocked attempt is repeated | Each attempt writes its own record. |

**Out of Scope**

The audit of an allowed attempt (M2-F14).

**Assumptions**

- The audit trail is the one used by the other features.

**References & Dependencies**

CC-1, CC-2, CC-5 to CC-7. PRD M2-F13 FR-308, AC01. Depends on story 3.

**Traceability:** SF M2-F13-SF03; FR FR-308; AC M2-F13-AC01; Lake rules BR-261.
