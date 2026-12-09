# M2-F10 Allocation file upload and draft persistence — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M2-F10 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99208](https://teamipreo.atlassian.net/jira/browse/FIBB-99208)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint behind the Allocation step applies a deny-by-default authorization check, so an unauthorized call returns no deal data and changes nothing. (SPEC constraint; PRD BR-100, D-003.)
- **CC-2** File type and content validation run on the server; client checks are a convenience. The server extracts the data and does not store the file; only the extracted rows and the Allocation Version are kept. If saving fails, the user stays on the step and the error message from the response is shown in a toaster. (SPEC constraint; PRD Scope D-04.)
- **CC-3** Only .csv and .xlsx are accepted, and the one import mode is 'Replace existing rows', shown as a disabled field. There is no append mode. (SPEC constraint; PRD BR-125, D-027.)
- **CC-4** The template is the first sheet of the file, or the CSV, with a header row of Investor ID, Investor Name, Allocation Amount, Investor Wallet Address and Investor LEI in that order. Investor LEI values may be empty. A file with no data rows is rejected. There is no template download in this release. (SPEC constraint; user answers.)
- **CC-5** A rejected file is rejected as a whole and changes nothing: the existing rows, the Final Issuance Amount and Allocation Version stay as they were. The user sees a toaster with the response's error message and an error list under the upload control naming the row number, the column and the M2-F09 validation message, with one entry for a template problem. The wording of toasts and any size limit are not asserted. (SPEC constraint; PRD D-007.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: an upload extracts the data and replaces all rows, the file is not saved, each successful upload increases Allocation Version by 1, a whole-file rejection, and automatic save instead of Save Draft. The step frame and Load Test Data belong to M2-F08, the row rules to M2-F09, and the confirm-final action to M2-F15. (SPEC constraint.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: File selection control and import mode

**User Story**

As a Deal User, I want to choose a CSV or XLSX allocation file, so that I can prepare allocations from a file.

**Context**

The Allocation File Upload section shows Choose File with 'No file chosen' and accepts only .csv and .xlsx files. Import mode is shown as a disabled field reading 'Replace existing rows'. Selecting a file shows its name beside Choose File and confirms by toast. The toast wording is not asserted. The upload itself is described in stories 2 to 4.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Allocation step is open
**WHEN** the Allocation File Upload section is viewed
**THEN** Choose File is shown with 'No file chosen'
**AND** Import mode is shown as a disabled field reading 'Replace existing rows'.

_Scenario 2_
**GIVEN** the file chooser opens
**WHEN** the files offered are checked
**THEN** only .csv and .xlsx files are accepted.

_Scenario 3_
**GIVEN** a .csv or .xlsx file is selected
**WHEN** the selection is made
**THEN** the file name is shown beside Choose File
**AND** a toast confirms the selection.

_Scenario 4_
**GIVEN** a file of another type is selected
**WHEN** the selection is made
**THEN** the file is not accepted
**AND** the existing rows are unchanged.

**Validations**

- Only .csv and .xlsx are accepted (CC-3).
- Import mode cannot be changed.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The user opens the chooser and cancels | 'No file chosen' or the last accepted name stays shown. |
| The same file is chosen twice | It is processed each time (story 2). |

**Out of Scope**

The upload and replace (story 2); the rejections (stories 3 and 4); the step frame (M2-F08).

**Assumptions**

- The file name shown is that of the last accepted upload.

**References & Dependencies**

CC-1 to CC-3, CC-6, CC-7. PRD M2-F10 SF01, FR-287, FR-288, FR-289, BR-125, AC01 (TS-094). Depends on M2-F08 (the step).

**Traceability:** SF M2-F10-SF01; FR FR-287, FR-288, FR-289; AC M2-F10-AC01; BR BR-125; Lake rules BR-278, BR-279, VAL-64.

## Story 2: A valid upload replaces all rows and creates a new version

**User Story**

As a Deal User, I want a valid file to replace my allocation rows, so that I do not type them.

**Context**

When the user selects a valid file, the server extracts its data, and all existing rows are replaced by the file's rows. The file itself is not saved. A new allocation version is created and Allocation Version increases by 1. The rows then show as in M2-F09, and Reconciliation is evaluated against the Final Issuance Amount. The file name is shown beside Choose File.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a valid file that follows the template and passes the row validation
**WHEN** the user selects it
**THEN** the server extracts its data
**AND** all existing rows are replaced by the file's rows
**AND** the file itself is not saved.

