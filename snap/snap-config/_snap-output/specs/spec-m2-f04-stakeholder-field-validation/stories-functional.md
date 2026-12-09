# M2-F04 Stakeholder field validation — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M2-F04 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99193](https://teamipreo.atlassian.net/jira/browse/FIBB-99193)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint behind the Stakeholders step applies a deny-by-default authorization check, so an unauthorized call returns no deal data and changes nothing. (SPEC constraint; PRD BR-100, D-003.)
- **CC-2** Validation runs on the server with the same messages as on the screen; screen validators are a convenience. A value the server rejects is not stored. A field error is shown against that field only; a failure that is not a field error shows the response's error message in a toaster. Continue is disabled while any error stands. (SPEC constraint; PRD Scope 3.3, D-04.)
- **CC-3** Strings are exact and asserted verbatim: 'Required field', 'Wallet address is required for DLT issuances.', '20-char LEI: 18 alphanumeric + 2 digits' and 'Wallet address must be an EVM address (0x + 40 hex chars).'. The Copy action messages are not asserted; only that a message of either kind appears. (SPEC constraint; PRD D-024.)
- **CC-4** The LEI rule is 20 characters, 18 alphanumeric followed by 2 digits; it is not an ISO 17442 checksum and placeholder text fails the format with no special rule. The wallet rule is 0x plus 40 hexadecimal characters in lower, upper or mixed case; the zero address is rejected and no EIP-55 checksum is applied. (SPEC constraint; PRD BR-109, BR-110, D-025.)
- **CC-5** Cleaning is done straight away when the user leaves the field: the LEI is trimmed and upper-cased, a pasted wallet has whitespace stripped, and a Name has surrounding whitespace trimmed. The cleaned value is the one stored, and no 'Pending Normalisation' status is shown. (SPEC constraint; memlog direction.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: immediate LEI cleaning, Name trimming and no placeholder-text special case. Uniqueness and the counter progression belong to M2-F05 and the cards to M2-F03. (SPEC constraint.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: Required-field validation for Name, LEI and Wallet Address

**User Story**

As a Deal User, I want a clear error on each empty required field, so that I can fix them quickly.

**Context**

Each of the seven cards raises 'Required field' for an empty Name and an empty LEI, and 'Wallet address is required for DLT issuances.' for an empty Wallet Address. Entering a value clears only that field's error. A whitespace-only value is treated as missing, so the error stays and Continue is disabled. Leading and trailing whitespace on a non-empty Name is trimmed before storing.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Stakeholders step is open and the cards are untouched
**WHEN** each of the seven cards is validated
**THEN** each card shows 'Required field' for an empty Name and an empty LEI
**AND** each card shows 'Wallet address is required for DLT issuances.' for an empty Wallet Address.

_Scenario 2_
**GIVEN** a field shows its required error
**WHEN** the user enters a value in that field
**THEN** that field's error clears
**AND** the errors of the other fields stay.

_Scenario 3_
**GIVEN** a field holds only whitespace
**WHEN** the field is validated
**THEN** it is treated as missing
**AND** its required error stays
**AND** Continue is disabled.

_Scenario 4_
**GIVEN** a Name has leading and trailing whitespace around text
**WHEN** the user leaves the field
**THEN** the surrounding whitespace is trimmed
**AND** the trimmed value is stored.

_Scenario 5_
**GIVEN** a request to save a card with an empty required field reaches the server
**WHEN** it is processed
**THEN** it is rejected with the same message and nothing is stored.

**Validations**

- The messages are exact (CC-3).
- Errors show against the offending field only (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| All seven cards are untouched | Every card shows its three required errors, except that the Issuer card's Name and LEI are filled from the Termsheet (M2-F03). |
| A field is cleared again after being filled | Its required error returns. |

**Out of Scope**

The LEI and wallet formats (stories 2 and 3); uniqueness (M2-F05); the card layout (M2-F03).

**Assumptions**

- The Issuer card Name and LEI are filled and disabled, so only its Wallet Address can show a required error.

**References & Dependencies**

CC-1 to CC-3, CC-5 to CC-7. PRD M2-F04 SF01, FR-241..243, AC01 (TS-044..046). Depends on M2-F03 (the seven cards).

**Traceability:** SF M2-F04-SF01; FR FR-241, FR-242, FR-243; AC M2-F04-AC01; Lake rules BR-160, BR-200, BR-201, VAL-12.

## Story 2: LEI format validation and cleaning

**User Story**

As a Deal User, I want a malformed LEI rejected and a pasted one cleaned, so that copy-paste mistakes do not fail validation.

**Context**

An LEI is accepted only if it is 20 characters made of 18 alphanumeric characters followed by 2 digits. A wrong length, non-numeric trailing characters, a hyphen, a space or special character, or placeholder text is invalid with '20-char LEI: 18 alphanumeric + 2 digits', and Continue is disabled. Surrounding whitespace is trimmed and lower case is changed to upper case when the user leaves the field, before validation and storage. There is no checksum check and no pending status.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an LEI of 18 alphanumeric characters followed by 2 digits is entered
**WHEN** the user leaves the field
**THEN** it is accepted
**AND** no error is shown.

_Scenario 2_
**GIVEN** an LEI has the wrong length, non-numeric trailing characters, a hyphen, a space, a special character or is placeholder text
**WHEN** the user leaves the field
**THEN** '20-char LEI: 18 alphanumeric + 2 digits' is shown
**AND** Continue is disabled.

_Scenario 3_
**GIVEN** an LEI has surrounding whitespace or lower case letters
**WHEN** the user leaves the field
**THEN** the whitespace is trimmed
**AND** lower case is changed to upper case
**AND** the cleaned value is validated and stored.

_Scenario 4_
**GIVEN** a request to save a card with an invalid LEI reaches the server
**WHEN** it is processed
**THEN** it is rejected with the same message and nothing is stored.

**Validations**

- The LEI rule is as in CC-4.
- The message is exact (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| An LEI with 19 characters and 1 final digit | It is invalid because of its length. |
| An LEI whose last two characters are letters | It is invalid because the trailing characters are not digits. |

**Out of Scope**

ISO 17442 checksum; the Termsheet LEI rules and Pending Normalisation (M1-F04, M1-F08); uniqueness (M2-F05).

**Assumptions**

- Placeholder text, such as a repeated placeholder word, fails because it does not match the format.

**References & Dependencies**

CC-1 to CC-7. PRD M2-F04 SF02, FR-244..246, BR-109, AC02 (TS-047..049). Depends on story 1.

**Traceability:** SF M2-F04-SF02; FR FR-244, FR-245, FR-246; AC M2-F04-AC02; BR BR-109; Lake rules BR-160, BR-166, BR-198, BR-200, BR-201, VAL-13.

## Story 3: EVM wallet format validation and counter increment

**User Story**

As a Deal User, I want a malformed wallet address rejected and pasted whitespace stripped, so that only valid addresses are used.

**Context**

A wallet is accepted only if it is 0x followed by 40 hexadecimal characters in lower, upper or mixed case. Each accepted address increments the wallet counter. A shorter or longer address, a missing prefix, a capital X, a non-hex character, the prefix alone or the zero address is invalid with 'Wallet address must be an EVM address (0x + 40 hex chars).', the counter is unchanged and Continue is disabled. Whitespace pasted into the field is stripped before validation and storage. The counter reading rules and Continue enabling belong to M2-F05.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a wallet of 0x followed by 40 hexadecimal characters is entered
**WHEN** the user leaves the field
**THEN** it is accepted
**AND** the counter increments by one.

_Scenario 2_
**GIVEN** the wallet is in lower, upper or mixed case
**WHEN** it is validated
**THEN** it is accepted in each case.

_Scenario 3_
**GIVEN** a wallet is shorter or longer than 40 characters after the prefix, has no prefix, has a capital X, has a non-hex character, is the prefix alone or is the zero address
**WHEN** the user leaves the field
**THEN** 'Wallet address must be an EVM address (0x + 40 hex chars).' is shown
**AND** the counter is unchanged
**AND** Continue is disabled.

_Scenario 4_
**GIVEN** an address is pasted with whitespace
**WHEN** the user leaves the field
**THEN** the whitespace is stripped
**AND** the cleaned value is validated and stored.

_Scenario 5_
**GIVEN** a request to save a card with an invalid wallet reaches the server
**WHEN** it is processed
**THEN** it is rejected with the same message and nothing is stored.

**Validations**

- The wallet rule is as in CC-4.
- The message is exact (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A valid address is replaced by an invalid one | The counter decreases accordingly and the error is shown. |
| The zero address in upper case | It is rejected as the zero address. |

**Out of Scope**

The EIP-55 checksum; uniqueness across cards (M2-F05); the full counter and Continue rules (M2-F05).

**Assumptions**

- The counter increments once per accepted address; its final value is shown as in M2-F03 and M2-F05.

**References & Dependencies**

CC-1 to CC-7. PRD M2-F04 SF03, FR-247..249, BR-110, AC03 (TS-050..053). Depends on story 1.

**Traceability:** SF M2-F04-SF03; FR FR-247, FR-248, FR-249; AC M2-F04-AC03; BR BR-110; Lake rules BR-160, BR-166, BR-199, BR-200, BR-201, VAL-14.

## Story 4: Copy action for the wallet address

**User Story**

As a Deal User, I want a Copy action on the wallet address, so that I can reuse the address.

**Context**

Each wallet field has a Copy action. When the field holds an address, Copy puts it on the clipboard and a message reports that the wallet address was copied. When the field is empty, a message reports that there is no wallet address to copy. The wording of both messages is not specified and is not asserted; only that a message of either kind appears.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a wallet field holds an address
**WHEN** the user uses Copy
**THEN** the address is placed on the clipboard
**AND** a message reports that it was copied.

_Scenario 2_
**GIVEN** a wallet field is empty
**WHEN** the user uses Copy
**THEN** nothing is placed on the clipboard
**AND** a message reports that there is no wallet address to copy.

_Scenario 3_
**GIVEN** a wallet field holds an address with an error
**WHEN** the user uses Copy
**THEN** the entered value is copied as shown or the empty message appears, as for any other value.

**Validations**

- The message wording is not asserted (CC-3).
- Copy does not change the field value.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Copy used twice in a row | A message appears each time. |
| Clipboard access is refused by the browser | A message reports that the copy could not be made; its wording is a build input. |

**Out of Scope**

The wording of the messages (to be supplied by the product owner); validation of the field (story 3).

**Assumptions**

- The Copy messages are a build input until the owner supplies the wording.

**References & Dependencies**

CC-1, CC-3, CC-6, CC-7. PRD M2-F04 SF03, FR-250, AC03 (TS-053). Depends on story 3.

**Traceability:** SF M2-F04-SF03; FR FR-250; AC M2-F04-AC03; Lake rules BR-199.
