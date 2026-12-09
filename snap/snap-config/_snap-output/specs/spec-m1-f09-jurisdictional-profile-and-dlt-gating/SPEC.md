---
id: SPEC-m1-f09-jurisdictional-profile-and-dlt-gating
companions:
  - ../../context/features/m1-f09-jurisdictional-profile-questionnaire-dlt-gating.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
refs: [M1-F09-SF01, M1-F09-SF02, M1-F09-SF03, M1-F09-SF04, M1-F09-SF05]
covers: [FR-043, FR-044, FR-045, FR-046, FR-047, FR-048]
acceptance: [M1-F09-AC01, M1-F09-AC02, M1-F09-AC03, M1-F09-AC04, M1-F09-AC05]
planner_rules: [BR-029, BR-030, BR-031, BR-032]
epic: FIBB-99174
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99174
order: 9
depends_on_specs:
  - spec-m1-f03-termsheet-workspace-and-gating
rules_touched: [BR-411, BR-412, BR-413, BR-414, BR-415, ST-60, ST-61, VAL-137, VAL-138, VAL-139]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M1-F09 Jurisdictional profile questionnaire and DLT gating

## Why

A mandate to meet. The platform derives the deal's obligations from the jurisdiction answers, and the proof of value covers tokenised bonds only. Step 2 therefore collects the Token Representation Model, Register Type and Transferability Model, and blocks a Deal User who declines DLT tokenisation. M1 is baselined from the finalized M1 workbook (D-006), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The Deal User opens Step 2 and sees the deal's jurisdiction context and an empty questionnaire.
  - **success:** Governing law, Issuer and Update are read-only with the values carried from the Termsheet. The Tokenized / DLT Bond Yes/No radio is shown, exactly three dropdowns have no selection, and the dropdowns and Continue are disabled. The Obligations preview shows Total obligations and Blocking obligations, and the note 'This profile drives the obligations reviewed in Step 7.' is displayed (AC01).

- **CAP-2**
  - **intent:** The Deal User cannot continue with a non-tokenised deal.
  - **success:** Answering No raises the DLT popup, disables the three dropdowns and Continue, and Stakeholders stays unreachable. Acknowledging with OK sets the radio to Yes and enables the dropdowns. Switching a completed profile back to No raises the popup again and re-disables every control (AC02).

- **CAP-3**
  - **intent:** The Deal User answers each question from a fixed list of options, each explained.
  - **success:** Each dropdown offers exactly its retained options and no withdrawn option. Every option shows its description, is selectable, is shown in the closed dropdown and closes the list on selection (AC03).

- **CAP-4**
  - **intent:** The Deal User completes the profile and moves on, or goes back, without losing work.
  - **success:** With Yes and all three dropdowns answered, Continue is enabled, advances to Stakeholders and marks Jurisdictional Profile 'Complete'. Reopening the step shows every selection with the preview kept, and Back to Terms returns to the Termsheet with the terms present. While any dropdown is unanswered, the preview stays unresolved for both metrics, Continue is disabled and Stakeholders is unreachable (AC04, AC05).

## Constraints

- Tokenized / DLT Bond must be Yes. Continue is enabled only when it is Yes, all three dropdowns are answered and the transferability answer is permitted (PRD BR-029, BR-031; the permitted check belongs to M1-F10).
- The server validates the profile: Tokenized / DLT Bond must be Yes and each dropdown answer must be one of the listed options (Scope D-04). One Deal User, no roles (D-003).
- Strings are exact and tests assert them verbatim. Popup: 'Bonds for this transaction will be minted on the blockchain. Therefore, DLT Tokenization is mandatory and cannot be set to No. Please select Yes to continue.' Note: 'This profile drives the obligations reviewed in Step 7.'
- Options and descriptions, supplied by the product owner (replacing the PRD's "description text set during build", D-005); the descriptions are asserted verbatim, with spelling corrected:
  - Token Representation Model: 'Legally authoritative security' (Native bond token security); 'Digital representation' (Representation token as a TradFI security).
  - Register Type: 'Central Registrar' (The security is recorded in a conventional central securities register model (non-crypto register path)); 'Crypto Securities Registrar' (The security is recorded in a crypto securities register model).
  - Transferability Model: 'Unrestricted' (No restrictions on transactions); 'Whitelist Only' (Only whitelist restriction based on pre-defined list).
- Withdrawn options are not offered: Electronic Security, Investor Market, and Register Type 'Others' (PRD BR-030). Central Registrar stays as in the final workbook (BR-032, D-010).
- Disabled dropdowns cannot be opened, and the popup blocks further interaction until OK. The 'Step 7' reference is Obligations in the 13-step order (D-004).
- Update is a read-only value carried from the Termsheet and shown as-is.

## Non-goals

- Calculating the obligations: M1-F13 computes the preview values, and this spec only shows them.
- Deciding whether a transferability answer is permitted: M1-F10.
- The Stakeholders step: M2.
- The Deal Calendar record for the saved profile and its stage and status values (PRD FR-049, AC06): left to the Deal Calendar spec.
- The removed options listed in Constraints, and the Central Registrar change CR-06 (D-010).

## Success signal

- Scenarios TS-119..124 and TS-128..130 pass on the dev environment: a tester sees the empty profile, is blocked by the popup on No, picks every documented option with its description, completes the profile to reach Stakeholders with the step marked 'Complete', and sees Continue stay disabled with an unanswered dropdown. No baseline or target measure is stated.

## Assumptions

- The Obligations preview is unresolved until all three dropdowns are answered. Its values come from the M1-F13 logic, so this spec fixes no numbers.
- The PRD does not say what 'Update' holds, so it is shown as read-only text carried from the Termsheet.

## Open Questions

- Business impact and success measure for the Jurisdictional profile: TBD, deferred by the owner (D-037).
