# M1 — Deal Setup & Jurisdiction Profile

| Item | Value |
|---|---|
| Milestone ID | M1 |
| Target date | 27-Nov-2026 (WBS v3, Sprint 3; Sprint 2 from 16-Nov-2026) |
| Master PRD | `/docs/02-master-prd/Master_PRD.md` (feature details, requirements and acceptance criteria are maintained there; this document does not duplicate them) |
| Basis | Baselined from the finalized workbook `M1 Test Scenarios and Acceptance Criteria.xlsx` (Deal Calendar, Termsheet, Jurisdictional Requirements Profile: 44 ACs, 120 scenarios; workbook dashboard reports all passed/met). Platform Foundation features (M1-F11..F14) are derived from the WBS v3 and Scope Report because the workbook has no sign-in, navigation, rule-engine or environment scenarios. |

## 1. Business objective
Let a user sign in, find or create a deal, enter a standardised, validated termsheet (including the DLT information block) and complete a jurisdiction profile whose obligations preview is derived under German law, on an environment that is live in the S&P tenant.

## 2. Scope and deliverables
Deliverables: sign-in with demo credentials and session audit; Deal Calendar (list, search, filter, sort, paginate, open, create); Termsheet with BDT validation/normalization panel; Jurisdictional Profile with DLT gating and obligations preview (German-law obligations only; no rule engine, D-038); workflow navigation, deal header and draft save/resume; dev environment, CI/CD baseline and key vault (dev). Post-deployment fields (contract address, DTI) are read-only in M1.
Out of scope for M1: Okta SSO (M2), stakeholders, transfer controls, allocation, contract generation/deployment (M2), obligation resolution/overrides (M3).

## 3. Modules and features

| Module | Feature | Type | MoSCoW | Status | Depends on |
|---|---|---|---|---|---|
| M1-MOD-01 Deal Calendar | M1-F01 Deal Calendar browse | New | Must | Baselined – final workbook (D-006) | — |
| M1-MOD-01 Deal Calendar | M1-F02 Open existing deal & create new deal | New | Must | Baselined – finalized workbook | M1-F01 |
| M1-MOD-02 Termsheet | M1-F03 Termsheet workspace, auto-generated values & step gating | New | Must | Baselined – final workbook (D-006) | M1-F02 |
| M1-MOD-02 Termsheet | M1-F04 Identifier, ISIN & LEI validation | New | Must | Baselined – finalized workbook | M1-F03 |
| M1-MOD-02 Termsheet | M1-F05 Economic terms validation | New | Must | Baselined – final workbook (D-006) | M1-F03 |
| M1-MOD-02 Termsheet | M1-F06 Maturity, classification & enumerated fields | New | Must | Baselined – final workbook (D-006) | M1-F03 |
| M1-MOD-02 Termsheet | M1-F07 DLT / tokenised-issuance section | New | Must | Baselined – final workbook (D-006) | M1-F03 |
| M1-MOD-02 Termsheet | M1-F08 BDT validation & normalization panel | New | Must | Baselined – finalized workbook | M1-F03, M1-F04, M1-F05 |
| M1-MOD-03 Jurisdictional Requirements Profile | M1-F09 Jurisdictional profile questionnaire & DLT gating | New | Must | Baselined – final workbook (D-006) | M1-F03, M1-F13 |
| M1-MOD-03 Jurisdictional Requirements Profile | M1-F10 Transferability rule & obligations preview | New | Must | Baselined – finalized workbook | M1-F09, M1-F13 |
| M1-MOD-04 Platform Foundation | M1-F11 Sign-in with demo credentials & session audit | New | Must | Derived – non-workbook sources | M1-F14 |
| M1-MOD-04 Platform Foundation | M1-F12 Workflow navigation, deal header & draft save/resume | New | Must | Derived – non-workbook sources | M1-F02, M1-F03 |
| M1-MOD-04 Platform Foundation | M1-F13 German-law obligations derivation (no rule engine) | New | Must | Derived – non-workbook sources; Confirmed (D-038) | M1-F14 |
| M1-MOD-04 Platform Foundation | M1-F14 Environments, CI/CD & key vault baseline | New | Must | Derived – non-workbook sources | — |

Counts: 14 features, 71 functional requirements, 61 acceptance criteria.

## 4. Dependencies
External: German-law (eWpG/BaFin) obligation content (Issuer-authored, D-023); termsheet field list and DLT enumerations; demo deal dataset; environment/access onboarding; M0 signed off on 18-Nov-2026. Downstream: M2 builds Stakeholders, Transfer Controls and Allocation on M1 Termsheet and Jurisdictional Profile outputs.

Cross-milestone prerequisites (feature level): none. Full matrix: `/docs/05-traceability/Feature_Dependency_Matrix.md`.

## 5. Entry criteria
- M0 documentation baseline signed off on 18-Nov-2026.
- Environment and access readiness completed (asset collection, machine set-up, access readiness 02–13 Nov 2026).
- Termsheet field list, DLT enumerations and eWpG/BaFin v1 content available (or built to Scope §8.2 defaults).
- Test data / demo deal dataset available.

## 6. Exit criteria
- M1 QA sign-off done on 5-Dec-2026.
- Recorded demo: sign-in → Deal Calendar → Create Deal → Termsheet → Jurisdictional Profile (WBS Sprint 3 evidence).
- Session and deal audit records available.
- M1 test report: all 44 workbook ACs / 120 scenarios executed and met (workbook-reported status), M1 regression and UI automation run.
- Dev environment live; sco-app running in both roles; Angular shell deployed (Scope D-01).
- Workbook acceptance criteria baselined as written (D-006/D-007).

## 7. Expected business outcome
A business user can create a deal and reach a validated, jurisdiction-profiled draft from which stakeholders, controls and allocation can proceed.

## 8. Open items affecting this milestone
Decisions are logged in Master PRD §10.2; remaining deferred items (D-037) in §10.3.
