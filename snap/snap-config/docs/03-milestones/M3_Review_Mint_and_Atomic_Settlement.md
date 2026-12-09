# M3 — Review, Obligations, Sign-off, Mint & Atomic Settlement

| Item | Value |
|---|---|
| Milestone ID | M3 |
| Target date | 01-Jan-2027, reviewed with S&P 04-Jan-2027 (WBS v3, Sprint 6–7) |
| Master PRD | `/docs/02-master-prd/Master_PRD.md` (feature details, requirements and acceptance criteria are maintained there; this document does not duplicate them) |
| Basis | Derived from the Scope Report (D-09..D-20, S-*, T1..T14), SCO Architecture (SCO-FR-*, sequences A–F), WBS v3 Sprint 6–7 and, as supporting evidence only, the older QA pack 05_Acceptance-Criteria (RV/OB/SO/CG/MI/SE). No finalized workbook exists for M3; M3-F01..F14 follow the confirmed decisions in Master PRD §10.2. |

## 1. Business objective
Complete the issuance: review and resolve obligations (with evidenced overrides), sign off and lock the terms, preview the generated contract, mint the full supply to B&D after approval, settle trades atomically and make every action reconcilable and traceable.

## 2. Scope and deliverables
Deliverables: worker signing policy, ChainInstruction processing and the SNS+SQS queue (M3-F15, moved from M2); Review; Obligations resolution and overrides with commentary and evidence; Sign-off with SHA-256 terms hash and lock; Smart Contract Code Preview and export; mint readiness and execution; mock cash funding and gas top-up; settlement approval and trade grid; atomic DvP through the DVD Transfer Manager; failure reason codes, retry and re-trigger; hash-chained audit trail; chain↔orchestrator reconciliation; traceability view.
Out of scope: investor UI/portal (D-020), corporate actions, secondary market, cross-chain settlement.

## 3. Modules and features

| Module | Feature | Type | MoSCoW | Status | Depends on |
|---|---|---|---|---|---|
| M3-MOD-01 Review & Obligations | M3-F01 Review step | New | Must | Derived – non-workbook sources; Confirmed (D-004, D-013) | M2-F11, M1-F12 |
| M3-MOD-01 Review & Obligations | M3-F02 Obligations resolution & overrides | Enhancement of M1-F13 (obligation evaluation becomes resolvable) | Must | Derived – non-workbook sources; Confirmed (D-012, D-023) | M1-F13, M1-F10, M2-F12 |
| M3-MOD-01 Review & Obligations | M3-F03 Rule-pack list, versions & configuration view (Withdrawn) | Enhancement of M1-F13 | Won't (this release) | Withdrawn (D-038) | M1-F13 |
| M3-MOD-02 Sign-off | M3-F04 Issuance sign-off & terms lock | New | Must | Derived – non-workbook sources; Confirmed (D-003, D-024) | M3-F01, M3-F02 |
| M3-MOD-03 Contract Code | M3-F05 Smart Contract Code Preview & export | Enhancement of M2-F12/M2-F14 (exposes back-end generation in the UI) | Must | Derived – non-workbook sources; Confirmed (D-019, D-028) | M3-F04, M2-F12, M2-F14 |
| M3-MOD-04 Mint | M3-F06 Mint preparation & readiness | New | Must | Derived – non-workbook sources; Confirmed (D-005) | M3-F05, M2-F14, M2-F15 |
| M3-MOD-04 Mint | M3-F07 Mint execution under B&D approval | New | Must | Derived – non-workbook sources; Confirmed (D-016, D-017) | M3-F06, M3-F15 |
| M3-MOD-05 Settlement (DvP) | M3-F08 Mock cash funding & gas top-up | New | Must | Derived – non-workbook sources; Confirmed (D-015) | M2-F15, M3-F15 |
| M3-MOD-05 Settlement (DvP) | M3-F09 Settlement approval & trade grid | New | Must | Derived – non-workbook sources; Confirmed (D-018, D-020) | M3-F07, M3-F08 |
| M3-MOD-05 Settlement (DvP) | M3-F10 Atomic DvP execution | New | Must | Derived – non-workbook sources; Confirmed (D-021) | M3-F09 |
| M3-MOD-05 Settlement (DvP) | M3-F11 Settlement failure handling & retry | New | Must | Derived – non-workbook sources | M3-F10, M3-F15 |
| M3-MOD-06 Audit, Reconciliation & Traceability | M3-F12 Hash-chained audit trail | Enhancement of M1-F11 (session/deal audit becomes tamper-evident) | Must | Derived – non-workbook sources; Confirmed (D-021, D-036) | M3-F15 |
| M3-MOD-06 Audit, Reconciliation & Traceability | M3-F13 Chain ↔ orchestrator reconciliation | New | Must | Derived – non-workbook sources | M3-F15, M3-F12 |
| M3-MOD-06 Audit, Reconciliation & Traceability | M3-F14 Traceability view | New | Must | Derived – non-workbook sources | M3-F12, M3-F13, M3-F02 |
| M3-MOD-07 Chain instruction processing | M3-F15 Worker signing policy & ChainInstruction processing | New | Must | Derived – non-workbook sources | M1-F14 |

Counts: 15 features, 80 functional requirements, 47 acceptance criteria.

## 4. Dependencies
External: UAT testers and entry/exit criteria; single POV user, no roles (D-003); off-chain B&D mint approval (D-017); whitelist / eligibility registry (D-018); M3 review slot 04-Jan-2027; holiday window (25-Dec, 01-Jan) with no S&P sessions. Upstream: M2-F11, M2-F12, M2-F14, M2-F15.

Cross-milestone prerequisites (feature level): M1-F10, M1-F12, M1-F13, M1-F14, M2-F11, M2-F12, M2-F14, M2-F15. Full matrix: `/docs/05-traceability/Feature_Dependency_Matrix.md`.

## 5. Entry criteria
- M2 accepted (including InfoSec review findings triaged).
- UAT testers identified and UAT entry/exit criteria agreed.
- Mint approval is the off-chain B&D approval (D-017).

## 6. Exit criteria
- Mint transaction and TokensMinted event recorded; governance approval and audit available (WBS Sprint 7 evidence).
- Recorded demo Review → Settlement; at least one DvP trade settled on testnet.
- Reconciliation of deployment, registry, mint and settlement events; traceability view working.
- RC1 built; internal issuance-to-mint regression passed; InfoSec re-check pack prepared (S-04 and S-15 passing for the mint path).
- Demo/simulated UX elements replaced by testnet transactions.

## 7. Expected business outcome
A signed deal can be minted and settled atomically on testnet with failures reverted, reason-coded and retryable, and every material event traceable from obligation to transaction hash.

## 8. Open items affecting this milestone
Decisions are logged in Master PRD §10.2; remaining deferred items (D-037) in §10.3.
