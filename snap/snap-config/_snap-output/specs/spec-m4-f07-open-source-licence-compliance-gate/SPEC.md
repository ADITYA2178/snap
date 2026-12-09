---
id: SPEC-m4-f07-open-source-licence-compliance-gate
companions:
  - ../../context/features/m4-f07-open-source-licence-compliance-gate.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m4-f07-open-source-licence-compliance-gate
refs: [M4-F07-SF01, M4-F07-SF02, M4-F07-SF03]
covers: [FR-619, FR-620, FR-621]
acceptance: [M4-F07-AC01, M4-F07-AC02]
planner_rules: [BR-301, BR-302]
epic: FIBB-99270
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99270
order: 51
depends_on_specs:
  - spec-m2-f14-erc-3643-suite-deployment-to-polygon-amoy
rules_touched: [BR-170, BR-246, BR-247, BR-248, BR-249, VAL-42, VAL-43]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M4-F07 Open-source licence compliance gate

## Why

Keep the proof of value's use of T-REX within the GPL-3.0 branch, exclude NonCommercial-licensed modules, and enable S&P's production-implementation decision. Licence compliance is enforced by the build, so no NonCommercial code is shipped. M4 is derived from non-workbook sources (the ERC-3643 architecture and legal disposition, Scope Report), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** NonCommercial code can never ship.
  - **success:** An SPDX licence scan covers all Solidity sources and the vendored contract dependencies in the repository and fails the release gate when any file carries an SPDX identifier containing NonCommercial or a similar non-open term, or carries no SPDX identifier. A failing scan blocks promotion in every environment with no override (FR-619, AC01). The list of blocked identifiers is confirmed with S&P Legal.

- **CAP-2**
  - **intent:** The platform stays a separate work from the GPL contracts.
  - **success:** NTT DATA-authored compliance modules replace the eleven shipped NonCommercial T-REX modules, and the scan confirms none of the eleven is in the build. A check shows that the Java and Angular build artifacts do not include the Solidity sources, and its result is in the evidence pack.

- **CAP-3**
  - **intent:** The contract layer's ingredients are listed.
  - **success:** A CycloneDX SBOM for the smart-contract layer lists each contract dependency, its version and its licence. It is regenerated on each release candidate, is added to the SBOM that M1-F14 already generates, and is included in the evidence pack (FR-620, AC02).

- **CAP-4**
  - **intent:** S&P can decide how to go to production.
  - **success:** A short decision paper presents the three routes (OpenZeppelin MIT preferred, Tokeny commercial, CMTAT fallback) with the evidence, a per-route cost estimate and a recommendation, delivered before the sign-off of M4-F06. S&P decides, and the decision is recorded separately (FR-621, D-022).

## Constraints

- T-REX under GPL-3.0 is used for the testnet proof of value only (BR-301). Legal interpretation rests with S&P Legal (BR-302).
- This feature only checks and gates. If any of the eleven NonCommercial modules is still in the build, the gate fails and the fix is a defect, not part of this feature.
- The decision paper uses cost figures agreed with the commercial team; the spec states none.

## Non-goals

- Choosing the production route (S&P decides), legal advice, and rewriting the contracts beyond replacing the eleven modules.
- A licence scan of non-contract dependencies beyond what M1-F14 already covers.

## Success signal

- AC01 and AC02 pass: a build containing a NonCommercial-licensed file fails the release gate and cannot be promoted; the evidence pack holds the CycloneDX contract SBOM, the GPL-separation check result and the decision paper. No baseline or target measure is stated.

## Assumptions

- The NTT DATA replacement modules exist in the contract suite of M2-F14; the delivery team confirms this.
- S&P Legal supplies or confirms the list of blocked SPDX identifiers.

## Open Questions

- Business impact and success measure for the licence gate: TBD, deferred by the owner (D-037).
