# Source Inventory

Source folder: `/source` (project root). 11 files were found: the two finalized milestone workbooks (M1, M2) plus 9 reference documents. The task brief anticipated about 11 reference documents in addition to the M1/M2 workbook, so up to 2 documents may be missing from the folder (see §4). All were read in full; the UI deck was re-read page by page on 2026-12-09 (see §4). Text was extracted programmatically (python-docx, openpyxl, pypdf) and analysed per document; no SharePoint links were provided or needed.
Last updated: 2026-12-09.

## 1. Primary reference – finalized M1 and M2 (source of truth for M1/M2)
| Ref | File | Content | Version / date | Authority | Used for |
|---|---|---|---|---|---|
| S-M1 | `M1 Test Scenarios and Acceptance Criteria.xlsx` | Sheets: Dashboard; Test Scenarios (TS-013..TS-132, 120 scenarios); Acceptance Criteria (44 ACs). Modules: Deal Calendar (CAL), Termsheet (TAX), Jurisdictional Requirements Profile (JUR). All 120 scenarios Passed, all ACs Met | not stated | Finalized – baseline for M1 | M1-F01..F10 |
| S-M2 | `M2 Test Scenarios and Acceptance Criteria.xlsx` | Sheets: Dashboard; Test Scenarios (TS-001..TS-104, 104 scenarios); Acceptance Criteria (48 ACs). Modules: Okta Login (OKTA), Stakeholders (STK), Transfer Controls (TRC), Allocation & Issuance Preparation (ALLOC), End-to-End. All Not Executed / Pending | not stated | Finalized – baseline for M2 | M2-F01..F11 |

## 2. Project reference documents (9 found; ~11 expected)
| Ref | File | Content | Version / date | Authority | Used for |
|---|---|---|---|---|---|
| S-01 | `01_Scope Report_v1.0.docx` | Build contract for the 10-week POV: scope, architecture/stack, developer work items D-01..D-20, contract requirements, security controls S-01..S-19, QA scope and acceptance tests T1..T14, DevOps, DoD, milestone gates, open items and contradictions | v1.0, 28-Oct-2026 (NTT Data for S&P Global); unsigned | High for scope/controls; milestone dates superseded by S-WBS | Scope, security, non-functional, M2–M4 derived features |
| S-02 | `02_SCO_Architecture_Document_v1.0.docx` | Technical specification: modules, components, 11-step flow, contracts, DvP, sequences A–G, SCO-FR-0..FR-19, NFR-01..06, security/audit/indexing, deployment; reviewer comments embedded (decisions) | v1.0, 28-Oct-2026; sections 7–9 WIP | High; reviewer-comment decisions (Identity Registry, DVD Transfer Manager, investor acceptance from own wallet) override diagram text | Architecture, M2–M3 derived features |
| S-03 | `03_Success_Factors_SCO_v1.0.docx` | Success framework, volume/quality/financial matrices, UAT acceptance, performance targets | v1.0, 28-Oct-2026; unsigned | Targets confirmed (D-021) | KPIs, NFRs, M4 |
| S-04 | `04_Environment_Readiness_v1.0.docx` | Environment, infrastructure, stack, dependencies, data stores, access/security, observability, readiness status (as of 13-Oct), open items | v1.0, 28-Oct-2026 | Supporting; several internal conflicts | NFRs, integrations, M1-F14, M4-F01 |
| S-05 | `05_Acceptance-Criteria_v1.0.xlsx` | QA pack for the front end: 129 scenarios / 189 ACs across Deal Calendar and Steps 1–11; Dashboard says v1.1 (28-Oct-2026); open questions Q9–Q19 | file v1.0 / dashboard v1.1 | Older than the finalized workbooks; supporting for M3 and for gaps | M3 derived ACs; D-024/D-025 |
| S-06 | `ERC3643_Architecture_and_Legal_Disposition - GPL.30 T-REX.docx` | Licensing and architecture disposition for T-REX (GPL-3.0), excluded NonCommercial modules, gate | issued for approval 5-Nov-2026 | Proposed decision | M4-F07, D-022 |
| S-07 | `Phase1 and Phase 2 Discussions.xlsx` | Change log by screen: sheets V1, V2, V3, V4-DemoCall with pointer, date, status, suggester | 20-Nov..30-Nov-2026; V4 dated 12-Feb (year 2026 as written, anomalous) | Decision log; "Implemented" items are reflected in workbooks; "Pending"/"to be implemented" items logged as CRs | Discussion items reviewed; outcomes in D-008..D-013, D-033 |
| S-08 | `SOC_WBS_Client_Delivery_Plan_v3_Sprint2_Rebaseline (1).xlsx` | Weekly sprint plan, milestones M0–M4, Gantt, revision notes, planning assumptions | v3 rebaseline (Sprint 2 from 16-Nov) | Latest schedule and milestone definition | Milestone structure (D-001), M2–M4 |
| S-09 | `S&P global UI Screens 18th nov.pdf` | 15 UI screens: Deal Calendar, 13-step wizard, Investor Portal | 18-Nov-2026 | Design reference; earlier mock-up – final workbooks win where they differ (D-005) | Step order (D-004), UI expectations |

Only the 9 files above exist in the folder besides the two workbooks. No SharePoint links were provided.

## 3. Other repository material reviewed
`/docs/guidelines/` (test design guidelines: TA-one-tc-one-test.md, context-lake-read.md, test-design-guideline.md) – testing guidance, not product requirements; used only to shape `06-quality/Testing_Strategy.md` conventions. Preserved unchanged.

## 4. Access limitations
| Item | Limitation | Impact |
|---|---|---|
| Expected reference documents | Brief expected ~11 reference documents; 9 were found (documents 01–05, ERC-3643 legal disposition, discussions log, WBS, UI deck) | Referenced but not supplied: the "detailed delivery plan", Technical Specification sections 3.2/3.3. The role matrix is not applicable (single user, D-003) |
| S-09 UI Screens PDF | Resolved 2026-12-09: all 15 pages rendered (PyMuPDF) and inspected | Step order and step names confirmed (D-004); the deck is an earlier mock-up and the final workbooks win where they differ (D-005) |
| UAT scripts T1–T14 | Referenced by S-01/S-03/S-08 but not in the folder | Not required: the acceptance-criteria scripts are the only UAT reference (D-030) |
| "Detailed delivery plan" | Referenced by S-08 ("separate detailed delivery plan") but not supplied | Scope/AC detail by sprint unavailable |
| Agreed role matrix | Referenced in S-05 (DC-04) but not supplied | Not applicable: POV is a single user with no roles (D-003) |
| Spec sections 3.2, 3.3.1–3.3.3, 7 | Referenced by S-05 ("Section 3.3.1" etc.) but not supplied | Older rules not reconcilable |

## 5. Source priority applied
1. Explicitly confirmed business decisions: the product-owner answers of 2026-12-09 (Master PRD §10.2, D-001..D-037), then items marked Implemented in S-07.
2. Finalized M1/M2 workbooks for their scope.
3. Latest agreed requirements in reference documents: S-08 (v3 rebaseline) for milestones; S-01/S-02 for scope/architecture (with S-02 reviewer comments as decisions); S-07 pending items logged as change requests, not baselined.
4. Supporting/historical: S-05 (older QA pack), S-04 readiness, S-03 proposed targets.
