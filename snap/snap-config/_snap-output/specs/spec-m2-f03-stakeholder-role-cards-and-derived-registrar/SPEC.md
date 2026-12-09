---
id: SPEC-m2-f03-stakeholder-role-cards-and-derived-registrar
companions:
  - ../../context/features/m2-f03-stakeholder-role-cards-derived-registrar.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m2-f03-stakeholder-role-cards-derived-registrar
refs: [M2-F03-SF01, M2-F03-SF02, M2-F03-SF03]
covers: [FR-233, FR-234, FR-235, FR-236, FR-237, FR-238, FR-239, FR-240]
acceptance: [M2-F03-AC01, M2-F03-AC02, M2-F03-AC03]
planner_rules: [BR-100, BR-106, BR-107, BR-108]
epic: FIBB-99193
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99193
order: 17
depends_on_specs:
  - spec-m1-f09-jurisdictional-profile-and-dlt-gating
  - spec-m1-f03-termsheet-workspace-and-gating
  - spec-m2-f01-okta-sign-in-redirect-and-sso-session
rules_touched: [BR-233, BR-234, BR-235, VAL-34, VAL-35]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M2-F03 Stakeholder role cards and derived registrar

## Why

A mandate to meet. Every role that needs an on-chain wallet must be captured before the deal can go on. The Stakeholders step therefore shows the full set of roles, prefilled with the Issuer from the Termsheet and with the registrar derived from the Jurisdictional Profile, so that the Deal User knows what to capture and why. M2 is baselined from the finalized M2 workbook (D-006, D-007, D-014), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The Deal User sees which deal the step belongs to and does not re-enter the Issuer.
  - **success:** The deal header shows the issuer, the governing law and today's date (YYYY-MM-DD) against Updated, as recorded on the Termsheet. The Issuer card holds Stakeholder Name and LEI fetched from the Termsheet, both disabled with no validation error, and both are still present and disabled when the deal is reopened from the Deal Calendar (AC01).

- **CAP-2**
  - **intent:** The Deal User sees every required role, why it is required and how far the wallet capture has got.
  - **success:** On first load the banner reads 'Wallet mode: EVM. Expected format: 0x + 40 hexadecimal characters.' and the counter reads 'Wallets captured: 0 / 7'. Exactly seven cards are shown, each stating the reason the role is required and carrying a 'Wallet mode: EVM' tag. Stakeholder Name, Stakeholder LEI and Wallet Address are marked mandatory with an asterisk on every card. All fields are empty except on the Issuer card, and Continue is disabled (AC02).

- **CAP-3**
  - **intent:** The registrar card follows the jurisdiction answer, and an incomplete one blocks.
  - **success:** The seventh card is Central Registrar or Crypto Securities Registrar, never both, with Name, LEI and Wallet Address. Changing Register Type replaces it with the other registrar as an empty card, and the count stays seven. While it is incomplete the counter reads 'Wallets captured: 6 / 7', Continue is disabled and 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed (AC03).

## Constraints

- The stakeholder set is always seven roles, six fixed and one derived registrar (PRD BR-106). The names follow D-032: Issuer; Lead Manager / Joint Bookrunner; Bill & Deliver Agent; Listing Agent; Common Safekeeper; Platform Operator; and Tokenisation Registrar, which is the derived card. All seven cards show whatever the bond type. The PRD marks Listing Agent "listed bonds" and Common Safekeeper "NGN only", and says the V2 request to remove Common Safekeeper is reflected in the workbook (D-033), but the workbook count of seven stands and no card is hidden.
- The Issuer card values come from the Termsheet and are not editable on this step (BR-107). Exactly one registrar card is shown. Register Type options are owned by the Jurisdictional Profile, and Central Registrar is kept as in the final workbooks (BR-108, D-010).
- Strings are exact and tests assert them verbatim: the banner, 'Wallets captured: 0 / 7', 'Wallets captured: 6 / 7', the tag 'Wallet mode: EVM' and the blocking reason. The reason text on each card is required, but its wording is not asserted.
- Product owner answers that settle the PRD: the role names and seven cards above, a reason on every card with wording set during the build, an empty replacement card when Register Type changes, and the date format YYYY-MM-DD used across the platform.
- One Deal User, no roles (BR-100). Card state is validated on the server (Scope D-04). Wallet addresses are public identifiers, and data is synthetic only (S-01).

## Non-goals

- Validation of Name, LEI and Wallet Address: M2-F04. Uniqueness, the counter progression and Continue: M2-F05.
- The Register Type options: M1-F09. The removed Euroclear section.
- Signing keys bound to on-chain roles: M2 contract work.

## Success signal

- AC01..AC03 pass on the dev environment (TS-037..043): a tester opens the Stakeholders step and sees the header with the Termsheet values, the disabled Issuer card, the banner, 'Wallets captured: 0 / 7' and seven cards with their reasons. The registrar card follows Register Type and the counter reads 'Wallets captured: 6 / 7' while it is incomplete. No baseline or target measure is stated.

## Assumptions

- The reason text on each card is supplied during the build, and the stories require it to be present and not empty.
- The 6 / 7 counter assumes the other six roles are complete (TS-043); the rules for partly filled cards belong to M2-F05.

## Open Questions

- Business impact and success measure for the stakeholder cards: TBD, deferred by the owner (D-037).
