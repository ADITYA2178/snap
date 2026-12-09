---
id: SPEC-m2-f16-infosec-review-evidence-pack
companions:
  - ../../context/features/m2-f17-infosec-review-evidence-pack.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m2-f17-infosec-review-evidence-pack
refs: [M2-F17-SF01, M2-F17-SF02, M2-F17-SF03, M2-F17-SF04]
covers: [FR-330, FR-331, FR-332, FR-333]
acceptance: [M2-F17-AC01, M2-F17-AC02]
planner_rules: [BR-143, BR-144, BR-145]
epic: FIBB-99270
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99270
order: 30
depends_on_specs:
  - spec-m1-f14-environments-cicd-and-key-vault-baseline
  - spec-m2-f14-erc-3643-suite-deployment-to-polygon-amoy
rules_touched: [BR-333, BR-334, BR-335, BR-336, BR-337, VAL-86, VAL-87]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M2-F17 InfoSec review evidence pack

## Why

A mandate to meet. Before the M2 milestone closes, the team must be able to show, in one place, that the security controls are in place and that the scanners report no open high findings. There is no separate InfoSec team, so the team consolidates its own tool reports into one internal security report, and keeps the control evidence next to it. This feature builds no screen or API. It is the report and the documents kept per milestone. M2 is derived from non-workbook sources (D-006, D-007), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** One internal report shows what the scanners found.
  - **success:** For each pull request created against the main branch, the team's tools produce one internal consolidated security report. It lists the CodeQL, Dependabot, Wiz and Checkmarx results, each with its tool, commit, date, count by severity and a link to the full report (AC02).

- **CAP-2**
  - **intent:** Each security control has a verifiable row.
  - **success:** A control evidence matrix has one row for each of S-01 to S-14 and S-16, with the control, its verification method, the evidence reference and a status. A control whose evidence belongs to a later milestone shows 'taken in M3' with its reason, and S-14 is shown that way. The S-06 row points to the Okta configuration and the client's attestation (AC01).

- **CAP-3**
  - **intent:** The pack explains the system the controls protect.
  - **success:** The pack includes the architecture specification, a data-flow description, an architecture and network diagram, an IAM/KMS key matrix, a secrets and encryption inventory with a data posture statement, and CI/CD controls and logging evidence (AC02).

- **CAP-4**
  - **intent:** Findings are tracked and the pack is safe to circulate.
  - **success:** Every finding in the consolidated report is logged with its id, description, owner and status for closure at the re-check. The M2 gate entry condition holds when every control row passes or is deferred by agreement, the deploy flow works, and CodeQL has zero open high findings. The pack holds no secrets, tokens or key material, and only synthetic or masked data (AC01).

## Constraints

- The M2 gate entry condition is S-01 to S-14 and S-16 passing and the deploy flow working (BR-143). A control row passes only with evidence or an agreed deferral.
- Only synthetic or masked data, and no personal or production data (BR-144, S-01). The pack contains no secrets, tokens or key material (S-12). Zero open high findings from CodeQL at M2 (BR-145, D-021).
- There is no application screen, API or table. The pack is the report and the documents, kept per milestone in the repository with links to the CI reports. A pack is also produced at M3 and M4 (D-035).
- Product owner answers that settle the PRD: there is no InfoSec team, so the consolidated internal report replaces the client review report; the report is generated from the tools' output when a pull request is created against the main branch, with the tools aligned with the offline team; Slither and S-14 are taken in M3, so the Slither part of FR-331 and BR-145 is not in the M2 pack.

## Non-goals

- Third-party audit and penetration testing, the M3 and M4 packs, and the mint review (S-04, S-15).
- The client review report, fixing findings, and Slither (taken in M3).
- An in-application evidence page.

## Success signal

- At the M2 gate, a reviewer sees one consolidated report from CodeQL, Dependabot, Wiz and Checkmarx for the pull request to main, a matrix with a passing or deferred row for each of S-01 to S-14 and S-16, the supporting documents, a finding log, zero open high CodeQL findings, and no secrets in the pack. No baseline or target measure is stated.

## Assumptions

- The repository holds a folder per milestone for the pack, and the CI reports are kept as links or artifacts.
- The control texts S-01 to S-14 and S-16 are those of the Scope Report, and the PRD does not restate them.

## Open Questions

- Business impact and success measure for the evidence pack: TBD, deferred by the owner (D-037).
