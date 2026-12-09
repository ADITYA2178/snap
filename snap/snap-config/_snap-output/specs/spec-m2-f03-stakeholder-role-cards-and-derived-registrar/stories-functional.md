# M2-F03 Stakeholder role cards and derived registrar — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M2-F03 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99193](https://teamipreo.atlassian.net/jira/browse/FIBB-99193)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint behind the Stakeholders step applies a deny-by-default authorization check, so an unauthorized call returns no deal data and changes nothing. (SPEC constraint; PRD BR-100, D-003.)
- **CC-2** The card state, the Issuer values and the derived registrar are decided on the server; the screen only shows them. If loading the step data fails, the user stays on the step and the error message from the response is shown in a toaster. (SPEC constraint; PRD Scope D-04.)
- **CC-3** The set is always seven cards, six fixed roles and one derived registrar. The names follow D-032: Issuer; Lead Manager / Joint Bookrunner; Bill & Deliver Agent; Listing Agent; Common Safekeeper; Platform Operator; and Tokenisation Registrar, which is the derived card. All seven cards show whatever the bond type. (SPEC constraint; PRD BR-106.)
- **CC-4** Strings are exact and asserted verbatim: 'Wallet mode: EVM. Expected format: 0x + 40 hexadecimal characters.', 'Wallets captured: 0 / 7', 'Wallets captured: 6 / 7', the tag 'Wallet mode: EVM' and 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles'. The reason text on each card is required but its wording is not asserted. (SPEC constraint.)
- **CC-5** The Issuer card values come from the Termsheet and are not editable on this step. Exactly one registrar card is shown, and Register Type options belong to M1-F09. (SPEC constraint; PRD BR-107, BR-108.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: the role names and seven always-shown cards, a reason on every card, an empty replacement registrar card when Register Type changes, and the date format YYYY-MM-DD. Field validation belongs to M2-F04 and the counter progression and Continue to M2-F05. (SPEC constraint; memlog direction.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: Deal header and the Issuer card

**User Story**

As a Deal User, I want the Issuer's name and LEI fetched from the Termsheet, so that I do not re-enter them.

**Context**

When the user reaches the Stakeholders step, the deal header shows the issuer, the governing law and today's date (YYYY-MM-DD) against Updated, as recorded on the Termsheet. The Issuer card holds Stakeholder Name and LEI fetched from the Termsheet. Both are disabled and show no validation error, and they are still present and disabled when the deal is reopened from the Deal Calendar.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the issuer name, the issuer LEI and the governing law are recorded on the Termsheet
**WHEN** the user reaches the Stakeholders step
**THEN** the deal header shows that issuer and that governing law
**AND** the header shows today's date in YYYY-MM-DD against Updated.

_Scenario 2_
**GIVEN** the Stakeholders step is open
**WHEN** the Issuer card is viewed
**THEN** Stakeholder Name and LEI hold the values from the Termsheet
**AND** both are disabled
**AND** no validation error is shown.

_Scenario 3_
**GIVEN** the user tries to edit the Issuer Name or LEI
**WHEN** an edit is attempted
**THEN** neither can be changed.

_Scenario 4_
**GIVEN** the deal is reopened from the Deal Calendar
**WHEN** the Stakeholders step is shown
**THEN** the Issuer Name and LEI are still present and disabled.

_Scenario 5_
**GIVEN** loading the step data fails
**WHEN** the failure is returned
**THEN** the user stays on the step
**AND** the error message from the response is shown in a toaster.

**Validations**

- Issuer values are read from the Termsheet, never typed here (CC-5).
- The date format is YYYY-MM-DD.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The Termsheet is missing the issuer name or LEI | The Issuer card shows the field empty and disabled, and the step stays blocked. |
| The deal is opened on a later day | Updated shows that day's date. |

**Out of Scope**

Validation of the Issuer values (M2-F04); the other six cards (stories 2 to 4); editing the Termsheet (M1-F03).

**Assumptions**

- The header's Update value is the date of opening, as the PRD says 'today's date'.

**References & Dependencies**

CC-1, CC-2, CC-5 to CC-7. PRD M2-F03 SF01, FR-233, FR-234, BR-107, AC01 (TS-037, TS-038). Depends on M1-F03 (Termsheet values) and M2-F01 (sign-in).

**Traceability:** SF M2-F03-SF01; FR FR-233, FR-234; AC M2-F03-AC01; BR BR-100, BR-107; Lake rules BR-234.

## Story 2: Wallet banner, counter and the seven role cards

**User Story**

As a Deal User, I want one card per required role stating why it is required, so that I know what to capture.

**Context**

The step shows the banner 'Wallet mode: EVM. Expected format: 0x + 40 hexadecimal characters.' and the counter 'Wallets captured: 0 / 7' on first load. Exactly seven cards are shown, six fixed roles and the derived registrar. Each card states the reason the role is required and carries a 'Wallet mode: EVM' tag. The roles are Issuer; Lead Manager / Joint Bookrunner; Bill & Deliver Agent; Listing Agent; Common Safekeeper; Platform Operator; and Tokenisation Registrar. All seven cards always show, whatever the bond type. The wording of the reason is supplied during the build.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Stakeholders step opens
**WHEN** it loads
**THEN** the banner reads 'Wallet mode: EVM. Expected format: 0x + 40 hexadecimal characters.'
**AND** the counter reads 'Wallets captured: 0 / 7'.

_Scenario 2_
**GIVEN** the step has loaded
**WHEN** the cards are counted
**THEN** exactly seven cards are shown
**AND** the roles are Issuer, Lead Manager / Joint Bookrunner, Bill & Deliver Agent, Listing Agent, Common Safekeeper, Platform Operator and the derived registrar.

_Scenario 3_
**GIVEN** the cards are shown
**WHEN** each is viewed
**THEN** each card states the reason its role is required
**AND** each card carries a 'Wallet mode: EVM' tag.

_Scenario 4_
**GIVEN** the deal is not a listed bond or not NGN
**WHEN** the step opens
**THEN** all seven cards are still shown.

**Validations**

- Exactly seven cards are always shown (CC-3).
- Reason text is present and not empty on every card; its wording is not asserted (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A card reason is empty | The card is reported as incomplete in the acceptance run. |
| The page is reloaded | The same seven cards and the same banner are shown. |

**Out of Scope**

Field validation (M2-F04); uniqueness and progression (M2-F05); hiding cards by bond type.

**Assumptions**

- The reason wording is a build input.

**References & Dependencies**

CC-1 to CC-4, CC-6, CC-7. PRD M2-F03 SF02, FR-235, FR-236, BR-106, AC02 (TS-039, TS-040). Depends on story 1.

**Traceability:** SF M2-F03-SF02; FR FR-235, FR-236; AC M2-F03-AC02; BR BR-106; Lake rules BR-233.

## Story 3: Mandatory fields, empty initial state and disabled Continue

**User Story**

As a Deal User, I want the required fields marked and the step blocked until they are done, so that I know what is still needed.

**Context**

On every card, Stakeholder Name, Stakeholder LEI and Wallet Address are marked mandatory with an asterisk. On first load all fields are empty except on the Issuer card, and Continue is disabled. The rules for filling the fields and for enabling Continue belong to M2-F04 and M2-F05.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Stakeholders step has just loaded
**WHEN** the cards are viewed
**THEN** Stakeholder Name, Stakeholder LEI and Wallet Address carry an asterisk on every card.

_Scenario 2_
**GIVEN** the step has just loaded
**WHEN** the fields are viewed
**THEN** all fields are empty except those on the Issuer card.

_Scenario 3_
**GIVEN** the step has just loaded
**WHEN** the Continue button is viewed
**THEN** Continue is disabled.

_Scenario 4_
**GIVEN** a request to complete the step with empty mandatory fields reaches the server
**WHEN** it is processed
**THEN** it is rejected and the step is not completed.

**Validations**

- The asterisk is shown on all three fields of every card.
- The server rejects an incomplete step (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The Issuer card | Its Name and LEI hold values and its Wallet Address is empty and mandatory. |
| The user reloads the step with nothing entered | The same empty state is shown. |

**Out of Scope**

The format validation of the fields (M2-F04); enabling Continue and the counter progression (M2-F05).

**Assumptions**

- The Issuer card Wallet Address is entered by the user like the other six.

**References & Dependencies**

CC-1, CC-2, CC-6, CC-7. PRD M2-F03 SF02, FR-237, AC02 (TS-039, TS-040). Depends on story 2.

**Traceability:** SF M2-F03-SF02; FR FR-237; AC M2-F03-AC02; Lake rules VAL-34.

## Story 4: Derived registrar card and the incomplete-registrar block

**User Story**

As a Deal User, I want the registrar card to follow my Register Type choice, so that the stakeholder set matches the jurisdiction profile.

**Context**

The seventh card is the registrar derived from Register Type: Central Registrar or Crypto Securities Registrar, never both. It has Name, LEI and Wallet Address. Changing Register Type replaces it with the other registrar as an empty card and the count stays seven. While it is incomplete, the counter reads 'Wallets captured: 6 / 7', Continue is disabled and 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed. The 6 / 7 reading assumes the other six roles are complete.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** Register Type on the Jurisdictional Profile is Central Registrar
**WHEN** the Stakeholders step is shown
**THEN** the seventh card is Central Registrar
**AND** it has Name, LEI and Wallet Address
**AND** Crypto Securities Registrar is not shown.

_Scenario 2_
**GIVEN** Register Type on the Jurisdictional Profile is Crypto Securities Registrar
**WHEN** the Stakeholders step is shown
**THEN** the seventh card is Crypto Securities Registrar
**AND** Central Registrar is not shown.

_Scenario 3_
**GIVEN** Register Type is changed to the other registrar
**WHEN** the Stakeholders step is shown again
**THEN** the card is replaced by the other registrar as an empty card
**AND** the card count stays seven
**AND** the counter drops accordingly.

_Scenario 4_
**GIVEN** the other six roles are complete and the derived registrar card is incomplete
**WHEN** the step is viewed
**THEN** the counter reads 'Wallets captured: 6 / 7'
**AND** Continue is disabled
**AND** 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed.

**Validations**

- Exactly one registrar card is shown (CC-5).
- The blocking reason is exact (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Register Type changed back to the first option | The earlier registrar card returns empty. |
| Register Type not set | The step cannot be reached because the Jurisdictional Profile is gated (M1-F09). |

**Out of Scope**

The Register Type options (M1-F09); the format validation of the registrar fields (M2-F04); the full counter and Continue rules (M2-F05).

**Assumptions**

- The 6 / 7 counter assumes the other six roles are complete (workbook TS-043).

**References & Dependencies**

CC-1 to CC-7. PRD M2-F03 SF03, FR-238..240, BR-108, AC03 (TS-041..043). Depends on stories 2 and 3 and on M1-F09 (Register Type).

**Traceability:** SF M2-F03-SF03; FR FR-238, FR-239, FR-240; AC M2-F03-AC03; BR BR-108; Lake rules BR-233, BR-235, VAL-35.
