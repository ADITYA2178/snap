# M3-F01 Review step — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M3-F01 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99223](https://teamipreo.atlassian.net/jira/browse/FIBB-99223)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint behind the Review step applies a deny-by-default authorization check, so an unauthorized call returns no deal data. (SPEC constraint; PRD BR-100, D-003, SCO-FR-19.)
- **CC-2** Review never changes data. Changes are made only in the originating step, and Review always shows the current stored values. (SPEC constraint; PRD BR-200.)
- **CC-3** Review is Step 7 of 13 in Phase 2 (Review and Authorization), after Obligations (Step 6) and before the Smart Contract Code Preview. This adopts the 'Obligations before Review' request over the PRD's earlier order. (SPEC constraint; user answers.)
- **CC-4** Section titles, descriptions, tile labels and the 'Edit', 'Back' and 'Continue' labels are asserted verbatim: 'Final Review of Terms', 'Review of Stakeholders', 'DLT / Wallet Review', 'Override Commentary Register', 'Obligations open', 'Stakeholders complete', 'DLT mode', 'Wallets captured', 'Overrides logged'. The sample data in the design, the tooltip on Wallet Address and the empty-state wording are not asserted. (SPEC constraint.)
- **CC-5** Displayed values are compared with the stored values of the synthetic reference deal, not with the sample values of the design. (SPEC constraint; user answers.)
- **CC-6** Review has no Transfer Controls section and no Allocation section, no Blocking checks, Warnings or Allocation Blocking Issue cards, and no contract address, public key or DTI field. (SPEC constraint; user answers.)
- **CC-7** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: Obligations before Review, five tiles instead of three counters, and the only link label 'Edit'. The Obligations and override actions belong to M3-F02, sign-off to M3-F04 and the Code Preview to M3-F05. Test data is synthetic only. (SPEC constraint; PRD S-01.)

## Story 1: Review opens as Step 7 with Back and Continue

**User Story**

As a Deal User, I want the Review step to open after Obligations with a clear way back and forward, so that I can check my deal before sign-off.

**Context**

The step shows 'STEP 7 OF 13 · PHASE 2: REVIEW AND AUTHORIZATION', the title 'Review' and the subtitle 'Human-in-the-loop review of all entered details before sign-off.' The footer has Back and Continue.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Obligations step is Complete
**WHEN** the Review step is opened
**THEN** the heading reads 'STEP 7 OF 13 · PHASE 2: REVIEW AND AUTHORIZATION'
**AND** the title is 'Review' and the subtitle is 'Human-in-the-loop review of all entered details before sign-off.'

_Scenario 2_
**GIVEN** the Review step is open
**WHEN** Back is used
**THEN** the Obligations step opens with its data intact

_Scenario 3_
**GIVEN** the Review step is open
**WHEN** Continue is used
**THEN** the Smart Contract Code Preview opens
**AND** Review shows 'Current step · Complete' in the workflow rail when it is revisited

_Scenario 4_
**GIVEN** the Obligations step is not Complete
**WHEN** the Review step is requested
**THEN** it is not reachable

**Validations**

- Review has no validation of its own (CC-2).
- Step order follows CC-3.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The deal is reopened from the Deal Calendar | The user lands on the last step reached. |

**Out of Scope**

The Obligations step (M3-F02) and the Code Preview (M3-F05); the rail itself (M1-F12).

**Assumptions**

- The rail and header are those of M1-F12.

**References & Dependencies**

CC-1 to CC-3, CC-7. PRD M3-F01 SF02, FR-403, AC03. Depends on M1-F12, M2-F11.

**Traceability:** SF M3-F01-SF02; FR FR-403; AC M3-F01-AC03; Lake rules ST-27.

## Story 2: The five summary tiles equal the stored deal state

**User Story**

As a Deal User, I want a quick summary of the deal's state, so that I can see what still needs attention.

**Context**

Five tiles sit above the sections: 'Obligations open', 'Stakeholders complete', 'DLT mode', 'Wallets captured' and 'Overrides logged'.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal with open obligations
**WHEN** Review is opened
**THEN** 'Obligations open' shows the count of obligations neither resolved nor overridden

