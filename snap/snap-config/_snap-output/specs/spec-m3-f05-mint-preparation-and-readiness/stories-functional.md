# M3-F06 Mint preparation and readiness — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M3-F06 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99238](https://teamipreo.atlassian.net/jira/browse/FIBB-99238)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** One Deal User, deny-by-default, acting user recorded. An unauthenticated call returns nothing and changes nothing. (SPEC constraint; PRD BR-100, D-003.)
- **CC-2** Readiness is the four conditions of FR-428: signed deal, deployed suite, completed investor registration and reconciled allocation. The seven checks of the UI deck are not used. The names of the conditions and the refusal wording are not asserted. (SPEC CAP-1; user answers.)
- **CC-3** Readiness is evaluated on the server and never on client state alone. READY means all four conditions are met. (SPEC constraint; PRD BR-210.)
- **CC-4** Reconciled means the saved allocation rows total equals the saved Final Issuance Amount (M2-F13). Completed investor registration means every wallet of the M2-F15 list, including the B&D wallet, has status registered. (SPEC CAP-1; PRD M2-F13, M2-F15.)
- **CC-5** The supply to mint is the Final Issuance Amount multiplied by 10^18 (wei, 18 decimals) and equals the supply cap frozen at deployment. This replaces the 'notional divided by denomination' rule. (SPEC CAP-3; user answers.)
- **CC-6** The B&D approval, the mint transaction, its progress, the event indexing and the post-execution display belong to M3-F07, and the signing worker to M3-F15. (SPEC constraint.)
- **CC-7** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: four readiness conditions, the wei supply and the snapshot contents. Test data is synthetic only. (SPEC constraint; PRD S-01.)

## Story 1: Step 11 shows the readiness conditions and READY state

**User Story**

As a Deal User, I want to see whether my deal can mint, so that I know what is still missing.

**Context**

The Step 11 preparation shows four conditions, each met or not met. The overall state is READY only when all four are met, and the Mint action stays disabled until then.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal in which some conditions are not met
**WHEN** Step 11 is opened
**THEN** each of the four conditions shows met or not met
**AND** the overall state is not READY
**AND** the Mint action is disabled

_Scenario 2_
**GIVEN** all four conditions are met
**WHEN** Step 11 is opened
**THEN** the overall state is READY
**AND** the Mint action is enabled

_Scenario 3_
**GIVEN** a condition stops being met after READY
**WHEN** Step 11 is viewed again
**THEN** the overall state is not READY
**AND** the Mint action is disabled

**Validations**

