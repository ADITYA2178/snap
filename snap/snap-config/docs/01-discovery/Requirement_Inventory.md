# Requirement Inventory

Generated from `/docs/02-master-prd/Master_PRD.md` (the PRD is authoritative; regenerate this file whenever the PRD changes). Priority/status come from each feature's attribute table.

## 1. Summary

| Milestone | Name | Features | Functional requirements | Business rules | Acceptance criteria |
|---|---|---|---|---|---|
| M1 | Deal Setup & Jurisdiction Profile | 14 | 71 | 44 | 61 |
| M2 | Identity, Stakeholders, Transfer Controls, Allocation & Deployment | 16 | 125 | 43 | 59 |
| M3 | Review, Obligations, Sign-off, Mint & Atomic Settlement | 15 | 80 | 24 | 47 |
| M4 | Hardening, UAT & PoV Acceptance | 7 | 22 | 3 | 13 |
| **Total** | | 52 | 298 | 114 | 180 |

Non-functional requirements (NFR-001..NFR-031) are registered in `/docs/06-quality/NFR.md`. Confirmed decisions are logged in Master PRD §10.2.

## 2. Feature register

| Feature | Name | Module | Type | MoSCoW | Status | Source |
|---|---|---|---|---|---|---|
| M1-F01 | Deal Calendar browse | M1-MOD-01 Deal Calendar | New | Must | Baselined – final workbook (D-006) | M1 Test Scenarios and Acceptance Criteria › Acceptance Criteria / Test Scenarios › CAL-01..08, CAL-11, CAL-12 (TS-013..025, TS-029..041); WBS v3 › Sprint 2 |
| M1-F02 | Open existing deal & create new deal | M1-MOD-01 Deal Calendar | New | Must | Baselined – finalized workbook | M1 Test Scenarios and Acceptance Criteria › CAL-09, CAL-10 (TS-026..028); WBS v3 › Sprint 2 (Create New Deal -> draft) |
| M1-F03 | Termsheet workspace, auto-generated values & step gating | M1-MOD-02 Termsheet | New | Must | Baselined – final workbook (D-006) | M1 Test Scenarios and Acceptance Criteria › TAX-01, TAX-02, TAX-13, TAX-21, TAX-22, TAX-23 (TS-042..045, TS-081..084, TS-107..112); WBS v3 › Sprint 2–3 |
| M1-F04 | Identifier, ISIN & LEI validation | M1-MOD-02 Termsheet | New | Must | Baselined – finalized workbook | M1 Test Scenarios and Acceptance Criteria › TAX-04, TAX-05, TAX-06, TAX-07 (TS-046..063) |
| M1-F05 | Economic terms validation | M1-MOD-02 Termsheet | New | Must | Baselined – final workbook (D-006) | M1 Test Scenarios and Acceptance Criteria › TAX-08..TAX-12 (TS-064..080); Discussions › V2 (Implemented items) |
| M1-F06 | Maturity, classification & enumerated fields | M1-MOD-02 Termsheet | New | Must | Baselined – final workbook (D-006) | M1 Test Scenarios and Acceptance Criteria › TAX-14, TAX-15, TAX-16, TAX-24 (TS-085..099, TS-113..118); Discussions › V2 (Implemented) |
| M1-F07 | DLT / tokenised-issuance section | M1-MOD-02 Termsheet | New | Must | Baselined – final workbook (D-006) | M1 Test Scenarios and Acceptance Criteria › TAX-17, TAX-18 (TS-100..103); WBS v3 › Sprint 3 (DLT/tokenised-issuance sections) |
| M1-F08 | BDT validation & normalization panel | M1-MOD-02 Termsheet | New | Must | Baselined – finalized workbook | M1 Test Scenarios and Acceptance Criteria › TAX-19, TAX-20 (TS-104..106); WBS v3 › Sprint 2–3 (BDT normalization service, panel) |
| M1-F09 | Jurisdictional profile questionnaire & DLT gating | M1-MOD-03 Jurisdictional Requirements Profile | New | Must | Baselined – final workbook (D-006) | M1 Test Scenarios and Acceptance Criteria › JUR-01, JUR-02, JUR-03, JUR-06, JUR-07, JUR-09 (TS-119..124, TS-128..130, TS-132); WBS v3 › Sprint 3 |
| M1-F10 | Transferability rule & obligations preview | M1-MOD-03 Jurisdictional Requirements Profile | New | Must | Baselined – finalized workbook | M1 Test Scenarios and Acceptance Criteria › JUR-04, JUR-05, JUR-08 (TS-125..127, TS-131); WBS v3 › Sprint 3 |
| M1-F11 | Sign-in with demo credentials & session audit | M1-MOD-04 Platform Foundation | New | Must | Derived – non-workbook sources | WBS v3 › Sprint 2 (sign in with demo credentials, no Okta; session audit); Scope Report › D-02, T1, S-06; M1 workbook Dashboard subtitle (D-002) |
| M1-F12 | Workflow navigation, deal header & draft save/resume | M1-MOD-04 Platform Foundation | New | Must | Derived – non-workbook sources | WBS v3 › Sprint 3 (workflow navigation, deal header, save/resume drafts, deal audit; post-deployment fields read-only); M1 workbook › TAX-01, JUR-06 context |
| M1-F13 | German-law obligations derivation (no rule engine) | M1-MOD-04 Platform Foundation | New | Must | Derived – non-workbook sources; Confirmed (D-038) | WBS v3 › Sprint 2–3 (obligations from eWpG/BaFin; obligations preview persisted); Scope Report › D-05, T2 |
| M1-F14 | Environments, CI/CD & key vault baseline | M1-MOD-04 Platform Foundation | New | Must | Derived – non-workbook sources | Scope Report › D-01, S-01, S-05, S-06, S-09, S-13, §6; WBS v3 › Sprint 2 (dev env, CI/CD in S&P env, key vault dev) |
| M2-F01 | Okta sign-in redirect & SSO session establishment | M2-MOD-01 Authentication (Okta) | Enhancement of M1-F11 | Must | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) | M2 workbook › Acceptance Criteria / Test Scenarios › OKTA-01..06 (TS-001..TS-020); WBS Sprint 4; Scope D-02, S-06 |
| M2-F02 | Okta password & Okta Verify MFA authentication | M2-MOD-01 Authentication (Okta) | Enhancement of M1-F11 | Must | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) | M2 workbook › Acceptance Criteria / Test Scenarios › OKTA-07..10 (TS-021..TS-036); WBS Sprint 4 |
| M2-F03 | Stakeholder role cards & derived registrar | M2-MOD-02 Stakeholders | New | Must | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) | M2 workbook › Acceptance Criteria / Test Scenarios › STK-01, STK-02, STK-03 (TS-037..TS-043); Discussions V2 (Stakeholder Page), V4 |
| M2-F04 | Stakeholder field validation | M2-MOD-02 Stakeholders | New | Must | Baselined – finalized workbook | M2 workbook › Acceptance Criteria / Test Scenarios › STK-04, STK-05, STK-06 (TS-044..TS-053) |
| M2-F05 | Uniqueness, wallet counter & step progression | M2-MOD-02 Stakeholders | New | Must | Baselined – finalized workbook | M2 workbook › Acceptance Criteria / Test Scenarios › STK-07..STK-12 (TS-054..TS-070) |
| M2-F06 | Eligibility policy & lock-up controls | M2-MOD-03 Transfer Controls | New | Must | Baselined – finalized workbook | M2 workbook › Acceptance Criteria / Test Scenarios › TRC-01..TRC-04 (TS-071..TS-076); Discussions V2, V3 (Transfer Control Page) |
| M2-F07 | Transfer notes, compliance controls & step completion | M2-MOD-03 Transfer Controls | New | Must | Baselined – finalized workbook | M2 workbook › Acceptance Criteria / Test Scenarios › TRC-05..TRC-07 (TS-077..TS-083); WBS Sprint 4 note |
| M2-F08 | Allocation record & system-generated fields | M2-MOD-04 Allocation & Issuance Preparation | New | Must | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) | M2 workbook › Acceptance Criteria / Test Scenarios › ALLOC-01..ALLOC-06 (TS-084..TS-089); Discussions V2 (Allocation Page) |
| M2-F09 | Allocation rows, validation & reconciliation | M2-MOD-04 Allocation & Issuance Preparation | New | Must | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) | M2 workbook › Acceptance Criteria / Test Scenarios › ALLOC-07, 08, 09, 10, 12 (TS-090..TS-093, TS-095); Scope D-11, S-08 |
| M2-F10 | Allocation file upload & draft persistence | M2-MOD-04 Allocation & Issuance Preparation | New | Should | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) | M2 workbook › Acceptance Criteria / Test Scenarios › ALLOC-11, ALLOC-13 (TS-094, TS-096); WBS Sprint 5 |
| M2-F11 | Cross-step journey integrity Deal Calendar→Allocation→Review | M2-MOD-05 End-to-end journeys | New | Must | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) | M2 workbook › Acceptance Criteria / Test Scenarios › STK-E2E-01/02, TRC-E2E-01/02, ALLOC-E2E-01/02 (TS-097..TS-104) |
| M2-F12 | Rule-to-capability mapping & token configuration assembly | M2-MOD-06 Contract configuration & deployment | New | Must | Derived – non-workbook sources | Scope Report › D-07, §2.2, §3.2; Architecture doc › FR-04, FR-06; WBS Sprint 4 |
| M2-F13 | Pre-deployment validation (deploy gate) | M2-MOD-06 Contract configuration & deployment | New | Must | Derived – non-workbook sources | Scope Report › D-08, T7; Architecture doc › FR-05; WBS Sprint 5 |
| M2-F14 | ERC-3643 suite deployment to Polygon Amoy via orchestrator & chain adapter | M2-MOD-06 Contract configuration & deployment | New | Must | Derived – non-workbook sources | Scope Report › D-08, T8, S-02, §2.2, §3.3; Architecture doc › FR-06, FR-13; WBS Sprint 5; Discussions V3 (Code Deployment naming) |
| M2-F15 | Allocated-investor on-chain registration | M2-MOD-06 Contract configuration & deployment | New | Must | Derived – non-workbook sources | Scope Report › D-12, T6; Architecture doc › FR-08, Sequence B; WBS Sprint 5 |
| M2-F17 | InfoSec review evidence pack | M2-MOD-07 Security gate | New | Must | Derived – non-workbook sources | Scope Report › §4.1 S-01..S-14, S-16, §4.2; WBS Sprint 4–5; Environment Readiness §5 (InfoSec evidence pack); Success Factors §4.3 |
| M3-F01 | Review step | M3-MOD-01 Review & Obligations | New | Must | Derived – non-workbook sources; Confirmed (D-004, D-013) | WBS v3 › Sprint 6; Scope Report › D-13; 05_AC › RV-01..03; UI deck 18-Nov › Step 6 Review |
| M3-F02 | Obligations resolution & overrides | M3-MOD-01 Review & Obligations | Enhancement of M1-F13 (obligation evaluation becomes resolvable) | Must | Derived – non-workbook sources; Confirmed (D-012, D-023) | Scope Report › D-10, T3, T4, FR-03; WBS v3 › Sprint 6; Arch doc › SCO-FR-02/03/05; 05_AC › OB-01..06; UI deck 18-Nov › Step 7 Obligations |
| M3-F03 | Rule-pack list, versions & configuration view (Withdrawn) | M3-MOD-01 Review & Obligations | Enhancement of M1-F13 | Won't (this release) | Withdrawn (D-038) | Scope Report › D-20, D-06; WBS v3 › Gantt workstream D |
| M3-F04 | Issuance sign-off & terms lock | M3-MOD-02 Sign-off | New | Must | Derived – non-workbook sources; Confirmed (D-003, D-024) | Scope Report › D-13; WBS v3 › Sprint 6; 05_AC › SO-01..08; AC-TRC-07; Discussions › V3 (Sign off Page); UI deck 18-Nov › Step 9 Sign-off |
| M3-F05 | Smart Contract Code Preview & export | M3-MOD-03 Contract Code | Enhancement of M2-F12/M2-F14 (exposes back-end generation in the UI) | Must | Derived – non-workbook sources; Confirmed (D-019, D-028) | WBS v3 › Sprint 5 note, Sprint 7; 05_AC › CG-01..08; Scope Report › D-07/D-08; UI deck 18-Nov › Steps 8 and 10 |
| M3-F06 | Mint preparation & readiness | M3-MOD-04 Mint | New | Must | Derived – non-workbook sources; Confirmed (D-005) | Scope Report › D-14, T9, T10; WBS v3 › Sprint 7; 05_AC › MI-01, MI-07, MI-08; UI deck 18-Nov › Step 11 Mint Preparation & Execution |
| M3-F07 | Mint execution under B&D approval | M3-MOD-04 Mint | New | Must | Derived – non-workbook sources; Confirmed (D-016, D-017) | Scope Report › D-14, T9, S-04, S-15; Arch doc › SCO-FR-09, Sequence C; WBS v3 › Sprint 5–7; 05_AC › MI-02..06; UI deck 18-Nov › Step 11 |
| M3-F08 | Mock cash funding & gas top-up | M3-MOD-05 Settlement (DvP) | New | Must | Derived – non-workbook sources; Confirmed (D-015) | Scope Report › D-15; Arch doc › SCO-FR-10; WBS v3 › Sprint 4 (mock cash token + test wallets) |
| M3-F09 | Settlement approval & trade grid | M3-MOD-05 Settlement (DvP) | New | Must | Derived – non-workbook sources; Confirmed (D-018, D-020) | WBS v3 › Sprint 7; Arch doc › SCO-FR-14, SCO-FR-18, Sequence D; Scope Report › D-16; 05_AC › SE-01, SE-02, SE-07, SE-10, SE-11; UI deck 18-Nov (Step 12 B&D App… |
| M3-F10 | Atomic DvP execution | M3-MOD-05 Settlement (DvP) | New | Must | Derived – non-workbook sources; Confirmed (D-021) | Scope Report › D-16, T11, T12; Arch doc › SCO-FR-11, Sequence D; 05_AC › SE-03..06, SE-08 |
| M3-F11 | Settlement failure handling & retry | M3-MOD-05 Settlement (DvP) | New | Must | Derived – non-workbook sources | Scope Report › D-17, §3.4, §5.4; Arch doc › SCO-FR-15, Sequence F; Success Factors › §3, §4.3 |
| M3-F12 | Hash-chained audit trail | M3-MOD-06 Audit, Reconciliation & Traceability | Enhancement of M1-F11 (session/deal audit becomes tamper-evident) | Must | Derived – non-workbook sources; Confirmed (D-021, D-036) | Scope Report › D-19, S-11; Arch doc › SCO-FR-12, §8.1; Success Factors › §4.1 |
| M3-F13 | Chain ↔ orchestrator reconciliation | M3-MOD-06 Audit, Reconciliation & Traceability | New | Must | Derived – non-workbook sources | Scope Report › D-19, S-17; Arch doc › §8.2, Sequence E; WBS v3 › Sprint 7 |
| M3-F14 | Traceability view | M3-MOD-06 Audit, Reconciliation & Traceability | New | Must | Derived – non-workbook sources | Scope Report › T14, D-19; WBS v3 › Sprint 7 |
| M3-F15 | Worker signing policy & ChainInstruction processing | M3-MOD-07 Chain instruction processing | New | Must | Derived – non-workbook sources | Scope Report › D-18, S-03, S-04, S-16, §2.2, §3.3, §3.4; Architecture doc › FR-17, SCO-FR-17 |
| M4-F01 | UAT environment readiness & build freeze | M4-MOD-01 UAT & Acceptance | New | Must | Derived – non-workbook sources | WBS v3 › Sprint 8; Environment Readiness › §1, §4, §7; Scope Report › §6.1, §7.2 |
| M4-F02 | UAT Wave 1: deal setup through mint (T1–T10) | M4-MOD-01 UAT & Acceptance | New | Must | Derived – non-workbook sources | WBS v3 › Sprint 9; Scope Report › §5.2 (T1–T10); Success Factors › §3, §6.1 |
| M4-F03 | UAT Wave 2: atomic settlement (T11–T14) | M4-MOD-01 UAT & Acceptance | New | Must | Derived – non-workbook sources | WBS v3 › Sprint 10; Scope Report › §5.2 (T11–T14), §5.4; Success Factors › §3, §4 |
| M4-F04 | End-to-end hardening & regression | M4-MOD-01 UAT & Acceptance | New | Must | Derived – non-workbook sources | WBS v3 › Sprint 8, Sprint 10; Scope Report › §5.1, §5.5; Success Factors › §4.3 |
| M4-F05 | InfoSec re-check & findings closure | M4-MOD-02 Security & Licence Closure | Enhancement of M2-F17 | Must | Derived – non-workbook sources | Scope Report › §4.2, S-15; WBS v3 › Sprint 7, 9, 10; Success Factors › §4.3 |
| M4-F06 | PoV sign-off, evidence pack & handover | M4-MOD-01 UAT & Acceptance | New | Must | Derived – non-workbook sources | WBS v3 › Sprint 10; Scope Report › §5.5, §7.3; Success Factors › §6 |
| M4-F07 | Open-source licence compliance gate | M4-MOD-02 Security & Licence Closure | New | Must | Derived – non-workbook sources | ERC3643 Architecture and Legal Disposition (GPL-3.0 T-REX); Scope Report › §8.2 |

## 3. Functional requirements register

| FR | Feature | Milestone | Requirement |
|---|---|---|---|
| FR-001 | M1-F01 | M1 | (SF01) On landing the system shall display heading 'Deal Calendar', sub-heading 'Open existing deals or start a new issuance workflow.', result count 'N deals', columns Deal, Issuer, Stage, Status, Updated, Action, one row per deal with an Open button in the Action cell, and a Create New Deal button; Clear filters is not displayed. |
| FR-002 | M1-F01 | M1 | (SF02) Search shall narrow the list to deals matching the text, update the count to '<n> of N deals' and reveal the Clear filters link; clearing the text shall restore all N deals and the 'N deals' count. |
| FR-003 | M1-F01 | M1 | (SF02) Searchable fields: deal name and issuer (workbook); Deal Id/ISIN per scenario title TS-016 and WBS Sprint 2. Exact field list and placeholder text 'Deal name, issuer,...' truncated in source: baselined as written in the final workbook (D-006). |
| FR-004 | M1-F01 | M1 | (SF03) Status dropdown shall offer exactly All, DRAFT, SIGNED with All default; selecting a value lists only deals with that badge and sets count '<n> of N deals'; selecting All restores the list. |
| FR-005 | M1-F01 | M1 | (SF04) Governing Law dropdown shall be disabled with default German Law. Source text truncated: baselined as written in the final workbook (D-006). |
| FR-006 | M1-F01 | M1 | (SF05) When no deal matches, the system shall list no rows, show 'No deals match these filters', a detail line naming the search text and the active Status and Governing Law filters, count '0 of N deals', and a 'Show all N deals' button. |
| FR-007 | M1-F01 | M1 | (SF06) Clear filters shall be shown only while a filter/search is active, and in one action clear search, reset both dropdowns to All, restore all N deals and the 'N deals' count and hide itself. Source wording garbled: baselined as written in the final workbook (D-006). |
| FR-008 | M1-F01 | M1 | (SF07) Sortable headers (Deal, Issuer, Governing Law, Stage, Status, Updated) shall cycle ascending, descending, unsorted on successive clicks with a matching sort indicator, applied on top of active filters. |
| FR-009 | M1-F01 | M1 | (SF08) The table shall paginate (page 1 default; control; 'Showing x-y of N deals'; Previous/Next enabled/disabled at boundaries; direct page selection; rows-per-page change), return to page 1 when the result set narrows, sort the whole result set across pages, show no deal on two pages, retain the current page after a deal is opened and closed, and show no pagination control when all matches fit one page or the calendar is empty. |
| FR-010 | M1-F01 | M1 | (SF09) With no deals the calendar shall show heading, sub-heading, an empty body with all column headers and no Open button, count '0 deals', empty Search, dropdowns on All, no Clear filters link, no filter-implying message, raise no error on sort/search/filter, and keep Create New Deal displayed and enabled. |
| FR-011 | M1-F02 | M1 | (SF01) Opening a deal from Open or from any point on its row shall open the deal workflow on the Termsheet step showing breadcrumb 'Deal Calendar / Deal <code>' and deal context with the correct Issuer, Governing Law and Status. |
| FR-012 | M1-F02 | M1 | (SF02) Clicking 'Deal Calendar' in the breadcrumb shall return to the calendar listing all N deals. |
| FR-013 | M1-F02 | M1 | (SF03) Create New Deal shall open a new draft on the Termsheet step with mandatory fields empty and Continue disabled; returning through the breadcrumb shall show 'N deals' unchanged. |
| FR-014 | M1-F03 | M1 | (SF01) A new draft shall open on Termsheet showing the single-tranche prototype banner, the '* Mandatory fields' legend, six sections (Identifiers, Instrument & issuer, Economics, Dates, Legal & distribution, DLT / Tokenised Issuance) with their documented fields and an asterisk against every mandatory field. |
| FR-015 | M1-F03 | M1 | (SF01) The header shall show Issuer, Governing Law and Update; actions are Load Test Data and Continue; no Save Draft action is offered. |
| FR-016 | M1-F03 | M1 | (SF02) Deal ID, Tranche ID, Trade Date and Settlement Date shall hold auto-generated read-only values; Maturity Date shall be empty and editable. |
| FR-017 | M1-F03 | M1 | (SF02) Trade Date and Settlement Date shall be auto-generated with the current date at draft creation, stay read-only (typing leaves the current date), raise no 'Required' error, not count toward Blocking errors, and be retained when the user returns via the workflow rail. |
| FR-018 | M1-F03 | M1 | (SF03) While mandatory fields are empty Continue shall be disabled and Blocking errors > 0; clicking Continue leaves the user on the step and the Jurisdictional Profile step is not displayed. |
| FR-019 | M1-F03 | M1 | (SF03) Entered values shall be retained when the user moves between sections. |
| FR-020 | M1-F03 | M1 | (SF04) Derived instrument name (read-only) shall show '-' until Issuer Name, Fixed Coupon Rate and Maturity Date are all present, then compose from the three and recompose immediately when a contributing field changes. Composition format not stated in workbook: baselined as written in the final workbook (D-006). |
| FR-021 | M1-F03 | M1 | (SF05, SF06) Load Test Data shall populate every mandatory field from the built-in reference deal (alphanumeric Deal ID and Tranche ID, permitted Product Type, ISIN with status 'Normalized', whole-digit issuance amount, Minimum and Multiple in whole thousands, Reoffer Price as % of par, Maturity Date later than current date, Fixed Coupon Rate normalized to decimal, both Bill & Deliver Agent fields), giving Blocking errors 0 and Continue enabled; a valid deal advances on Continue with data retained on return; an invalid reference deal shows blocking errors on screen, drives the counter and disables Continue. |
| FR-022 | M1-F04 | M1 | (SF01) Deal ID, Tranche ID and Correlation ID shall accept alphabetic, numeric or alphanumeric values; any value with a space, separator or symbol shall be rejected with an invalid-format error, the field marked invalid and Continue disabled. |
| FR-023 | M1-F04 | M1 | (SF02) ISIN shall be exactly 12 characters: 2 alphabetic country-code characters, 9 alphanumeric characters, 1 numeric check digit satisfying modulus-10; conforming input shall show no error, status 'Valid' and note 'Valid ISIN format + check digit'. |
| FR-024 | M1-F04 | M1 | (SF03) Issuer LEI shall be exactly 20 characters: 18 alphanumeric followed by 2 digits, no spaces, hyphens or punctuation; conforming input shall show note 'LEI format appears valid'. |
| FR-025 | M1-F04 | M1 | (SF04) Bill & Deliver Agent LEI shall be optional; when supplied it shall satisfy the 20-character LEI rule; an invalid supplied value shall set Blocking errors to 1 and disable Continue; clearing it removes the error and returns the counter to 0. |
| FR-026 | M1-F05 | M1 | (SF01) Expected Tranche Issuance Amount shall be captured as a whole amount in digits (e.g. 500000000, 750000000, 400000000, 5000000), retained as entered with no normalization; shorthand 5m, 5mm, 5000k, 0.5b, 0.5bn shall be rejected with an invalid-amount error, field invalid, Continue disabled. |
| FR-027 | M1-F05 | M1 | (SF01) Empty amount shall show 'Amount is required'; negative 'Amount cannot be negative'; words, thousands separators or a currency prefix 'Amount must be numeric'; Continue disabled in every case. |
| FR-028 | M1-F05 | M1 | (SF02) Minimum and Multiple shall both be mandatory and captured in thousands; whole thousands (e.g. 100000, 1000, 200000) accepted and retained; a value that is not a whole number of thousands shall be rejected with an error stating the value must be in thousands. |
| FR-029 | M1-F05 | M1 | (SF03) Reoffer Price shall be captured as percentage of par and the field shall indicate so; 98, 99 and 99.9 are accepted as entered; a trailing percent sign is reduced to the numeric value; non-decimal input is normalized with message 'Enter a decimal price as % of par'. |
| FR-030 | M1-F05 | M1 | (SF04) Fixed Coupon Rate shall be required; numeric rates (3.93, 3.375) accepted with note 'Numeric rate'; percentage form normalized to decimal (3.93% -> 0.0393, 3.375% -> 0.03375) with note 'Coupon normalized to decimal'. Rejection behaviour for non-numeric/floating input: source truncated: baselined as written in the final workbook (D-006). |
| FR-031 | M1-F06 | M1 | (SF01) Maturity Date shall be mandatory and later than the current date; empty gives 'Required field'; current or earlier date is rejected with an error that the maturity date must be after the current date (field invalid, Continue disabled); correcting reduces Blocking errors by 1. |
| FR-032 | M1-F06 | M1 | (SF02) Offering Type shall offer exactly Domestic and Regulation S and Governing Law exactly German law; a permitted option is selectable, raises no error and is retained after navigating to another section and back; Offering Type is non-mandatory (TS-091). |
| FR-033 | M1-F06 | M1 | (SF03) Product Type shall be displayed in Instrument & issuer, mandatory, with exactly Corporate Bonds, Structured Notes, Syndicated Loan; empty gives 'Required field', invalid, Continue disabled; each option is selectable, retained across section navigation, replaceable, and releases the blocking error. |
| FR-034 | M1-F06 | M1 | (SF04) Use of Proceeds shall offer exactly nine categories (below), each selectable, retained across section navigation and after Continue, replaceable; optional (empty raises no error, no Blocking errors contribution); no free-text statement. |
| FR-035 | M1-F06 | M1 | (SF05) Day Count Convention shall be an enumeration: 30/360 method, 30/365 method, Act/Act ICMA method, Actual/360 method, Actual/365 method, Actual/Actual method; Coupon Frequency: Annually, Semi-Annually, Quarterly, Monthly, Bi-Weekly, Weekly, Daily (Discussions V2 Implemented; no workbook AC). |
| FR-036 | M1-F07 | M1 | (SF01) Blockchain / Platform shall be displayed read-only with tag 'EVM'. |
| FR-037 | M1-F07 | M1 | (SF02) Network shall be mandatory (asterisk), offer option 'TestNet (Amoy)' as non-editable, show no error and reduce Blocking errors by 1 when satisfied. Initial value (no selection vs read-only) conflicts between AC and TS-101: baselined as written in the final workbook (D-007). |
| FR-038 | M1-F07 | M1 | (SF03) With Network 'TestNet (Amoy)', a blank platform operator name shall display 'Platform operator name is mandatory for DLT issuances'. baselined as written in the final workbook (D-006): scenarios cover read-only fields only. |
| FR-039 | M1-F07 | M1 | (SF04) The issuance descriptor shall be read-only with value 'Issuance and Settlement'; Smart Contract Type 'ERC-3643' and Token Type 'Security' shall be read-only. |
| FR-040 | M1-F08 | M1 | (SF01) The panel shall display hint 'Blur any field to reveal validation and normalization outcomes. Only blocking errors and changes are shown.', Checks run equal to the total validated fields, Normalized fields = 0 on an empty form, and a result card per validated field (title, severity, rule, current value, status, validation note). |
| FR-041 | M1-F08 | M1 | (SF02) When an invalid value becomes normalized, status shall change from ERROR / Pending Normalisation to NORMALIZED, Normalized fields +1 and Blocking errors -1. |
| FR-042 | M1-F08 | M1 | (SF03) The bulk-normalize button shall be disabled when nothing is to apply and enabled once normalizable values exist; clicking shall rewrite every pending field (ISIN and Issuer LEI to upper case, Currency to upper case, percentage Fixed Coupon Rate to decimal, percent-signed Reoffer Price to numeric), confirm with a toast, then be disabled again. Button label not stated in the workbook or UI deck; set during build (D-005). |
| FR-043 | M1-F09 | M1 | (SF01) On load the step shall display Governing law, Issuer and Update read-only with values carried from the termsheet, the Tokenized / DLT Bond radio (Yes/No), exactly three dropdowns with no selection, all three dropdowns and Continue disabled, the Obligations preview (Total obligations, Blocking obligations) and note 'This profile drives the obligations reviewed in Step 7.' |
| FR-044 | M1-F09 | M1 | (SF02) Answering No shall raise the popup "Bonds for this transaction will be minted on the blockchain. Therefore, DLT Tokenization is mandatory and cannot be set to No. Please select Yes to continue.", disable the three dropdowns and Continue, prevent disabled dropdowns opening and keep the Stakeholders step unreachable. |
| FR-045 | M1-F09 | M1 | (SF02) Acknowledging with OK shall clear the popup, set the radio to Yes and enable the three dropdowns; every enabled dropdown opens on click; Continue stays disabled until every jurisdiction control is answered; switching a completed profile back to No shall raise the popup again and re-disable all controls. |
| FR-046 | M1-F09 | M1 | (SF03) Token Representation Model shall offer exactly 'Legally authoritative security' and 'Digital representation'; Register Type exactly 'Central Registrar' and 'Crypto Securities Registrar'; Transferability Model exactly 'Unrestricted' and 'Whitelist Only'; each option shows its documented description (text not in the workbook or UI deck; set during build, D-005), is selectable, shown in the closed dropdown and closes the list on selection. |
| FR-047 | M1-F09 | M1 | (SF04) A valid four-answer profile shall enable Continue, advance to the Stakeholders step and mark Jurisdictional Profile 'Complete'; re-selecting the step in the rail redisplays every selection with the preview still 2; Back to Terms returns to Termsheet with previously entered terms present. |
| FR-048 | M1-F09 | M1 | (SF05) If any one of the three dropdowns is unanswered the preview shall stay unresolved for both metrics, Continue disabled and Stakeholders unreachable. |
| FR-049 | M1-F09 | M1 | (SF06) After saving the profile the record shall be visible on the Deal Calendar listing for the issuer. Stage 'Jurisdictional' and status 'Draft' in source conflict with BR-001: baselined as written in the final workbook (D-007). |
| FR-050 | M1-F10 | M1 | (SF01) Selecting Transferability = Unrestricted shall raise the popup 'Unrestricted transferability is not permitted. Please select "Whitelist Only" to proceed.', set Total obligations to '-', disable Continue and keep Stakeholders unreachable; correcting to Whitelist Only shall resolve the preview to 2 total obligations and enable Continue. |
| FR-051 | M1-F10 | M1 | (SF02) With Whitelist Only the preview shall show 2 total and 2 blocking obligations and Continue enabled; with Unrestricted it shall show 'Blocked' and 'All' with Continue disabled regardless of the other two answers; the step note shall be displayed throughout. |
| FR-052 | M1-F10 | M1 | (SF03) Whitelist Only shall give 2 total / 2 blocking and Continue enabled for either Token Representation Model and either Register Type; Unrestricted shall give Blocked / all blocked and Continue disabled. |
| FR-053 | M1-F11 | M1 | (SF01) The system shall authenticate the user with demo credentials and open the Deal Calendar. Credential values, screen layout and error texts are not specified in any source; set during build (D-002). |
| FR-054 | M1-F11 | M1 | (SF02) The system shall record session events (sign-in and sign-out) in the audit trail under the acting user (WBS Sprint 2–3; Scope D-02: "session events audited"). |
| FR-055 | M1-F11 | M1 | (SF03) An unauthenticated call shall be refused (Scope D-02 done-when). Session timeout and token lifetime are not specified in any source; set during build (D-014). |
| FR-056 | M1-F12 | M1 | (SF01) The workflow rail shall show phases and step status (e.g. 'Complete') and allow returning to a completed step. |
| FR-057 | M1-F12 | M1 | (SF02) Back and Continue shall navigate between steps, retaining entered data (workbook: Back to Terms). |
| FR-058 | M1-F12 | M1 | (SF03) A deal header shall show Issuer, Governing Law and Update (workbook) and deal context on the opened deal. |
| FR-059 | M1-F12 | M1 | (SF04) A draft deal shall persist and be resumable from the Deal Calendar. Mechanism and auto-save timing are not specified in the final workbook (D-007); Termsheet has no Save Draft action. |
| FR-060 | M1-F12 | M1 | (SF05) Post-deployment fields (contract address, DTI) shall be read-only in M1. |
| FR-061 | M1-F12 | M1 | (SF06) Deal events (create, step completion) shall be audited under the acting user (Scope D-03; WBS Sprint 3 "session + deal audit on frontend"). Event list beyond create and step completion is not specified in the final workbook (D-007). |
| FR-062 | M1-F13 | M1 | (SF01) Obligations shall be derived from German law (eWpG/BaFin) as a fixed obligation set loaded from a static extract; there is no rule engine, no rule packs and no generic default (D-038). |
| FR-063 | M1-F13 | M1 | (SF02) The system shall evaluate the jurisdiction profile answers (M1-F09) against the German-law obligation set and return Total and Blocking obligations consistent with BR-033. |
| FR-064 | M1-F13 | M1 | (SF03) Obligations total and blocking shall be persisted with the deal. |
| FR-065 | M1-F13 | M1 | (SF02) Each obligation shall carry its source rule (the German-law provision), mandatory or overridable status and a reason (Scope D-05, T2, "100% of obligations explained"); M1 UI only shows counts; the V3 "remove rule source" request is not adopted (D-012). |
| FR-066 | M1-F14 | M1 | (SF01) The pipeline shall deploy the sco-app image in both roles (api, worker) and the Angular shell (D-01 done-when) to the dev environment in the client tenant. |
| FR-067 | M1-F14 | M1 | (SF01) QA and UAT environments shall exist per D-01; hosting is ECS, runtime Java 21, container registry IHS Markit Artifactory, static analysis Checkmarx, IaC Terraform, internal ALB (D-031). |
| FR-068 | M1-F14 | M1 | (SF02) Secrets shall be kept in Secrets Manager (KMS-encrypted, read at startup) and none in repo, images, env files or CI logs; a secret scan in CI shall block the build (S-05); key vault (dev) established (WBS Sprint 2). |
| FR-069 | M1-F14 | M1 | (SF03) The data-load script shall reject non-synthetic fixtures (S-01). |
| FR-070 | M1-F14 | M1 | (SF04) TLS everywhere, only CloudFront public behind WAF, app and database in private subnets (S-09; verified by Terraform review). |
| FR-071 | M1-F14 | M1 | (SF05) Dependencies shall be pinned, an SBOM generated, Dependabot enabled for Java, Angular and contracts, and a known-vulnerability scan shall fail the build above an agreed severity (S-13). |
| FR-200 | M2-F01 | M2 | (SF01): An unauthenticated user with no active Okta session opening the Application URL is redirected to the S&P Global Okta Sign In page showing a Sign In card. |
| FR-201 | M2-F01 | M2 | (SF01): The first Okta screen shows a Username field, a 'Keep me signed in' check box and a red Next button, and no Password field. |
| FR-202 | M2-F01 | M2 | (SF01): For a returning user who selected 'Keep me signed in', Username is pre-filled with the work email and remains editable. |
| FR-203 | M2-F01 | M2 | (SF01): Next with Username cleared keeps the user on the Sign In page and shows a required-field validation message (text not specified in the final workbook; D-014). |
| FR-204 | M2-F01 | M2 | (SF02): Next with a valid work email sends the username to Okta for verification; the value is unchanged on screen. |
| FR-205 | M2-F01 | M2 | (SF02): A username not provisioned in Okta raises an authentication error, keeps the user on the Okta Sign In page and never redirects to the SSO page (error text not specified in the final workbook; D-014). |
| FR-206 | M2-F01 | M2 | (SF03): After an Okta-provisioned username is accepted, the browser is redirected to the SSO service; a brief blank white page (about 1 second) is expected and the flow continues without error. |
| FR-207 | M2-F01 | M2 | (SF03): The SSO page loads showing 'Sign in with your account to access SPGlobal', the S&P Global header, and a card with the S&P Global logo and a spinner. |
| FR-208 | M2-F01 | M2 | (SF03): After the SSO page contacts the identity provider, the card shows the Okta check icon, 'Verifying your identity', a spinner and a 'Back to sign in' link. |
| FR-209 | M2-F01 | M2 | (SF03): With a valid existing Okta session the check completes on its own within a few seconds with no one-time passcode field and no code required (numeric threshold not specified in the final workbook; D-014). |
| FR-210 | M2-F01 | M2 | (SF03): 'Back to sign in' returns to the Okta Sign In page without signing the user in. |
| FR-211 | M2-F01 | M2 | (SF03): A failed identity check shows an error message (text not specified in the final workbook; D-014), does not redirect to Deal Calendar, and lets the user return to the Okta Sign In page. |
| FR-212 | M2-F01 | M2 | (SF04): On successful verification the card text changes to 'Signing in to SPGlobal' with a spinner and the browser is sent to the application's configured sign-in return address (an empty card on the S&P Global page during redirect is expected). |
| FR-213 | M2-F01 | M2 | (SF04): On return, the card shows 'Completing sign-in...' on a light grey background while the application establishes the session. |
| FR-214 | M2-F01 | M2 | (SF04): The whole automatic flow from Next to Deal Calendar completes within the expected time with no screen stuck on a spinner (threshold not specified in the final workbook; D-014). |
| FR-215 | M2-F01 | M2 | (SF05): Completed sign-in lands on Deal Calendar showing header 'Smart Contracts for Fixed Income Bond Issuance', title 'Deal Calendar', the signed-in user's avatar top right, the user's deals in Draft/Signed status and a Create New Deal button. |
| FR-216 | M2-F01 | M2 | (SF05): A browser refresh leaves the user signed in on Deal Calendar. |
| FR-217 | M2-F01 | M2 | (SF04): Session events (sign-in) are audited under the acting user and every endpoint refuses unauthenticated calls (deny-by-default) (Scope D-02, S-06; session audit continues from M1-F11). |
| FR-218 | M2-F02 | M2 | (SF01): A user with no active Okta session submitting a valid username is shown the Okta password screen with a Password field and a Verify button; typed characters are masked as dots. |
| FR-219 | M2-F02 | M2 | (SF01): A correct password and Verify moves the user to the multi-factor authentication screen. |
| FR-220 | M2-F02 | M2 | (SF01): An incorrect password shows an error (text not specified in the final workbook; D-014), keeps the user on the password screen and allows re-entry. |
| FR-221 | M2-F02 | M2 | (SF01): Verify with an empty Password shows a required-field message and keeps the user on the screen. |
| FR-222 | M2-F02 | M2 | (SF02): After the correct password the screen 'Verify it is you with a security method' offers 'Okta Verify: enter a code' and 'Okta Verify: get a push notification', each with a Select button. |
| FR-223 | M2-F02 | M2 | (SF02): Selecting the code option opens the 'Enter the code from Okta Verify' screen with a Code field and a Verify button. |
| FR-224 | M2-F02 | M2 | (SF02): Selecting the push option sends a push to the registered Okta Verify device and waits for approval on the phone. |
| FR-225 | M2-F02 | M2 | (SF02): Attempting to reach the application without choosing a method leaves the user unsigned-in on the security method screen. |
| FR-226 | M2-F02 | M2 | (SF03): The Okta Verify app on the registered mobile lists the SPGlobal account against the user's work email and displays a 6-digit code refreshing every 30 seconds. |
| FR-227 | M2-F02 | M2 | (SF03): The current code plus Verify succeeds and shows 'Signing in to SPGlobal'. |
| FR-228 | M2-F02 | M2 | (SF03): An invalid code, expired code, fewer than 6 digits, or non-numeric characters each show an error (text not specified in the final workbook; D-014), keep the user on the code entry screen and let the user enter the next code. |
| FR-229 | M2-F02 | M2 | (SF03): The next rotated code after an expired one verifies successfully. |
| FR-230 | M2-F02 | M2 | (SF04): Approving the push on the registered phone completes verification with no code typed in the browser and shows 'Signing in to SPGlobal'. |
| FR-231 | M2-F02 | M2 | (SF04): Denying the push fails verification and the user cannot reach Deal Calendar. |
| FR-232 | M2-F02 | M2 | (SF05): Valid username, correct password and Okta Verify with a valid code or approved push take the user through the 'Signing in to SPGlobal' and 'Completing sign-in...' cards to Deal Calendar with the avatar top right. |
| FR-233 | M2-F03 | M2 | (SF01): When the user reaches the Stakeholders step, the deal header shows the issuer, governing law and today's date against Updated, as recorded on the Termsheet. |
| FR-234 | M2-F03 | M2 | (SF01): The Issuer card holds Stakeholder Name and LEI auto-fetched from the Termsheet, both disabled with no validation error, and both remain present and disabled when the deal is reopened from Deal Calendar. |
| FR-235 | M2-F03 | M2 | (SF02): The step shows the banner 'Wallet mode: EVM. Expected format: 0x + 40 hexadecimal characters.' and the counter 'Wallets captured: 0 / 7' on first load. |
| FR-236 | M2-F03 | M2 | (SF02): Exactly seven cards are shown (six fixed roles plus the registrar derived from Register Type), each stating the reason the role is required and carrying a 'Wallet mode: EVM' tag. |
| FR-237 | M2-F03 | M2 | (SF02): Stakeholder Name, Stakeholder LEI and Wallet Address are marked mandatory with an asterisk on every card; all fields are empty (except the Issuer card) and Continue is disabled. |
| FR-238 | M2-F03 | M2 | (SF03): The Register Type on the Jurisdictional Requirements Profile is reflected as the seventh card, Central Registrar or Crypto Securities Registrar, never both, with Name, LEI and Wallet Address. |
| FR-239 | M2-F03 | M2 | (SF03): Changing Register Type replaces the card with the other registrar and the card count stays seven. |
| FR-240 | M2-F03 | M2 | (SF03): The derived registrar card is mandatory: while incomplete the counter reads 'Wallets captured: 6 / 7', Continue is disabled and the blocking reason 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed. |
| FR-241 | M2-F04 | M2 | (SF01): Each of the seven cards raises 'Required field' for an empty Name and an empty LEI, and 'Wallet address is required for DLT issuances.' for an empty Wallet Address. |
| FR-242 | M2-F04 | M2 | (SF01): Entering a value clears only that field's error. |
| FR-243 | M2-F04 | M2 | (SF01): A whitespace-only value is treated as missing, the error stays and Continue is disabled. |
| FR-244 | M2-F04 | M2 | (SF02): An LEI is accepted only if it is 20 characters made of 18 alphanumeric characters followed by 2 digits. |
| FR-245 | M2-F04 | M2 | (SF02): A wrong length, non-numeric trailing characters, a hyphen, space or special character, or placeholder text is marked invalid with '20-char LEI: 18 alphanumeric + 2 digits' and Continue is disabled. |
| FR-246 | M2-F04 | M2 | (SF02): Surrounding whitespace is trimmed and lower case is normalised to upper case before validation and storage. |
| FR-247 | M2-F04 | M2 | (SF03): A wallet is accepted only if it is 0x followed by 40 hexadecimal characters in lower, upper or mixed case; each accepted address increments the counter. |
| FR-248 | M2-F04 | M2 | (SF03): A wallet that is shorter or longer than 40 characters after the prefix, has a missing prefix, a capital X, a non-hex character, is the prefix alone, or is the zero address is invalid with 'Wallet address must be an EVM address (0x + 40 hex chars).', the counter is unchanged and Continue is disabled. |
| FR-249 | M2-F04 | M2 | (SF03): Whitespace pasted into the wallet field is stripped before validation and storage. |
| FR-250 | M2-F04 | M2 | (SF03): The Copy action reports either that the wallet address was copied or that there is no wallet address to copy (message text not specified in the final workbook; D-024). |
| FR-251 | M2-F05 | M2 | (SF01): Stakeholder Name is unique across all seven roles, ignoring case and surrounding whitespace; a duplicate is marked invalid on the edited card with 'Stakeholder name must be unique across all stakeholders.', the original card remains untouched and error-free, and Continue is disabled. |
| FR-252 | M2-F05 | M2 | (SF01): Stakeholder LEI is unique across all seven roles including the derived registrar card, case-insensitive; a duplicate shows 'Stakeholder LEI must be unique across all stakeholders.', the original card remains untouched and Continue is disabled. |
| FR-253 | M2-F05 | M2 | (SF01): Wallet Address is unique across the seven roles, case-insensitive, after whitespace is stripped; a duplicate shows 'Wallet address must be unique across all stakeholders.', with no counter increment and Continue disabled. |
| FR-254 | M2-F05 | M2 | (SF01): A malformed wallet raises the EVM format error, not the uniqueness error; correcting a duplicate clears its error and retains the value (and increments the counter for wallets). |
| FR-255 | M2-F05 | M2 | (SF02): The counter tracks only unique, format-valid wallets out of seven; a malformed or already-used address is not counted and each raises its own error. |
| FR-256 | M2-F05 | M2 | (SF02): Correcting a malformed wallet increments the counter; clearing a captured address decrements it and raises 'Wallet address is required for DLT issuances.'; distinct valid addresses on all seven roles read 'Wallets captured: 7 / 7'. |
| FR-257 | M2-F05 | M2 | (SF03): Continue stays disabled, the step is not marked Complete and 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed while any role is missing Name, LEI or Wallet, breaks the LEI or EVM format rule, or duplicates another role's name, LEI or wallet. |
| FR-258 | M2-F05 | M2 | (SF04): A complete, valid, unique set of seven enables Continue, advances to Transfer Controls and marks the Stakeholders step 'Complete', for either registrar type. |
| FR-259 | M2-F05 | M2 | (SF04): Reselecting Stakeholders in the workflow rail redisplays every captured value including the derived registrar card, the counter 'Wallets captured: 7 / 7', no uniqueness error and Continue enabled. |
| FR-260 | M2-F06 | M2 | (SF01): When the user reaches Transfer Controls by continuing or by reopening a saved deal from Deal Calendar and opening the step, the deal header shows issuer, governing law and today's date against Updated, as recorded on the Termsheet. |
| FR-261 | M2-F06 | M2 | (SF02): Eligibility Policy is pre-selected with the only value Professional Only and is disabled; an attempt to change or clear it leaves it Professional Only and raises no validation error. |
| FR-262 | M2-F06 | M2 | (SF03): Lock-up Days displays default 0 and is disabled; the trade date is displayed as, and equals, the settlement date; no validation error appears on Lock-up Days. |
| FR-263 | M2-F06 | M2 | (SF03): A whole number, a cleared value or letters entered into Lock-up Days are each refused; the field stays 0, no validation error is raised and Continue stays enabled. |
| FR-264 | M2-F06 | M2 | (SF03): An info tooltip icon beside Lock-up Days shows 'As this is an atomic transaction, lock-up days are locked to the default of 0.' on hover and hides it when the pointer leaves. |
| FR-265 | M2-F07 | M2 | (SF01): Transfer Notes accepts 0, 1, 127 or 128 characters, the counter shows the length out of 128 and no error is raised. |
| FR-266 | M2-F07 | M2 | (SF01): A typed 129th character and a pasted 500-character note are capped at 128, the counter shows '128 / 128' and the message 'Transfer notes cannot exceed 128 characters.' is shown. |
| FR-267 | M2-F07 | M2 | (SF01): A saved note is redisplayed after reload exactly as typed, as plain text, with no script run and no popup. |
| FR-268 | M2-F07 | M2 | (SF02): Three compliance enforcement controls, Wallet Registration Required, Freeze Wallet Capability and Forced Transfer Capability, each switch on and off independently and are shown in the state selected with no validation error. |
| FR-269 | M2-F07 | M2 | (SF03): A transfer note, the compliance controls and the locked Lock-up Days of 0 complete the step, move to the next step in the workflow rail, mark the step 'Complete' and raise no validation error. |
| FR-270 | M2-F07 | M2 | (SF03): Captured values survive navigating away, returning and reloading (Lock-up still 0 and disabled, counter restored) and are displayed on the Review step. |
| FR-271 | M2-F07 | M2 | (SF03): Once the deal is signed off, every field and control is read-only with the message 'This step is locked after the deal is signed off.' |
| FR-272 | M2-F08 | M2 | (SF01): The step opens with title 'Allocation & Issuance Preparation', description 'Capture final issuance inputs and investor allocations for review and downstream readiness checks.', four sections (Allocation record, Issuance inputs, Reconciliation, Allocation File Upload) and an action bar with Back: Transfer Controls, Save Draft and Next. |
| FR-273 | M2-F08 | M2 | (SF02): Deal ID, Tranche ID, Correlation ID and Allocation ID are auto-generated at record creation, non-empty under Allocation record and disabled; change attempts are refused and the value is unchanged. |
| FR-274 | M2-F08 | M2 | (SF03): Allocation Version is auto-generated with the current version number, non-empty, disabled and refuses edits; no validation message is ever shown against it. |
| FR-275 | M2-F08 | M2 | (SF03): Allocation Source is auto-generated as IssueBook (the only source in scope for this release), non-empty, disabled and refuses edits. |
| FR-276 | M2-F08 | M2 | (SF04): Allocation Date & Time holds a system-generated timestamp in format YYYY-MM-DDThh:mm matching the system date and time of record creation within a 60 second tolerance, disabled, with no back- or forward-dating. |
| FR-277 | M2-F08 | M2 | (SF04): Pricing Date, Trade Date and Settlement Date are auto-populated with today's date in format YYYY-MM-DD, disabled; change is refused. |
| FR-278 | M2-F09 | M2 | (SF01): When the sum of the Allocation Amount column equals Final Issuance Amount, Reconciliation reports the allocation total and the final issuance target as the same figure with a MATCH badge and no difference text. |
| FR-279 | M2-F09 | M2 | (SF01): When the allocated total diverges from Final Issuance Amount, Reconciliation shows a MISMATCH badge and a signed difference equal to allocation total minus issuance target (over-allocation positive, under-allocation negative). |
| FR-280 | M2-F09 | M2 | (SF02): The rows table is empty on load with the message 'No allocation rows. Add a row, or use Demo Tools to load test allocation data.' ("Demo Tools" is not otherwise described in the final workbook; D-007). |
| FR-281 | M2-F09 | M2 | (SF02): + Add Allocation Row appends one row with all editable columns empty and removes the empty message; per-row Remove deletes the row and the last removal returns to the empty-state message, not an empty grid. |
| FR-282 | M2-F09 | M2 | (SF03): Row validation shows 'Required field' for an empty Investor ID, Investor Name, Allocation Amount or Investor Wallet Address. |
| FR-283 | M2-F09 | M2 | (SF03): Row validation shows 'Numeric amount' for a non-numeric Allocation Amount, '0x + 40 hexadecimal characters' for a malformed or unprefixed Investor Wallet Address, and 'Invalid LEI format' for a malformed Investor LEI. |
| FR-284 | M2-F09 | M2 | (SF03): Next is disabled while any row error stands; Investor LEI is the only optional column (a format error is possible, never a required error). |
| FR-285 | M2-F09 | M2 | (SF04): Next is gated on row quality with the reason shown: a missing required value disables Next with 'Complete required fields in every allocation row' beside it. |
| FR-286 | M2-F09 | M2 | (SF04): A malformed wallet or non-numeric amount disables Next with 'Fix invalid allocation row values'; entering a valid value in the same column re-enables Next and clears the reason. |
| FR-287 | M2-F10 | M2 | (SF01): Allocation File Upload shows Choose File with 'No file chosen' and accepts only .csv and .xlsx files. |
| FR-288 | M2-F10 | M2 | (SF01): Import mode defaults to 'Replace existing rows'. |
| FR-289 | M2-F10 | M2 | (SF01): Selecting a file shows the file name beside Choose File and confirms by toast; already-captured rows are left untouched (toast wording not specified in the final workbook; D-007; import replaces all existing investors, D-027). |
| FR-290 | M2-F10 | M2 | (SF02): Save Draft confirms by toast (wording not specified in the final workbook; D-007). |
| FR-291 | M2-F10 | M2 | (SF02): Back: Transfer Controls then Next preserves rows and Final Issuance Amount exactly, with Allocation ID and Allocation Source still the system-generated values. |
| FR-292 | M2-F11 | M2 | (SF01): A deal created from Deal Calendar carries Termsheet values through the Jurisdictional Requirements Profile to a complete seven-card stakeholder set, with each of Termsheet, Jurisdictional Profile and Stakeholders marked 'Complete' on hand-off to Transfer Controls. |
| FR-293 | M2-F11 | M2 | (SF01): Changing Register Type after Stakeholders is complete replaces the registrar card with an empty one, drops the counter to 'Wallets captured: 6 / 7', disables Continue and removes the 'Complete' marking; the other six cards keep their values. |
| FR-294 | M2-F11 | M2 | (SF02): A new deal passes Termsheet, Jurisdictional Requirements Profile and Stakeholders and reaches Transfer Controls with Eligibility Policy Professional Only (disabled), Lock-up Days 0 (disabled) and trade date shown as settlement date; entering a transfer note and switching all three compliance controls on completes the step. |
| FR-295 | M2-F11 | M2 | (SF02): Invalid input on Termsheet and Stakeholders holds the user on the step with the stated field error and makes the next step unreachable until a valid value is entered. |
| FR-296 | M2-F11 | M2 | (SF02): Selecting Unrestricted for Transferability Model on the Jurisdictional Requirements Profile raises an error popup, disables Continue and leaves Transfer Controls unreachable until changed to Whitelist Only (popup text: see the note under this feature's acceptance criteria, D-007). |
| FR-297 | M2-F11 | M2 | (SF03): A complete pass through Allocation (all record fields auto-generated and disabled, two valid investor rows summing to the target) shows MATCH, enables Next and advances to Review with Deal ID, Tranche ID and Correlation ID carried unchanged. |
| FR-298 | M2-F11 | M2 | (SF03): Tampering with Allocation ID, Allocation Source or Settlement Date keeps the system values; an invalid or under-allocated row never reaches Review. |
| FR-299 | M2-F12 | M2 | (SF01): Obligations map only to the closed set of five capabilities: Whitelist transfer, Registrar approval, Mint authority, Transfer lock, Freeze wallet. |
| FR-300 | M2-F12 | M2 | (SF01): No obligation, rule or Transfer Controls value may introduce a contract setting outside the five capabilities. |
| FR-301 | M2-F12 | M2 | (SF02): The system assembles one token configuration (capability manifest) per deal from the mapped capabilities and the saved Transfer Controls configuration. |
| FR-302 | M2-F12 | M2 | (SF02): The contract package (capability manifest, ABI and deploy script) is assembled once mandatory obligations are resolved and is not deployed at that point (Architecture Sequence A). |
| FR-303 | M2-F12 | M2 | (SF03): Contract generation uses only pre-reviewed obligation-selected modules and runs static analysis (Slither) on every contract change; no generated Solidity beyond those modules. |
| FR-304 | M2-F12 | M2 | (SF03): Contract generation is back-end only in M2 and is exposed to users through the Smart Contract Code Preview screen in M3. |
| FR-305 | M2-F13 | M2 | (SF01): Deployment is blocked while any mandatory obligation is open. |
| FR-306 | M2-F13 | M2 | (SF02): Deployment is blocked until the allocation reconciles (allocation total equals the final issuance target; see M2-F09). |
| FR-307 | M2-F13 | M2 | (SF03): A blocked deployment attempt displays the specific blocking reason (message text not specified in sources; set during build). |
| FR-308 | M2-F13 | M2 | (SF03): A blocked deployment attempt is audited under the acting user. |
| FR-309 | M2-F14 | M2 | (SF01): A deployment request returns 202 with an operation id; progress is delivered over SSE with polling as fallback. |
| FR-310 | M2-F14 | M2 | (SF02): The worker deploys one ERC-3643 suite per deal (token, Identity Registry, claim registries, compliance modules) through the T-REX factory, configured from the capability manifest (M2-F12). |
| FR-311 | M2-F14 | M2 | (SF03): The chain adapter isolates network, RPC and chain id; no module imports a network constant; chain id, RPC endpoint and contract addresses are configuration, never constants. |
| FR-312 | M2-F14 | M2 | (SF03): The chain adapter refuses a mainnet chain id unless an explicit controlled flag is set (Scope S-02). |
| FR-313 | M2-F14 | M2 | (SF04): On confirmation the suite addresses, deployment ID, tx hash and timestamp are written back to the deal. |
| FR-314 | M2-F14 | M2 | (SF05): The supply cap is frozen at the allocation total, which must equal notional divided by denomination in whole units. |
| FR-315 | M2-F14 | M2 | (SF01): The business change, the Queued ChainInstruction and the pending audit row are written in one database transaction (see M3-F15). |
| FR-316 | M2-F15 | M2 | (SF01): After token deployment, the worker creates an identity (ONCHAINID) for each allocated wallet. |
| FR-317 | M2-F15 | M2 | (SF02): Each identity receives an "eligible investor" claim signed by the SCO claim-issuer KMS key and no other key. |
| FR-318 | M2-F15 | M2 | (SF03): Each wallet is registered in the token's Identity Registry; only the token agent may write to it. |
| FR-319 | M2-F15 | M2 | (SF03): Tx hashes for identity, claim and registry actions are recorded and audited. |
| FR-320 | M2-F15 | M2 | (SF04): A re-upload replaces the previous investor list until the allocation is confirmed final. |
| FR-330 | M2-F17 | M2 | (SF01): For each of S-01..S-14 and S-16 the pack records the control, its verification method and the evidence reference. |
| FR-331 | M2-F17 | M2 | (SF02): The pack includes security reports generated via Wiz, Checkmarx, Dependabot and CodeQL (D-035), plus the Slither report for contracts (Scope S-14). |
| FR-332 | M2-F17 | M2 | (SF03): The pack includes the architecture specification, a data-flow description, an architecture and network diagram, an IAM/KMS key matrix, a secrets and encryption inventory with data posture statement, and CI/CD controls and logging evidence. |
| FR-333 | M2-F17 | M2 | (SF04): The client review report is attached and every M2 finding is logged for closure at the re-check. |
| FR-400 | M3-F01 | M3 | The Review step shall display, read-only, the values captured in Termsheet, Jurisdictional Profile, Stakeholders (incl. wallets), Transfer Controls and Allocation (incl. allocation issues), matching the stored inputs (05_AC RV-01). |
| FR-401 | M3-F01 | M3 | The Review step shall display Transfer Controls values (transfer note, compliance controls, Lock-up Days 0) (src AC-TRC-07). |
| FR-402 | M3-F01 | M3 | The Review step shall list obligations and overrides recorded for the deal (WBS Sprint 6). |
| FR-403 | M3-F01 | M3 | Each section shall offer an Edit/Fix link that opens the originating step with data intact (05_AC RV-03). |
| FR-404 | M3-F01 | M3 | The Review step shall show counters for blocking checks, warnings and overrides (retained; the pending V3 request to remove them is not adopted, D-013). |
| FR-405 | M3-F02 | M3 | The step shall list the obligations derived under German law for the deal's jurisdiction profile, each with its mandatory/overridable status and a reason (Scope D-05, SCO-FR-02). |
| FR-406 | M3-F02 | M3 | An obligation shall be marked complete only with a met value (05_AC OB-06). |
| FR-407 | M3-F02 | M3 | An override of any obligation shall be refused unless commentary and an evidence file are supplied (Scope D-10, SCO-FR-03; T3; D-023). |
| FR-408 | M3-F02 | M3 | Withdrawn (D-023): all obligations can be overridden, so no obligation is refused as non-overridable (Scope T4 is superseded); every override attempt, accepted or refused, is audited and only the Issuer can perform it. |
| FR-409 | M3-F02 | M3 | Accepted overrides shall record commentary, evidence file reference, acting user and timestamp, store the evidence in S3 Object Lock and appear in an Override Commentary Register with an "Overrides logged" count (05_AC OB-04). |
| FR-410 | M3-F02 | M3 | Override evidence files shall be limited by size and type and parsed safely (S-08). |
| FR-411 | M3-F02 | M3 | Each obligation shall display its source rule together with its explanation and mandatory/overridable status (D-012); the pending V3 requests to remove the rule source and to remap headings (CR-O1) are not adopted. |
| FR-412 | M3-F03 | M3 | Withdrawn (D-038). |
| FR-413 | M3-F03 | M3 | Withdrawn (D-038). |
| FR-414 | M3-F03 | M3 | Withdrawn (D-038). |
| FR-415 | M3-F04 | M3 | "Sign and Lock" shall be enabled only after the governance acknowledgement is checked (05_AC SO-01). |
| FR-416 | M3-F04 | M3 | Signer name shall come from the logged-in user and not be editable (SO-02). |
| FR-417 | M3-F04 | M3 | Sign-off shall record signer, timestamp (UTC) and the terms SHA-256 hash and lock the deal (WBS Sprint 6; SO-06). |
| FR-418 | M3-F04 | M3 | After sign-off every upstream step shall be read-only with the message "This step is locked after the deal is signed off." (src AC-TRC-07); any change requires a new hash. |
| FR-419 | M3-F04 | M3 | Open mandatory obligations shall block sign-off (BR-202). |
| FR-420 | M3-F04 | M3 | The Sign-off page shall label the hash as "Termsheet SHA" (Discussions V3 – pending, CR-S1). |
| FR-421 | M3-F04 | M3 | Withdrawn (D-024): the price-required-before-sign-off rule (05_AC SO-08/Q12) is not required beyond the M1/M2 workbooks. |
| FR-422 | M3-F05 | M3 | The preview shall be available only for a signed deal and shall embed the terms hash and signer (WBS Sprint 7). |
| FR-423 | M3-F05 | M3 | Generated constants (ISIN, issuer LEI, currency, tranche issuance amount, terms hash) shall equal the signed terms (05_AC CG-01). |
| FR-424 | M3-F05 | M3 | Transfer Controls shall be reflected in the generated code (whitelist check, lock-up until settlement + N days, freeze/forced transfer registrar-only where selected) (05_AC CG-03) – freeze, forced transfer and lock-up are stored as configuration only; on-chain enforcement is out of scope (D-026, D-028). |
| FR-425 | M3-F05 | M3 | The user shall be able to copy code, download .sol and export JSON (address, chainId, tx hash, terms hash, dealId, trancheId, correlationId) (WBS Sprint 7; 05_AC CG-07/08). |
| FR-426 | M3-F05 | M3 | Deployment from the screen shall be wallet-based (the issuer's connected wallet signs the deployment), shall be blocked when the wallet is on a network other than Polygon Amoy (chain id 80002), and shall show network "Polygon", explorer "PolygonScan" and "Amoy Testnet" (Discussions V3; D-019); the chain adapter still isolates network and chain id. |
| FR-427 | M3-F05 | M3 | Injected special characters in text fields shall be escaped so generated code compiles (05_AC TX-15/26; S-08). |
| FR-428 | M3-F06 | M3 | Mint readiness shall require a signed deal, deployed suite, completed investor registration and reconciled allocation (05_AC MI-01). The Step 11 readiness checks list (UI deck) is: Sign-off completed, Smart contract deployed, Final issuance amount captured, Allocation rows present, Allocation validation clear, Bill and Deliver actor assigned, Bill and Deliver wallet assigned; the page also shows token supply, issuance amount, executed-at time and transaction hash after execution. |
| FR-429 | M3-F06 | M3 | A Mint Instruction Snapshot shall be shown when READY (MI-07). |
| FR-430 | M3-F06 | M3 | Supply cap shall equal the allocation total and notional ÷ denomination in whole units (SCO-FR-13; T10). |
| FR-431 | M3-F06 | M3 | The mint API shall reject requests for an unsigned deal (MI-08). |
| FR-432 | M3-F07 | M3 | Mint shall be refused without B&D approval (T9; SCO-FR-09). |
| FR-433 | M3-F07 | M3 | After approval the full supply shall be minted to the B&D wallet only (SCO-FR-09). |
| FR-434 | M3-F07 | M3 | Mint shall be a long-running action returning 202 with an operation id; progress via SSE with polling fallback (Scope §3.3). |
| FR-435 | M3-F07 | M3 | A double submission shall result in a single mint (05_AC MI-02) via idempotency key. |
| FR-436 | M3-F07 | M3 | Mint by a non-owner/non-token-agent shall revert; mint above cap shall revert (MI-05/06; S-15). |
| FR-437 | M3-F07 | M3 | The TokensMinted event and tx hash shall be indexed (finalized blocks only) and recorded (WBS Sprint 7). |
| FR-438 | M3-F08 | M3 | Mock cash shall be minted to each registered investor wallet before settlement (SCO-FR-10). |
| FR-439 | M3-F08 | M3 | Testnet POL shall be topped up to investor wallets when funding cash (Arch §4.3). |
| FR-440 | M3-F08 | M3 | Mock cash shall be labelled mock in UI and contract metadata and never described as real cash (S-19). |
| FR-441 | M3-F09 | M3 | One trade shall exist per allocation (SCO-FR-14, Sequence D). |
| FR-442 | M3-F09 | M3 | Before initiation a funds check shall verify the investor's on-chain cash balance and approval to the DVD Transfer Manager; a short trade shall be refused (SCO-FR-14; T13). |
| FR-443 | M3-F09 | M3 | B&D initiation shall be signed with the B&D key via the worker; the trade shall then wait in "Awaiting acceptance" until investor acceptance appears on chain (SCO-FR-18). |
| FR-444 | M3-F09 | M3 | Initiate Settlement shall be disabled until required approvals exist; investor approval alone is insufficient without B&D approval (05_AC SE-01/02). |
| FR-445 | M3-F09 | M3 | A trade without investor acceptance shall remain in Awaiting acceptance and shall not block other trades (Scope risks). |
| FR-446 | M3-F09 | M3 | If the allocation changes after approval, the allocation version shall increase and approvals reset (05_AC SE-11; reused from the 05_AC pack, D-025). |
| FR-447 | M3-F09 | M3 | A pending-trades counter shall be shown (SE-07). |
| FR-448 | M3-F10 | M3 | Each trade shall settle in one DVD Transfer Manager transaction; any failed check reverts both legs (SCO-FR-11; T11). |
| FR-449 | M3-F10 | M3 | A transfer to a wallet not in the Identity Registry shall revert on-chain (T12; S-15). |
| FR-450 | M3-F10 | M3 | A trade shall be marked Settled once the swap is confirmed on finalized blocks (T11). |
| FR-451 | M3-F10 | M3 | A second settlement of the same trade shall be rejected (05_AC SE-03). |
| FR-452 | M3-F10 | M3 | Free transfer by an outsider wallet shall revert (05_AC SE-08). |
| FR-453 | M3-F10 | M3 | Settlement confirmation target is <60 s after investor acceptance (confirmed, D-021). |
| FR-454 | M3-F11 | M3 | A failed trade shall be assigned a reason code and shown to the operator (SCO-FR-15). |
| FR-455 | M3-F11 | M3 | Infrastructure failures (KMS/RPC) shall retry automatically up to 3 times; reverted transactions shall never auto-retry (Scope D-17, §3.4). |
| FR-456 | M3-F11 | M3 | Business failures (cash, eligibility) shall be fixed by the operator, who re-triggers the trade (Sequence F). |
| FR-457 | M3-F11 | M3 | A stuck or dropped transaction shall be re-sent with the same nonce and more gas by the operator (Scope §3.4). |
| FR-458 | M3-F11 | M3 | The investor shall be notified when funds are short (Sequence F; notification channel not specified in source; set during build). |
| FR-459 | M3-F11 | M3 | The seven failure scenarios (unregistered wallet, missing cash approval, insufficient cash, investor never accepts, RPC outage mid-settlement, duplicate retry, dropped and replaced tx) shall each end with both legs reverted or nothing sent, and a retry path (Scope §5.4). |
| FR-460 | M3-F12 | M3 | Every state change shall write a pending audit row in the same database transaction (Scope §3.3). |
| FR-461 | M3-F12 | M3 | Only the worker shall append; each entry shall include the previous entry's SHA-256, FR link and tx hash where relevant (SCO-FR-12). |
| FR-462 | M3-F12 | M3 | The application DB user shall have UPDATE and DELETE revoked on audit rows (S-11). |
| FR-463 | M3-F12 | M3 | The latest hash shall be anchored to S3 Object Lock at the end of each step; retention is 90 days (confirmed, D-021). |
| FR-464 | M3-F12 | M3 | An on-demand verify job shall fail when any row is altered (S-11 tamper test). |
| FR-465 | M3-F13 | M3 | The indexer shall read finalized blocks only and persist a cursor (§8.2). |
| FR-466 | M3-F13 | M3 | The indexer shall treat the RPC provider as untrusted: verify contract and event signature, de-duplicate by tx hash and log index (S-17). |
| FR-467 | M3-F13 | M3 | Every ChainInstruction shall match one event; missing or unexpected events shall alert (§8.2). |
| FR-468 | M3-F13 | M3 | Reconciliation shall cover deployment, registry, mint and settlement events (WBS Sprint 7); target 100% (Success Factors §4.3). |
| FR-469 | M3-F14 | M3 | The system shall link each obligation to its rule, capability, contract function and tx hash and display the chain (T14). |
| FR-470 | M3-F14 | M3 | The audit verify job shall pass for the traced deal (T14). |
| FR-321 | M3-F15 | M3 | (SF01): Every signing request must match a Queued ChainInstruction; anything else is refused and alerted (SCO-FR-17). |
| FR-322 | M3-F15 | M3 | (SF01): Each KMS key may call only its allowed contracts and functions (for example the B&D key only the DVD Transfer Manager); an off-policy request is refused and alerted. |
| FR-323 | M3-F15 | M3 | (SF01): No platform private key leaves KMS; only the worker IAM role has kms:Sign (S-03). |
| FR-324 | M3-F15 | M3 | (SF02): A ChainInstruction progresses Queued (idempotency key saved) → Signed (nonce set, KMS signature) → Broadcast (hash saved, then sent) → Pending (waiting for receipt) → Confirmed (finalized, event indexed). |
| FR-325 | M3-F15 | M3 | (SF02): A send error (KMS or RPC call failed) returns the instruction to Queued for retry, maximum 3. |
| FR-326 | M3-F15 | M3 | (SF02): A stuck or dropped transaction (timeout) is re-sent by the operator with the same nonce and more gas; a reverted transaction (status 0) is not retried and raises an alert and log. |
| FR-327 | M3-F15 | M3 | (SF03): Every ChainInstruction carries an idempotency key saved at Queued; a retry never creates a second transaction and a replacement reuses the same nonce. |
| FR-328 | M3-F15 | M3 | (SF03): The api writes the business change, any Queued ChainInstruction and the pending audit row in the same database transaction; an instruction or audit entry exists if and only if the business change committed. |
| FR-329 | M3-F15 | M3 | (SF04): A single sender per key is enforced (the worker holds a PostgreSQL advisory lock) and an instruction is marked Confirmed only after finalized blocks. |
| FR-600 | M4-F01 | M4 | The UAT build shall be promoted unchanged from the image built once per commit (Scope §6.2) and pass a smoke test before UAT starts. |
| FR-601 | M4-F01 | M4 | UAT shall contain synthetic data only (S-01), investor test wallets generated per run and topped up with testnet POL (Scope §5.4). |
| FR-602 | M4-F01 | M4 | A UAT reset-to-seeded-state procedure shall exist (runbook, Scope §6.5). |
| FR-603 | M4-F01 | M4 | A change freeze shall apply during sign-off (doc 04 §1). |
| FR-604 | M4-F02 | M4 | T1–T10 shall be executed by S&P users from a clean deploy (Scope §5.5; Success Factors §3). |
| FR-605 | M4-F02 | M4 | Test-to-milestone mapping follows WBS v3 (Wave 1 = T1–T10); the acceptance-criteria scripts are the only reference for UAT scripts, and the Scope Report mapping is superseded (D-030); UAT scripts are the acceptance-criteria scripts only. |
| FR-606 | M4-F02 | M4 | Defects shall be triaged daily; no critical/high defect shall remain open at exit (Scope §5.5). |
| FR-607 | M4-F03 | M4 | T11–T14 shall be executed by S&P users with settlement and reversion tx hashes, retry record, traceability and reconciliation report as evidence (WBS Sprint 10). |
| FR-608 | M4-F03 | M4 | Volume targets shall be met: ≥1 deal end to end, German law only (no rule engine), 5–10 investors registered, ≥5 trades settled, 7/7 failure scenarios, 14/14 tests (Success Factors §3). |
| FR-609 | M4-F03 | M4 | Safety metrics shall show zero partial settlements, zero ineligible transfers, zero mints above cap, zero unapproved mints, zero off-policy signatures, zero duplicates (Success Factors §4.2). |
| FR-610 | M4-F04 | M4 | Regression shall run T1–T14 against the target environment from a clean deploy (WBS Sprint 8). |
| FR-611 | M4-F04 | M4 | The nightly Playwright run shall exceed 90% stability in the final two sprints (Success Factors §4.3). |
| FR-612 | M4-F04 | M4 | A demonstration run of 15 minutes shall complete cleanly (Scope §7.2). |
| FR-613 | M4-F05 | M4 | All controls S-01..S-19 shall pass at the re-check; all M2 findings shall be closed with a closure log (Scope §4.2). |
| FR-614 | M4-F05 | M4 | Zero open high findings from Slither and CodeQL shall exist at the re-check (Success Factors §4.3); the milestone security report is generated via Wiz, Checkmarx, Dependabot and CodeQL (D-035). |
| FR-615 | M4-F06 | M4 | The evidence pack shall contain the recorded demonstration, tx hashes, test results and audit anchor (Scope §5.5). |
| FR-616 | M4-F06 | M4 | Runbooks (reset environment; redeploy suite; recover stuck transaction; rotate secret/KMS key; restart worker; re-drive instructions; switch chain adapter) shall be delivered (Scope §6.5). |
| FR-617 | M4-F06 | M4 | External wording shall be approved by S&P before release (Scope §7.3). |
| FR-618 | M4-F06 | M4 | Withdrawn (D-034): ROI is out of scope. |
| FR-619 | M4-F07 | M4 | The build shall fail when any NonCommercial-licensed file is present (SPDX scan and release gate). |
| FR-620 | M4-F07 | M4 | An SBOM for the smart-contract layer shall be produced in the evidence pack. |
| FR-621 | M4-F07 | M4 | NTT DATA shall present evidence, per-route cost and a recommendation at the production-implementation gate; S&P decides. |

## 4. Business rules register

| BR | Feature | Milestone | Rule |
|---|---|---|---|
| BR-001 | M1-F01 | M1 | Deal Status values are DRAFT and SIGNED; Stage values are TERMS, OBLIGATIONS and SETTLEMENT (M1-F09 source expects 'Jurisdictional'/'Draft': baselined as written in the final workbook (D-007)). |
| BR-002 | M1-F01 | M1 | Where Issuer (or the sorted column value) is missing the row shows 'Not provided'; in sorting such rows are placed after all rows with a value. |
| BR-003 | M1-F01 | M1 | Search is case insensitive. |
| BR-004 | M1-F01 | M1 | Search, Status and Governing Law filters apply together; sorting applies on top of them. |
| BR-005 | M1-F01 | M1 | Column count: six columns (landing) vs seven column headers (empty state) and Governing Law as sortable but not among the six: baselined as written in the final workbook (D-007). |
| BR-006 | M1-F02 | M1 | A newly created draft has all mandatory fields empty and Continue disabled. |
| BR-007 | M1-F02 | M1 | Opening an existing deal lands on the Termsheet step (workbook); resume-at-stage behaviour is not baselined. |
| BR-008 | M1-F03 | M1 | Deal ID and Tranche ID are system-generated (creative liberty for ID generation, V2 Implemented); Correlation ID format and visibility as in the final workbook (D-011). |
| BR-009 | M1-F03 | M1 | Trade Date = current date at draft creation; Settlement Date = Trade Date. |
| BR-010 | M1-F03 | M1 | Continue is enabled only when Blocking errors = 0. |
| BR-011 | M1-F03 | M1 | The Termsheet has no Save Draft action; draft persistence via Continue (TS-111); how WBS "save/resume drafts" is realised: see M1-F12 (mechanism not specified in the final workbook, D-007). |
| BR-012 | M1-F04 | M1 | Lower-case ISIN is normalized to upper case; lower-case Issuer LEI is normalized to upper case with status 'Normalized'. |
| BR-013 | M1-F04 | M1 | ISIN and Issuer LEI are mandatory; empty shows 'Required field'. |
| BR-014 | M1-F04 | M1 | Bill & Deliver Agent LEI is optional but blocking when supplied invalid. |
| BR-015 | M1-F04 | M1 | Bill & Deliver Agent name mandatory and Correlation ID format/visibility stay as in the final workbook (CR-08, CR-09 not adopted, D-011). |
| BR-016 | M1-F05 | M1 | Amount fields (Expected Tranche Issuance Amount, Minimum, Multiple) are never normalized; no M, K or B shorthand. |
| BR-017 | M1-F05 | M1 | Minimum and Multiple are expressed in thousands. |
| BR-018 | M1-F05 | M1 | Reoffer Price is a percentage of par; Reoffer Price empty gives 'Required field'; Fixed Coupon Rate empty is an error. |
| BR-019 | M1-F05 | M1 | Currency supports EUR and USD only (V2 Implemented, D-008). Currency mandatory and EUR default removed (CR-01, CR-02) are not adopted (D-008). |
| BR-020 | M1-F06 | M1 | Maturity Date must be after the current date. |
| BR-021 | M1-F06 | M1 | Offering Type options are only Domestic and Regulation S; Governing Law only German law, read-only (V2 Implemented). |
| BR-022 | M1-F06 | M1 | Product Type has exactly three options. |
| BR-023 | M1-F06 | M1 | Use of Proceeds categories: Renewable_Energy, Energy_Efficiency, Pollution_Prevention_Control, Sustainable_Water_Wastewater, Clean_Transportation, Green_Buildings, Sustainable_Land_Use_Biodiversity, Climate_Change_Adaptation, Circular_Economy. |
| BR-024 | M1-F06 | M1 | Governing Law position (CR-05) and a Germany-only Listing Venue (CR-03, CR-04) are not adopted; all venues are offered (D-009). |
| BR-025 | M1-F07 | M1 | Pilot network is TestNet (Amoy); chain selection is configuration, not user input. |
| BR-026 | M1-F07 | M1 | Network naming 'Polygon' / 'Amoy Testnet' on deployment screens (CR-10, CR-12) is treated as reflected where the workbook shows it; M1 keeps 'TestNet (Amoy)' (D-033). |
| BR-027 | M1-F08 | M1 | Whole-amount fields (Expected Tranche Issuance Amount, Minimum, Multiple) are never offered for normalization. |
| BR-028 | M1-F08 | M1 | Blocking errors counter = number of fields in blocking error; Continue (M1-F03) depends on it. |
| BR-029 | M1-F09 | M1 | Tokenized / DLT Bond must be Yes; No is blocked by popup. |
| BR-030 | M1-F09 | M1 | Options per control are exactly as listed in FR-046; withdrawn options are not offered (Register Type 'Others' removed, V2 Implemented). |
| BR-031 | M1-F09 | M1 | Continue is enabled only when Tokenized / DLT Bond = Yes, all three dropdowns are answered and the transferability answer is permitted (M1-F10). |
| BR-032 | M1-F09 | M1 | Central Registrar stays as in the final workbook (CR-06 not adopted, D-010). |
| BR-033 | M1-F10 | M1 | Obligation contributions: Token Representation Model 0; Register Type 1 (either option); Whitelist Only 1; total 2, all blocking. |
| BR-034 | M1-F10 | M1 | Unrestricted transferability is not permitted (V2 Implemented; the Discussions V2 popup wording differs from the workbook string; workbook baselined; D-033). |
| BR-035 | M1-F10 | M1 | Step reference 'Step 7' in the note is Obligations in the 13-step order (D-004); CR-13 (Obligations before Review) is not adopted. |
| BR-036 | M1-F11 | M1 | M1 authentication uses demo credentials, not Okta (WBS Sprint 2, Revision Notes); Okta SSO is committed for M2. |
| BR-037 | M1-F11 | M1 | A single POV user; no role management (D-003). |
| BR-038 | M1-F12 | M1 | Step order and numbering follow the 13-step UI deck (D-004): Review is Step 6 and Obligations Step 7; 'Obligations before Review' is not adopted. |
| BR-039 | M1-F12 | M1 | Contract address and DTI are not editable in M1. |
| BR-040 | M1-F13 | M1 | All obligations can be overridden and only the Issuer can write obligation content (D-023); reference data comes from a static extract loaded by the seed script (D-023). |
| BR-041 | M1-F13 | M1 | Withdrawn (D-038): the "rule content changes without a code release" rule applied to a rule engine, which is not built. |
| BR-042 | M1-F14 | M1 | Only synthetic or masked data is used (S-01). |
| BR-043 | M1-F14 | M1 | Configuration via environment variables and Secrets Manager only (Scope §6.2). |
| BR-044 | M1-F14 | M1 | Okta authentication control S-06 is allocated to M1 by Scope Report but sign-in in M1 uses demo credentials (WBS v3 wins; D-001, D-014). |
| BR-100 | M2-F01 | M2 | The POV has a single user and no role management; roles Admin/Syndicate/B&D operator/Investor are out of POV (D-003). |
| BR-101 | M2-F01 | M2 | Authentication is by Okta (OIDC) with short-lived tokens (Scope S-06). |
| BR-102 | M2-F01 | M2 | Okta sign-in supersedes the M1 demo-credential sign-in (M1-F11); demo credentials are not retained as a fallback (the final workbook is authoritative; D-014). Doc 04 states "Okta not part of POV"; WBS v3 (Okta committed in M2) and the final workbook prevail (D-014). |
| BR-103 | M2-F01 | M2 | With a valid existing Okta session the password step is skipped; session lifetime and 'Keep me signed in' duration are not specified in the final workbook (D-014). |
| BR-104 | M2-F02 | M2 | The second factor cannot be bypassed; the application is unreachable until Okta Verify succeeds. |
| BR-105 | M2-F02 | M2 | Okta Verify (code or push) are the only second-factor methods in scope. |
| BR-106 | M2-F03 | M2 | The stakeholder set is always seven roles: six fixed roles plus one derived registrar. Role names (D-032, as shown in the UI deck and 05_AC): Issuer; Lead Manager / Joint Bookrunner; Bill & Deliver Agent; Listing Agent (listed bonds); Common Safekeeper (NGN only); Tokenisation Registrar (the derived registrar card; DLT issuances); Platform Operator (DLT issuances). The workbook counts seven cards without naming them; the workbook count stands. |
| BR-107 | M2-F03 | M2 | The Issuer card values come from the Termsheet and are not editable on this step. |
| BR-108 | M2-F03 | M2 | Exactly one registrar card is shown; Register Type options are owned by the Jurisdictional Profile (M1); Central Registrar is retained as in the final workbooks (D-010). |
| BR-109 | M2-F04 | M2 | LEI rule is "20 chars = 18 alphanumeric + 2 digits"; it is not an ISO 17442 checksum rule and "placeholder text" is not further defined in the workbook. |
| BR-110 | M2-F04 | M2 | EVM wallet rule is 0x + 40 hex; the zero address is rejected; EIP-55 checksum is not mentioned although mixed case is accepted (checksum validation is Scope S-08 for allocation files, a candidate enhancement not baselined in M2; D-025). |
| BR-111 | M2-F05 | M2 | Name uniqueness is case- and whitespace-insensitive across all seven roles. |
| BR-112 | M2-F05 | M2 | LEI uniqueness is case-insensitive across all seven roles including the derived registrar. |
| BR-113 | M2-F05 | M2 | Wallet uniqueness is case-insensitive after whitespace stripping; a duplicate error applies only to a format-valid wallet. |
| BR-114 | M2-F05 | M2 | The Stakeholders step is Complete only when all seven roles are complete, valid and unique. |
| BR-115 | M2-F06 | M2 | Eligibility Policy has a single value, Professional Only, and cannot be edited. |
| BR-116 | M2-F06 | M2 | Lock-up Days is fixed at 0 because the deal settles as an atomic transaction; trade date equals settlement date. Lock-up is configuration only; no on-chain enforcement (D-026). |
| BR-117 | M2-F07 | M2 | Transfer Notes are limited to 128 characters and stored and displayed as plain text; never executed. |
| BR-118 | M2-F07 | M2 | Freeze Wallet Capability and Forced Transfer Capability switches are stored as configuration; there is no on-chain enforcement (configuration only; D-026, D-028). KYC Required and AML Required controls are not in the finalized workbook (removed per Discussions V2). |
| BR-119 | M2-F07 | M2 | The Transfer Controls step is read-only after sign-off. |
| BR-120 | M2-F08 | M2 | System-generated allocation record fields are never user-editable; the server rejects tampered values. |
| BR-121 | M2-F08 | M2 | IssueBook is the only Allocation Source in this release; no other allocation sources are offered (D-024). |
| BR-122 | M2-F09 | M2 | Reconciliation difference = allocation total minus Final Issuance Amount (signed). |
| BR-123 | M2-F09 | M2 | Investor LEI is the only optional allocation row column. |
| BR-124 | M2-F09 | M2 | Next is blocked until every row is complete and valid; whether Next is also blocked on MISMATCH is not stated in the workbook (not specified in the final workbook; D-007); Scope D-11 and WBS require reconciliation before deployment (see M2-F13). |
| BR-125 | M2-F10 | M2 | Only .csv and .xlsx are accepted; the default import mode is 'Replace existing rows'. |
| BR-126 | M2-F10 | M2 | Re-uploads replace the list until the allocation is confirmed final (Scope D-11, T6); an upload replaces all existing investors (D-027); the confirm-final action is not defined in the workbook (D-007; see M2-F15). |
| BR-127 | M2-F11 | M2 | A downstream step is reachable only when its upstream step is valid and Complete. |
| BR-128 | M2-F11 | M2 | Changing an upstream value that affects a derived downstream value invalidates the downstream Complete status. |
| BR-129 | M2-F12 | M2 | The capability set is closed at five; extending it requires a change request. |
| BR-130 | M2-F12 | M2 | There are no free-form contract settings and no generated Solidity beyond pre-reviewed modules (Scope D-07). |
| BR-131 | M2-F12 | M2 | Freeze, forced transfer and lock-up configured on the Transfer Controls screen are stored as configuration; there is no on-chain enforcement (configuration only; D-026, D-028). |
| BR-132 | M2-F13 | M2 | The deploy gate is evaluated on the server, never on client state alone. |
| BR-133 | M2-F13 | M2 | The gate opens only when the allocation reconciles and all mandatory obligations are met (WBS Sprint 5). |
| BR-134 | M2-F14 | M2 | Testnet only; pilot tokens are labelled testnet (Scope S-02, S-19). |
| BR-135 | M2-F14 | M2 | One ERC-3643 suite per deal; supply fixed at deployment (Scope §2.2). |
| BR-136 | M2-F14 | M2 | Deployment is not attempted while the deploy gate (M2-F13) is closed. |
| BR-137 | M2-F15 | M2 | Investor registration occurs after token deployment; allocation file checks remain off-chain (Architecture Sequence B). |
| BR-138 | M2-F15 | M2 | One wallet per investor (Scope §8.1). |
| BR-139 | M2-F15 | M2 | Registration of allocated wallets is performed through ChainInstructions under the signing policy (M3-F15). |
| BR-143 | M2-F17 | M2 | The M2 gate entry condition is S-01..S-14 and S-16 passing and the deploy flow working. |
| BR-144 | M2-F17 | M2 | Synthetic or masked data only; no personal or production data (S-01). |
| BR-145 | M2-F17 | M2 | Zero open high findings from Slither and CodeQL at M2 (Success Factors; target confirmed, D-021). |
| BR-200 | M3-F01 | M3 | Review never mutates data; changes are made only in the originating step. |
| BR-201 | M3-F02 | M3 | Every obligation may be overridden with mandatory commentary and evidence; the mandatory/overridable status is still displayed (D-023). Only the Issuer can write overrides and obligation content. |
| BR-202 | M3-F02 | M3 | A mandatory obligation that is neither resolved nor overridden blocks deployment (see M2-F13) and sign-off. |
| BR-203 | M3-F02 | M3 | Every obligation attempt (accepted or refused) is audited with the acting user. |
| BR-204 | M3-F02 | M3 | Commentary is required; a minimum length (05_AC OB-02) is a candidate enhancement not baselined (D-025). |
| BR-205 | M3-F03 | M3 | Withdrawn (D-038). |
| BR-206 | M3-F04 | M3 | Terms hash is SHA-256 over the locked terms; the hash shown in the UI equals the hash embedded in generated code (05_AC SO-05). |
| BR-207 | M3-F04 | M3 | Controls are included in the terms hash (05_AC TC-17; reused here from the 05_AC pack, D-025). |
| BR-208 | M3-F05 | M3 | Network is Polygon Amoy only; mainnet requires explicit controlled flag (S-02). |
| BR-209 | M3-F05 | M3 | Mock/testnet labelling visible (S-19). |
| BR-210 | M3-F06 | M3 | Supply is fixed at deployment; mint above cap is impossible. |
| BR-211 | M3-F07 | M3 | Only the token-agent role mints, using the single POV KMS key and only via signing policy (S-04; D-016). |
| BR-212 | M3-F07 | M3 | Supply is minted once. |
| BR-213 | M3-F08 | M3 | Only registered wallets are funded. |
| BR-214 | M3-F08 | M3 | Funding runs as a ChainInstruction under signing policy. |
| BR-215 | M3-F09 | M3 | The orchestrator never settles on behalf of the investor. |
| BR-216 | M3-F09 | M3 | Eligible set = wallets on the whitelist / eligibility registry, i.e. registered wallets (SE-10; D-018). |
| BR-217 | M3-F10 | M3 | Both tokens must be on the same chain (known limitation). |
| BR-218 | M3-F10 | M3 | No custom DvP contract is written. |
| BR-219 | M3-F11 | M3 | A retry never creates a second transaction (idempotency key). |
| BR-220 | M3-F11 | M3 | Reverts alert and log. |
| BR-142 | M3-F15 | M3 | unchanged \| |
| BR-140 | M3-F15 | M3 | Only the worker signs, sends and appends to the audit log; the api records intent and never touches KMS or the chain. |
| BR-141 | M3-F15 | M3 | Long-running actions return 202 with an operation id (Scope §3.3). |
| BR-300 | M4-F01 | M4 | No new scope is introduced during UAT (WBS planning assumptions); changes follow change-request governance. |
| BR-301 | M4-F07 | M4 | T-REX under GPL-3.0 is used for the testnet POV only. |
| BR-302 | M4-F07 | M4 | Legal interpretation rests with S&P Legal. |
