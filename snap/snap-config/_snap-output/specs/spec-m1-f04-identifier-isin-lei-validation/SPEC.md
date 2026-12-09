---
id: SPEC-m1-f04-identifier-isin-lei-validation
companions:
  - ../../context/features/m1-f04-identifier-isin-lei-validation.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m1-f04-identifier-isin-lei-validation
refs: [M1-F04-SF01, M1-F04-SF02, M1-F04-SF03, M1-F04-SF04]
covers: [FR-022, FR-023, FR-024, FR-025]
acceptance: [M1-F04-AC01, M1-F04-AC02, M1-F04-AC03, M1-F04-AC04]
planner_rules: [BR-012, BR-013, BR-014, BR-015]
epic: FIBB-99166
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99166
order: 4
depends_on_specs:
  - spec-m1-f03-termsheet-workspace-and-gating
rules_touched: [BR-160, BR-300, BR-301, BR-302, BR-303, BR-304, VAL-74, VAL-75, VAL-76, VAL-77, ST-21, ST-22, ST-23]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M1-F04 Identifier, ISIN and LEI validation

## Why

A mandate to meet. The Termsheet must hold well-formed identifiers, ISIN and LEIs before the deal advances to the Jurisdictional Profile, because the later on-chain steps rely on them. The Deal User needs immediate feedback on a malformed ISIN or LEI, and an optional agent LEI must not block when left empty. M1 is baselined from the finalized M1 workbook (D-006), with the product owner's overrides noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The Deal User never has to type Deal ID, Tranche ID or Correlation ID, because the system generates unique, well-formed values.
  - **success:** Deal ID, Tranche ID and Correlation ID are generated in an incrementing sequence and are read-only. The server accepts only unique ids, and rejects any id containing a space, separator or symbol if one reaches it through the API (AC01, as amended).

- **CAP-2**
  - **intent:** The Deal User gets immediate feedback on whether the ISIN is well formed.
  - **success:** An ISIN of exactly 12 characters, 2 upper-case letters followed by 10 digits, shows no error, status 'Valid' and note 'Valid ISIN format'. Wrong length, a non-letter in the first two positions, a non-digit in the last ten, or a separator shows 'Invalid ISIN', marks the field invalid and disables Continue. A lower-case value that is otherwise valid shows status 'Pending Normalisation' without blocking Continue, and is rewritten to upper case with status 'Normalized' when Continue is pressed (normalization is applied on Continue, M1-F08). An empty ISIN shows 'Required field' (AC02, as amended).

- **CAP-3**
  - **intent:** The Deal User gets immediate feedback on whether the Issuer LEI is well formed.
  - **success:** An Issuer LEI of exactly 20 characters, 18 alphanumeric followed by 2 digits, with no spaces, hyphens or punctuation, shows no error and note 'LEI format appears valid'. Any other value shows 'Invalid LEI format', marks the field invalid and disables Continue. A lower-case value that is otherwise valid shows status 'Pending Normalisation' without blocking Continue, and is rewritten to upper case with status 'Normalized' when Continue is pressed (M1-F08). An empty Issuer LEI shows 'Required field' (AC03).

- **CAP-4**
  - **intent:** The Deal User can leave the Bill & Deliver Agent LEI empty, and is blocked only if a supplied value is malformed.
  - **success:** Empty shows no error. A valid value shows 'LEI format appears valid'. An invalid supplied value shows 'Invalid LEI format', sets Blocking errors to 1 and disables Continue. Clearing it removes the error, returns the counter to 0 and re-enables Continue (AC04).

## Constraints

- Validation of every field runs on the server; client-side validators are only a convenience (Scope D-04, S-08). One Deal User, no roles (D-003).
- ISIN and Issuer LEI are mandatory (PRD BR-013). Bill & Deliver Agent LEI is optional but blocking when supplied invalid (PRD BR-014). The Bill & Deliver Agent name stays mandatory (PRD BR-015, D-011).
- Product owner overrides of the PRD, which take precedence: identifiers are system-generated and non-editable, not user-entered (replacing FR-022 and AC01); the ISIN is 2 upper-case letters plus 10 digits with no modulus-10 check-digit step (replacing FR-023 and AC02, and the check-digit cases of TS-050..054). The LEI rule is as in the PRD.
- Message strings are exact and tests assert them verbatim: 'Invalid ISIN', 'Invalid LEI format', 'Required field', 'Valid ISIN format', 'LEI format appears valid', and the statuses 'Valid', 'Pending Normalisation' and 'Normalized'.
- The Blocking errors counter and Continue state are those of M1-F03; this spec only adds the errors that feed them.

## Non-goals

- LEI checksum validation: not required (D-024).
- ISIN existence lookup, and the ISIN modulus-10 check digit (product owner decision).
- Showing results in the BDT panel: M1-F08.
- Validation of the other Termsheet fields: M1-F05..F07.
- The Termsheet gating and Blocking errors behaviour itself: M1-F03.
- The exact pattern of generated identifiers beyond incrementing and unique.

## Success signal

- The scenarios of TS-046..063 that remain after the overrides pass on the dev environment: a tester sees generated read-only identifiers, enters valid and invalid ISINs and LEIs and sees the exact messages, and Continue follows the errors. No baseline or target measure is stated.

## Assumptions

- Uniqueness of generated identifiers is across all deals; the scope is not stated.

## Open Questions

- Business impact and success measure for identifier and LEI validation: TBD, deferred by the owner (D-037).
