---
id: SPEC-m4-f06-pov-sign-off-evidence-pack-and-handover
companions:
  - ../../context/features/m4-f06-pov-sign-off-evidence-pack-handover.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m4-f06-pov-sign-off-evidence-pack-handover
refs: [M4-F06-SF01, M4-F06-SF02, M4-F06-SF03]
covers: [FR-615, FR-616, FR-617]
acceptance: [M4-F06-AC01]
planner_rules: []
epic: FIBB-99277
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99277
order: 50
depends_on_specs:
  - spec-m4-f03-uat-wave-2-atomic-settlement
  - spec-m4-f05-infosec-re-check-and-findings-closure
  - spec-m4-f07-open-source-licence-compliance-gate
rules_touched: [BR-144, BR-145, BR-153, BR-255, BR-256, BR-257, VAL-48, VAL-49, VAL-50]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M4-F06 PoV sign-off, evidence pack and handover

## Why

Formally close the proof of value with an auditable evidence pack and a clean handover. S&P approves the PoV from a complete pack, runbooks and handover documents, and a sign-off executed by both parties. M4 adds no new functionality. It is derived from non-workbook sources (WBS v3 Sprint 10, Scope Report, Success Factors), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The sponsor can approve the PoV from proof, not promises.
  - **success:** The evidence pack holds the recorded demonstration, the transaction hashes, the test results and the audit anchor evidence (FR-615). The recorded demonstration is a screen recording of the closing demonstration on UAT, running the synthetic demo deal from creation through settlement with scripted investor actions and a short walk-through. The audit anchor evidence is the S3 anchor hashes per step, the passing verify result and the audit export of the demo deal. The pack also includes the SBOM and licence scan results of M4-F07 by reference.

- **CAP-2**
  - **intent:** The platform can be run and understood by others.
  - **success:** Seven runbooks are delivered (FR-616): reset environment, redeploy suite, recover stuck transaction, rotate secret or KMS key, restart worker, re-drive instructions and switch chain adapter. The handover documents are the as-built architecture, the deployment and operations guide, the security pack reference, the known limitations (testnet only, both tokens on the same chain, GPL-3.0 T-REX for the proof of value) and the list of decisions that differ from the original requirements.

- **CAP-3**
  - **intent:** What is said outside matches what was built.
  - **success:** A wording review sheet lists each external claim with the evidence it matches, and S&P approves it in writing before release (FR-617).

- **CAP-4**
  - **intent:** The PoV is closed on the record.
  - **success:** At UAT exit, T1 to T14 pass with no critical or high defect, the InfoSec re-check is closed, and the evidence pack, runbooks and handover documents are delivered. A sign-off block is executed by the S&P sponsor and the NTT DATA delivery lead as a signed document listing the UAT results, the open defects, the InfoSec closure and the licence evidence (AC01).

## Constraints

- The runbook 'recover stuck transaction' describes the failed-and-retry behaviour as built, with no same-nonce re-send. 'Switch chain adapter' is a short runbook for pointing the platform at a different RPC provider or chain configuration, with no new adapter.
- The sign-off is a signed document kept in the evidence pack; nothing is signed inside the application. The pack is kept in the repository and the delivery folder, with no application screen.
- Evidence uses synthetic data only. ROI is out of scope (FR-618 withdrawn, D-034).

## Non-goals

- New functionality, production go-live, ROI, and the closing regression and freeze (M4-F04).
- The licence gate itself (M4-F07) and the InfoSec closure itself (M4-F05); this pack only includes their evidence.

## Success signal

- AC01 passes at the closing review: S&P sees the recorded demonstration, the transaction hashes, the test results, the audit anchor evidence, the SBOM and licence results, the seven runbooks, the handover documents and the approved wording sheet, and both parties execute the sign-off block. No baseline or target measure is stated.

## Assumptions

- The list of decisions that differ from the original requirements is compiled from the product owner's decisions recorded during specification.
- The signatories are named before the closing review.

## Open Questions

- Business impact and success measure for the PoV sign-off: TBD, deferred by the owner (D-037).