_Scenario 2_
**GIVEN** the upload succeeds
**WHEN** the Allocation record is viewed
**THEN** Allocation Version has increased by 1
**AND** the file name is shown beside Choose File.

_Scenario 3_
**GIVEN** the upload succeeds
**WHEN** Reconciliation is viewed
**THEN** it shows MATCH or MISMATCH against the Final Issuance Amount as in M2-F09.

_Scenario 4_
**GIVEN** rows were captured by hand
**WHEN** a valid file is uploaded
**THEN** the hand-captured rows are replaced and not appended.

_Scenario 5_
**GIVEN** a valid file is uploaded and then a second valid file is uploaded
**WHEN** the second upload succeeds
**THEN** the second file's rows replace the first file's rows
**AND** Allocation Version increases by 1 again.

**Validations**

- The replacement is of all existing rows (CC-3).
- The file is not stored (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A file with a single data row | It replaces all rows with that one row. |
| A file with the same rows as the table | The rows are replaced by identical rows and the version still increases. |

**Out of Scope**

The rejections (stories 3 and 4); the confirm-final action (M2-F15); parsing hardening.

**Assumptions**

- The file name is recorded with the allocation version for traceability; the file content is not kept.

**References & Dependencies**

CC-1 to CC-4, CC-6, CC-7. PRD M2-F10 SF01, FR-289 as amended, BR-126, D-027, AC01. Depends on story 1 and on M2-F09 (the rows and their validation).

**Traceability:** SF M2-F10-SF01; FR FR-289; AC M2-F10-AC01; BR BR-126; Lake rules BR-279, BR-280, BR-281, BR-282, ST-12.

## Story 3: Reject a wrong file type, wrong template or empty file

**User Story**

As a Deal User, I want a file that does not follow the template rejected, so that my rows are not replaced by bad data.

**Context**

A file that is not a .csv or .xlsx, that does not follow the template, or that has no data rows is rejected as a whole. Nothing is replaced and Allocation Version is unchanged. The user sees a toaster with the response's error message, and a template problem is one entry in the error list under the upload control. The wording is not asserted.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a file that is not a .csv or .xlsx reaches the server
**WHEN** it is processed
**THEN** it is rejected as a whole
**AND** the existing rows are unchanged
**AND** Allocation Version is unchanged.

_Scenario 2_
**GIVEN** a file has a missing, renamed or reordered header column
**WHEN** the user selects it
**THEN** it is rejected as a whole
**AND** a toaster shows the response's error message
**AND** the error list shows one entry for the template problem.

_Scenario 3_
**GIVEN** a file has a header row and no data rows
**WHEN** the user selects it
**THEN** it is rejected as a whole
**AND** the existing rows are unchanged.

_Scenario 4_
**GIVEN** a file is rejected
**WHEN** the Allocation record is viewed
**THEN** Allocation Version is unchanged
**AND** the file name shown is still that of the last accepted upload.

**Validations**

- Rejection is of the whole file (CC-5).
- The template is as in CC-4.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A file with extra columns after the five template columns | It is rejected as not following the template. |
| An .xlsx with the data on a second sheet | It is rejected, because only the first sheet is read. |

**Out of Scope**

A rejection for failed values (story 4); size limits; safe-parsing hardening.

**Assumptions**

- The wording of the toaster and of the template entry is a build input.

**References & Dependencies**

CC-1 to CC-7. PRD M2-F10 BR-125, AC01 as amended. Depends on story 1.

**Traceability:** SF M2-F10-SF01; FR FR-289; AC M2-F10-AC01; BR BR-125; Lake rules BR-278, BR-283, VAL-64, VAL-65, VAL-66, ST-12.

## Story 4: Reject a file with values that fail the row validation

**User Story**

As a Deal User, I want to know which values in my file are wrong, so that I can correct the file.

**Context**

A file that follows the template but holds any value that fails the M2-F09 row validation is rejected as a whole. Nothing is replaced and Allocation Version is unchanged. The user sees a toaster with the response's error message and an error list under the upload control that names the row number, the column and the M2-F09 message for every failing value. Investor LEI may be empty. A MISMATCH against the Final Issuance Amount is not a rejection.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a file has an empty required value
**WHEN** the user selects it
**THEN** it is rejected as a whole
**AND** the error list shows the row number and the column with 'Required field'.

_Scenario 2_
**GIVEN** a file has a non-numeric amount, an amount of 0 or less, a malformed wallet or a malformed LEI
**WHEN** the user selects it
**THEN** it is rejected as a whole
**AND** each failing value is listed with its row number, its column and its M2-F09 message.

_Scenario 3_
**GIVEN** a file has several failing values
**WHEN** the error list is viewed
**THEN** every failing value is listed.

_Scenario 4_
**GIVEN** a file is rejected
**WHEN** the table is viewed
**THEN** the existing rows and the Final Issuance Amount are unchanged
**AND** Allocation Version is unchanged.

_Scenario 5_
**GIVEN** a file has an empty Investor LEI and all other values are valid
**WHEN** the user selects it
**THEN** it is accepted.

_Scenario 6_
**GIVEN** a valid file whose total differs from the Final Issuance Amount
**WHEN** the user selects it
**THEN** it is accepted
**AND** Reconciliation shows MISMATCH.

**Validations**

- Messages are the M2-F09 messages (CC-5).
- The server applies the same rules as the screen (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The same wrong value in several rows | Each row is listed. |
| The error list is long | It is scrollable or paged; the display is set during the build. |

**Out of Scope**

The rows and their messages on screen (M2-F09); template problems (story 3).

**Assumptions**

- The error list shows every failing value.

**References & Dependencies**

CC-1, CC-2, CC-4 to CC-7. PRD M2-F10 BR-125, AC01 as amended; M2-F09 FR-282..284. Depends on stories 2 and 3 and on M2-F09.

**Traceability:** SF M2-F10-SF01; FR FR-289; AC M2-F10-AC01; BR BR-125; Lake rules BR-283, VAL-67, ST-12.

## Story 5: Automatic save and keeping rows across Back and Continue

**User Story**

As a Deal User, I want my rows and the Final Issuance Amount kept when I leave the step, so that I can resume later.

**Context**

Rows and the Final Issuance Amount are saved automatically, as in the other steps. Pressing Back opens Transfer Controls, and pressing Continue there returns to the Allocation step with the rows and the Final Issuance Amount exactly as before. The Allocation ID and Allocation Source are still the system-generated values. The PRD's Save Draft button is replaced by this automatic save. If saving fails, the user stays on the step and the error message from the response is shown in a toaster.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** rows and a Final Issuance Amount are entered or uploaded
**WHEN** the user moves between fields or steps
**THEN** the values are saved automatically.

_Scenario 2_
**GIVEN** rows and a Final Issuance Amount are present
**WHEN** the user presses Back and then Continue
**THEN** the rows and the Final Issuance Amount are shown exactly as before
**AND** Allocation ID and Allocation Source show the same system-generated values.

_Scenario 3_
**GIVEN** the step is reloaded
**WHEN** the rows are viewed
**THEN** the saved rows and the Final Issuance Amount are shown.

_Scenario 4_
**GIVEN** saving fails
**WHEN** the failure is returned
**THEN** the user stays on the step
**AND** the error message from the response is shown in a toaster.

_Scenario 5_
**GIVEN** the action bar is viewed
**WHEN** its buttons are listed
**THEN** there is no Save Draft button.

**Validations**

- Values are preserved exactly (CC-6).
- The automatic save follows M1-F12.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The user uploads a file and then presses Back | The uploaded rows are kept. |
| The browser is closed after an upload | The uploaded rows are present on reopening. |

**Out of Scope**

The Save Draft button (replaced); the version increase (story 2); the confirm-final action (M2-F15).

**Assumptions**

- The automatic save also covers rows loaded by Load Test Data.

**References & Dependencies**

CC-1, CC-2, CC-6, CC-7. PRD M2-F10 SF02, FR-291, AC02 (TS-096), FR-290 replaced. Depends on M2-F08 and M1-F12 (auto-save).

**Traceability:** SF M2-F10-SF02; FR FR-290, FR-291; AC M2-F10-AC02; Lake rules BR-284, BR-285, ST-13.
