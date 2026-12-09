# M1-F07 DLT / tokenised-issuance section — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M1-F07 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99166](https://teamipreo.atlassian.net/jira/browse/FIBB-99166)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint behind the Termsheet applies a deny-by-default authorization check, so an unauthorized call returns no deal data and changes nothing. (SPEC constraint; PRD D-003.)
- **CC-2** Validation of the DLT fields runs on the server; client-side state is a convenience only. A value the server rejects is not stored, and Blocking errors and Continue state are decided by the server's validation result. (SPEC constraint; PRD Scope D-04.)
- **CC-3** Continue is enabled only when Blocking errors is 0. The counter and the Continue state belong to M1-F03; nothing in this spec adds to them. (SPEC constraint; PRD BR-010.)
- **CC-4** Every DLT field is non-editable in the UI. A deal with Status SIGNED opens with every Termsheet field non-editable, so a SIGNED deal changes nothing in this section. (SPEC constraint; M1-F02.)
- **CC-5** Strings are exact and asserted verbatim: 'EVM', 'TestNet (Amoy)', 'Issuance and Settlement', 'ERC-3643', 'Security' and 'Platform operator name is mandatory for DLT issuances'. (SPEC constraint.)
- **CC-6** Where this spec and the PRD differ, the product owner's override in the SPEC takes precedence: Network and Platform operator name are disabled with fixed values (replacing the user-facing behaviour of FR-037, FR-038, AC01 and AC02). Showing these values in the BDT panel belongs to M1-F08. (SPEC constraint.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: DLT section platform tag and read-only issuance descriptors

**User Story**

As a Deal User, I want to see the blockchain platform and the fixed descriptors of the tokenised issuance in the DLT section, so that I know the issuance setup without being able to change it.

**Context**

The DLT / Tokenised Issuance section is one of the six Termsheet sections owned by M1-F03; this story supplies the fields shown for the platform and the issuance descriptors. Blockchain / Platform is shown read-only with the tag 'EVM'. The issuance descriptor shows 'Issuance and Settlement', Smart Contract Type shows 'ERC-3643' and Token Type shows 'Security'. All four are display only and are not choices, since the proof of value runs only on the pilot setup.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Deal User opens the DLT / Tokenised Issuance section
**WHEN** the section is viewed
**THEN** Blockchain / Platform is shown with the tag 'EVM'
**AND** the field is read-only.

_Scenario 2_
**GIVEN** the Deal User opens the DLT / Tokenised Issuance section
**WHEN** the section is viewed
**THEN** the issuance descriptor shows 'Issuance and Settlement'
**AND** Smart Contract Type shows 'ERC-3643'
**AND** Token Type shows 'Security'.

_Scenario 3_
**GIVEN** the DLT section is displayed
**WHEN** the user tries to edit Blockchain / Platform, the issuance descriptor, Smart Contract Type or Token Type
**THEN** none of them can be changed.

_Scenario 4_
**GIVEN** the form is validated, including with an empty form
**WHEN** the DLT section is evaluated
**THEN** no error is shown against Blockchain / Platform, the issuance descriptor, Smart Contract Type or Token Type
**AND** they add nothing to Blocking errors.

_Scenario 5_
**GIVEN** a deal with Status SIGNED
**WHEN** its Termsheet is opened
**THEN** the same values are shown, unchanged and non-editable.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Navigating to another section and back | The same values are shown |
| A new deal and an existing deal | The same values are shown in both |

**Out of Scope**

The DLT section's place in the Termsheet and the six-section layout (M1-F03); Network and Platform operator name (story 2); post-deployment fields, contract address and DTI (M1-F12); the Jurisdictional Profile DLT / tokenised choice (M1-F09); showing the values in the BDT panel (M1-F08); deployment to Amoy (M2).

**Assumptions**

- These four values are fixed for the pilot; the PRD and the product owner state no way to change them.

**References & Dependencies**

CC-1, CC-3 to CC-7. PRD M1-F07 SF01, SF04, FR-036, FR-039 and AC01, AC02 (TS-100, TS-102, TS-103). Depends on M1-F03 (Termsheet screen and the DLT section).