_Scenario 2_
**GIVEN** all seven stakeholder cards are complete
**WHEN** Review is opened
**THEN** 'Stakeholders complete' shows Yes
**AND** 'Wallets captured' shows 7 / 7

_Scenario 3_
**GIVEN** a stakeholder card is incomplete
**WHEN** Review is opened
**THEN** 'Stakeholders complete' shows No
**AND** 'Wallets captured' shows the stored count out of 7

_Scenario 4_
**GIVEN** the Termsheet DLT section holds EVM
**WHEN** Review is opened
**THEN** 'DLT mode' shows EVM

_Scenario 5_
**GIVEN** overrides are recorded
**WHEN** Review is opened
**THEN** 'Overrides logged' shows the count of overrides

**Validations**

- The tiles read stored state (CC-2, CC-5).
- No Blocking checks or Warnings tile exists (CC-6).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| No override exists | 'Overrides logged' shows 0. |

**Out of Scope**

Recording obligations and overrides (M3-F02).

**Assumptions**

- Obligations and overrides are read from the records of M3-F02.

**References & Dependencies**

CC-1, CC-2, CC-4 to CC-7. PRD M3-F01 SF03, FR-404 as amended, AC04. Depends on M1-F12.

**Traceability:** SF M3-F01-SF03; FR FR-404; AC M3-F01-AC04; Lake rules BR-312, BR-314, BR-315, BR-316.

## Story 3: Final Review of Terms shows the stored terms read-only

**User Story**

As a Deal User, I want to see all the terms of my deal in one section, so that I can catch errors before sign-off.

**Context**

'Final Review of Terms' (description 'Review all instrument, economics, dates, and legal/distribution fields.') shows four groups: Instrument, Economics, Dates and Legal / Distribution.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal with Termsheet and Jurisdictional values
**WHEN** the 'Final Review of Terms' section is viewed
**THEN** Instrument shows Deal ID, Tranche ID, Correlation ID, Product Type, Issuer Rating, Tranche Name, ISIN, Issuer Name and Issuer LEI
**AND** each value equals the stored value

_Scenario 2_
**GIVEN** the section is viewed
**WHEN** the Economics group is checked
**THEN** it shows Currency, Expected Tranche Issuance Amount, Minimum (in thousand), Multiple (in thousand), Reoffer Price, Fixed Coupon Rate, Day Count Convention and Coupon Frequency
**AND** each value equals the stored value

_Scenario 3_
**GIVEN** the section is viewed
**WHEN** the Dates and Legal / Distribution groups are checked
**THEN** Dates shows Trade Date, Settlement Date and Maturity Date
**AND** Legal / Distribution shows Listing Venue, Offering Type, Governing Law, Use of Proceeds, Bill & Deliver Agent Name and Bill & Deliver Agent LEI
**AND** each value equals the stored value

_Scenario 4_
**GIVEN** any field in the section
**WHEN** an edit is attempted
**THEN** nothing changes

**Validations**

- Values are read-only and equal to the stored values (CC-2, CC-5).
- Dates are shown as YYYY-MM-DD.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A value is empty in the stored data | It is shown empty. |

**Out of Scope**

The field rules (M1).

**Assumptions**

- The listed fields are those of the design.

**References & Dependencies**

CC-1, CC-2, CC-4, CC-5, CC-7. PRD M3-F01 SF01, FR-400, AC01. Depends on M1-F12.

**Traceability:** SF M3-F01-SF01; FR FR-400; AC M3-F01-AC01; Lake rules BR-312.

## Story 4: Stakeholders and DLT details are shown without contract fields

**User Story**

As a Deal User, I want to check my stakeholders, wallets and DLT details, so that I catch mistakes before sign-off.

**Context**

'Review of Stakeholders' shows a table of Role, Stakeholder Name, Stakeholder LEI and Wallet Address. 'DLT / Wallet Review' shows the DLT fields.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal with seven stakeholders
**WHEN** 'Review of Stakeholders' is viewed
**THEN** the seven stored roles are listed with Stakeholder Name, Stakeholder LEI and Wallet Address
**AND** each value equals the stored value
**AND** exactly one registrar appears

