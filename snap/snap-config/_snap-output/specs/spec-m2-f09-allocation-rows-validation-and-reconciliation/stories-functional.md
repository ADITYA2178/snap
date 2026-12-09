# M2-F09 Allocation rows, validation and reconciliation — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M2-F09 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99208](https://teamipreo.atlassian.net/jira/browse/FIBB-99208)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint behind the Allocation step applies a deny-by-default authorization check, so an unauthorized call returns no deal data and changes nothing. (SPEC constraint; PRD BR-100, D-003.)
- **CC-2** Validation and reconciliation run on the server with the same messages as on the screen; the screen only shows the result. A value the server rejects is not stored. If saving fails, the user stays on the step and the error message from the response is shown in a toaster. Row values are rendered as plain text. (SPEC constraint; PRD Security, Scope D-04.)
- **CC-3** Strings are exact and asserted verbatim: 'Required field', 'Numeric amount', 'Amount must be greater than 0', '0x + 40 hexadecimal characters', 'Invalid LEI format', 'Complete required fields in every allocation row', 'Fix invalid allocation row values', 'Allocation total must equal the final issuance amount', the badges MATCH and MISMATCH, and the empty-state messages 'No allocation rows. Add a row, or use Load Test Data to load test allocation data.' (where Load Test Data is shown) and 'No allocation rows. Add a row.' (in production). The wording of 'Amount must be greater than 0' and 'Allocation total must equal the final issuance amount' is product wording agreed with the owner. (SPEC constraint.)
- **CC-4** The reconciliation difference is the allocation total minus the Final Issuance Amount, signed: positive for over-allocation and negative for under-allocation. Amounts may have decimals and no rounding is assumed; the exact decimal places are set during the build. (SPEC constraint; PRD BR-122.)
- **CC-5** Investor LEI is the only optional row column. Allocation Amount is a number greater than 0 and decimals are allowed. (SPEC constraint; PRD BR-123; product owner answer.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: the action bar is Back, Load Test Data and Continue so Next is Continue; a MISMATCH blocks Continue; Allocation Amount greater than 0 with decimals; the Final Issuance Amount rules. The upload, drafts and versioned uploads belong to M2-F10, the step frame and Load Test Data to M2-F08, and the deploy-time reconciliation gate to M2-F13. (SPEC constraint.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: Final Issuance Amount and reconciliation

**User Story**

As a Deal User, I want to see whether my allocations match the final issuance amount, so that I can fix differences.

**Context**

The Issuance inputs section holds the Final Issuance Amount. It is required and must be a number greater than 0. The Termsheet currency is shown beside it, and it is empty until the user or Load Test Data fills it. When the sum of the Allocation Amount column equals it, Reconciliation reports the allocation total and the final issuance target as the same figure with a MATCH badge and no difference text. When they differ, Reconciliation shows a MISMATCH badge and a signed difference equal to the allocation total minus the target. Until the Final Issuance Amount is valid, no badge is shown.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Final Issuance Amount is valid and the Allocation Amount column adds up to it
**WHEN** Reconciliation is viewed
**THEN** the allocation total and the final issuance target are shown as the same figure
**AND** a MATCH badge is shown
**AND** no difference text is shown.

_Scenario 2_
**GIVEN** the allocation total is higher than the Final Issuance Amount
**WHEN** Reconciliation is viewed
**THEN** a MISMATCH badge is shown
**AND** the difference is positive and equals the allocation total minus the target.

_Scenario 3_
**GIVEN** the allocation total is lower than the Final Issuance Amount
**WHEN** Reconciliation is viewed
**THEN** a MISMATCH badge is shown
**AND** the difference is negative and equals the allocation total minus the target.

_Scenario 4_
**GIVEN** the Final Issuance Amount is empty, not a number, or 0 or less
**WHEN** the user leaves the field
**THEN** an error is shown against it
**AND** no MATCH or MISMATCH badge is shown.

_Scenario 5_
**GIVEN** a request saves an invalid Final Issuance Amount
**WHEN** it reaches the server
**THEN** it is rejected with the same message and nothing is stored.

**Validations**

- Final Issuance Amount is required and greater than 0 (CC-5).
- Difference follows CC-4.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| An allocation total of 1000.50 against a target of 1000.00 | MISMATCH with a difference of 0.50, with no rounding assumed. |
| No rows and a valid Final Issuance Amount | The allocation total is 0 and the result is a MISMATCH with a negative difference. |

**Out of Scope**

The deploy-time reconciliation gate (M2-F13); the rows (stories 2 and 3); the step frame (M2-F08).

**Assumptions**

- The messages for the Final Issuance Amount reuse 'Required field', 'Numeric amount' and 'Amount must be greater than 0'.

**References & Dependencies**

CC-1 to CC-7. PRD M2-F09 SF01, FR-278, FR-279, BR-122, AC01, AC02 (TS-090, TS-091). Depends on M2-F08 (the step).

**Traceability:** SF M2-F09-SF01; FR FR-278, FR-279; AC M2-F09-AC01, M2-F09-AC02; BR BR-122; Lake rules BR-160, BR-416, VAL-140, ST-63, ST-64.

## Story 2: Allocation rows table: empty state, add and remove

**User Story**

As a Deal User, I want to add and remove investor rows, so that I can capture each allocation.

**Context**

The rows table is empty on load and shows the empty-state message: 'No allocation rows. Add a row, or use Load Test Data to load test allocation data.' where Load Test Data is shown, and 'No allocation rows. Add a row.' in production. + Add Allocation Row appends one row with all editable columns empty and removes the message. Per-row Remove deletes the row, and the last removal returns to the empty-state message, not an empty grid. The columns are Investor ID, Investor Name, Allocation Amount, Investor Wallet Address and Investor LEI.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Allocation step loads in a non-production environment
**WHEN** the rows table is viewed
**THEN** it is empty
**AND** the message 'No allocation rows. Add a row, or use Load Test Data to load test allocation data.' is shown.

_Scenario 2_
**GIVEN** the Allocation step loads in production
**WHEN** the rows table is viewed
**THEN** it is empty
**AND** the message 'No allocation rows. Add a row.' is shown.

_Scenario 3_
**GIVEN** the table is empty
**WHEN** the user presses + Add Allocation Row
**THEN** one row is appended
**AND** all its editable columns are empty
**AND** the empty-state message is removed.

_Scenario 4_
**GIVEN** rows exist
**WHEN** the user presses Remove on a row
**THEN** that row is deleted
**AND** the other rows are unchanged.

_Scenario 5_
**GIVEN** one row remains
**WHEN** the user presses Remove on it
**THEN** the row is deleted
**AND** the empty-state message is shown, not an empty grid.

**Validations**

- The empty-state messages are exact (CC-3).
- A new row has every editable column empty.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| + Add Allocation Row pressed several times | One empty row is appended each time. |
| A row is removed while it shows errors | The errors go with the row and Continue is re-evaluated. |

**Out of Scope**

Row validation (story 3); file upload (M2-F10); the Load Test Data button (M2-F08).

**Assumptions**

- Rows are shown in the order they were added.

**References & Dependencies**

CC-1 to CC-3, CC-6, CC-7. PRD M2-F09 SF02, FR-280, FR-281, AC03 (TS-092). Depends on M2-F08.

**Traceability:** SF M2-F09-SF02; FR FR-280, FR-281; AC M2-F09-AC03; Lake rules BR-419, ST-67, ST-68.

## Story 3: Row validation messages

**User Story**

As a Deal User, I want a clear error on each wrong row value, so that I can correct rows quickly.

**Context**

Row validation shows 'Required field' for an empty Investor ID, Investor Name, Allocation Amount or Investor Wallet Address; 'Numeric amount' for a non-numeric Allocation Amount; 'Amount must be greater than 0' for an amount of 0 or less; '0x + 40 hexadecimal characters' for a malformed or unprefixed Investor Wallet Address; and 'Invalid LEI format' for a malformed Investor LEI. Investor LEI is the only optional column, so it can show a format error and never a required error. The server enforces the same rules and rejects a row that breaks them.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a row has an empty Investor ID, Investor Name, Allocation Amount or Investor Wallet Address
**WHEN** the row is validated
**THEN** 'Required field' is shown against each empty column.

_Scenario 2_
**GIVEN** an Allocation Amount is not a number
**WHEN** the row is validated
**THEN** 'Numeric amount' is shown.

_Scenario 3_
**GIVEN** an Allocation Amount is 0 or less
**WHEN** the row is validated
**THEN** 'Amount must be greater than 0' is shown.

_Scenario 4_
**GIVEN** an Allocation Amount is a positive number with decimals
**WHEN** the row is validated
**THEN** no error is shown for it.

_Scenario 5_
**GIVEN** an Investor Wallet Address is malformed or has no 0x prefix
**WHEN** the row is validated
**THEN** '0x + 40 hexadecimal characters' is shown.

_Scenario 6_
**GIVEN** an Investor LEI is malformed
**WHEN** the row is validated
**THEN** 'Invalid LEI format' is shown.

_Scenario 7_
**GIVEN** an Investor LEI is empty
**WHEN** the row is validated
**THEN** no error is shown, as it is optional.

_Scenario 8_
**GIVEN** a request saves a row that breaks a rule
**WHEN** it reaches the server
**THEN** it is rejected with the same message and nothing is stored.

**Validations**

- Messages are exact (CC-3).
- Investor LEI is optional (CC-5).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A row with several wrong values | Each wrong column shows its own message. |
| An amount of exactly 0 | It shows 'Amount must be greater than 0'. |

**Out of Scope**

The whole-unit, checksum and formula-injection checks (not baselined); uniqueness of investors or wallets across rows; the gating (story 4).

**Assumptions**

- The LEI format check is the same as in the stakeholder rule (M2-F04).

**References & Dependencies**

CC-1 to CC-3, CC-5 to CC-7. PRD M2-F09 SF03, FR-282..284, BR-123, AC04 (TS-093). Depends on story 2.

**Traceability:** SF M2-F09-SF03; FR FR-282, FR-283, FR-284; AC M2-F09-AC04; BR BR-123; Lake rules BR-160, BR-417, VAL-141, VAL-142, VAL-143, VAL-144, VAL-145.

## Story 4: Continue gating with the stated reason

**User Story**

As a Deal User, I want a clear reason when Continue is blocked, so that I know what to fix.

**Context**

Continue is disabled with a reason beside it while the set is not ready. A missing required value shows 'Complete required fields in every allocation row'. A malformed wallet or an invalid amount shows 'Fix invalid allocation row values'. A MISMATCH shows 'Allocation total must equal the final issuance amount'. A valid value in the same column re-enables Continue and clears the reason. Continue is enabled only when every row is complete and valid and the total equals the Final Issuance Amount.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a required value is missing in any row
**WHEN** the step is viewed
**THEN** Continue is disabled
**AND** 'Complete required fields in every allocation row' is shown beside it.

_Scenario 2_
**GIVEN** a wallet is malformed or an amount is invalid
**WHEN** the step is viewed
**THEN** Continue is disabled
**AND** 'Fix invalid allocation row values' is shown beside it.

_Scenario 3_
**GIVEN** all rows are valid and the allocation total differs from the Final Issuance Amount
**WHEN** the step is viewed
**THEN** Continue is disabled
**AND** 'Allocation total must equal the final issuance amount' is shown beside it.

_Scenario 4_
**GIVEN** Continue is blocked by a malformed wallet
**WHEN** the user enters a valid wallet in the same column
**THEN** the reason clears
**AND** Continue is enabled if nothing else blocks it.

_Scenario 5_
**GIVEN** every row is complete and valid and the total equals the Final Issuance Amount
**WHEN** the step is viewed
**THEN** Continue is enabled
**AND** no reason is shown.

_Scenario 6_
**GIVEN** a request to continue with blocked rows or a MISMATCH reaches the server
**WHEN** it is processed
**THEN** it is rejected and the step is not completed.

**Validations**

- Reasons are exact (CC-3).
- The block follows CC-6.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Several problems at once | The reasons for the missing value and the invalid value take precedence over the MISMATCH reason; each shows until fixed. |
| No rows at all | Continue is disabled; the allocation total is 0 and the MISMATCH reason applies. |

**Out of Scope**

The deploy-time reconciliation gate (M2-F13); the rows and messages (stories 2 and 3); Back and Load Test Data (M2-F08).

**Assumptions**

- When more than one reason applies, one reason is shown at a time in the order missing, invalid, mismatch.

**References & Dependencies**

CC-1 to CC-3, CC-6, CC-7. PRD M2-F09 SF04, FR-285, FR-286, BR-124 as amended, AC05 (TS-095). Depends on stories 1 to 3.

**Traceability:** SF M2-F09-SF04; FR FR-284, FR-285, FR-286; AC M2-F09-AC05; BR BR-124; Lake rules BR-418, VAL-146, ST-65, ST-66.

## Story 5: Persist the rows with the allocation record

**User Story**

As a Deal User, I want my rows saved as I edit them, so that I do not lose them.

**Context**

The rows and the Final Issuance Amount are persisted with the allocation record by the same automatic draft save as the other steps. Leaving the step and returning, or reloading, shows the saved values. If saving fails, the user stays on the step and the error message from the response is shown in a toaster. The draft handling for a file upload belongs to M2-F10.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** rows and a Final Issuance Amount are entered
**WHEN** the user moves between fields
**THEN** the values are saved with the allocation record.

_Scenario 2_
**GIVEN** rows were saved
**WHEN** the user navigates away and returns, or reloads
**THEN** the Final Issuance Amount and every row are shown as saved
**AND** Reconciliation and Continue are evaluated again.

_Scenario 3_
**GIVEN** saving fails
**WHEN** the failure is returned
**THEN** the user stays on the step
**AND** the error message from the response is shown in a toaster.

_Scenario 4_
**GIVEN** a row is removed
**WHEN** the change is saved
**THEN** the removed row is gone after a reload.

**Validations**

- Rows are stored with the allocation record (CC-2).
- Row values are rendered as plain text.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The browser is closed mid-entry | The values saved before closing are present on reopening. |
| A saved row holds script-like text | It is shown as plain text and nothing runs. |

**Out of Scope**

Draft handling for a file upload and versioned uploads (M2-F10); the record fields (M2-F08).

**Assumptions**

- The save uses the draft mechanism of M1-F12.

**References & Dependencies**

CC-1, CC-2, CC-6, CC-7. PRD M2-F09 Data note (rows persisted with the allocation record). Depends on stories 1 to 3 and on M1-F12 (auto-save).

**Traceability:** Lake rules BR-420, BR-421, BR-430.
