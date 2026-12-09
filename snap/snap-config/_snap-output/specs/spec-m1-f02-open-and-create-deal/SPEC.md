---
id: SPEC-m1-f02-open-and-create-deal
companions:
  - ../../context/features/m1-f02-open-existing-deal-create-new-deal.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m1-f02-open-existing-deal-create-new-deal
refs: [M1-F02-SF01, M1-F02-SF02, M1-F02-SF03]
covers: [FR-011, FR-012, FR-013]
acceptance: [M1-F02-AC01, M1-F02-AC02]
planner_rules: [BR-006, BR-007]
epic: FIBB-99161
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99161
order: 2
depends_on_specs:
  - spec-m1-f01-deal-calendar-browse
rules_touched: [BR-152, BR-202, BR-203, VAL-15]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M1-F02 Open existing deal and create new deal

## Why

A mandate to meet. The Deal Calendar (M1-F01) lists deals, but the Deal User must be able to continue an existing deal or start a new issuance workflow from it, and get back. Without this, the calendar leads nowhere and the 13-step workflow cannot start. M1 is baselined from the finalized M1 workbook (D-006).

## Capabilities

- **CAP-1**
  - **intent:** The Deal User can open an existing deal from its Open button or from anywhere on its row to continue working on its terms.
  - **success:** The workflow opens on the Termsheet step with the breadcrumb 'Deal Calendar / Deal <Deal ID>' and the correct Issuer, Governing Law and Status shown for that deal, whichever way it was opened (AC01). A deal with Status SIGNED opens with every Termsheet field non-editable.

- **CAP-2**
  - **intent:** The Deal User can return from an open deal to the Deal Calendar.
  - **success:** Clicking 'Deal Calendar' in the breadcrumb shows the calendar listing all N deals (AC01).

- **CAP-3**
  - **intent:** The Deal User can start a new issuance workflow by creating a new draft deal.
  - **success:** Create New Deal opens a new draft on the Termsheet step, with the breadcrumb 'Deal Calendar / Deal <Deal ID>' showing its auto-generated Deal ID, all mandatory fields empty and Continue disabled; returning through the breadcrumb shows the calendar with 'N deals' unchanged (AC02).

## Constraints

- One Deal User, no roles or RBAC (D-003); every endpoint passes a deny-by-default authorization check.
- Opening any existing deal lands on the Termsheet step, never at the deal's last stage (PRD BR-007, D-025). Resume-at-stage is not built here.
- The breadcrumb string is exactly 'Deal Calendar / Deal <Deal ID>', with the Deal ID the auto-generated identifier of M1-F03; tests assert it verbatim.
- A new draft that has not been touched is not counted by the calendar: 'N deals' is unchanged on return (FR-013). Persisting the draft is done by Continue on the Termsheet (PRD M1-F03 BR-011), so this spec must not create a counted deal record at the moment Create New Deal is pressed.
- Where the workbook, the UI deck and the older QA pack differ, the workbook wins (D-005..D-007); source silence is recorded as written, not repaired.

## Non-goals

- Opening a deal at its last stage, and blocking blank drafts: not baselined (D-025).
- Save and resume mechanism for drafts: M1-F12.
- Termsheet fields, validation and step gating: M1-F03.
- The calendar list, search, filters, sort and paging, including which page is retained after a deal is closed: M1-F01 (this spec only defines the return through the breadcrumb).
- Editing a SIGNED deal: read-only only; no edit path is built.

## Success signal

- Scenarios TS-026..028 pass on the dev environment: a tester opens a deal by button and by row, returns through the breadcrumb, creates a new draft and returns with the count unchanged. No baseline or target measure is stated.

## Assumptions

- An untouched new draft is not persisted until Continue (inferred from PRD M1-F03 BR-011 and "N deals unchanged"; M1-F02 is silent, D-007).
- Issuer is a required Termsheet field, so no special display for a missing Issuer is specified in the deal context.
- The effect of read-only on step navigation of a SIGNED deal is left to M1-F03 and later features.

## Open Questions

- Business impact and success measure for open and create: TBD, deferred by the owner (D-037).
