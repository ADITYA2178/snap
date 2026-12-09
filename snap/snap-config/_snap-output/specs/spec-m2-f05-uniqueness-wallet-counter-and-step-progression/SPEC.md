---
id: SPEC-m2-f05-uniqueness-wallet-counter-and-step-progression
companions:
  - ../../context/features/m2-f05-uniqueness-wallet-counter-step-progression.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m2-f05-uniqueness-wallet-counter-step-progression
refs: [M2-F05-SF01, M2-F05-SF02, M2-F05-SF03, M2-F05-SF04]
covers: [FR-251, FR-252, FR-253, FR-254, FR-255, FR-256, FR-257, FR-258, FR-259]
acceptance: [M2-F05-AC01, M2-F05-AC02, M2-F05-AC03, M2-F05-AC04, M2-F05-AC05, M2-F05-AC06]
planner_rules: [BR-111, BR-112, BR-113, BR-114]
epic: FIBB-99193
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99193
order: 19
depends_on_specs:
  - spec-m2-f03-stakeholder-role-cards-and-derived-registrar
  - spec-m2-f04-stakeholder-field-validation
rules_touched: [BR-204, BR-205, BR-206, BR-207, BR-208, BR-209, VAL-16, VAL-17, VAL-18, VAL-19, VAL-20, VAL-21, ST-4, ST-5]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M2-F05 Uniqueness, wallet counter and step progression

## Why

A mandate to meet. The seven stakeholders must be distinct parties with distinct wallets, and the step must only complete when the whole set is valid, because an on-chain role bound to the same wallet or identity twice breaks the separation the deal relies on. M2 is baselined from the finalized M2 workbook (D-006, D-007), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The Deal User cannot give two roles the same name, LEI or wallet.
  - **success:** Name, LEI and Wallet Address are unique across all seven roles, including the derived registrar. A duplicate is marked invalid on the edited card with 'Stakeholder name must be unique across all stakeholders.', 'Stakeholder LEI must be unique across all stakeholders.' or 'Wallet address must be unique across all stakeholders.' The original card stays untouched and error-free, and Continue is disabled. A malformed wallet shows the EVM format error, not the uniqueness error. Correcting a duplicate clears its error and keeps the value, and distinct values on all seven are accepted (AC01, AC02, AC03).

- **CAP-2**
  - **intent:** The Deal User sees true progress through the wallets.
  - **success:** The counter counts only unique, format-valid wallets out of seven. A malformed or already-used address is not counted and each raises its own error. Correcting one increments the counter. Clearing a captured address decrements it and raises 'Wallet address is required for DLT issuances.' Seven distinct valid addresses read 'Wallets captured: 7 / 7' (AC03, AC04).

- **CAP-3**
  - **intent:** The Deal User cannot proceed, and is told why, while the set is incomplete or invalid.
  - **success:** While any role is missing a Name, LEI or Wallet, breaks the LEI or EVM format rule, or duplicates another role's name, LEI or wallet, Continue stays disabled, the step is not marked Complete and 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed (AC05).

- **CAP-4**
  - **intent:** A complete, valid set moves the deal on, and what was captured is kept.
  - **success:** A complete, valid, unique set of seven enables Continue, advances to Transfer Controls and marks the Stakeholders step 'Complete', for either registrar type. Reselecting Stakeholders in the rail shows every captured value including the registrar card, 'Wallets captured: 7 / 7', no uniqueness error and Continue enabled. Editing a Complete step into an invalid or duplicate value takes it back to incomplete with Continue disabled (AC06).

## Constraints

- Name uniqueness ignores case and surrounding whitespace only, so spaces inside a name make names different (product owner answer). LEI uniqueness is case-insensitive across all seven roles including the derived registrar. Wallet uniqueness is case-insensitive after whitespace is stripped, and a duplicate error applies only to a format-valid wallet (PRD BR-111, BR-112, BR-113).
- The step is Complete only when all seven roles are complete, valid and unique (BR-114). The server enforces uniqueness across all seven roles: a save with a duplicate is rejected with the same message and nothing is stored, and the acting user is recorded on write (Scope D-04). Any other failure shows the response's error message in a toaster.
- Strings are exact and tests assert them verbatim: the three uniqueness messages, 'Wallet address is required for DLT issuances.', 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' and 'Wallets captured: 7 / 7'.
- One Deal User, no roles (BR-100). Synthetic data only (S-01).

## Non-goals

- The field format rules and the Copy action: M2-F04. The cards and the registrar swap: M2-F03.
- Copy from a previous draft, which the WBS mentions but no workbook criterion covers (D-025).
- The Transfer Controls step: M2-F06. The rail, Back and Continue shell: M1-F12.

## Success signal

- AC01..AC06 pass on the dev environment (TS-054..070): a tester duplicates a name, an LEI and a wallet on a second card and sees the right message on that card only, sees the counter move with each valid, malformed, duplicate and cleared address, sees Continue blocked in every outline case, completes seven distinct stakeholders for both registrar types and reaches Transfer Controls, and finds the same values on reselecting the step. No baseline or target measure is stated.

## Assumptions

- The counter reading follows the pattern 'Wallets captured: N / 7'; the PRD quotes 0 / 7, 6 / 7 and 7 / 7.
- When two cards duplicate and the user edits one, the error appears on the card being edited. If the user later edits the other, that card shows the error and the first clears.

## Open Questions

- Business impact and success measure for stakeholder uniqueness and progression: TBD, deferred by the owner (D-037).
