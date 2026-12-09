---
id: SPEC-m4-f05-infosec-re-check-and-findings-closure
companions:
  - ../../context/features/m4-f05-infosec-re-check-findings-closure.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m4-f05-infosec-re-check-findings-closure
refs: [M4-F05-SF01, M4-F05-SF02]
covers: [FR-613, FR-614]
acceptance: [M4-F05-AC01]
planner_rules: []
epic: FIBB-99270
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99270
order: 49
depends_on_specs:
  - spec-m2-f16-infosec-review-evidence-pack
  - spec-m3-f06-mint-execution-under-b-and-d-approval
  - spec-m3-f14-worker-signing-policy-and-chaininstruction-processing
rules_touched: [BR-169, BR-210, BR-211, BR-212, BR-213, VAL-22, ST-6, ST-69]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M4-F05 InfoSec re-check and findings closure

## Why

Close every security finding raised at the M2 review and confirm all controls pass, so the proof of value can be approved. This enhances M2-F17: the M4 re-check pack and closure log cover all earlier findings. There is no InfoSec team, so the consolidated internal report stands in for the review, as in M2-F17. M4 is derived from non-workbook sources (Scope Report, WBS v3, Success Factors), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** All controls are shown to pass.
  - **success:** The re-check pack holds a control matrix with one row for each of S-01 to S-19, each with its control, verification method, evidence reference and status. Every row passes with evidence, and none is left deferred unless the product owner agrees in writing (FR-613, AC01).

- **CAP-2**
  - **intent:** Every finding ends in a decision.
  - **success:** Every finding from M2 and the later milestones has a closure entry. A finding is closed when it is fixed and the tool re-scan no longer shows it, or accepted with a reason by the product owner. No high finding is open, and medium and low findings may stay open with a reason. The closure log is prepared by the delivery team's security owner and signed by the product owner (FR-613, AC01).

- **CAP-3**
  - **intent:** The money-moving contract paths are shown safe.
  - **success:** The contract security evidence covers access control, the supply cap invariant, no partial DvP and unregistered transfer reverts for the mint and DvP paths. It is the Hardhat tests of M3-F10 and M3-F15 with their results included in the pack, new tests only for gaps, plus the manual audit record of the contract code showing no high vulnerability.

- **CAP-4**
  - **intent:** The report matches what ships.
  - **success:** The M4 security report is consolidated from the CodeQL, Wiz, Checkmarx and Dependabot output (D-035) with zero open high findings, generated when a pull request is created against the main branch. The pack is submitted with release candidate 1 and regenerated on the final release (FR-614).

## Constraints

- There is no InfoSec team: the consolidated internal report replaces the client review report. Slither is not run in CI; the contract evidence is the manual audit and the Hardhat tests. FR-614 is changed accordingly, with zero open high CodeQL findings.
- The pack, the matrix and the closure log are kept in the repository per milestone. There is no application screen or API.
- The control texts S-01 to S-19 are those of the Scope Report and are not restated.

## Non-goals

- New security controls, a third-party penetration test, a client review report, and Slither runs in CI.
- Functional hardening and the release freeze (M4-F04).

## Success signal

- AC01 passes: a reviewer sees the matrix with all 19 controls passing with evidence, the closure log with an entry for every finding signed by the product owner, no open high finding, the contract security evidence, and the consolidated report generated for the final release. No baseline or target measure is stated.

## Assumptions

- The security owner of the delivery team is named before the re-check.
- The M2-F17 finding log and matrix are the starting point of this pack.

## Open Questions

- Business impact and success measure for the InfoSec re-check: TBD, deferred by the owner (D-037).
