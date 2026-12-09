---
id: SPEC-m2-f04-stakeholder-field-validation
companions:
  - ../../context/features/m2-f04-stakeholder-field-validation.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m2-f04-stakeholder-field-validation
refs: [M2-F04-SF01, M2-F04-SF02, M2-F04-SF03]
covers: [FR-241, FR-242, FR-243, FR-244, FR-245, FR-246, FR-247, FR-248, FR-249, FR-250]
acceptance: [M2-F04-AC01, M2-F04-AC02, M2-F04-AC03]
planner_rules: [BR-109, BR-110]
epic: FIBB-99193
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99193
order: 18
depends_on_specs:
  - spec-m2-f03-stakeholder-role-cards-and-derived-registrar
rules_touched: [BR-160, BR-166, BR-198, BR-199, BR-200, BR-201, VAL-12, VAL-13, VAL-14]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M2-F04 Stakeholder field validation

## Why

A mandate to meet. Every stakeholder Name, LEI and Wallet Address must be present and well formed before it can be used on chain, because a wrong wallet or identifier on a deployed deal cannot be quietly corrected. The Stakeholders step therefore validates each field and cleans stray whitespace. M2 is baselined from the finalized M2 workbook (D-006, D-007), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The Deal User is told which required field is empty, and only that field.
  - **success:** Each of the seven cards raises 'Required field' for an empty Name and an empty LEI, and 'Wallet address is required for DLT issuances.' for an empty Wallet Address. Entering a value clears only that field's error. A whitespace-only value counts as missing, so the error stays and Continue is disabled. Leading and trailing whitespace on a non-empty Name is trimmed before storing (AC01).

- **CAP-2**
  - **intent:** Only a well-formed LEI is accepted, and it is cleaned for the user.
  - **success:** An LEI is accepted only if it is 20 characters made of 18 alphanumeric characters followed by 2 digits. A wrong length, non-numeric trailing characters, a hyphen, a space or special character, or placeholder text is invalid with '20-char LEI: 18 alphanumeric + 2 digits', and Continue is disabled. Surrounding whitespace is trimmed and lower case is changed to upper case when the user leaves the field, before validation and storage (AC02).

- **CAP-3**
  - **intent:** Only a well-formed EVM wallet is accepted, and pasting does not cause errors.
  - **success:** A wallet is accepted only if it is 0x followed by 40 hexadecimal characters in lower, upper or mixed case, and each accepted address increments the counter. A shorter or longer address, a missing prefix, a capital X, a non-hex character, the prefix alone or the zero address is invalid with 'Wallet address must be an EVM address (0x + 40 hex chars).', the counter is unchanged and Continue is disabled. Pasted whitespace is stripped before validation and storage. The Copy action reports that the address was copied or that there is none to copy (AC03).

## Constraints

- The server validation is the control, and the screen validators are a convenience, with the same messages (Scope 3.3, D-04). Errors show against the offending field only, and Continue is disabled while any error stands.
- The LEI rule is 20 characters, 18 alphanumeric plus 2 digits. It is not an ISO 17442 checksum (PRD BR-109, D-025), and placeholder text has no special rule: it fails the format. The wallet rule is 0x plus 40 hex, the zero address is rejected, mixed case is accepted, and no EIP-55 checksum is applied (BR-110, D-025).
- Strings are exact and tests assert them verbatim: 'Required field', 'Wallet address is required for DLT issuances.', '20-char LEI: 18 alphanumeric + 2 digits' and 'Wallet address must be an EVM address (0x + 40 hex chars).' The Copy messages are not asserted, because their wording is not specified (D-024) and the owner will supply it later.
- Product owner answers that settle the PRD: the LEI is cleaned straight away when the user leaves the field, with no pending status; placeholder text is not a special case; Name whitespace is trimmed; the Copy wording follows later.
- One Deal User, no roles (BR-100). Synthetic data only (S-01).

## Non-goals

- Cross-card uniqueness and the counter progression beyond the increment, and enabling Continue: M2-F05.
- The ISO 17442 and EIP-55 checksums, which are not baselined.
- The card layout and the reasons: M2-F03. The Termsheet LEI rule and its Pending Normalisation: M1-F04, M1-F08.

## Success signal

- AC01..AC03 pass on the dev environment (TS-044..053): a tester sees the required-field errors on all seven untouched cards, each LEI example in the outline rejected or cleaned, each wallet example in the outline rejected or accepted with the counter moving only on accepted ones, and every case also rejected by a direct server call. No baseline or target measure is stated.

## Assumptions

- The Copy action messages are a build input until the owner supplies the wording; the stories assert only that a message of either kind appears.
- The stakeholder LEI is cleaned on leaving the field, and the cleaned value is the one stored; it is not shown as pending.

## Open Questions

- Business impact and success measure for the stakeholder validation: TBD, deferred by the owner (D-037).
