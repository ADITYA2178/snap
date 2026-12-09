# M1-F09 Jurisdictional profile questionnaire and DLT gating — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M1-F09 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99174](https://teamipreo.atlassian.net/jira/browse/FIBB-99174)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint behind Step 2 applies a deny-by-default authorization check, so an unauthorized call returns no deal data and changes nothing. (SPEC constraint; PRD D-003.)
- **CC-2** The profile is validated on the server: Tokenized / DLT Bond must be Yes and each dropdown answer must be one of the listed options. A value the server rejects is not stored. If saving the profile fails on Continue, the user stays on Step 2 and the error message from the response is shown in a toaster. (SPEC constraint; PRD Scope D-04.)
- **CC-3** Continue is enabled only when Tokenized / DLT Bond is Yes, all three dropdowns are answered and the transferability answer is permitted. The permitted check belongs to M1-F10. (SPEC constraint; PRD BR-031.)
- **CC-4** Strings are exact and asserted verbatim: the popup 'Bonds for this transaction will be minted on the blockchain. Therefore, DLT Tokenization is mandatory and cannot be set to No. Please select Yes to continue.', the note 'This profile drives the obligations reviewed in Step 7.', and the option names and descriptions listed in story 3. (SPEC constraint.)
- **CC-5** Withdrawn options are never offered: Electronic Security, Investor Market and Register Type 'Others'. (PRD BR-030.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: the option descriptions are asserted verbatim, Update is a read-only value carried from the Termsheet, and the Deal Calendar record with its stage and status (PRD FR-049, AC06) is left to the Deal Calendar spec. (SPEC constraint; memlog direction.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: Step 2 initial state and Obligations preview

**User Story**

As a Deal User, I want Step 2 to open showing my deal's jurisdiction context and an empty questionnaire, so that I know what to answer and what the profile will drive.

**Context**

Step 2 is the Jurisdictional Profile. Governing law, Issuer and Update are read-only and carry the values from the Termsheet. The Tokenized / DLT Bond Yes/No radio is shown, and exactly three dropdowns (Token Representation Model, Register Type, Transferability Model) have no selection. The dropdowns and Continue start disabled. The Obligations preview shows Total obligations and Blocking obligations; its values are computed by M1-F13 and this story only displays them. The note 'This profile drives the obligations reviewed in Step 7.' is shown.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal whose Termsheet is complete
**WHEN** the Deal User opens Step 2
**THEN** Governing law, Issuer and Update are shown read-only with the values carried from the Termsheet
**AND** they cannot be edited.

_Scenario 2_
**GIVEN** Step 2 has just opened
**WHEN** the screen loads
**THEN** the Tokenized / DLT Bond Yes/No radio is shown
**AND** exactly three dropdowns are shown with no selection
**AND** all three dropdowns and Continue are disabled.

_Scenario 3_
**GIVEN** Step 2 has just opened
**WHEN** the screen loads
**THEN** the Obligations preview shows Total obligations and Blocking obligations
**AND** the note 'This profile drives the obligations reviewed in Step 7.' is displayed.

_Scenario 4_
**GIVEN** a deal with Status SIGNED
**WHEN** its Step 2 is opened
**THEN** the values are shown unchanged and no control can be changed.

**Validations**

- The note text is exact (CC-4).
- Governing law, Issuer and Update are never editable on this screen.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Governing law or Issuer was not set on the Termsheet | The read-only field is shown empty; nothing is invented. |
| Step 2 opened for a deal with no stored profile | Every control starts in the initial state described above. |

**Out of Scope**

The Obligations calculation (M1-F13); the DLT popup and enabling the dropdowns (story 2); the option lists (story 3); Continue and Back to Terms (stories 4 and 5); the Deal Calendar record (CC-6).

**Assumptions**

- The preview shows an unresolved state until all three dropdowns are answered; its numbers are decided by M1-F13.

**References & Dependencies**

CC-1, CC-4, CC-6, CC-7. PRD M1-F09 SF01, FR-043, AC01 (TS-119). Depends on M1-F03 (Termsheet values and step rail).

**Traceability:** SF M1-F09-SF01; FR FR-043; AC M1-F09-AC01; Lake rules BR-415.

## Story 2: DLT gating popup and switching back to No

**User Story**

As a Deal User, I want to be stopped when I decline DLT tokenisation, so that I do not continue a non-tokenised deal.

**Context**

Tokenized / DLT Bond must be Yes (BR-029). Answering No raises the popup 'Bonds for this transaction will be minted on the blockchain. Therefore, DLT Tokenization is mandatory and cannot be set to No. Please select Yes to continue.', disables the three dropdowns and Continue, prevents a disabled dropdown from opening and keeps the Stakeholders step unreachable. The popup blocks further interaction until OK is pressed. OK clears the popup, sets the radio to Yes and enables the three dropdowns; every enabled dropdown opens on click. Continue stays disabled until every jurisdiction control is answered. Switching a completed profile back to No raises the popup again and re-disables all controls.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** Step 2 is open
**WHEN** the user selects No
**THEN** the popup with the exact text is shown
**AND** the three dropdowns and Continue are disabled
**AND** the Stakeholders step is unreachable.

_Scenario 2_
**GIVEN** the popup is shown
**WHEN** the user tries to interact with anything else
**THEN** nothing else on the screen responds until OK is pressed.

_Scenario 3_
**GIVEN** the popup is shown
**WHEN** the user presses OK
**THEN** the popup is cleared
**AND** the radio is set to Yes
**AND** the three dropdowns are enabled and each opens on click
**AND** Continue stays disabled until every control is answered.

_Scenario 4_
**GIVEN** the dropdowns are disabled
**WHEN** the user clicks one
**THEN** it does not open.

_Scenario 5_
**GIVEN** a completed profile
**WHEN** the user switches the radio back to No
**THEN** the popup is raised again
**AND** all controls and Continue are re-disabled.

_Scenario 6_
**GIVEN** a request to save the profile with Tokenized / DLT Bond set to No reaches the server
**WHEN** it is processed
**THEN** it is rejected and nothing is stored.

**Validations**

- The popup text is exact (CC-4).
- The server accepts only Yes for Tokenized / DLT Bond (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The user selects No twice in a row | The popup is shown each time and the state stays blocked. |
| The user selects Yes directly without ever selecting No | The dropdowns are enabled with no popup. |
| Previously chosen dropdown answers when the radio is switched back to No | All controls are disabled and the answers are not lost until the user changes them (see Assumptions). |

**Out of Scope**

The option lists (story 3); Continue and advance (story 4); the Obligations preview values (M1-F13).

**Assumptions**

- Switching to No and then OK keeps the earlier dropdown answers rather than clearing them; the PRD does not say they are cleared.

**References & Dependencies**

CC-1 to CC-4, CC-7. PRD M1-F09 SF02, FR-044, FR-045, BR-029, AC02 (TS-120..122). Depends on story 1.

**Traceability:** SF M1-F09-SF02; FR FR-044, FR-045; AC M1-F09-AC02; BR BR-029; Lake rules BR-411, BR-413, ST-60, VAL-137, VAL-139.

## Story 3: Dropdown options with descriptions

**User Story**

As a Deal User, I want each jurisdiction dropdown to offer only the valid options with a clear explanation of each, so that I can choose correctly.

**Context**

Three dropdowns are available after the user has answered Yes to Tokenized / DLT Bond. Token Representation Model offers 'Legally authoritative security' (Native bond token security) and 'Digital representation' (Representation token as a TradFI security). Register Type offers 'Central Registrar' (The security is recorded in a conventional central securities register model (non-crypto register path)) and 'Crypto Securities Registrar' (The security is recorded in a crypto securities register model). Transferability Model offers 'Unrestricted' (No restrictions on transactions) and 'Whitelist Only' (Only whitelist restriction based on pre-defined list). The descriptions come from the product owner and are asserted verbatim.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the dropdowns are enabled
**WHEN** the user opens Token Representation Model
**THEN** exactly 'Legally authoritative security' and 'Digital representation' are offered
**AND** each shows its description.

_Scenario 2_
**GIVEN** the dropdowns are enabled
**WHEN** the user opens Register Type
**THEN** exactly 'Central Registrar' and 'Crypto Securities Registrar' are offered
**AND** each shows its description
**AND** 'Others' is not offered.

_Scenario 3_
**GIVEN** the dropdowns are enabled
**WHEN** the user opens Transferability Model
**THEN** exactly 'Unrestricted' and 'Whitelist Only' are offered
**AND** each shows its description.

_Scenario 4_
**GIVEN** a dropdown is open
**WHEN** the user selects an option
**THEN** the option is shown in the closed dropdown
**AND** the list closes.

_Scenario 5_
**GIVEN** a request to save the profile with a value that is not a listed option
**WHEN** it reaches the server
**THEN** it is rejected and nothing is stored.

**Validations**

- Option names and descriptions are exact (CC-4).
- Withdrawn options are never offered (CC-5).
- The server accepts only the listed options (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The user opens a dropdown and closes it without choosing | The previous state is kept. |
| The user changes an earlier choice | The new choice replaces it and the closed dropdown shows it. |

**Out of Scope**

Whether a transferability answer is permitted (M1-F10); the Obligations preview (M1-F13); enabling the dropdowns (story 2).

**Assumptions**

- Description spelling is corrected from the product owner's text (conventional, securities) and then fixed.

**References & Dependencies**

CC-1, CC-2, CC-4, CC-5, CC-7. PRD M1-F09 SF03, FR-046, BR-030, AC03 (TS-123, TS-124). Depends on story 2.

**Traceability:** SF M1-F09-SF03; FR FR-046; AC M1-F09-AC03; BR BR-030, BR-032; Lake rules BR-412, BR-414, VAL-138.

## Story 4: Complete the profile, continue and go back to Terms

**User Story**

As a Deal User, I want to complete the profile and move to Stakeholders, or return to the Termsheet, so that I can progress without losing my answers.

**Context**

With Yes and all three dropdowns answered (for example Legally authoritative security, Crypto Securities Registrar, Whitelist Only), Continue is enabled. Pressing it saves the profile, advances to the Stakeholders step and marks Jurisdictional Profile 'Complete'. Re-selecting the step in the rail shows every selection with the preview unchanged. Back to Terms returns to the Termsheet with the previously entered terms present, and answers already given on Step 2 are kept when the user returns. If saving fails, the user stays on Step 2 and the response's error message is shown in a toaster (CC-2). The permitted check on the transferability answer is owned by M1-F10 and Continue honours its result.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** Yes and all three dropdowns are answered with a permitted combination
**WHEN** the user looks at Continue
**THEN** Continue is enabled.

_Scenario 2_
**GIVEN** Continue is enabled
**WHEN** the user presses it
**THEN** the profile is saved
**AND** the user is taken to the Stakeholders step
**AND** Jurisdictional Profile is marked 'Complete'.

_Scenario 3_
**GIVEN** the profile is complete
**WHEN** the user re-selects Step 2 in the rail
**THEN** every selection is shown
**AND** the Obligations preview is unchanged.

_Scenario 4_
**GIVEN** the user is on Step 2
**WHEN** the user presses Back to Terms
**THEN** the Termsheet opens with the previously entered terms present
**AND** answers already given on Step 2 are kept when the user returns.

_Scenario 5_
**GIVEN** the server cannot save the profile
**WHEN** Continue is pressed
**THEN** the user stays on Step 2
**AND** the error message from the response is shown in a toaster
**AND** the step is not marked 'Complete'.

**Validations**

- Continue state follows CC-3.
- The save is validated on the server (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Back to Terms with a partly answered profile | The answers are kept, and the profile stays Incomplete until all four are answered. |
| Switching the profile back to No after completion | Continue is disabled again and the step is no longer treated as complete until re-answered. |

**Out of Scope**

The Stakeholders step (M2); the Obligations calculation (M1-F13); the transferability permitted check (M1-F10); the Deal Calendar record (CC-6).

**Assumptions**

- The step is marked 'Complete' only when the save succeeds.

**References & Dependencies**

CC-1 to CC-3, CC-6, CC-7. PRD M1-F09 SF04, FR-047, BR-031, AC04 (TS-128, TS-129). Depends on stories 1 to 3 and on M1-F03 (step rail and Termsheet).

**Traceability:** SF M1-F09-SF04; FR FR-047; AC M1-F09-AC04; BR BR-031; Lake rules BR-413, BR-415, ST-61.

## Story 5: Unanswered dropdown keeps the profile blocked

**User Story**

As a Deal User, I want the screen to stay blocked while any jurisdiction question is unanswered, so that I cannot proceed on an incomplete profile.

**Context**

If any one of the three dropdowns is unanswered, the Obligations preview stays unresolved for both Total obligations and Blocking obligations, Continue is disabled and the Stakeholders step is unreachable. This applies whichever dropdown is the missing one and however many are missing.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** Yes is selected and one of the three dropdowns is unanswered
**WHEN** the user reads the preview
**THEN** both Total obligations and Blocking obligations are unresolved.

_Scenario 2_
**GIVEN** one of the three dropdowns is unanswered
**WHEN** the user looks at Continue
**THEN** Continue is disabled.

_Scenario 3_
**GIVEN** one of the three dropdowns is unanswered
**WHEN** the user tries to reach Stakeholders from the rail
**THEN** the Stakeholders step is unreachable.

_Scenario 4_
**GIVEN** a request to save a profile with an unanswered dropdown reaches the server
**WHEN** it is processed
**THEN** it is rejected and nothing is stored.

**Validations**

- Every one of the three dropdowns is required for Continue (CC-3).
- The server rejects an incomplete profile (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Only the first, only the second or only the third dropdown is unanswered | Each gives the same blocked result. |
| All three are unanswered after OK on the popup | The same blocked result applies. |

**Out of Scope**

Showing the resolved preview numbers (M1-F13); the DLT popup (story 2); the transferability permitted check (M1-F10).

**Assumptions**

- An unresolved preview is shown as empty or a placeholder; the PRD does not specify the exact display.

**References & Dependencies**

CC-1 to CC-3, CC-7. PRD M1-F09 SF05, FR-048, AC05 (TS-130). Depends on stories 1 and 2.

**Traceability:** SF M1-F09-SF05; FR FR-048; AC M1-F09-AC05; BR BR-031; Lake rules BR-413, BR-415.
