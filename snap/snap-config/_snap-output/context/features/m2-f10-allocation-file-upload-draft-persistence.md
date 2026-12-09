---
type: Feature
title: "Allocation file upload & draft persistence"
slug: m2-f10-allocation-file-upload-draft-persistence
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M2-F10
release: M2
origin: snapct-intake
owner: needs-confirmation
---

# Allocation file upload & draft persistence

## 1. Purpose and scope

The Deal User prepares investor allocations from a CSV or XLSX file. A valid upload replaces all allocation rows. The allocation draft is saved automatically and survives Back and Continue. Module: M2-MOD-04 Allocation & Issuance Preparation. Depends on M2-F08 and M2-F09. Priority: Should.

**In scope**
- Allocation File Upload control (CSV/XLSX), file-name display and toast.
- Import mode as a disabled field reading 'Replace existing rows'.
- Whole-file rejection with an error list under the upload control.
- A new allocation version for each valid upload.
- Automatic draft save in place of Save Draft.
- Row and amount preservation across Back and Continue.
- Removal of the Settlement Venue option under the upload table (pending change request, reflected; D-033).

**Out of scope**
- Toast wording and size limits (not specified; D-007).
- Storing the uploaded file.
- A template download.
- An append import mode.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Choose a file, upload it, read the error list, and go Back and Continue without losing rows. |
| The system | Extracts the data, validates the whole file, replaces the rows, creates the allocation version and saves the draft automatically. |

## 3. Feature journeys

#### UJ-46: Upload an allocation file
scope: feature
feature: m2-f10-allocation-file-upload-draft-persistence

**Actor:** Deal User · **Goal:** Replace the allocation rows with the rows of a CSV or XLSX file.

1. The Deal User opens the Allocation File Upload section. It shows Choose File with 'No file chosen' and Import mode 'Replace existing rows' (disabled).
2. The Deal User chooses a .csv or .xlsx file.
3. The system shows the file name beside Choose File and confirms by toast.
4. The system validates the whole file, replaces all existing rows and increases Allocation Version by 1.

**Alternate paths**
- At step 2: the Deal User uploads a second valid file before the allocation is confirmed final → its rows replace the rows of the first.

**Error paths**
- At step 4: the file fails the template or a row validation → nothing is replaced, a toaster shows the error message, and the error list shows row number, column and message.

```mermaid
flowchart LR
  A[Choose File] --> B[File name and toast] --> C{Whole file valid?}
  C -->|Yes| D[Rows replaced, version +1]
  C -->|No| E[Rejected, error list]
```

#### UJ-47: Keep the draft across Back and Continue
scope: feature
feature: m2-f10-allocation-file-upload-draft-persistence

**Actor:** Deal User · **Goal:** Leave and return to the allocation step without losing data.

1. The Deal User enters rows and the Final Issuance Amount.
2. The system saves them automatically.
3. The Deal User goes Back, then Continue.
4. The system shows the same rows and Final Issuance Amount, with the system-generated Allocation ID and Allocation Source.

**Alternate paths**
- At step 1: the rows came from an upload → the same automatic save applies.

**Error paths**
- At step 2: the automatic save fails → not specified (see Q-98).

```mermaid
flowchart LR
  A[Enter rows and amount] --> B[Automatic save] --> C[Back] --> D[Continue] --> E[Same rows and amount]
```

## 4. Functional requirements

#### FR-599: Choose File control
The Deal User can open the Allocation File Upload control, which shows Choose File with 'No file chosen' and accepts only .csv and .xlsx files. Realizes UJ-46. Planner FR-287 (M2-F10-SF01).

**Consequences (testable):**
- On load the section shows Choose File with 'No file chosen'.
- Only .csv and .xlsx files are accepted.

Rules: BR-278, VAL-64

#### FR-600: Import mode field
The Deal User sees Import mode as a disabled field reading 'Replace existing rows'. Realizes UJ-46. Planner FR-288 (M2-F10-SF01).

**Consequences (testable):**
- The Import mode field is disabled and reads 'Replace existing rows'.
- No append mode exists.

Rules: BR-279

#### FR-601: Valid upload replaces rows
The Deal User can select a valid file, see its name and a toast, and have all existing rows replaced by the rows of the file. Realizes UJ-46. Planner FR-289 (M2-F10-SF01).

**Consequences (testable):**
- The file name shows beside Choose File and a toast confirms the selection.
- All existing rows are replaced by the rows of the file.
- The server extracts the data and does not save the file.
- A new allocation version is created and Allocation Version increases by 1.

Rules: BR-279, BR-280, BR-281, BR-282, VAL-65

**Out of Scope:** Toast wording is not asserted (D-007).

#### FR-602: Whole-file rejection
The Deal User sees a whole-file rejection when the file is not a .csv or .xlsx, does not follow the template, has no data rows, or holds any value that fails the M2-F09 row validation. Realizes UJ-46. Planner FR-289 (M2-F10-SF01).

**Consequences (testable):**
- Nothing is replaced and Allocation Version is unchanged.
- A toaster shows the error message of the response.
- An error list under the upload control names the row number, the column and the M2-F09 message.
- A template problem gives one entry in the error list.
- Existing rows and Final Issuance Amount stay as they were.

Rules: BR-283, VAL-64, VAL-65, VAL-66, VAL-67

