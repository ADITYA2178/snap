---
id: SPEC-m2-f08-allocation-record-and-system-generated-fields
companions:
  - ../../context/features/m2-f08-allocation-record-system-generated-fields.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m2-f08-allocation-record-system-generated-fields
refs: [M2-F08-SF01, M2-F08-SF02, M2-F08-SF03, M2-F08-SF04]
covers: [FR-272, FR-273, FR-274, FR-275, FR-276, FR-277]
acceptance: [M2-F08-AC01, M2-F08-AC02, M2-F08-AC03, M2-F08-AC04, M2-F08-AC05, M2-F08-AC06]
planner_rules: [BR-120, BR-121]
epic: FIBB-99208
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99208
order: 22
depends_on_specs:
  - spec-m1-f03-termsheet-workspace-and-gating
  - spec-m2-f07-transfer-notes-compliance-controls-and-step-completion
rules_touched: [BR-188, BR-189, BR-190, BR-191, VAL-6, VAL-7, VAL-8, VAL-9]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M2-F08 Allocation record and system-generated fields

## Why

A mandate to meet. The Allocation & Issuance Preparation step needs an allocation record whose identity and provenance cannot be tampered with, because the later review and the on-chain registration rely on it. The step therefore opens with a system-generated, non-editable record and an action bar, and a Load Test Data button lets the demo and the test teams fill the step quickly with synthetic data. M2 is baselined from the finalized M2 workbook (D-006, D-007, D-014), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The Deal User opens the allocation step and sees its frame and the three actions.
  - **success:** The step shows the title 'Allocation & Issuance Preparation', the description 'Capture final issuance inputs and investor allocations for review and downstream readiness checks.', and four sections: Allocation record, Issuance inputs, Reconciliation and Allocation File Upload. The action bar has Back, Load Test Data and Continue. Back returns to Transfer Controls with its values kept (AC01).

- **CAP-2**
  - **intent:** The allocation record has a reliable identity that nobody can edit.
  - **success:** Deal ID, Tranche ID, Correlation ID and Allocation ID are system-generated in an incremental format, non-empty and disabled under Allocation record. Change attempts are refused with the value unchanged, and the server rejects tampered values. The record is created the first time the user continues from Transfer Controls into the step and is kept, so reopening shows the same values (AC02).

- **CAP-3**
  - **intent:** The record shows its version and source without letting the user change them.
  - **success:** Allocation Version is system-generated and incremental, starting at 1, non-empty and disabled, and refuses edits. No validation message is ever shown against it. Allocation Source shows IssueBook, the only source in this release, non-empty and disabled, and refuses edits (AC03, AC04).

- **CAP-4**
  - **intent:** The record carries a trustworthy time and the deal's dates without manual entry.
  - **success:** Allocation Date & Time holds a system-generated ISO 8601 timestamp in UTC shown as YYYY-MM-DDThh:mm, matching the system date and time of record creation within 60 seconds. It is disabled, with no back- or forward-dating. Pricing Date and Trade Date equal the Termsheet Trade Date, and Settlement Date equals the Termsheet Settlement Date, all in YYYY-MM-DD, disabled with change refused (AC05, AC06).

- **CAP-5**
  - **intent:** A demo or test user can fill the step with realistic synthetic data in one action.
  - **success:** Load Test Data, shown only in non-production environments, makes one API call that fills the editable form fields of the step, the Issuance inputs and the allocation rows, with the synthetic demo deal data from the server. The user can edit the filled values afterwards. The system-generated record fields are not touched, and the reconciliation then evaluates the values normally.

## Constraints

- System-generated allocation record fields are never user-editable, and the server rejects tampered values (PRD BR-120, Scope D-04). IssueBook is the only Allocation Source in this release, and no other source is offered (BR-121, D-024).
- Strings are exact and tests assert them verbatim: the title, the description, the four section names, 'IssueBook', and the button labels 'Back', 'Load Test Data' and 'Continue'.
- The identifiers are incremental system-generated values like the Termsheet identifiers (M1-F04), and Correlation Id follows the workbook (D-011). Allocation Version is incremental from 1, and its later increments on a new allocation file version belong to M2-F10.
- Dates: Allocation Date & Time is ISO 8601 in UTC shown as YYYY-MM-DDThh:mm, and the Pricing, Trade and Settlement dates are YYYY-MM-DD. They carry the Termsheet values and do not use today's date (product owner answer replacing PRD FR-277). Pricing Date is the same as Trade Date (PRD pending request reflected in the workbook, D-033).
- Load Test Data is available only in non-production environments, where only synthetic data is allowed (PRD BR-042, S-01), and the server rejects the call in production. If the call fails, the user stays on the step and the error message from the response is shown in a toaster. One Deal User, no roles (BR-100).
- Product owner answers that settle the PRD: the action bar of Back, Load Test Data and Continue replaces Back: Transfer Controls, Save Draft and Next; the Allocation Version rule; the ISO 8601 UTC timestamp; the dates from the Termsheet; the record created on first continue into the step.

## Non-goals

- Allocation rows, validation, reconciliation and the Continue gating: M2-F09. File upload, draft persistence and Allocation Version increments: M2-F10.
- The Save Draft and Next buttons, the Blocking Issues card, the Warning card and the Settlement Venue option (removed per Discussions V2).
- Other allocation sources, on-chain registration (M2-F15), and Load Test Data on other steps.

## Success signal

- AC01..AC06 pass on the dev environment (TS-084..089), adjusted for the action bar and the dates: a tester opens the step and sees the frame and the three buttons, finds the identifiers, version, source, timestamp and dates generated and disabled with edits refused, finds the same record on reopening, presses Load Test Data and sees the editable fields filled with synthetic data while the record fields are unchanged, and finds a direct server call with tampered values rejected. No baseline or target measure is stated.

## Assumptions

- Load Test Data shows only in non-production environments, and Continue is enabled only when the rows are valid and reconcile (M2-F09), because the recommended answers were taken.
- Allocation Version is 1 for the first record of a deal; the PRD gives no value.

## Open Questions

- Business impact and success measure for the allocation record: TBD, deferred by the owner (D-037).
