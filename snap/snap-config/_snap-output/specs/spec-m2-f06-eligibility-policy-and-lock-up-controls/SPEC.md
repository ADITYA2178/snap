---
id: SPEC-m2-f06-eligibility-policy-and-lock-up-controls
companions:
  - ../../context/features/m2-f06-eligibility-policy-lock-up-controls.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m2-f06-eligibility-policy-lock-up-controls
refs: [M2-F06-SF01, M2-F06-SF02, M2-F06-SF03]
covers: [FR-260, FR-261, FR-262, FR-263, FR-264]
acceptance: [M2-F06-AC01, M2-F06-AC02, M2-F06-AC03, M2-F06-AC04]
planner_rules: [BR-115, BR-116]
epic: FIBB-99202
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99202
order: 20
depends_on_specs:
  - spec-m2-f05-uniqueness-wallet-counter-and-step-progression
rules_touched: [BR-165, BR-230, BR-231, BR-232, VAL-31, VAL-32, VAL-33]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M2-F06 Eligibility policy and lock-up controls

## Why

A mandate to meet. The deal settles as an atomic Delivery-versus-Payment transaction, so the Deal User must not be able to set an eligibility policy or a lock-up that atomic settlement does not support. The Transfer Controls step therefore shows fixed, non-editable settings. M2 is baselined from the finalized M2 workbook (D-006, D-007), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The Deal User knows which deal the step belongs to.
  - **success:** On reaching Transfer Controls, whether by continuing or by reopening a saved deal from the Deal Calendar and opening the step, the deal header shows the issuer, the governing law and today's date (YYYY-MM-DD) against Updated, as recorded on the Termsheet (AC01).

- **CAP-2**
  - **intent:** The Deal User sees the one supported eligibility policy and cannot change it.
  - **success:** Eligibility Policy is pre-selected with its only value, Professional Only, and is disabled. An attempt to change or clear it leaves it Professional Only and raises no validation error. The server rejects any other value (AC02).

- **CAP-3**
  - **intent:** The Deal User sees that there is no lock-up and why.
  - **success:** Lock-up Days shows 0 and is disabled, and a read-only Settlement date equal to the Termsheet Trade Date is shown beside it. A whole number, a cleared value or letters are each refused: the field stays 0, no validation error is raised and Continue stays enabled. The info tooltip 'As this is an atomic transaction, lock-up days are locked to the default of 0.' shows on hover or keyboard focus and hides when the pointer or the focus leaves. The server rejects any non-zero Lock-up Days. The fixed values are stored with the deal when the user first continues into the step (AC03, AC04).

## Constraints

- Eligibility Policy has the single value Professional Only and cannot be edited (PRD BR-115). Lock-up Days is fixed at 0 because the deal settles as an atomic transaction, and the trade date equals the settlement date. Lock-up is configuration only, with no on-chain enforcement (BR-116, D-026).
- The server rejects tampered values: an Eligibility Policy other than Professional Only and a Lock-up Days other than 0 are rejected and nothing is stored (PRD Definition of Done, Scope D-04). If saving or loading the step fails, the user stays on the step and the error message from the response is shown in a toaster. One Deal User, no roles (BR-100).
- Strings are exact and tests assert them verbatim: 'Professional Only' and the tooltip text. Updated shows today's date even on reopening (workbook observation, TS-072), in YYYY-MM-DD.
- Product owner answers that settle the PRD: a read-only Settlement date beside Lock-up Days, the tooltip also on keyboard focus, and the fixed values stored when the user first continues into the step.

## Non-goals

- The transfer notes, the compliance switches and the step completion: M2-F07.
- The removed Transfer Model field and the KYC/AML check boxes, and stored KYC/AML flags (V2, D-026).
- On-chain enforcement of lock-up, and any other eligibility policy.
- The rail, and Back and Continue: M1-F12.

## Success signal

- AC01..AC04 pass on the dev environment (TS-071..076): a tester opens Transfer Controls by continuing and by reopening a saved deal and sees the header with today's date, sees Professional Only and Lock-up Days 0 disabled with the Settlement date, finds every edit attempt refused with no error and Continue enabled, sees the tooltip on hover and on focus, and finds a direct server call with other values rejected. No baseline or target measure is stated.

## Assumptions

- The label and exact placement of the read-only Settlement date are set during the build; its value equals the Termsheet Trade Date.
- The step has Continue enabled when it loads, since the fixed fields raise no error. The notes and compliance gating belong to M2-F07.

## Open Questions

- Business impact and success measure for the transfer controls: TBD, deferred by the owner (D-037).
