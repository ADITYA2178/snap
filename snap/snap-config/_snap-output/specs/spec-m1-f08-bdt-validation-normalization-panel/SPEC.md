---
id: SPEC-m1-f08-bdt-validation-normalization-panel
companions:
  - ../../context/features/m1-f08-bdt-validation-normalization-panel.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m1-f08-bdt-validation-normalization-panel
refs: [M1-F08-SF01, M1-F08-SF02, M1-F08-SF03]
covers: [FR-040, FR-041, FR-042]
acceptance: [M1-F08-AC01, M1-F08-AC02]
planner_rules: [BR-027, BR-028]
epic: FIBB-99166
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99166
order: 8
depends_on_specs:
  - spec-m1-f03-termsheet-workspace-and-gating
  - spec-m1-f04-identifier-isin-lei-validation
  - spec-m1-f05-economic-terms-validation
rules_touched: [BR-239, BR-240, BR-241, BR-242, BR-243, BR-244, BR-245, ST-8, VAL-39, VAL-40, VAL-41]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M1-F08 BDT validation and normalization panel

## Why

A mandate to meet and a pain to solve. The Deal User needs to see which Termsheet fields were checked, which are blocking and which were changed, so that the reason Continue is disabled is never a mystery. Values that only need a mechanical fix, such as upper case or a decimal rate, should be corrected for the user instead of blocking them. M1 is baselined from the finalized M1 workbook (D-006), with the product owner's normalization model noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The Deal User can see the validation outcome of every checked field in one panel beside the form.
  - **success:** A right-hand 'BDT Step in Action' panel shows the hint 'Blur any field to reveal validation and normalization outcomes. Only blocking errors and changes are shown.', Checks run equal to the number of result cards, Normalized fields at 0 on an empty form, a Blocking errors count, and one result card per validated field showing title, severity, rule, current value, status and validation note (AC01).

- **CAP-2**
  - **intent:** The Deal User can tell which values will be corrected automatically without being blocked.
  - **success:** A value that needs normalizing (a lower-case ISIN, Issuer LEI or agent LEI; a percentage Fixed Coupon Rate; a percent-signed Reoffer Price) shows the status 'Pending Normalisation' on its card, adds nothing to Blocking errors and does not disable Continue (AC01, as amended).

- **CAP-3**
  - **intent:** The Deal User gets pending values corrected when they continue, without a separate action.
  - **success:** Pressing Continue rewrites every pending field (ISIN and LEIs to upper case, a percentage coupon to decimal, a percent-signed Reoffer Price to its numeric value), the statuses become 'Normalized', and Normalized fields counts them. Whole-amount fields are never offered for normalization. If the server cannot normalize, the user stays on the Termsheet, the fields stay 'Pending Normalisation' and the response's error message is shown in a toaster. Rewritten values and statuses are retained when the user returns (AC02, as amended).

## Constraints

- Normalization runs on the server through the normalization service, and the panel shows the server's results (Scope D-04). One Deal User, no roles (D-003).
- The Blocking errors counter is the number of fields in blocking error, and Continue depends on it (PRD BR-028, M1-F03). A pending normalization is never a blocking error.
- Whole-amount fields (Expected Tranche Issuance Amount, Minimum, Multiple) are never normalized (PRD BR-027, BR-016).
- Product owner decision that replaces the PRD: normalization is applied automatically when Continue is pressed, and there is no bulk-normalize button (replacing the behaviour of FR-041, FR-042, AC01 and AC02).
- Strings are exact and tests assert them verbatim: the hint text above and the statuses 'Valid', 'Pending Normalisation' and 'Normalized'.

## Non-goals

- A bulk-normalize button and its toast: dropped by the product owner decision.
- Normalizing whole-amount fields.
- The field validation rules themselves: M1-F04..F07. Currency is a fixed dropdown (M1-F05), so it needs no normalization.
- Termsheet gating and the Continue state: M1-F03.

## Success signal

- Scenarios TS-104..106 pass on the dev environment, adjusted for normalization on Continue: a tester sees the panel counters, a card per validated field, a pending status for a lower-case ISIN or a percentage coupon, and after Continue the rewritten values with status 'Normalized'. No baseline or target measure is stated.

## Assumptions

- The status label is 'Pending Normalisation'. The PRD wrote 'ERROR / Pending Normalisation'; the ERROR prefix is dropped because a pending value is no longer a blocking error.
- No success message is shown on normalization, since none is specified and the bulk button is dropped; only a failure shows the response's error message in a toaster.

## Open Questions

- Business impact and success measure for the panel: TBD, deferred by the owner (D-037).