_Scenario 2_
**GIVEN** the DLT section is stored
**WHEN** 'DLT / Wallet Review' is viewed
**THEN** it shows DLT Bond Indicator, Platform Type, Platform Name, Platform Accessibility, Platform Role, Smart Contract Type and Token Type
**AND** each value equals the stored value

_Scenario 3_
**GIVEN** the Review is viewed
**WHEN** the sections are checked
**THEN** no Smart Contract Address, Smart contract Public key or DTI field is shown

**Validations**

- The roles are those stored by M2-F03 (CC-5).
- Contract fields are covered after code deployment (CC-6).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A wallet address is long | It is shown in full. |

**Out of Scope**

The stakeholder rules (M2-F03 to M2-F05); the DLT rules (M1-F07).

**Assumptions**

- The tooltip on Wallet Address is not asserted.

**References & Dependencies**

CC-2, CC-4 to CC-7. PRD M3-F01 SF01, FR-400, AC01. Depends on M1-F12.

**Traceability:** SF M3-F01-SF01; FR FR-400; AC M3-F01-AC01; Lake rules BR-311.

## Story 5: The Override Commentary Register lists each override

**User Story**

As a Deal User, I want to see why obligations were overridden, so that the rationale is visible before sign-off.

**Context**

'Override Commentary Register' (description 'Review captured rationale for each overridden obligation.') lists each override recorded for the deal.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an obligation has been overridden with commentary
**WHEN** the register is viewed
**THEN** it lists the obligation
**AND** it shows the commentary
**AND** it shows who overrode it and when

_Scenario 2_
**GIVEN** several overrides exist
**WHEN** the register is viewed
**THEN** each appears as its own entry

_Scenario 3_
**GIVEN** no override exists
**WHEN** the register is viewed
**THEN** an empty state is shown

**Validations**

- The register reads recorded overrides (SPEC CAP-4).
- The empty-state wording is not asserted (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| An override has long commentary | It is shown in full. |

**Out of Scope**

Recording an override (M3-F02).

**Assumptions**

- Overrides are recorded by M3-F02.

**References & Dependencies**

CC-1, CC-2, CC-4, CC-7. PRD M3-F01 FR-402, AC04. Depends on M3-F02.

**Traceability:** SF M3-F01-SF01; FR FR-402; AC M3-F01-AC04.

## Story 6: Edit opens the originating step and Review never changes data

**User Story**

As a Deal User, I want to fix a mistake in the step that owns it, so that Review stays a safe read-only check.

**Context**

Each section has an 'Edit' link. Review never changes data, and once the deal is signed off the links are disabled.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Review is open
**WHEN** 'Edit' on a section is used
**THEN** the originating step opens
**AND** its data is intact

_Scenario 2_
**GIVEN** a value is changed in the originating step and the user returns to Review
**WHEN** Review is viewed
**THEN** Review shows the new stored value

_Scenario 3_
**GIVEN** the deal is signed off
**WHEN** the Edit links are viewed
**THEN** they are disabled

_Scenario 4_
**GIVEN** the Review is open
**WHEN** a value is edited in place
**THEN** nothing changes and no data is written

**Validations**

- Review is read-only (CC-2).
- Edit links exist on the terms, stakeholders, DLT and override register sections.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The user presses Edit on Override Commentary Register | The Obligations step opens. |

**Out of Scope**

The sign-off action (M3-F04); the step rules after an edit (earlier specs).

**Assumptions**

- After an edit the user moves forward through the steps again and the existing step rules apply.

**References & Dependencies**

CC-1 to CC-3, CC-7. PRD M3-F01 SF02, FR-403, BR-200, AC03. Depends on M1-F12, M3-F04 for sign-off.

**Traceability:** SF M3-F01-SF02; FR FR-403; AC M3-F01-AC03; BR BR-200; Lake rules BR-310, BR-312, BR-313, ST-28.
