---
id: SPEC-m1-f03-termsheet-workspace-and-gating
companions:
  - ../../context/features/m1-f03-termsheet-workspace-auto-generated-values-step.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m1-f03-termsheet-workspace-auto-generated-values-step
refs: [M1-F03-SF01, M1-F03-SF02, M1-F03-SF03, M1-F03-SF04, M1-F03-SF05, M1-F03-SF06]
covers: [FR-014, FR-015, FR-016, FR-017, FR-018, FR-019, FR-020, FR-021]
acceptance: [M1-F03-AC01, M1-F03-AC02, M1-F03-AC03, M1-F03-AC04, M1-F03-AC05, M1-F03-AC06]
planner_rules: [BR-008, BR-009, BR-010, BR-011]
epic: FIBB-99166
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99166
order: 3
depends_on_specs:
  - spec-m1-f02-open-and-create-deal
rules_touched: [BR-160, BR-305, BR-306, BR-307, BR-308, BR-309, VAL-78, VAL-79, VAL-80, VAL-81, ST-24, ST-25, ST-26]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M1-F03 Termsheet workspace, auto-generated values and step gating

## Why

A mandate to meet. Step 1 of the 13-step workflow is the Termsheet, where the Deal User captures the terms of a single tranche. The system must generate the identifiers and dates itself, and must stop the user from advancing to the Jurisdictional Profile with invalid data. The field-level rules live in M1-F04..F08; this spec is the workspace and the gate around them. M1 is baselined from the finalized M1 workbook (D-006).

## Capabilities

- **CAP-1**
  - **intent:** The Deal User can work on a structured single-tranche Termsheet screen to capture terms.
  - **success:** A new draft opens on the Termsheet showing the single-tranche prototype banner, the '* Mandatory fields' legend, six sections (Identifiers, Instrument & issuer, Economics, Dates, Legal & distribution, DLT / Tokenised Issuance) with their documented fields, an asterisk on every mandatory field, a header with Issuer, Governing Law and Update, and the actions Load Test Data and Continue, with no Save Draft action (AC01).

- **CAP-2**
  - **intent:** The Deal User does not have to enter identifiers and dates, because the system generates them.
  - **success:** Deal ID and Tranche ID hold system-generated read-only values. Trade Date and Settlement Date both hold the current date at draft creation in `YYYY-MM-DD`, Settlement Date equals Trade Date, both are read-only (typing leaves the current date), raise no 'Required' error, do not count toward Blocking errors, and are retained on return via the workflow rail. Maturity Date is empty and editable (AC01, AC03).

- **CAP-3**
  - **intent:** The Deal User cannot advance with invalid data and does not lose what was entered.
  - **success:** While mandatory fields are empty, Continue is disabled and Blocking errors is above 0; pressing Continue keeps the user on the step and the Jurisdictional Profile step is not displayed; values entered are retained when moving between sections (AC02).

- **CAP-4**
  - **intent:** The Deal User sees a derived instrument name built from the terms entered.
  - **success:** The read-only Derived instrument name shows '-' until Issuer Name, Fixed Coupon Rate and Maturity Date are all present, then is composed from the three and recomposes immediately when any of them changes (AC04).

- **CAP-5**
  - **intent:** The Deal User can load a reference deal to demonstrate the flow quickly.
  - **success:** Load Test Data, fed by the backend through an API, populates every mandatory field from the reference deal, giving Blocking errors 0 and Continue enabled (AC05). If the API call fails, the error message from the response is shown in a toaster. Load Test Data is disabled on a SIGNED deal.

- **CAP-6**
  - **intent:** The Deal User can complete step 1 once the terms are valid.
  - **success:** With a valid deal, Continue completes the step and advances, with data retained on return. With an invalid reference deal, blocking errors show on screen, the Blocking errors counter reflects them and Continue is disabled (AC06).

## Constraints

- One Deal User, no roles (D-003); synthetic test data only (S-01). Validation of every field runs on the server; client-side validators are only a convenience (Scope D-04).
- Continue is enabled only when Blocking errors is 0 (PRD BR-010). A draft is persisted through Continue; the Termsheet has no Save Draft action (PRD BR-011), and the save and resume mechanism belongs to M1-F12.
- Deal ID and Tranche ID are system-generated and read-only. Trade Date is the current date at draft creation and Settlement Date equals it (PRD BR-009); the Trade Date rule stays as the PRD states it (confirmed by the product owner).
- Load Test Data values come from the backend API and are never embedded in the client. A failed call shows the response's error message in a toaster and changes no field.
- A deal with Status SIGNED opens with every Termsheet field non-editable (from M1-F02), so Load Test Data is disabled for it.
- Where the workbook, the UI deck and the older QA pack differ, the workbook wins; garbled or truncated source, such as the reference deal's Maturity Date wording and the Blocking errors counter wording, is built as written (D-005..D-007).

## Non-goals

- Field validation rules and vocabulary (identifiers, economics, maturity and enumerations, DLT section): M1-F04..F08.
- The BDT validation and normalization panel: M1-F08.
- Save Draft, save and resume, and workflow rail navigation: M1-F12.
- Multiple tranches: single tranche only.
- The Jurisdictional Profile step itself: M1-F09.
- Opening and creating a draft: M1-F02.

## Success signal

- Scenarios TS-042..045, TS-081..084 and TS-107..112 pass on the dev environment: a tester creates a draft, sees generated identifiers and dates, cannot advance while mandatory fields are empty, loads the reference deal and advances with data retained. No baseline or target measure is stated.

## Assumptions

- The format of the Derived instrument name is not specified in the workbook; it is built as written (D-006) and left to the build.
- The current date for Trade Date and Settlement Date is the server date; the timezone is not specified in the PRD.

## Open Questions

- Business impact and success measure for the Termsheet workspace: TBD, deferred by the owner (D-037).
