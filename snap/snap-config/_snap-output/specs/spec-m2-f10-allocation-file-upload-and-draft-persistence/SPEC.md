---
id: SPEC-m2-f10-allocation-file-upload-and-draft-persistence
companions:
  - ../../context/features/m2-f10-allocation-file-upload-draft-persistence.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m2-f10-allocation-file-upload-draft-persistence
refs: [M2-F10-SF01, M2-F10-SF02]
covers: [FR-287, FR-288, FR-289, FR-290, FR-291]
acceptance: [M2-F10-AC01, M2-F10-AC02]
planner_rules: [BR-125, BR-126]
epic: FIBB-99208
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99208
order: 24
depends_on_specs:
  - spec-m2-f08-allocation-record-and-system-generated-fields
  - spec-m2-f09-allocation-rows-validation-and-reconciliation
rules_touched: [BR-278, BR-279, BR-280, BR-281, BR-282, BR-283, BR-284, BR-285, VAL-64, VAL-65, VAL-66, VAL-67, ST-12, ST-13]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M2-F10 Allocation file upload and draft persistence

## Why

A mandate to meet. A syndicate holds its allocations in a file, and typing hundreds of rows by hand invites mistakes. The Deal User needs to load the allocations from a CSV or XLSX file and to leave and resume the allocation without losing rows. M2 is baselined from the finalized M2 workbook (D-006, D-007, D-014), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The Deal User chooses an allocation file of the right type.
  - **success:** Allocation File Upload shows Choose File with 'No file chosen' and accepts only .csv and .xlsx. Import mode is a disabled field reading 'Replace existing rows'. Selecting a file shows its name beside Choose File and confirms by toast (AC01).

- **CAP-2**
  - **intent:** A good file replaces the allocation rows in one step, and the change is versioned.
  - **success:** A valid upload replaces all existing rows with the rows of the file. The server extracts the data, and the file itself is not saved. A new allocation version is created and Allocation Version increases by 1. The rows then show as in M2-F09 with Reconciliation evaluated (AC01).

- **CAP-3**
  - **intent:** A bad file never changes the allocation, and the user is told what to fix.
  - **success:** A file that does not follow the template, has no data rows, is not a .csv or .xlsx, or holds any value that fails the M2-F09 row validation is rejected as a whole. Nothing is replaced and Allocation Version is unchanged. The user sees a toaster with the response's error message and an error list under the upload control that names the row number, the column and the M2-F09 message, with one entry for a template problem (AC01).

- **CAP-4**
  - **intent:** The Deal User can leave the step and come back without losing rows.
  - **success:** Rows and the Final Issuance Amount are saved automatically. Back followed by Continue preserves them exactly, and Allocation ID and Allocation Source are still the system-generated values (AC02).

## Constraints

- Only .csv and .xlsx are accepted, and the one import mode is 'Replace existing rows', with no append mode (PRD BR-125, D-027). An upload replaces all existing investors, and re-uploads replace the list until the allocation is confirmed final. That confirm-final action is not defined here (BR-126, D-007, M2-F15).
- The server extracts the data and does not store the file. Only the extracted rows and the Allocation Version are kept. The template is the first sheet of the file, or the CSV, with a header row of Investor ID, Investor Name, Allocation Amount, Investor Wallet Address and Investor LEI in that order. Investor LEI values may be empty, a file with no data rows is rejected, and there is no template download in this release.
- A rejected file changes nothing: the existing rows, the Final Issuance Amount and Allocation Version stay as they were. The error list reuses the M2-F09 messages. Size limits and the wording of the toasts are not specified and are not asserted (D-007). Safe parsing and formula-injection neutralisation are candidate enhancements (D-025, Scope S-08).
- The PRD's Save Draft button is replaced by the automatic draft save of M1-F12, because the action bar is Back, Load Test Data and Continue (M2-F08). The server enforces file type and content validation, and client checks are a convenience (Scope D-04). If saving fails, the user stays on the step and the error message from the response is shown in a toaster. One Deal User, no roles (BR-100). Synthetic data only (S-01).
- Product owner answers that settle the PRD: an upload extracts the data and replaces all rows, the file is not saved, each upload bumps the version, a whole-file rejection on a template problem or any failed value, and the disabled Import mode field.

## Non-goals

- The step frame, identifiers and Load Test Data: M2-F08. The rows table and the row validation: M2-F09.
- The confirm-final action and on-chain registration: M2-F15.
- Safe-parsing hardening and formula-injection neutralisation (D-025), size limits, a template download, an append mode, saving the uploaded file, and the Save Draft button.

## Success signal

- AC01 and AC02 pass on the dev environment (TS-094, TS-096), adjusted for the replace-all upload and the automatic save: a tester chooses a valid file and sees the file name, the rows replaced, Allocation Version up by 1 and Reconciliation evaluated, chooses files with a wrong type, a wrong template, no data rows and a bad value and sees each rejected with the toaster and the error list with the rows and the version unchanged, and finds the rows and the Final Issuance Amount preserved after Back and Continue. No baseline or target measure is stated.

## Assumptions

- The file name is shown beside Choose File after a selection and recorded with the allocation version for traceability, and the file content is not kept.
- A rejected upload does not change the file name shown, which stays that of the last accepted upload.

## Open Questions

- Business impact and success measure for the allocation file upload: TBD, deferred by the owner (D-037).
