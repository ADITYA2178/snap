# Requirements Traceability Matrix

Generated from `/docs/02-master-prd/Master_PRD.md`. Chain: Source document/section → Milestone → Module → Feature → Sub-feature/User story → Functional requirements → Acceptance criteria. Source IDs for M1/M2 are the finalized workbook AC IDs; for M3/M4 they are Scope Report (D-/S-/T-), SCO Architecture (SCO-FR-), WBS, Success Factors, Legal Disposition or the older QA pack (05_AC) references. Sub-feature IDs (e.g. M1-F01-SF01) are defined inside each feature in the PRD.

## 1. Feature-level traceability

| Milestone | Module | Feature | Source | User stories | FRs | ACs |
|---|---|---|---|---|---|---|
| M1 | M1-MOD-01 Deal Calendar | M1-F01 Deal Calendar browse | M1 Test Scenarios and Acceptance Criteria › Acceptance Criteria / Test Scenarios › CAL-01..08, CAL-11, CAL-12 (TS-013..025, TS-029..041); WBS v3 › Sp… | M1-F01-US01, M1-F01-US02, M1-F01-US03 | FR-001 … FR-010 (10) | M1-F01-AC01 … M1-F01-AC10 (10) |
| M1 | M1-MOD-01 Deal Calendar | M1-F02 Open existing deal & create new deal | M1 Test Scenarios and Acceptance Criteria › CAL-09, CAL-10 (TS-026..028); WBS v3 › Sprint 2 (Create New Deal -> draft) | M1-F02-US01, M1-F02-US02 | FR-011, FR-012, FR-013 | M1-F02-AC01, M1-F02-AC02 |
| M1 | M1-MOD-02 Termsheet | M1-F03 Termsheet workspace, auto-generated values & step gating | M1 Test Scenarios and Acceptance Criteria › TAX-01, TAX-02, TAX-13, TAX-21, TAX-22, TAX-23 (TS-042..045, TS-081..084, TS-107..112); WBS v3 › Sprint 2… | M1-F03-US01, M1-F03-US02, M1-F03-US03 | FR-014 … FR-021 (8) | M1-F03-AC01 … M1-F03-AC06 (6) |
| M1 | M1-MOD-02 Termsheet | M1-F04 Identifier, ISIN & LEI validation | M1 Test Scenarios and Acceptance Criteria › TAX-04, TAX-05, TAX-06, TAX-07 (TS-046..063) | M1-F04-US01, M1-F04-US02 | FR-022, FR-023, FR-024, FR-025 | M1-F04-AC01, M1-F04-AC02, M1-F04-AC03, M1-F04-AC04 |
| M1 | M1-MOD-02 Termsheet | M1-F05 Economic terms validation | M1 Test Scenarios and Acceptance Criteria › TAX-08..TAX-12 (TS-064..080); Discussions › V2 (Implemented items) | M1-F05-US01, M1-F05-US02 | FR-026 … FR-030 (5) | M1-F05-AC01 … M1-F05-AC05 (5) |
| M1 | M1-MOD-02 Termsheet | M1-F06 Maturity, classification & enumerated fields | M1 Test Scenarios and Acceptance Criteria › TAX-14, TAX-15, TAX-16, TAX-24 (TS-085..099, TS-113..118); Discussions › V2 (Implemented) | M1-F06-US01, M1-F06-US02 | FR-031 … FR-035 (5) | M1-F06-AC01, M1-F06-AC02, M1-F06-AC03, M1-F06-AC04 |
| M1 | M1-MOD-02 Termsheet | M1-F07 DLT / tokenised-issuance section | M1 Test Scenarios and Acceptance Criteria › TAX-17, TAX-18 (TS-100..103); WBS v3 › Sprint 3 (DLT/tokenised-issuance sections) | M1-F07-US01 | FR-036, FR-037, FR-038, FR-039 | M1-F07-AC01, M1-F07-AC02 |
| M1 | M1-MOD-02 Termsheet | M1-F08 BDT validation & normalization panel | M1 Test Scenarios and Acceptance Criteria › TAX-19, TAX-20 (TS-104..106); WBS v3 › Sprint 2–3 (BDT normalization service, panel) | M1-F08-US01, M1-F08-US02 | FR-040, FR-041, FR-042 | M1-F08-AC01, M1-F08-AC02 |
| M1 | M1-MOD-03 Jurisdictional Requirements Profile | M1-F09 Jurisdictional profile questionnaire & DLT gating | M1 Test Scenarios and Acceptance Criteria › JUR-01, JUR-02, JUR-03, JUR-06, JUR-07, JUR-09 (TS-119..124, TS-128..130, TS-132); WBS v3 › Sprint 3 | M1-F09-US01, M1-F09-US02 | FR-043 … FR-049 (7) | M1-F09-AC01 … M1-F09-AC06 (6) |
| M1 | M1-MOD-03 Jurisdictional Requirements Profile | M1-F10 Transferability rule & obligations preview | M1 Test Scenarios and Acceptance Criteria › JUR-04, JUR-05, JUR-08 (TS-125..127, TS-131); WBS v3 › Sprint 3 | M1-F10-US01 | FR-050, FR-051, FR-052 | M1-F10-AC01, M1-F10-AC02, M1-F10-AC03 |
| M1 | M1-MOD-04 Platform Foundation | M1-F11 Sign-in with demo credentials & session audit | WBS v3 › Sprint 2 (sign in with demo credentials, no Okta; session audit); Scope Report › D-02, T1, S-06; M1 workbook Dashboard subtitle (D-002) | M1-F11-US01 | FR-053, FR-054, FR-055 | M1-F11-AC01, M1-F11-AC02, M1-F11-AC03, M1-F11-AC04 |
| M1 | M1-MOD-04 Platform Foundation | M1-F12 Workflow navigation, deal header & draft save/resume | WBS v3 › Sprint 3 (workflow navigation, deal header, save/resume drafts, deal audit; post-deployment fields read-only); M1 workbook › TAX-01, JUR-06 … | M1-F12-US01, M1-F12-US02 | FR-056 … FR-061 (6) | M1-F12-AC01 … M1-F12-AC05 (5) |
| M1 | M1-MOD-04 Platform Foundation | M1-F13 German-law obligations derivation (no rule engine) | WBS v3 › Sprint 2–3 (obligations from eWpG/BaFin; obligations preview persisted); Scope Report › D-05, T2 | M1-F13-US01 | FR-062, FR-063, FR-064, FR-065 | M1-F13-AC01, M1-F13-AC02, M1-F13-AC03 |
| M1 | M1-MOD-04 Platform Foundation | M1-F14 Environments, CI/CD & key vault baseline | Scope Report › D-01, S-01, S-05, S-06, S-09, S-13, §6; WBS v3 › Sprint 2 (dev env, CI/CD in S&P env, key vault dev) | M1-F14-US01, M1-F14-US02 | FR-066 … FR-071 (6) | M1-F14-AC01 … M1-F14-AC05 (5) |
| M2 | M2-MOD-01 Authentication (Okta) | M2-F01 Okta sign-in redirect & SSO session establishment | M2 workbook › Acceptance Criteria / Test Scenarios › OKTA-01..06 (TS-001..TS-020); WBS Sprint 4; Scope D-02, S-06 | M2-F01-US01, M2-F01-US02, M2-F01-US03 | FR-200 … FR-217 (18) | M2-F01-AC01 … M2-F01-AC06 (6) |
| M2 | M2-MOD-01 Authentication (Okta) | M2-F02 Okta password & Okta Verify MFA authentication | M2 workbook › Acceptance Criteria / Test Scenarios › OKTA-07..10 (TS-021..TS-036); WBS Sprint 4 | M2-F02-US01, M2-F02-US02 | FR-218 … FR-232 (15) | M2-F02-AC01, M2-F02-AC02, M2-F02-AC03, M2-F02-AC04 |
| M2 | M2-MOD-02 Stakeholders | M2-F03 Stakeholder role cards & derived registrar | M2 workbook › Acceptance Criteria / Test Scenarios › STK-01, STK-02, STK-03 (TS-037..TS-043); Discussions V2 (Stakeholder Page), V4 | M2-F03-US01, M2-F03-US02, M2-F03-US03 | FR-233 … FR-240 (8) | M2-F03-AC01, M2-F03-AC02, M2-F03-AC03 |
| M2 | M2-MOD-02 Stakeholders | M2-F04 Stakeholder field validation | M2 workbook › Acceptance Criteria / Test Scenarios › STK-04, STK-05, STK-06 (TS-044..TS-053) | M2-F04-US01, M2-F04-US02 | FR-241 … FR-250 (10) | M2-F04-AC01, M2-F04-AC02, M2-F04-AC03 |
| M2 | M2-MOD-02 Stakeholders | M2-F05 Uniqueness, wallet counter & step progression | M2 workbook › Acceptance Criteria / Test Scenarios › STK-07..STK-12 (TS-054..TS-070) | M2-F05-US01, M2-F05-US02, M2-F05-US03 | FR-251 … FR-259 (9) | M2-F05-AC01 … M2-F05-AC06 (6) |
| M2 | M2-MOD-03 Transfer Controls | M2-F06 Eligibility policy & lock-up controls | M2 workbook › Acceptance Criteria / Test Scenarios › TRC-01..TRC-04 (TS-071..TS-076); Discussions V2, V3 (Transfer Control Page) | M2-F06-US01, M2-F06-US02 | FR-260 … FR-264 (5) | M2-F06-AC01, M2-F06-AC02, M2-F06-AC03, M2-F06-AC04 |
| M2 | M2-MOD-03 Transfer Controls | M2-F07 Transfer notes, compliance controls & step completion | M2 workbook › Acceptance Criteria / Test Scenarios › TRC-05..TRC-07 (TS-077..TS-083); WBS Sprint 4 note | M2-F07-US01, M2-F07-US02, M2-F07-US03 | FR-265 … FR-271 (7) | M2-F07-AC01, M2-F07-AC02, M2-F07-AC03 |
| M2 | M2-MOD-04 Allocation & Issuance Preparation | M2-F08 Allocation record & system-generated fields | M2 workbook › Acceptance Criteria / Test Scenarios › ALLOC-01..ALLOC-06 (TS-084..TS-089); Discussions V2 (Allocation Page) | M2-F08-US01, M2-F08-US02 | FR-272 … FR-277 (6) | M2-F08-AC01 … M2-F08-AC06 (6) |
| M2 | M2-MOD-04 Allocation & Issuance Preparation | M2-F09 Allocation rows, validation & reconciliation | M2 workbook › Acceptance Criteria / Test Scenarios › ALLOC-07, 08, 09, 10, 12 (TS-090..TS-093, TS-095); Scope D-11, S-08 | M2-F09-US01, M2-F09-US02 | FR-278 … FR-286 (9) | M2-F09-AC01 … M2-F09-AC05 (5) |
| M2 | M2-MOD-04 Allocation & Issuance Preparation | M2-F10 Allocation file upload & draft persistence | M2 workbook › Acceptance Criteria / Test Scenarios › ALLOC-11, ALLOC-13 (TS-094, TS-096); WBS Sprint 5 | M2-F10-US01, M2-F10-US02 | FR-287 … FR-291 (5) | M2-F10-AC01, M2-F10-AC02 |
| M2 | M2-MOD-05 End-to-end journeys | M2-F11 Cross-step journey integrity Deal Calendar→Allocation→Review | M2 workbook › Acceptance Criteria / Test Scenarios › STK-E2E-01/02, TRC-E2E-01/02, ALLOC-E2E-01/02 (TS-097..TS-104) | M2-F11-US01, M2-F11-US02 | FR-292 … FR-298 (7) | M2-F11-AC01 … M2-F11-AC06 (6) |
| M2 | M2-MOD-06 Contract configuration & deployment | M2-F12 Rule-to-capability mapping & token configuration assembly | Scope Report › D-07, §2.2, §3.2; Architecture doc › FR-04, FR-06; WBS Sprint 4 | M2-F12-US01, M2-F12-US02 | FR-299 … FR-304 (6) | M2-F12-AC01, M2-F12-AC02 |
| M2 | M2-MOD-06 Contract configuration & deployment | M2-F13 Pre-deployment validation (deploy gate) | Scope Report › D-08, T7; Architecture doc › FR-05; WBS Sprint 5 | M2-F13-US01 | FR-305, FR-306, FR-307, FR-308 | M2-F13-AC01, M2-F13-AC02 |
| M2 | M2-MOD-06 Contract configuration & deployment | M2-F14 ERC-3643 suite deployment to Polygon Amoy via orchestrator & chain adapter | Scope Report › D-08, T8, S-02, §2.2, §3.3; Architecture doc › FR-06, FR-13; WBS Sprint 5; Discussions V3 (Code Deployment naming) | M2-F14-US01, M2-F14-US02 | FR-309 … FR-315 (7) | M2-F14-AC01, M2-F14-AC02, M2-F14-AC03 |
| M2 | M2-MOD-06 Contract configuration & deployment | M2-F15 Allocated-investor on-chain registration | Scope Report › D-12, T6; Architecture doc › FR-08, Sequence B; WBS Sprint 5 | M2-F15-US01 | FR-316 … FR-320 (5) | M2-F15-AC01, M2-F15-AC02 |
| M2 | M2-MOD-07 Security gate | M2-F17 InfoSec review evidence pack | Scope Report › §4.1 S-01..S-14, S-16, §4.2; WBS Sprint 4–5; Environment Readiness §5 (InfoSec evidence pack); Success Factors §4.3 | M2-F17-US01 | FR-330, FR-331, FR-332, FR-333 | M2-F17-AC01, M2-F17-AC02 |
| M3 | M3-MOD-01 Review & Obligations | M3-F01 Review step | WBS v3 › Sprint 6; Scope Report › D-13; 05_AC › RV-01..03; UI deck 18-Nov › Step 6 Review | M3-F01-US01 | FR-400 … FR-404 (5) | M3-F01-AC01, M3-F01-AC02, M3-F01-AC03, M3-F01-AC04 |
| M3 | M3-MOD-01 Review & Obligations | M3-F02 Obligations resolution & overrides | Scope Report › D-10, T3, T4, FR-03; WBS v3 › Sprint 6; Arch doc › SCO-FR-02/03/05; 05_AC › OB-01..06; UI deck 18-Nov › Step 7 Obligations | M3-F02-US01, M3-F02-US02 | FR-405 … FR-411 (7) | M3-F02-AC01 … M3-F02-AC05 (5) |
| M3 | M3-MOD-01 Review & Obligations | M3-F03 Rule-pack list, versions & configuration view (Withdrawn) | Scope Report › D-20, D-06; WBS v3 › Gantt workstream D |  | FR-412, FR-413, FR-414 |  |
| M3 | M3-MOD-02 Sign-off | M3-F04 Issuance sign-off & terms lock | Scope Report › D-13; WBS v3 › Sprint 6; 05_AC › SO-01..08; AC-TRC-07; Discussions › V3 (Sign off Page); UI deck 18-Nov › Step 9 Sign-off | M3-F04-US01 | FR-415 … FR-421 (7) | M3-F04-AC01 … M3-F04-AC05 (5) |
| M3 | M3-MOD-03 Contract Code | M3-F05 Smart Contract Code Preview & export | WBS v3 › Sprint 5 note, Sprint 7; 05_AC › CG-01..08; Scope Report › D-07/D-08; UI deck 18-Nov › Steps 8 and 10 | M3-F05-US01 | FR-422 … FR-427 (6) | M3-F05-AC01 … M3-F05-AC05 (5) |
| M3 | M3-MOD-04 Mint | M3-F06 Mint preparation & readiness | Scope Report › D-14, T9, T10; WBS v3 › Sprint 7; 05_AC › MI-01, MI-07, MI-08; UI deck 18-Nov › Step 11 Mint Preparation & Execution | M3-F06-US01 | FR-428, FR-429, FR-430, FR-431 | M3-F06-AC01, M3-F06-AC02, M3-F06-AC03, M3-F06-AC04 |
| M3 | M3-MOD-04 Mint | M3-F07 Mint execution under B&D approval | Scope Report › D-14, T9, S-04, S-15; Arch doc › SCO-FR-09, Sequence C; WBS v3 › Sprint 5–7; 05_AC › MI-02..06; UI deck 18-Nov › Step 11 | M3-F07-US01 | FR-432 … FR-437 (6) | M3-F07-AC01, M3-F07-AC02, M3-F07-AC03, M3-F07-AC04 |
| M3 | M3-MOD-05 Settlement (DvP) | M3-F08 Mock cash funding & gas top-up | Scope Report › D-15; Arch doc › SCO-FR-10; WBS v3 › Sprint 4 (mock cash token + test wallets) | M3-F08-US01 | FR-438, FR-439, FR-440 | M3-F08-AC01, M3-F08-AC02 |
| M3 | M3-MOD-05 Settlement (DvP) | M3-F09 Settlement approval & trade grid | WBS v3 › Sprint 7; Arch doc › SCO-FR-14, SCO-FR-18, Sequence D; Scope Report › D-16; 05_AC › SE-01, SE-02, SE-07, SE-10, SE-11; UI deck 18-Nov (Step … | M3-F09-US01 | FR-441 … FR-447 (7) | M3-F09-AC01, M3-F09-AC02, M3-F09-AC03, M3-F09-AC04 |
| M3 | M3-MOD-05 Settlement (DvP) | M3-F10 Atomic DvP execution | Scope Report › D-16, T11, T12; Arch doc › SCO-FR-11, Sequence D; 05_AC › SE-03..06, SE-08 | M3-F10-US01 | FR-448 … FR-453 (6) | M3-F10-AC01, M3-F10-AC02, M3-F10-AC03, M3-F10-AC04 |
| M3 | M3-MOD-05 Settlement (DvP) | M3-F11 Settlement failure handling & retry | Scope Report › D-17, §3.4, §5.4; Arch doc › SCO-FR-15, Sequence F; Success Factors › §3, §4.3 | M3-F11-US01 | FR-454 … FR-459 (6) | M3-F11-AC01, M3-F11-AC02, M3-F11-AC03 |
| M3 | M3-MOD-06 Audit, Reconciliation & Traceability | M3-F12 Hash-chained audit trail | Scope Report › D-19, S-11; Arch doc › SCO-FR-12, §8.1; Success Factors › §4.1 | M3-F12-US01 | FR-460 … FR-464 (5) | M3-F12-AC01, M3-F12-AC02 |
| M3 | M3-MOD-06 Audit, Reconciliation & Traceability | M3-F13 Chain ↔ orchestrator reconciliation | Scope Report › D-19, S-17; Arch doc › §8.2, Sequence E; WBS v3 › Sprint 7 | M3-F13-US01 | FR-465, FR-466, FR-467, FR-468 | M3-F13-AC01, M3-F13-AC02 |
| M3 | M3-MOD-06 Audit, Reconciliation & Traceability | M3-F14 Traceability view | Scope Report › T14, D-19; WBS v3 › Sprint 7 | M3-F14-US01 | FR-469, FR-470 | M3-F14-AC01 |
| M3 | M3-MOD-07 Chain instruction processing | M3-F15 Worker signing policy & ChainInstruction processing | Scope Report › D-18, S-03, S-04, S-16, §2.2, §3.3, §3.4; Architecture doc › FR-17, SCO-FR-17 | M3-F15-US01, M3-F15-US02 | FR-321 … FR-329 (9) | M3-F15-AC01, M3-F15-AC02 |
| M4 | M4-MOD-01 UAT & Acceptance | M4-F01 UAT environment readiness & build freeze | WBS v3 › Sprint 8; Environment Readiness › §1, §4, §7; Scope Report › §6.1, §7.2 | M4-F01-US01 | FR-600, FR-601, FR-602, FR-603 | M4-F01-AC01, M4-F01-AC02 |
| M4 | M4-MOD-01 UAT & Acceptance | M4-F02 UAT Wave 1: deal setup through mint (T1–T10) | WBS v3 › Sprint 9; Scope Report › §5.2 (T1–T10); Success Factors › §3, §6.1 | M4-F02-US01 | FR-604, FR-605, FR-606 | M4-F02-AC01, M4-F02-AC02 |
| M4 | M4-MOD-01 UAT & Acceptance | M4-F03 UAT Wave 2: atomic settlement (T11–T14) | WBS v3 › Sprint 10; Scope Report › §5.2 (T11–T14), §5.4; Success Factors › §3, §4 | M4-F03-US01 | FR-607, FR-608, FR-609 | M4-F03-AC01, M4-F03-AC02, M4-F03-AC03 |
| M4 | M4-MOD-01 UAT & Acceptance | M4-F04 End-to-end hardening & regression | WBS v3 › Sprint 8, Sprint 10; Scope Report › §5.1, §5.5; Success Factors › §4.3 | M4-F04-US01 | FR-610, FR-611, FR-612 | M4-F04-AC01, M4-F04-AC02 |
| M4 | M4-MOD-02 Security & Licence Closure | M4-F05 InfoSec re-check & findings closure | Scope Report › §4.2, S-15; WBS v3 › Sprint 7, 9, 10; Success Factors › §4.3 | M4-F05-US01 | FR-613, FR-614 | M4-F05-AC01 |
| M4 | M4-MOD-01 UAT & Acceptance | M4-F06 PoV sign-off, evidence pack & handover | WBS v3 › Sprint 10; Scope Report › §5.5, §7.3; Success Factors › §6 | M4-F06-US01 | FR-615, FR-616, FR-617, FR-618 | M4-F06-AC01 |
| M4 | M4-MOD-02 Security & Licence Closure | M4-F07 Open-source licence compliance gate | ERC3643 Architecture and Legal Disposition (GPL-3.0 T-REX); Scope Report › §8.2 | M4-F07-US01 | FR-619, FR-620, FR-621 | M4-F07-AC01, M4-F07-AC02 |

## 2. Acceptance-criterion-level traceability

| AC | Feature | Milestone | Source reference (priority; scenarios) |
|---|---|---|---|
| M1-F01-AC01 | M1-F01 | M1 | src AC-CAL-01; P1; TS-013 |
| M1-F01-AC02 | M1-F01 | M1 | src AC-CAL-02; P1; TS-014, TS-015 |
| M1-F01-AC03 | M1-F01 | M1 | src AC-CAL-03; P2; TS-016 |
| M1-F01-AC04 | M1-F01 | M1 | src AC-CAL-04; P1; TS-017..019 |
| M1-F01-AC05 | M1-F01 | M1 | src AC-CAL-05; P1; TS-020 |
| M1-F01-AC06 | M1-F01 | M1 | src AC-CAL-06; P2; TS-021 |
| M1-F01-AC07 | M1-F01 | M1 | src AC-CAL-07; P2; TS-022 |
| M1-F01-AC08 | M1-F01 | M1 | src AC-CAL-08; P2; TS-023..025 |
| M1-F01-AC09 | M1-F01 | M1 | src AC-CAL-11; P2; TS-029..032 |
| M1-F01-AC10 | M1-F01 | M1 | src AC-CAL-12; P2; TS-033..041 |
| M1-F02-AC01 | M1-F02 | M1 | src AC-CAL-09; P1; TS-026, TS-027 |
| M1-F02-AC02 | M1-F02 | M1 | src AC-CAL-10; P1; TS-028 |
| M1-F03-AC01 | M1-F03 | M1 | src AC-TAX-01; P1; TS-042, TS-043 |
| M1-F03-AC02 | M1-F03 | M1 | src AC-TAX-02; P1; TS-044, TS-045 |
| M1-F03-AC03 | M1-F03 | M1 | src AC-TAX-13; P1; TS-081..084 |
| M1-F03-AC04 | M1-F03 | M1 | src AC-TAX-21; P2; TS-107, TS-108 |
| M1-F03-AC05 | M1-F03 | M1 | src AC-TAX-22; P2; TS-109 |
| M1-F03-AC06 | M1-F03 | M1 | src AC-TAX-23; P1; TS-110..112 |
| M1-F04-AC01 | M1-F04 | M1 | src AC-TAX-04; P1; TS-046..049 |
| M1-F04-AC02 | M1-F04 | M1 | src AC-TAX-05; P1; TS-050..054 |
| M1-F04-AC03 | M1-F04 | M1 | src AC-TAX-06; P1; TS-055..059 |
| M1-F04-AC04 | M1-F04 | M1 | src AC-TAX-07; P1; TS-060..063 |
| M1-F05-AC01 | M1-F05 | M1 | src AC-TAX-08; P1; TS-064, TS-065 |
| M1-F05-AC02 | M1-F05 | M1 | src AC-TAX-09; P1; TS-066, TS-067 |
| M1-F05-AC03 | M1-F05 | M1 | src AC-TAX-10; P1; TS-068..072 |
| M1-F05-AC04 | M1-F05 | M1 | src AC-TAX-11; P1; TS-073..076 |
| M1-F05-AC05 | M1-F05 | M1 | src AC-TAX-12; P1; TS-077..080 |
| M1-F06-AC01 | M1-F06 | M1 | src AC-TAX-14; P1; TS-085..088 |
| M1-F06-AC02 | M1-F06 | M1 | src AC-TAX-15; P1; TS-089..092 |
| M1-F06-AC03 | M1-F06 | M1 | src AC-TAX-16; P1; TS-093..099 |
| M1-F06-AC04 | M1-F06 | M1 | src AC-TAX-24; P1; TS-113..118 |
| M1-F07-AC01 | M1-F07 | M1 | src AC-TAX-17; P1; TS-100, TS-101 |
| M1-F07-AC02 | M1-F07 | M1 | src AC-TAX-18; P2; TS-102, TS-103 |
| M1-F08-AC01 | M1-F08 | M1 | src AC-TAX-19; P1; TS-104 |
| M1-F08-AC02 | M1-F08 | M1 | src AC-TAX-20; P1; TS-105, TS-106 |
| M1-F09-AC01 | M1-F09 | M1 | src AC-JUR-01; P1; TS-119 |
| M1-F09-AC02 | M1-F09 | M1 | src AC-JUR-02; P1; TS-120..122 |
| M1-F09-AC03 | M1-F09 | M1 | src AC-JUR-03; P1; TS-123, TS-124 |
| M1-F09-AC04 | M1-F09 | M1 | src AC-JUR-06; P1; TS-128, TS-129 |
| M1-F09-AC05 | M1-F09 | M1 | src AC-JUR-07; P1; TS-130 |
| M1-F09-AC06 | M1-F09 | M1 | src AC-JUR-09; P1; TS-132 |
| M1-F10-AC01 | M1-F10 | M1 | src AC-JUR-04; P1; TS-125, TS-126 |
| M1-F10-AC02 | M1-F10 | M1 | src AC-JUR-05; P1; TS-127 |
| M1-F10-AC03 | M1-F10 | M1 | src AC-JUR-08; P1; TS-131 |
| M1-F11-AC01 | M1-F11 | M1 | src derived: WBS v3 Sprint 2 and Sprint 3 evidence "recorded demo (sign-in -> Deal Calendar ... |
| M1-F11-AC02 | M1-F11 | M1 | src derived: Scope D-02 done-when "session events audited"; P1 |
| M1-F11-AC03 | M1-F11 | M1 | src derived: Scope D-02 done-when "unauthenticated ... call is refused"; P1 |
| M1-F11-AC04 | M1-F11 | M1 | src derived: D-002; P1 |
| M1-F12-AC01 | M1-F12 | M1 | src derived: WBS v3 Sprint 3 "workflow navigation (phases, step status, Back/Continue |
| M1-F12-AC02 | M1-F12 | M1 | src derived: WBS v3 Sprint 3 "deal header"; P1 |
| M1-F12-AC03 | M1-F12 | M1 | src derived: WBS v3 Sprint 3 "save/resume drafts"; P1 |
| M1-F12-AC04 | M1-F12 | M1 | src derived: WBS v3 Sprint 3 note "post-deployment fields (contract address, DTI |
| M1-F12-AC05 | M1-F12 | M1 | src derived: WBS v3 Sprint 3 evidence "audit records"; Scope T1 "deal events audited"; P1 |
| M1-F13-AC01 | M1-F13 | M1 | Withdrawn, D-038; src derived: Scope D-06 "rule content changes without a code release" |
| M1-F13-AC02 | M1-F13 | M1 | src derived: WBS v3 Sprint 3 "evaluated by eWpG/BaFin v1 rules, obligations preview (total/blocking |
| M1-F13-AC03 | M1-F13 | M1 | src derived: Scope D-05 done-when and T2; P2 |
| M1-F14-AC01 | M1-F14 | M1 | src derived: Scope D-01 done-when; P1 |
| M1-F14-AC02 | M1-F14 | M1 | src derived: Scope S-05 verified-by; P1 |
| M1-F14-AC03 | M1-F14 | M1 | src derived: Scope S-01 verified-by; P1 |
| M1-F14-AC04 | M1-F14 | M1 | src derived: Scope S-09 verified-by; P2 |
| M1-F14-AC05 | M1-F14 | M1 | src derived: Scope S-13 verified-by; P2 |
| M2-F01-AC01 | M2-F01 | M2 | src AC-OKTA-01; P1; TS-001..004 |
| M2-F01-AC02 | M2-F01 | M2 | src AC-OKTA-02; P1; TS-005..006 |
| M2-F01-AC03 | M2-F01 | M2 | src AC-OKTA-03; P1; TS-007..008 |
| M2-F01-AC04 | M2-F01 | M2 | src AC-OKTA-04; P1; TS-009..012 |
| M2-F01-AC05 | M2-F01 | M2 | src AC-OKTA-05; P1; TS-013..016 |
| M2-F01-AC06 | M2-F01 | M2 | src AC-OKTA-06; P1; TS-017..020 |
| M2-F02-AC01 | M2-F02 | M2 | src AC-OKTA-07; P1; TS-021..025 |
| M2-F02-AC02 | M2-F02 | M2 | src AC-OKTA-08; P1; TS-026..029 |
| M2-F02-AC03 | M2-F02 | M2 | src AC-OKTA-09; P1; TS-030..033 |
| M2-F02-AC04 | M2-F02 | M2 | src AC-OKTA-10; P1; TS-034..036 |
| M2-F03-AC01 | M2-F03 | M2 | src AC-STK-01; P1; TS-037..038 |
| M2-F03-AC02 | M2-F03 | M2 | src AC-STK-02; P1; TS-039..040 |
| M2-F03-AC03 | M2-F03 | M2 | src AC-STK-03; P1; TS-041..043 |
| M2-F04-AC01 | M2-F04 | M2 | src AC-STK-04; P1; TS-044..046 |
| M2-F04-AC02 | M2-F04 | M2 | src AC-STK-05; P1; TS-047..049 |
| M2-F04-AC03 | M2-F04 | M2 | src AC-STK-06; P1; TS-050..053 |
| M2-F05-AC01 | M2-F05 | M2 | src AC-STK-07; P1; TS-054..056 |
| M2-F05-AC02 | M2-F05 | M2 | src AC-STK-08; P1; TS-057..059 |
| M2-F05-AC03 | M2-F05 | M2 | src AC-STK-09; P1; TS-060..063 |
| M2-F05-AC04 | M2-F05 | M2 | src AC-STK-10; P1; TS-064..066 |
| M2-F05-AC05 | M2-F05 | M2 | src AC-STK-11; P1; TS-067..068 |
| M2-F05-AC06 | M2-F05 | M2 | src AC-STK-12; P1; TS-069..070 |
| M2-F06-AC01 | M2-F06 | M2 | src AC-TRC-01; P1; TS-071..072 |
| M2-F06-AC02 | M2-F06 | M2 | src AC-TRC-02; P1; TS-073 |
| M2-F06-AC03 | M2-F06 | M2 | src AC-TRC-03; P1; TS-074 |
| M2-F06-AC04 | M2-F06 | M2 | src AC-TRC-04; P1; TS-075..076 |
| M2-F07-AC01 | M2-F07 | M2 | src AC-TRC-05; P2; TS-077..079 |
| M2-F07-AC02 | M2-F07 | M2 | src AC-TRC-06; P1; TS-080 |
| M2-F07-AC03 | M2-F07 | M2 | src AC-TRC-07; P1; TS-081..083 |
| M2-F08-AC01 | M2-F08 | M2 | src AC-ALLOC-01; P1; TS-084 |
| M2-F08-AC02 | M2-F08 | M2 | src AC-ALLOC-02; P1; TS-085 |
| M2-F08-AC03 | M2-F08 | M2 | src AC-ALLOC-03; P2; TS-086 |
| M2-F08-AC04 | M2-F08 | M2 | src AC-ALLOC-04; P2; TS-087 |
| M2-F08-AC05 | M2-F08 | M2 | src AC-ALLOC-05; P2; TS-088 |
| M2-F08-AC06 | M2-F08 | M2 | src AC-ALLOC-06; P1; TS-089 |
| M2-F09-AC01 | M2-F09 | M2 | src AC-ALLOC-07; P1; TS-090 |
| M2-F09-AC02 | M2-F09 | M2 | src AC-ALLOC-08; P1; TS-091 |
| M2-F09-AC03 | M2-F09 | M2 | src AC-ALLOC-09; P1; TS-092 |
| M2-F09-AC04 | M2-F09 | M2 | src AC-ALLOC-10; P1; TS-093 |
| M2-F09-AC05 | M2-F09 | M2 | src AC-ALLOC-12; P1; TS-095 |
| M2-F10-AC01 | M2-F10 | M2 | src AC-ALLOC-11; P2; TS-094 |
| M2-F10-AC02 | M2-F10 | M2 | src AC-ALLOC-13; P2; TS-096 |
| M2-F11-AC01 | M2-F11 | M2 | src AC-STK-E2E-01; P1; TS-097 |
| M2-F11-AC02 | M2-F11 | M2 | src AC-STK-E2E-02; P1; TS-098..099 |
| M2-F11-AC03 | M2-F11 | M2 | src AC-TRC-E2E-01; P1; TS-100 |
| M2-F11-AC04 | M2-F11 | M2 | src AC-TRC-E2E-02; P1; TS-101..102 |
| M2-F11-AC05 | M2-F11 | M2 | src AC-ALLOC-E2E-01; P1; TS-103 |
| M2-F11-AC06 | M2-F11 | M2 | src AC-ALLOC-E2E-02; P1; TS-104 |
| M2-F12-AC01 | M2-F12 | M2 | src Scope D-07; derived |
| M2-F12-AC02 | M2-F12 | M2 | src WBS Sprint 4 evidence; derived |
| M2-F13-AC01 | M2-F13 | M2 | src T7, D-08; derived |
| M2-F13-AC02 | M2-F13 | M2 | src WBS Sprint 5; derived |
| M2-F14-AC01 | M2-F14 | M2 | src T8, D-08; derived |
| M2-F14-AC02 | M2-F14 | M2 | src S-02; derived |
| M2-F14-AC03 | M2-F14 | M2 | src FR-13, T10 precondition; derived |
| M2-F15-AC01 | M2-F15 | M2 | src D-12, FR-08; derived |
| M2-F15-AC02 | M2-F15 | M2 | src T6; derived |
| M2-F17-AC01 | M2-F17 | M2 | src S-01..S-14, S-16; derived |
| M2-F17-AC02 | M2-F17 | M2 | src §4.2, WBS Sprint 5; derived |
| M3-F01-AC01 | M3-F01 | M3 | src 05_AC RV-01; P1 |
| M3-F01-AC02 | M3-F01 | M3 | src AC-TRC-07; P1 |
| M3-F01-AC03 | M3-F01 | M3 | src 05_AC RV-03; P3 |
| M3-F01-AC04 | M3-F01 | M3 | src 05_AC RV-02; P2; D-013 |
| M3-F02-AC01 | M3-F02 | M3 | src Scope T3; P1 |
| M3-F02-AC02 | M3-F02 | M3 | src Scope T4, as amended by D-023; P1 |
| M3-F02-AC03 | M3-F02 | M3 | src 05_AC OB-04; P2 |
| M3-F02-AC04 | M3-F02 | M3 | src Scope §5.3 / SC; P1; D-012 |
| M3-F02-AC05 | M3-F02 | M3 | src 05_AC OB-06; P2 |
| M3-F04-AC01 | M3-F04 | M3 | src 05_AC SO-01; P1 |
| M3-F04-AC02 | M3-F04 | M3 | src 05_AC SO-02; P2 |
| M3-F04-AC03 | M3-F04 | M3 | src 05_AC SO-04 / AC-TRC-07; P1 |
| M3-F04-AC04 | M3-F04 | M3 | src 05_AC SO-05; P1 |
| M3-F04-AC05 | M3-F04 | M3 | src 05_AC SO-07; P1 |
| M3-F05-AC01 | M3-F05 | M3 | src 05_AC CG-01; P1 |
| M3-F05-AC02 | M3-F05 | M3 | src 05_AC CG-02; P1 |
| M3-F05-AC03 | M3-F05 | M3 | src 05_AC CG-07; P2 |
| M3-F05-AC04 | M3-F05 | M3 | src Discussions V3; P2 |
| M3-F05-AC05 | M3-F05 | M3 | src 05_AC CG-04; P2; D-019 |
| M3-F06-AC01 | M3-F06 | M3 | src T10; P1 |
| M3-F06-AC02 | M3-F06 | M3 | src 05_AC MI-01; P1 |
| M3-F06-AC03 | M3-F06 | M3 | src 05_AC MI-08; P1 |
| M3-F06-AC04 | M3-F06 | M3 | src 05_AC MI-07; P3 |
| M3-F07-AC01 | M3-F07 | M3 | src T9; P1 |
| M3-F07-AC02 | M3-F07 | M3 | src 05_AC MI-02; P1 |
| M3-F07-AC03 | M3-F07 | M3 | src 05_AC MI-05/MI-06; P1 |
| M3-F07-AC04 | M3-F07 | M3 | src 05_AC MI-03/MI-04; P1 |
| M3-F08-AC01 | M3-F08 | M3 | src SCO-FR-10; P1 |
| M3-F08-AC02 | M3-F08 | M3 | src S-19; P2 |
| M3-F09-AC01 | M3-F09 | M3 | src T13; P1 |
| M3-F09-AC02 | M3-F09 | M3 | src T13; P1 |
| M3-F09-AC03 | M3-F09 | M3 | src 05_AC SE-01; P1 |
| M3-F09-AC04 | M3-F09 | M3 | src 05_AC SE-11; P1; D-025 |
| M3-F10-AC01 | M3-F10 | M3 | src T11; P1 |
| M3-F10-AC02 | M3-F10 | M3 | src T12; P1 |
| M3-F10-AC03 | M3-F10 | M3 | src 05_AC SE-04; P1 |
| M3-F10-AC04 | M3-F10 | M3 | src 05_AC SE-03; P1 |
| M3-F11-AC01 | M3-F11 | M3 | src T12; P1 |
| M3-F11-AC02 | M3-F11 | M3 | src Scope §3.4; P1 |
| M3-F11-AC03 | M3-F11 | M3 | src Scope §5.4; P1 |
| M3-F12-AC01 | M3-F12 | M3 | src S-11; P1 |
| M3-F12-AC02 | M3-F12 | M3 | src SCO-FR-12; P1 |
| M3-F13-AC01 | M3-F13 | M3 | src S-17; P1 |
| M3-F13-AC02 | M3-F13 | M3 | src Success Factors §4.3; P1 |
| M3-F14-AC01 | M3-F14 | M3 | src T14; P1 |
| M3-F15-AC01 | M3-F15 | M3 | src D-18, S-04; derived |
| M3-F15-AC02 | M3-F15 | M3 | src S-16, §3.4; derived |
| M4-F01-AC01 | M4-F01 | M4 | src WBS Sprint 8; P1 |
| M4-F01-AC02 | M4-F01 | M4 | src Scope §6.5; P2 |
| M4-F02-AC01 | M4-F02 | M4 | src Scope §5.2; P1 |
| M4-F02-AC02 | M4-F02 | M4 | src Scope §5.5; P1 |
| M4-F03-AC01 | M4-F03 | M4 | src Scope T11–T14; P1 |
| M4-F03-AC02 | M4-F03 | M4 | src Success Factors §4.2; P1 |
| M4-F03-AC03 | M4-F03 | M4 | src Success Factors §4.3; P1 |
| M4-F04-AC01 | M4-F04 | M4 | src Success Factors §4.3; P2 |
| M4-F04-AC02 | M4-F04 | M4 | src Scope §7.2; P1 |
| M4-F05-AC01 | M4-F05 | M4 | src Scope §4.2; P1 |
| M4-F06-AC01 | M4-F06 | M4 | src Success Factors §6.2; P1 |
| M4-F07-AC01 | M4-F07 | M4 | src Legal Disposition › Controls; P1 |
| M4-F07-AC02 | M4-F07 | M4 | src Legal Disposition › Controls; P2 |

## 3. Source workbook coverage (M1/M2 baseline)
Every finalized-workbook acceptance criterion maps to exactly one PRD acceptance criterion: M1 – AC-CAL-01..12, AC-TAX-01, 02, 04..24 (AC-TAX-03 absent in source, D-007), AC-JUR-01..09 (44); M2 – AC-OKTA-01..10, AC-STK-01..12, AC-TRC-01..07, AC-ALLOC-01..13 and the six E2E ACs (48). Verified by script at generation time (0 missing, 0 duplicates).