#### FR-603: Automatic draft save
The Deal User has rows and the Final Issuance Amount saved automatically when they are entered. Realizes UJ-47. Planner FR-290 (M2-F10-SF02).

**Consequences (testable):**
- Rows and Final Issuance Amount are saved without a Save Draft action.
- The action bar shows Back, Load Test Data and Continue.

Rules: BR-284

#### FR-604: Back preserves the draft
The Deal User can go Back and then Continue and find rows and Final Issuance Amount exactly as entered. Realizes UJ-47. Planner FR-291 (M2-F10-SF02).

**Consequences (testable):**
- Rows and Final Issuance Amount are identical after Back then Continue.
- Allocation ID and Allocation Source are still the system-generated values.

Rules: BR-284, BR-285

## 5. Business rules this feature owns

- BR-278 Only .csv and .xlsx files are accepted for upload (planner BR-125).
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- BR-279 An upload replaces all existing investors. The only import mode is 'Replace existing rows'. There is no append mode (planner BR-125, D-027).
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#102-decision-log-product-owner-answers-2026-12-09
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- BR-280 Re-uploads replace the list until the allocation is confirmed final (planner BR-126).
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- BR-281 The server extracts the data from the uploaded file and does not store the file.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- BR-282 Each valid upload creates a new allocation version, and Allocation Version increases by 1.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- BR-283 A file that fails any check is rejected as a whole. Existing rows, Final Issuance Amount and Allocation Version stay as they were.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- BR-284 Rows and the Final Issuance Amount are saved automatically. The automatic draft save of M1-F12 replaces the Save Draft button, because the action bar is Back, Load Test Data and Continue.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- BR-285 Allocation ID and Allocation Source remain the system-generated values after Back then Continue.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-64 The server accepts only .csv and .xlsx files and rejects any other file type.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- VAL-65 The template is the first sheet of the file, or the CSV. It has a header row of Investor ID, Investor Name, Allocation Amount, Investor Wallet Address and Investor LEI, in that order. Investor LEI values may be empty. There is no template download.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- VAL-66 A file with no data rows is rejected.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- VAL-67 Every value in the file must pass the M2-F09 row validation. The error messages are the M2-F09 messages.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

The server enforces file type and content validation.

## 7. Critical scenarios

- SC-167 When a valid file is uploaded → all existing rows are replaced by the rows of the file, a new allocation version is created and Allocation Version increases by 1.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-168 When a file is selected → its name shows beside Choose File and a toast confirms the selection.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-169 When a second valid file is uploaded before the allocation is confirmed final → the rows of the second file replace the rows of the first.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-170 When the user goes Back and then Continue → rows and Final Issuance Amount are exactly as entered, and Allocation ID and Allocation Source are the system-generated values.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-12 Allocation: version N → N+1 when a valid file is uploaded. A rejected file leaves the version unchanged.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- ST-13 Allocation draft: rows and Final Issuance Amount unsaved → saved automatically when they are entered.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> VersionN
  VersionN --> VersionN1: valid upload
  VersionN --> VersionN: rejected file
```

## 9. Exceptions and error handling

- SC-171 When the file does not follow the template → the whole file is rejected, a toaster shows the response error message, and the error list shows one entry for the template problem.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-172 When the file is not a .csv or .xlsx → the whole file is rejected with the error toaster and error list; nothing is replaced.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-173 When any value fails the M2-F09 row validation → the whole file is rejected; the error list under the upload control names the row number, the column and the M2-F09 message for each failure.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-174 When the file has no data rows → the whole file is rejected; existing rows, Final Issuance Amount and Allocation Version are unchanged.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

- A toast confirms file selection (wording not specified; Q-94).
- A toaster shows the response error message when a file is rejected.
- Integration: the row validation and messages of M2-F09 are reused.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M2-F08 (allocation record and system-generated fields) and M2-F09 (row validation and messages).
- The automatic draft save of M1-F12 is reused.
- M2-F15 (on-chain registration) depends on this feature.
- Acceptance criteria M2-F10-AC01 and M2-F10-AC02 (source AC-ALLOC-11 and AC-ALLOC-13) are covered by FR-599 to FR-604.

**Open questions**
- Q-94 [NEEDS HUMAN INPUT] Toast wording and file size limits are not specified. What are they?
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF01

- Q-95 [NEEDS HUMAN INPUT] Safe parsing, size and type limits and formula-injection neutralisation (Scope S-08, malformed-file pack T5) are candidate enhancements (D-025) and not baselined in M2. Which release builds them?
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF01

- Q-96 [NEEDS HUMAN INPUT] The confirm-final action that ends re-uploads is not defined in the workbook (BR-126). Where is it defined? See M2-F15.
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF01


- Q-98 [NEEDS HUMAN INPUT] The automatic draft save has no stated trigger, timing or failure behaviour. What are they?
  feature: m2-f10-allocation-file-upload-draft-persistence
  source: plan:02-master-prd/Master_PRD.md#M2-F10-SF02


**Decisions**
- None recorded.
- Resolved Q-97: The Import mode is a disabled field reading 'Replace existing rows', an upload replaces all existing rows, and rows and the Final Issuance Amount are saved by the automatic draft save instead of a Save Draft button (product owner, via spec-m2-f10-allocation-file-upload-and-draft-persistence).
  feature: m2-f10-allocation-file-upload-draft-persistence

## Retired

None.
