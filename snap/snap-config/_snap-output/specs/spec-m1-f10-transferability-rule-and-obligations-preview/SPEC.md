---
id: SPEC-m1-f10-transferability-rule-and-obligations-preview
companions:
  - ../../context/features/m1-f10-transferability-rule-obligations-preview.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m1-f10-transferability-rule-obligations-preview
refs: [M1-F10-SF01, M1-F10-SF02, M1-F10-SF03]
covers: [FR-050, FR-051, FR-052]
acceptance: [M1-F10-AC01, M1-F10-AC02, M1-F10-AC03]
planner_rules: [BR-033, BR-034, BR-035]
epic: FIBB-99174
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99174
order: 10
depends_on_specs:
  - spec-m1-f09-jurisdictional-profile-and-dlt-gating
rules_touched: [BR-218, BR-219, BR-220, BR-221, BR-222, VAL-25, VAL-26, VAL-27]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M1-F10 Transferability rule and obligations preview

## Why

A mandate to meet. The platform must stop an issuance that uses the unrestricted transferability model, which is not permitted, and must show the Deal User how many obligations the answers create so that the effort ahead is known. M1 is baselined from the finalized M1 workbook (D-006), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The Deal User cannot proceed with Unrestricted transferability.
  - **success:** Selecting Unrestricted raises the popup, shows Total obligations '-' while it is open, disables Continue and keeps Stakeholders unreachable. After OK the selection stays Unrestricted and the preview shows 'Blocked' and 'All'. The server rejects a profile saved with Unrestricted (AC01).

- **CAP-2**
  - **intent:** The Deal User sees the obligations the permitted answer creates, and the step explains what they drive.
  - **success:** With Whitelist Only the preview shows 2 total and 2 blocking obligations and Continue is enabled once the rest of the profile is complete. Correcting from Unrestricted to Whitelist Only resolves the preview to 2 total. The note 'This profile drives the obligations reviewed in Step 7.' is displayed throughout (AC01, AC02).

- **CAP-3**
  - **intent:** The Deal User gets the same result whichever other answers are chosen.
  - **success:** Whitelist Only gives 2 total and 2 blocking, with Continue enabled, for either Token Representation Model and either Register Type. Unrestricted gives 'Blocked' and 'All' with Continue disabled regardless of the other two answers, including when they are unanswered (AC02, AC03).

## Constraints

- Obligation contributions: Token Representation Model 0, Register Type 1 (either option), Whitelist Only 1; total 2, all blocking (PRD BR-033). The count is computed and persisted by the M1-F13 logic, and this spec shows the result.
- Unrestricted transferability is not permitted (PRD BR-034). The server rejects a profile saved with Unrestricted and stores nothing (Scope D-04). One Deal User, no roles (D-003).
- Strings are exact and tests assert them verbatim: the popup 'Unrestricted transferability is not permitted. Please select "Whitelist Only" to proceed.', the preview values '-', 'Blocked' and 'All', and the note 'This profile drives the obligations reviewed in Step 7.' The popup wording follows the workbook, not the Discussions V2 wording (D-033). 'Step 7' is Obligations in the 13-step order (D-004; CR-13 not adopted).
- Product owner answers that settle the PRD: Total obligations shows '-' while the popup is open and 'Blocked' and 'All' afterwards (the PRD gives '-' in AC01 and 'Blocked' / 'All' in AC02); after OK the dropdown stays on Unrestricted and the user must pick Whitelist Only; the Blocked state takes precedence over the unresolved state of M1-F09, so Unrestricted shows Blocked / All even if another dropdown is unanswered.
- The unresolved preview of M1-F09 (an unanswered dropdown) still applies whenever Transferability is not Unrestricted.

## Non-goals

- The obligation detail list (Step 7, M3) and overrides.
- Counting, explanation data and persistence of obligations: M1-F13.
- Step 2 layout, the other two dropdowns and the DLT gating: M1-F09.
- The Stakeholders step: M2.

## Success signal

- Scenarios TS-125..127 and TS-131 pass on the dev environment: a tester selects Unrestricted and sees the popup, '-', then 'Blocked' and 'All' with Continue disabled, switches to Whitelist Only and sees 2 and 2 with Continue enabled, and sees the same result across the four Representation / Register combinations. No baseline or target measure is stated.

## Assumptions

- A preview with Transferability not Unrestricted and an unanswered dropdown stays unresolved, as in M1-F09.

## Open Questions

- Business impact and success measure for the obligations preview: TBD, deferred by the owner (D-037).
