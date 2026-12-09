---
id: SPEC-m1-f07-dlt-tokenised-issuance-section
companions:
  - ../../context/features/m1-f07-dlt-tokenised-issuance-section.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m1-f07-dlt-tokenised-issuance-section
refs: [M1-F07-SF01, M1-F07-SF02, M1-F07-SF03, M1-F07-SF04]
covers: [FR-036, FR-037, FR-038, FR-039]
acceptance: [M1-F07-AC01, M1-F07-AC02]
planner_rules: [BR-025, BR-026]
epic: FIBB-99166
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99166
order: 7
depends_on_specs:
  - spec-m1-f03-termsheet-workspace-and-gating
rules_touched: [BR-193, BR-194, BR-195, BR-196, BR-197, VAL-10, VAL-11]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M1-F07 DLT / tokenised-issuance section

## Why

A mandate to meet. The Termsheet must record the DLT information block that describes the tokenised issuance, and the proof of value runs only on the pilot setup. The section therefore shows fixed pilot values so that the Deal User cannot select an unsupported network or an inconsistent platform. M1 is baselined from the finalized M1 workbook (D-006), with the product owner's answer noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The Deal User sees which blockchain platform the issuance uses.
  - **success:** Blockchain / Platform is read-only and shows the tag 'EVM' (AC01).

- **CAP-2**
  - **intent:** The Deal User sees the pilot network and cannot choose another one.
  - **success:** Network shows 'TestNet (Amoy)', is disabled and cannot be edited, shows no error and adds nothing to Blocking errors. The server rejects any other network value (AC01, as amended).

- **CAP-3**
  - **intent:** The Deal User sees the platform operator name without having to enter it.
  - **success:** Platform operator name is disabled and holds a fixed, non-empty value set by the system, which cannot be changed. If a blank name reaches the server while Network is 'TestNet (Amoy)', the server rejects it with 'Platform operator name is mandatory for DLT issuances' (AC02, as amended).

- **CAP-4**
  - **intent:** The Deal User sees the fixed descriptors of the issuance.
  - **success:** The issuance descriptor shows 'Issuance and Settlement', Smart Contract Type shows 'ERC-3643' and Token Type shows 'Security', all read-only (AC02).

## Constraints

- The pilot network is TestNet (Amoy). Chain selection is configuration, not user input, and no mainnet network is offered (PRD BR-025; testnet only, S-02 intent, enforced in M2). The name 'TestNet (Amoy)' is kept in M1 (PRD BR-026, D-033).
- The server validates the DLT fields: it rejects any Network other than 'TestNet (Amoy)' and a blank Platform operator name (Scope D-04). One Deal User, no roles (D-003).
- Every DLT field is non-editable in the UI, so a SIGNED deal (non-editable from M1-F02) changes nothing in this section.
- Product owner answer that replaces the PRD: Network and Platform operator name are both disabled with fixed values (replacing the user-facing behaviour of FR-037, FR-038, AC01 and AC02). This also resolves the PRD's own conflict about Network's initial value ("no selected value" versus "read only").
- Strings are exact and tests assert them verbatim: 'EVM', 'TestNet (Amoy)', 'Issuance and Settlement', 'ERC-3643', 'Security', and 'Platform operator name is mandatory for DLT issuances'.

## Non-goals

- Mainnet networks.
- The post-deployment fields, contract address and DTI: read-only in M1 and owned by M1-F12.
- The Jurisdictional Profile's DLT / tokenised choice: M1-F09.
- Showing these values in the BDT panel: M1-F08. Deployment to Amoy: M2.
- Other Termsheet fields: M1-F03..F06.

## Success signal

- Scenarios TS-100..103 pass on the dev environment, adjusted for the fixed values: a tester sees the DLT section with 'EVM', 'TestNet (Amoy)', the operator name and the three descriptors, none of them editable, and a server call with another network or a blank operator name is rejected. No baseline or target measure is stated.

## Assumptions

- The fixed Platform operator name is system configuration; neither the PRD nor the product owner states its value.
- Network keeps its asterisk as a mandatory field but is always satisfied, so it never adds a Blocking error.

## Open Questions

- Business impact and success measure for the DLT section: TBD, deferred by the owner (D-037).
