---
id: SPEC-m3-f01-review-step
companions:
  - ../../context/features/m3-f01-review-step.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m3-f01-review-step
refs: [M3-F01-SF01, M3-F01-SF02, M3-F01-SF03]
covers: [FR-400, FR-402, FR-403, FR-404]
acceptance: [M3-F01-AC01, M3-F01-AC02, M3-F01-AC03, M3-F01-AC04]
planner_rules: [BR-200]
epic: FIBB-99223
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99223
order: 31
depends_on_specs:
  - spec-m1-f12-workflow-navigation-header-and-draft-resume
  - spec-m2-f11-cross-step-journey-integrity
rules_touched: [BR-310, BR-311, BR-312, BR-313, BR-314, BR-315, BR-316, ST-27, ST-28]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M3-F01 Review step

## Why

A mandate to meet. Before the deal is authorised and signed, the Deal User must see everything that was captured in one place and catch mistakes while they can still be corrected. The Review step is that single read-only view. It changes nothing and sends the user back to the step that owns a value when it needs fixing. M3 is derived from non-workbook sources (D-009, D-013, D-004), with the product owner's screenshots and answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The user knows at a glance where the deal stands.
  - **success:** The Review opens as Step 7 of 13 in Phase 2 (Review and Authorization), after Obligations, with the title 'Review' and the subtitle 'Human-in-the-loop review of all entered details before sign-off.' Five summary tiles equal the stored deal state: 'Obligations open' (obligations neither resolved nor overridden), 'Stakeholders complete' (Yes when all seven cards are complete, otherwise No), 'DLT mode' (from the Termsheet DLT section), 'Wallets captured' (n / 7) and 'Overrides logged' (the count of overrides) (AC04).

- **CAP-2**
  - **intent:** The terms the deal will carry can be checked in one place.
  - **success:** The 'Final Review of Terms' section shows read-only values that equal the stored Termsheet and Jurisdictional values, grouped as Instrument, Economics, Dates and Legal / Distribution (AC01).

- **CAP-3**
  - **intent:** The people, wallets and DLT details can be checked.
  - **success:** The 'Review of Stakeholders' section shows the seven stored roles with Stakeholder Name, Stakeholder LEI and Wallet Address. The 'DLT / Wallet Review' section shows the DLT fields. Neither shows a contract address, public key or DTI field (AC01).

- **CAP-4**
  - **intent:** The reasons behind overrides are visible before sign-off.
  - **success:** The 'Override Commentary Register' lists each override recorded for the deal with the obligation, the commentary, and who overrode it and when. When there are none it shows an empty state (AC04).

- **CAP-5**
  - **intent:** A mistake is fixed where it was made, and the review itself never changes data.
  - **success:** Each section has an 'Edit' link that opens the originating step with its data intact. Review never changes data. Once the deal is signed off the Edit links are disabled. Back returns to Obligations, and Continue goes to the Smart Contract Code Preview and marks the step 'Complete' (AC03).

## Constraints

- Review never changes data, and changes are made only in the originating step (BR-200). It always shows the current stored values. Authenticated user only, deny-by-default (SCO-FR-19). One Deal User, no roles (D-003).
- Section titles, descriptions, tile labels and link and button labels from the product owner's screenshots are asserted verbatim: 'Final Review of Terms', 'Review of Stakeholders', 'DLT / Wallet Review', 'Override Commentary Register', 'Obligations open', 'Stakeholders complete', 'DLT mode', 'Wallets captured', 'Overrides logged', 'Edit', 'Back' and 'Continue'. The sample data in the screenshots, the tooltip on Wallet Address and the empty-state wording are not asserted.
- Product owner answers that settle the PRD: Obligations is Step 6 and Review is Step 7 (CR-R1 adopted over BR-038 and D-004); the Blocking checks, Warnings and Allocation Blocking Issue cards are replaced by the five tiles; the Review has no Transfer Controls section and no Allocation section, overriding FR-400, FR-401 and AC02; the Smart Contract Address, Smart contract Public key and DTI fields are removed from Review because they are covered after code deployment; the only link label is 'Edit'.

## Non-goals

- Editing in place, the Obligations and override actions (M3-F02), sign-off (M3-F04) and the Code Preview (M3-F05).
- A Transfer Controls section, an Allocation section, the contract address, public key and DTI fields, and the Blocking checks, Warnings and Allocation Blocking Issue cards.

## Success signal

- AC01 to AC04 pass on the dev environment: a tester opens Review for the reference deal and sees the five tiles, the terms, stakeholders and DLT sections matching the stored values, the override register, Edit links that open the owning step with data intact and are disabled after sign-off, and Back and Continue moving to Obligations and the Code Preview. No baseline or target measure is stated.

## Assumptions

- Obligations and overrides are recorded by M3-F02. Until that spec exists the tiles and the register read those records.
- The Figma design could not be opened, and the product owner's screenshots are the reference for layout and labels.

## Open Questions

- Business impact and success measure for the Review step: TBD, deferred by the owner (D-037).