**Traceability:** SF M1-F07-SF01, M1-F07-SF04; FR FR-036, FR-039; AC M1-F07-AC01, M1-F07-AC02; Lake rules BR-195.

## Story 2: Pilot network and platform operator name fixed and server-protected

**User Story**

As a Deal User, I want the Network and the Platform operator name pre-set to the pilot values and locked, so that I cannot select an unsupported network or leave the operator inconsistent.

**Context**

The product owner replaced the PRD behaviour: Network and Platform operator name are both disabled with fixed values. Network shows 'TestNet (Amoy)' and cannot be edited; no mainnet network is offered. This also resolves the PRD conflict about Network's initial value (no selected value versus read-only). Network keeps its asterisk as a mandatory field but is always satisfied, so it shows no error and adds nothing to Blocking errors. Platform operator name shows a fixed, non-empty value set by the system as configuration. The pilot network is configuration, not user input (BR-025), and the name 'TestNet (Amoy)' is kept in M1 (BR-026). The server still validates both fields, because a request can reach it without going through the screen.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Deal User opens the DLT / Tokenised Issuance section
**WHEN** the section is viewed
**THEN** Network shows 'TestNet (Amoy)' with its mandatory asterisk
**AND** the field is disabled and cannot be edited
**AND** no other network is offered.

_Scenario 2_
**GIVEN** the DLT section is displayed
**WHEN** the form is validated, including with an otherwise empty form
**THEN** no error is shown against Network
**AND** Network adds nothing to Blocking errors.

_Scenario 3_
**GIVEN** the DLT section is displayed
**WHEN** the Deal User views Platform operator name
**THEN** it shows a fixed, non-empty value set by the system
**AND** the field is disabled and cannot be edited
**AND** no error is shown against it and it adds nothing to Blocking errors.

_Scenario 4_
**GIVEN** a request carries a Network other than 'TestNet (Amoy)', sent without going through the screen
**WHEN** the server validates it
**THEN** the server rejects the value
**AND** the stored Network is unchanged.

_Scenario 5_
**GIVEN** a request carries a blank Platform operator name while Network is 'TestNet (Amoy)', sent without going through the screen
**WHEN** the server validates it
**THEN** the server rejects it with 'Platform operator name is mandatory for DLT issuances'
**AND** the stored name is unchanged.

_Scenario 6_
**GIVEN** a deal with Status SIGNED
**WHEN** its Termsheet is opened
**THEN** Network and Platform operator name show the same fixed values, unchanged and non-editable.

**Validations**

- Network must equal 'TestNet (Amoy)'; any other value is rejected by the server.
- Platform operator name must not be blank while Network is 'TestNet (Amoy)'; the message is 'Platform operator name is mandatory for DLT issuances'.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Request with a mainnet or any other network name | Rejected by the server |
| Request with a blank Platform operator name | Rejected with 'Platform operator name is mandatory for DLT issuances' |
| Form opened with nothing else filled in | Network and Platform operator name already show their fixed values, no error |

**Out of Scope**

Mainnet networks; the Blocking errors counter and Continue behaviour themselves (M1-F03); the platform tag and descriptors (story 1); post-deployment fields (M1-F12); the Jurisdictional Profile DLT choice (M1-F09); the BDT panel (M1-F08); deployment to Amoy and testnet enforcement (M2).

**Assumptions**

- The fixed Platform operator name is system configuration; neither the PRD nor the product owner states its value (SPEC assumption).
- Network keeps its asterisk but is always satisfied, so it never adds a Blocking error (SPEC assumption).

**References & Dependencies**

CC-1 to CC-7. PRD M1-F07 SF02, SF03, FR-037, FR-038, BR-025, BR-026 and AC01, AC02 as amended (TS-101, TS-102). Depends on M1-F03 (Termsheet screen, Blocking errors counter, Continue).

**Traceability:** SF M1-F07-SF02, M1-F07-SF03; FR FR-037, FR-038; AC M1-F07-AC01, M1-F07-AC02; BR BR-025, BR-026; Lake rules BR-193, BR-194, BR-195, BR-196, BR-197, VAL-10, VAL-11.
