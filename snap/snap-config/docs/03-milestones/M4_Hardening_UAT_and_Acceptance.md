# M4 — Hardening, UAT & PoV Acceptance

| Item | Value |
|---|---|
| Milestone ID | M4 |
| Target date | 22-Jan-2027 (WBS v3, Sprint 8–10) |
| Master PRD | `/docs/02-master-prd/Master_PRD.md` (feature details, requirements and acceptance criteria are maintained there; this document does not duplicate them) |
| Basis | Derived from WBS v3 Sprint 8–10, Scope Report §5/§7, Success Factors and the ERC-3643 legal disposition. M4 introduces no new end-user functionality; UAT scripts are the acceptance-criteria scripts (D-030). |

## 1. Business objective
Prove the complete journey with S&P users, close all security findings and licence gates, and hand over the PoV with an auditable evidence pack.

## 2. Scope and deliverables
Deliverables: UAT environment and build freeze; UAT Wave 1 (T1–T10: deal setup through mint); UAT Wave 2 (T11–T14: atomic DvP, reversion/retry, traceability); end-to-end hardening and regression; InfoSec re-check and closure; open-source licence gate (SPDX, SBOM); PoV sign-off, evidence pack, runbooks, handover and closing demo.
Stretch items are out of scope (D-028).

## 3. Modules and features

| Module | Feature | Type | MoSCoW | Status | Depends on |
|---|---|---|---|---|---|
| M4-MOD-01 UAT & Acceptance | M4-F01 UAT environment readiness & build freeze | New | Must | Derived – non-workbook sources | M1-F14, M3-F14 |
| M4-MOD-01 UAT & Acceptance | M4-F02 UAT Wave 1: deal setup through mint (T1–T10) | New | Must | Derived – non-workbook sources | M4-F01 |
| M4-MOD-01 UAT & Acceptance | M4-F03 UAT Wave 2: atomic settlement (T11–T14) | New | Must | Derived – non-workbook sources | M4-F02, M3-F11, M3-F14 |
| M4-MOD-01 UAT & Acceptance | M4-F04 End-to-end hardening & regression | New | Must | Derived – non-workbook sources | M3-F14 |
| M4-MOD-01 UAT & Acceptance | M4-F06 PoV sign-off, evidence pack & handover | New | Must | Derived – non-workbook sources | M4-F03, M4-F05, M4-F07 |
| M4-MOD-02 Security & Licence Closure | M4-F05 InfoSec re-check & findings closure | Enhancement of M2-F17 | Must | Derived – non-workbook sources | M2-F17, M3-F07 |
| M4-MOD-02 Security & Licence Closure | M4-F07 Open-source licence compliance gate | New | Must | Derived – non-workbook sources | M2-F14 |

Counts: 7 features, 22 functional requirements, 13 acceptance criteria.

## 4. Dependencies
External: S&P UAT testers (11–22 Jan 2027 TBC); InfoSec re-check; S&P Legal on licence gate; ROI is out of scope (D-034). Upstream: all M3 features.

Cross-milestone prerequisites (feature level): M1-F14, M2-F14, M2-F17, M3-F07, M3-F11, M3-F14. Full matrix: `/docs/05-traceability/Feature_Dependency_Matrix.md`.

## 5. Entry criteria
- M3 reviewed with S&P (04-Jan-2027) and findings triaged.
- UAT build frozen and deployed (from 04-Jan after code freeze), smoke-tested, with test data, wallets and Okta users.
- UAT scripts = acceptance-criteria scripts (D-030).

## 6. Exit criteria
- UAT Wave 1 (T1–T10) and Wave 2 (T11–T14) executed by S&P users; no critical/high defects open; medium defects have fix dates.
- Settlement and reversion tx hashes, retry record, traceability and reconciliation report delivered.
- InfoSec closure; final regression and release freeze.
- UAT exit and PoV sign-off; evidence pack, runbooks and handover documents delivered; closing demo clean.

## 7. Expected business outcome
S&P Global has accepted the PoV on evidence: a business user completes the flow unaided; obligations are explainable; ineligible transfers are refused; settlement is atomic; every material event is traceable.

## 8. Open items affecting this milestone
Decisions are logged in Master PRD §10.2; remaining deferred items (D-037) in §10.3.