- The four conditions are those of CC-2.
- Names are not asserted (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The deal has not been deployed | The suite condition is not met and the others are shown as they are. |

**Out of Scope**

The approval and the mint action (M3-F07).

**Assumptions**

- The screen reads the server's evaluation (story 2).

**References & Dependencies**

CC-1 to CC-3, CC-6, CC-7. PRD M3-F06 SF01, FR-428 as amended, AC02. Depends on M3-F05, M2-F14, M2-F15.

**Traceability:** SF M3-F06-SF01; FR FR-428; AC M3-F06-AC02; BR BR-210; Lake rules BR-177, BR-178, BR-184, VAL-2, ST-1, ST-2.

## Story 2: Each condition is evaluated on the server from the stored state

**User Story**

As a reviewer, I want each readiness condition decided by the server from what is stored, so that the screen cannot make a deal look ready.

**Context**

The server evaluates the signed deal, the deployed suite, the completed investor registration and the reconciled allocation from the stored state.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal that is not signed
**WHEN** readiness is evaluated
**THEN** the signed-deal condition is not met

_Scenario 2_
**GIVEN** a deal whose suite is not deployed
**WHEN** readiness is evaluated
**THEN** the deployed-suite condition is not met

_Scenario 3_
**GIVEN** an investor wallet or the B&D wallet whose status is pending or failed
**WHEN** readiness is evaluated
**THEN** the investor-registration condition is not met

_Scenario 4_
**GIVEN** a saved allocation whose total differs from the Final Issuance Amount
**WHEN** readiness is evaluated
**THEN** the reconciled-allocation condition is not met

_Scenario 5_
**GIVEN** a signed, deployed, registered and reconciled deal
**WHEN** readiness is evaluated
**THEN** all four conditions are met

**Validations**

- Evaluation uses stored state (CC-3).
- Registration and reconciliation follow CC-4.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A client sends a claim that the deal is ready | The claim is ignored. |

**Out of Scope**

The refusal of a request (story 5).

**Assumptions**

- The statuses are those stored by M3-F04, M2-F14 and M2-F15.

**References & Dependencies**

CC-1 to CC-4, CC-7. PRD M3-F06 SF01, FR-428, AC02. Depends on M3-F05, M2-F14, M2-F15.

**Traceability:** SF M3-F06-SF01; FR FR-428; AC M3-F06-AC02; BR BR-210; Lake rules BR-177, VAL-2, ST-1.

## Story 3: The supply is the Final Issuance Amount in wei and equals the frozen cap

**User Story**

As a Deal User, I want the minted supply to be exactly the issuance amount, so that nothing more or less than I allocated is minted.

**Context**

The supply to mint is the Final Issuance Amount converted to wei, multiplied by 10^18. It equals the supply cap frozen at deployment.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the synthetic reference deal with a Final Issuance Amount of 500000000
**WHEN** the supply is computed
**THEN** it is 500000000 multiplied by 10^18
**AND** it equals the supply cap frozen at deployment

_Scenario 2_
**GIVEN** a Final Issuance Amount with decimals, for example 500000000.5
**WHEN** the supply is computed
**THEN** it is 500000000500000000000000000 wei

_Scenario 3_
**GIVEN** a supply that differs from the frozen cap
**WHEN** readiness is evaluated
**THEN** the deal is not ready

_Scenario 4_
**GIVEN** the supply is shown
**WHEN** it is read
**THEN** it is expressed in wei

**Validations**

- The conversion is exact for up to 18 decimal places (SPEC assumption).
- The 'notional divided by denomination' rule is not used (CC-5).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The Final Issuance Amount is a whole number | The supply is that number followed by 18 zeros. |

**Out of Scope**

The mint transaction (M3-F07).

**Assumptions**

- The cap was frozen as the same amount in M2-F14 (as overridden).

**References & Dependencies**

CC-3, CC-5, CC-7. PRD M3-F06 SF03, FR-430 as amended, BR-210, AC01. Depends on M2-F14.

**Traceability:** SF M3-F06-SF03; FR FR-430; AC M3-F06-AC01; BR BR-210; Lake rules BR-179, BR-180, VAL-3, ST-2.

## Story 4: The Mint Instruction Snapshot is shown only when READY

**User Story**

As a Deal User, I want to see what the mint will do before it is done, so that I can check it.

**Context**

When the overall state is READY the screen shows a Mint Instruction Snapshot.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the state is READY
**WHEN** Step 11 is viewed
**THEN** the snapshot is shown
**AND** it shows the Deal ID, Tranche ID and Correlation ID
**AND** it shows the deployed token address

_Scenario 2_
**GIVEN** the snapshot is shown
**WHEN** its contents are read
**THEN** it shows the B&D wallet that receives the tokens
**AND** it shows the supply in wei and the issuance amount
**AND** it shows the 'Termsheet SHA'

_Scenario 3_
**GIVEN** the state is not READY
**WHEN** Step 11 is viewed
**THEN** the snapshot is not shown

_Scenario 4_
**GIVEN** the snapshot is shown
**WHEN** its values are compared with the deal
**THEN** each equals the stored value

**Validations**

- The snapshot is shown only at READY (CC-3).
- The supply is the one of CC-5.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The deal stops being ready | The snapshot is no longer shown. |

**Out of Scope**

The values shown after execution (M3-F07).

**Assumptions**

- The B&D wallet is the Bill & Deliver Agent wallet.

**References & Dependencies**

CC-1 to CC-3, CC-5 to CC-7. PRD M3-F06 SF02, FR-429, AC04. Depends on M3-F04, M2-F14.

**Traceability:** SF M3-F06-SF02; FR FR-429; AC M3-F06-AC04; BR BR-210; Lake rules BR-181, BR-183.

## Story 5: A mint request for a deal that is not ready is refused and audited

**User Story**

As a reviewer, I want the server to refuse a mint for a deal that is not ready, so that nothing is minted early.

**Context**

The server evaluates readiness on every mint request and refuses one for an unsigned deal or one whose four conditions are not all met.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an unsigned deal
**WHEN** a mint request is made
**THEN** it is refused
**AND** the signed-deal condition is named

_Scenario 2_
**GIVEN** a deal whose conditions are not all met
**WHEN** a mint request is made
**THEN** it is refused
**AND** every failed condition is named
**AND** no mint is started

_Scenario 3_
**GIVEN** a refused request
**WHEN** the audit is read
**THEN** an entry exists with the acting user and the failed conditions

_Scenario 4_
**GIVEN** an unauthenticated call
**WHEN** a mint request is made
**THEN** it is refused and returns nothing

_Scenario 5_
**GIVEN** a ready deal
**WHEN** a mint request is made
**THEN** it is accepted for the approval and mint of M3-F07

**Validations**

- The refusal wording is not asserted (CC-2).
- The decision is made on the server (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Two requests arrive at the same time | Each is evaluated on the stored state. |

**Out of Scope**

The approval, the mint and the idempotency (M3-F07).

**Assumptions**

- The refusal follows the M2-F13 pattern.

**References & Dependencies**

CC-1 to CC-3, CC-6, CC-7. PRD M3-F06 FR-431, AC02, AC03. Depends on M3-F04.

**Traceability:** SF M3-F06-SF01; FR FR-431; AC M3-F06-AC02, M3-F06-AC03; BR BR-210; Lake rules BR-182, VAL-4.
