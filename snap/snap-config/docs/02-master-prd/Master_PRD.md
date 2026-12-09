# Master Product Requirements Document — Smart Contract Orchestrator (SCO)
**S&P Global — Bond Tokenization Proof of Value (POV) · Polygon Amoy · ERC-3643 (T-REX)**

| Item | Value |
|---|---|
| Document | Master PRD (single source of truth, all milestones) |
| Version | 0.2 – decisions of 2026-12-09 applied; baseline for review and freeze |
| Date / last updated | 2026-12-09 |
| Decisions | Product-owner answers to all earlier open questions were confirmed on 2026-12-09 and are logged in §10 as D-001..D-042 (formerly OQ-001..OQ-037). The UI deck (15 pages) was re-read on the same date. |
| Client / delivery partner | S&P Global / NTT Data |
| Engagement window | 19-Oct-2026 → 22-Jan-2027 (WBS v3 rebaseline; Scope Report v1.0 stated 25-Dec-2026 – D-001, confirmed) |
| Milestones | M0 (documentation baseline, 30-Oct-2026; signed off 18-Nov-2026) · M1 (27-Nov-2026; QA sign-off 5-Dec-2026) · M2 (11-Dec-2026) · M3 (01-Jan-2027, review 04-Jan) · M4 (22-Jan-2027) |
| Status of M1 / M2 | Baselined from the finalized workbooks "M1 Test Scenarios and Acceptance Criteria.xlsx" and "M2 Test Scenarios and Acceptance Criteria.xlsx" |
| Status of M3 / M4 | Derived from the reference documents and confirmed decisions D-001..D-042; only owner-deferred items (D-037) remain **TBD** |
| Companion documents | `/docs/01-discovery`, `/docs/03-milestones`, `/docs/05-traceability`, `/docs/06-quality` |

**How to read this document.** Section 5 holds every feature with IDs, requirements and acceptance criteria. "Baselined" means taken from a finalized workbook without reinterpretation. "Derived" means assembled from the Scope Report, architecture/readiness documents, WBS and discussions log. Decisions are cited as "D-nnn" (formerly OQ-nnn) and are listed in §10; "TBD – deferred by owner (D-037)" marks the only items left open. Source-document architecture requirements are written `SCO-FR-nn` (document 02, FR-0..FR-19) to avoid confusion with this PRD's `FR-nnn`.

---

## 1. Product Overview

### 1.1 Product vision and objectives
The SCO is a web application and API that takes a finalised termsheet through a jurisdiction profile, stakeholder and transfer-control configuration, allocation upload, contract configuration, deployment of an ERC-3643 (T-REX) token suite per deal, minting into B&D Bank inventory and atomic delivery-versus-payment (DvP) settlement on Polygon Amoy, with synthetic data, fully audited and explainable (Scope Report §1).
The POV must demonstrate four things (SCO Architecture §2):
1. Jurisdiction rules drive the deal; an override needs commentary and evidence.
2. Only eligible investors can hold the bond.
3. Delivery and payment are atomic (bond and cash both move, or neither).
4. Every action is traceable, from requirement to transaction hash.

### 1.2 Business background and problem statement
Business background: S&P Global is evaluating tokenised primary bond issuance through a proof of value delivered by NTT Data. The flow starts post-mandate, at term finalisation; bookbuilding, pricing and allocation stay off-chain and arrive as a file (Scope Report §1). An explicit problem statement is not written in the source documents; the POV objectives above and the success framework (§1.5) stand in for it. *TBD – deferred by owner (D-037) if a formal problem statement is wanted.*

### 1.3 Business goals and expected outcomes
- A business user completes the flow unaided from finalised termsheet to settlement (UAT criterion, Success Factors §6.1).
- Every obligation is explainable; a transfer to an unregistered wallet is refused by the token; settlement is atomic; every material event is traceable (the five QA claims, Scope §5).
- Claims made externally must match what was built: "first rules-driven tokenised bond contract configured and deployed" is defensible; "issued a tokenised bond" is not (testnet, EURD test token) (Scope §7.3). [Amended: product owner, cross-cutting]

### 1.4 Target users, personas and stakeholders
| Persona / stakeholder | Description (as stated in sources) |
|---|---|
| Deal User (POV single user) | Issuer-side / syndicate user who creates and progresses deals; the only authenticated user type in the POV (Scope §1; SCO-FR-19). Also referred to as "syndicate manager" (M2 TS-103) and "issuer" (AC-JUR-09). |
| B&D Bank operator | Starts and re-triggers trades, receives minted supply in the B&D wallet; blueprint role (Arch §7.1); POV approvals by the single user (D-003, D-017). |
| Investor | Holds a wallet (EOA) and accepts trades from their own wallet; no investor UI in the POV per Scope/Arch, the UI deck's Investor Portal page is a reference mock only (D-020, confirmed). |
| S&P Global | Client sponsor; UAT testers (11–22 Jan 2027 TBC); InfoSec; Legal (open-source counsel); Enterprise Architecture; Cloud and Okta teams. |
| NTT Data | Delivery partner: product, architecture, development pods, QA, DevOps. |

### 1.5 Success metrics and KPIs (Success Factors doc 03; targets confirmed, D-021)
| Category | Metric | Target |
|---|---|---|
| Volume | Deals end to end / jurisdiction / investors registered / trades settled | ≥1 / German law only / 5–10 / ≥5 |
| Volume | Failure scenarios; acceptance tests | 7 of 7; 14 of 14 (T1–T14) |
| Quality – explainability | Obligation explainability; override evidence; audit linkage; end-to-end trace; audit chain integrity | 100% each |
| Quality – explainability | Evidence correctness and explanation clarity (panel rating) | ≥90% agree |
| Quality – on-chain safety (zero tolerance) | Partial settlements; ineligible transfers; mints above cap; unapproved mints; off-policy signatures; duplicates; key exposures; unauthorised actions | 0 each |
| Quality – system | Reconciliation completeness; allocation-validation detection (seeded malformed-file pack); deploy-gate correctness; failure handling | 100% each |
| Quality – system | Open high findings (CodeQL; security report pack from Wiz, Checkmarx, Dependabot, CodeQL at M2, M3 and M4 – D-035); nightly E2E stability | 0; >90% in final two sprints [Amended: product owner, cross-cutting] |
| Performance | Termsheet → deployed suite (user time); deployment confirmation on Amoy; settlement after investor acceptance | <30 min; <2 min; <60 s |
| Financial | ROI – Withdrawn (D-034): out of scope | n/a |
Counter-metrics: the zero-tolerance safety metrics are the counter-measures to speed targets – no performance target may be met by weakening validation, signing policy or audit (derived from Success Factors §4.2).

---

## 2. Scope Definition

### 2.1 In scope (committed)
- Deal Calendar, deal history and holistic view; deal creation from finalised terms; Termsheet entry with DLT information block and standard nomenclature (BDT validation and normalization).
- Jurisdiction profile: German law only (eWpG and BaFin); live obligations preview. There is no rule engine and no generic or second jurisdiction (D-038).
- Stakeholders and authority assignment (no registrar integration); transfer controls; allocation and issuance preparation (file upload and manual rows).
- Obligations with overrides requiring commentary and evidence; Review; Sign-off with terms hash and lock.
- Contract configuration from a closed set of five capabilities; deploy gate; ERC-3643 suite per deal through the T-REX factory on Polygon Amoy (switchable to mainnet by configuration, guarded).
- Investor identity registration; mint of the full supply to B&D inventory after approval; EURD test token funding; atomic DvP via the DVD Transfer Manager with funds check, revert, failure notice and retry. [Amended: product owner, cross-cutting]
- Hash-chained audit trail, reconciliation and end-to-end traceability; Okta login (M2).
- Environments (local, dev, QA, UAT), CI/CD, security controls and InfoSec reviews, UAT waves and PoV sign-off.

### 2.2 Out of scope
Pre-issuance workflows ahead of mandate; bookbuilding, pricing and allocation systems; corporate actions (coupons, redemption, registry updates); real-time KYC/AML, CRM and book-builder integration; secondary market; cross-chain settlement; omnibus custodian wallets; investor UI/portal (investors sign from their own wallet; D-020); user roles beyond the single POV user (blueprint); third-party security audit, penetration test, performance engineering, production deployment; second region and multi-environment roll-out beyond dev, QA, UAT (blueprint); registrar integration.
**Out of scope (D-028):** stretch items (on-chain freeze/pause/forced transfer; on-chain lock-up; post-mint inventory migration; second jurisdiction; OpenZeppelin Defender) are removed from the plan; ROI measurement is out of scope (D-034). The lock-up, freeze, forced-transfer and wallet-registration flags are stored and audited as configuration only (D-026).

### 2.3 Assumptions
- A-01 Synthetic or masked data only; testnet only; the EURD test token is not real cash (Scope S-01/S-02/S-19). [Amended: product owner, cross-cutting]
- A-02 Single POV user, no role management; blueprint adds roles without touching endpoints (Scope §8.1).
- A-03 One wallet per investor (Scope §8.1).
- A-04 Milestone structure and dates follow WBS v3; engagement ends 22-Jan-2027 and other source dates are kept as stated (D-001, D-029).
- A-05 Where finalized M1/M2 workbooks differ from the older QA pack (05_Acceptance-Criteria v1.0), the workbooks prevail; 05_AC rules absent from M2 are not baselined (D-006, D-007, D-024, D-025).
- A-06 Decisions D-001..D-042 are confirmed by the product owner; items built behind an interface (Scope §8.2) follow the confirmed decision.
- A-07 Step numbers 1–13 follow the UI deck (D-004); the UI deck is an early mock-up and the final M1/M2 workbooks prevail where they differ (D-005).
- A-08 Hosting and tooling: ECS, Java 21, IHS Markit Artifactory, Checkmarx, Terraform IaC, internal ALB (D-031); one KMS key (D-016); SNS + SQS queue (D-015).

### 2.4 Constraints
Engagement window and rebaselined milestone dates; access to S&P tenant (AWS accounts, Okta clientID, Splunk endpoints) is on the critical path (Environment Readiness §7); no GPL Solidity compiled or linked into off-chain processes; NonCommercial-licensed T-REX compliance modules excluded (Legal Disposition); holiday windows (25-Dec, 01-Jan) with no S&P sessions; both tokens in DvP must be on the same chain (Arch §4.3).

### 2.5 Dependencies
S&P: tenant and pipeline access, Okta tenant/clientID/test accounts, RPC provider choice and testnet funding route, German-law obligation content, reference data, UAT testers, InfoSec review window, Legal decisions on licensing (see §10 decision log and `/docs/05-traceability/Feature_Dependency_Matrix.md`).

### 2.6 Risks (Scope §8.4, WBS)
Late tenant access (mitigate: local Hardhat); single worker bottleneck (accepted, restart runbook); investor acceptance depends on an external wallet (scripted EOA; Awaiting acceptance state); T-REX suite configuration complexity (sprint-1 spike); late German-law obligation content (German law only, explainability first); RPC rate limits/outages (bounded retries, finalized-block indexing); InfoSec lead time unknown; year-end availability; licence interpretation (Legal Disposition); conflicts between documents (resolved by decisions, see §9).

---

## 3. Product & Functional Architecture

### 3.1 Major product modules
| Business module | Capability | Milestone |
|---|---|---|
| Deal Calendar | Browse, search, filter, sort, paginate, open, create | M1 |
| Termsheet | Standardised term entry with validation/normalization (BDT) and DLT block | M1 |
| Jurisdictional Profile & Obligations | Questionnaire, German-law obligations derivation, obligations preview | M1 (→M3 obligations resolution) |
| Platform Foundation | Sign-in, workflow navigation, German-law obligations, environments/CI/CD | M1 |
| Authentication (Okta) | SSO, password and MFA | M2 |
| Stakeholders | Seven role cards with name, LEI, EVM wallet | M2 |
| Transfer Controls | Eligibility policy, lock-up, notes, compliance controls | M2 |
| Allocation & Issuance Preparation | Allocation record, rows, reconciliation, upload | M2 |
| Contract Configuration & Deployment | Capability mapping, deploy gate, ERC-3643 deployment, investor registration | M2 |
| Chain Instruction Processing | Signing policy, ChainInstruction lifecycle, DB-row hand-off, SNS+SQS queue | M3 |
| Review, Obligations & Sign-off | Review, overrides, terms hash and lock | M3 |
| Contract Code | Preview, export, deploy record | M3 |
| Mint | Readiness, approval, mint | M3 |
| Settlement (DvP) | EURD test token, approvals, atomic swap, failure/retry | M3 [Amended: product owner, cross-cutting] |
| Audit, Reconciliation & Traceability | Hash-chained log, indexer, trace view | M3 |
| UAT & Acceptance | Hardening, UAT waves, InfoSec closure, handover | M4 |

Backend modules (Scope §2.1): deal, rules, contract, allocation, workflow, settlement (api role); chain, audit (worker role). Each is a top-level package with its own schema; no cross-schema foreign keys.

### 3.2 High-level functional architecture
One Spring Boot application (Spring Modulith) built as one image, run in two roles. **api role** (1..n tasks): serves the Angular app, writes business data, records intent (Queued ChainInstruction and pending audit row in one commit); cannot sign. **worker role** (exactly one task): the only component that signs (AWS KMS, secp256k1), manages nonces, sends transactions, indexes finalized chain events, reconciles and appends the hash-chained audit log. Hand-off api→worker uses an SNS + SQS queue (D-015; Kafka/MSK dropped; queue transport is introduced in M3, M2 keeps the database-row ChainInstruction model); the database row is the source of truth. Signing uses one AWS KMS key in the POV (D-016); role separation is enforced by the signing policy (allowed contracts and functions per request). Runtime: Java 21 on ECS behind an internal ALB; images in IHS Markit Artifactory; infrastructure as code with Terraform; Checkmarx scanning (D-031). Contract deployment is wallet-based: it is started from the deploying wallet and a wrong-network deployment is blocked, while the chain adapter still isolates network and chain id (D-019). Data in RDS PostgreSQL (schema per module) and S3 (evidence files, audit anchors in Object Lock). Front end: Angular 22 on S3/CloudFront; ALB routes /api to the api role. Chain access through an adapter isolating network, RPC and chain id (Polygon Amoy via third-party RPC; mainnet only by configuration plus explicit controlled flag).

### 3.3 Business workflows
End-to-end issuance flow (SCO Architecture §4.1, WBS v3):
1. Sign in (demo credentials in M1; Okta in M2) → Deal Calendar → Create/Open deal.
2. 13 steps in three phases (UI deck, D-004). Phase 1 Deal Setup: Termsheet/Taxonomy Standardization (Step 1) → Jurisdictional Profile (2) → Stakeholders (3) → Transfer Controls (4) → Allocation & Issuance Preparation (5). Phase 2 Review and Authorization: Obligations (6) → Review (7) → Smart Contract Code Preview (8) → Sign-off (9). Phase 3 Execution and Settlement: Code Deployment (10) → Mint Preparation & Execution (11) → B&D Approval (12) → Initiate DVD Transaction (13). The Investor Portal "Settlement Approval & Execution" page is outside the 13 steps and is a reference mock only (D-020). Obligations precedes Review (CR-13 adopted by the product owner). [Amended: product owner, spec-m3-f01 step order]
3. Deployment: obligations map to five capabilities; deploy gate blocks while a mandatory obligation is open; worker deploys the per-deal ERC-3643 suite via the T-REX factory; supply cap frozen at allocation total.
4. Investor registration after deployment: per wallet an identity, an eligibility claim signed by the claim-issuer key and an entry in the whitelist / eligibility registry (implemented with the ERC-3643 Identity Registry; D-018).
5. Mint after B&D approval to the B&D wallet only; EURD test tokens funded to registered wallets; B&D initiates each trade; investor accepts from own wallet; DVD Transfer Manager swaps in one transaction; failures revert both legs and are reason-coded for retry. [Amended: product owner, cross-cutting]
6. Reconcile (every instruction matched to its event), anchor audit hash, trace any obligation to tx hash.

### 3.4 User journeys
- UJ-1 (M1): Deal User signs in, opens Deal Calendar, creates a deal, completes Termsheet and Jurisdictional Profile, sees obligations preview (AC-JUR-09, AC-CAL-09/10).
- UJ-2 (M2): Deal User signs in through Okta, completes Stakeholders, Transfer Controls and Allocation (Step 5) and the deal is ready for Review; Review (Step 7) is delivered in M3 and is not part of this journey (D-040) (AC-STK-E2E-01, AC-TRC-E2E-01, AC-ALLOC-E2E-01). [Amended: product owner, spec-m3-f01 step order]
- UJ-3 (M3): Deal User resolves obligations, signs off, deploys and mints, funds cash, initiates trades; an ineligible trade reverts, is reported and retried (T11–T13).
- UJ-4 (M3/M4): Reviewer traces one obligation to its transaction hash (T14).
Named protagonists are not provided in the sources; journeys are written against the Deal User persona.

### 3.5 System interactions and integration overview
Okta (OIDC); Polygon Amoy via RPC provider; AWS KMS, Secrets Manager, S3 Object Lock, RDS, ECS (Fargate), IHS Markit Artifactory (image registry), CloudFront/WAF/Route 53/ALB; CloudWatch, CloudTrail and Splunk (OTel); GitHub Actions; T-REX factory and shared contracts; investor EOA wallets. Detail in §7.

### 3.6 Data flow overview
Browser → CloudFront/WAF → ALB → api (validates Okta token, deny-by-default) → PostgreSQL (business change + Queued ChainInstruction + pending audit row, one commit) → queue signal (SNS + SQS) → worker (policy check → KMS sign → RPC → Amoy) → finalized-block indexer → reconciliation vs instructions → hash-chained audit append → anchor to S3 Object Lock. Evidence files are stored in S3 Object Lock. Progress of long-running actions (deploy, register, mint, settle) returns 202 with an operation id and is streamed over SSE with polling fallback.

---

## 4. User Roles & Permissions

### 4.1 POV position (confirmed)
The POV has a single authenticated user with no role management; every endpoint passes a deny-by-default authorization check and every write and audit entry records the acting user (SCO-FR-19, Scope D-02, S-07). Roles are added in the blueprint without touching endpoints. There is no role matrix in the POV (D-003); the Issuer is the only user who can write rule content and overrides (D-023).

### 4.2 On-chain / system actors (confirmed)
| Actor | Responsibility |
|---|---|
| api role | Records intent; cannot sign |
| worker role | Only signer/sender/indexer/audit appender |
| Signing key | One AWS KMS key in the POV (D-016); the signing policy limits each request to its allowed contract and function |
| Owner role | Configures the suite |
| Token agent role | Registers identities, mints; can freeze/force-transfer (configuration only, D-026) |
| Claim issuer role | Signs eligibility claims |
| B&D wallet | Receives supply and starts each trade behind a settlement-party signer interface |
| Investor EOA | Approves cash and accepts trades from own wallet; platform never moves investor cash without on-chain approval |

### 4.3 Blueprint roles (out of POV; SCO Architecture §7.1)
POV = single user, no roles, no RBAC (D-003). The table below records only source statements for the post-POV blueprint and is not a POV requirement; the "agreed role matrix" of 05_Acceptance-Criteria DC-04 is not applicable.
| Capability | Admin | Syndicate | B&D operator | Investor |
|---|---|---|---|---|
| Manage German-law obligation content; view all deals and audit | ✔ | | | |
| Approve mints / start trades | ✘ | ✘ (cannot approve own mint) | ✔ (start/re-trigger trades on assigned deals; approve mints if named) | |
| Create deals, questionnaire, override, upload allocations, request deployment | | ✔ | | |
| See unassigned deals | | | ✘ | |
| See own allocation, wallet, trades; accept trades | | | | ✔ |
| See other investors | | | | ✘ |
Older QA-pack roles (Viewer – no edit/override/sign; Signer) are cited in 05_Acceptance-Criteria and are not applicable to the POV (D-003).

### 4.4 Feature-level access restrictions (confirmed)
Authenticated access required for all features (M1: demo credentials; M2: Okta); after sign-off all upstream steps are read-only (AC-TRC-07); Generate Smart Contract Code is disabled before sign-off; mint refused without approval; signing only under policy; audit rows are append-only for the application DB user.

---

## 5. Functional Requirements

### 5.0 Conventions, definition of done and priority scheme
**Hierarchy:** Product → Milestone → Module → Feature → Sub-feature → User story → Acceptance criterion. IDs: M1, M1-MOD-01, M1-F01, M1-F01-SF01, M1-F01-US01, M1-F01-AC01, FR-nnn, BR-nnn, NFR-nnn. FR/BR ranges: M1 FR-001–199 / BR-001–099; M2 FR-200–399 / BR-100–199; M3 FR-400–599 / BR-200–299; M4 FR-600–699 / BR-300–399.
**MoSCoW for workbook-based features:** source priority P1 = Must, P2 = Should, P3 = Could (highest priority present in the feature). Each acceptance criterion cites its source ID and priority.
**Enhancement vs new:** each feature's Type states whether it is New or an Enhancement of an earlier feature.
**Global Definition of Done (Scope Report §7.1), applies to every feature:** code reviewed by a second developer with no unresolved comment; unit, module and integration tests written and passing (contract changes carry Hardhat tests); lint, CodeQL, Checkmarx, Dependabot, secret scan and dependency scan clean in CI and the Spring Modulith boundary check green; server-side validation and deny-by-default authorization in place with negative cases tested; pending audit row written in the same commit for every state change, linked to its requirement and, where relevant, tx hash; OpenAPI file updated and client regenerated; Flyway migrations included and repeatable; deployed to dev from a clean deploy and exercised by QA; any new configuration or runbook step documented. [Amended: product owner, cross-cutting]
**Step numbers** 1–13 follow the UI deck (D-004); features keep their IDs. **Decisions** are logged in §10 as D-nnn (formerly OQ-nnn).
**Engineering conventions that bind all features (Scope §3.3):** API contract first (one OpenAPI file; client generated; build fails on drift); long-running actions return 202 with an operation id and progress over SSE with polling fallback; one commit for business change + ChainInstruction + pending audit row; idempotency key on every ChainInstruction; no cross-module schema foreign keys; validation lives on the server (Angular validators are a convenience only).


## 5.1 Feature catalogue by milestone

### M1 — Deal Setup & Jurisdiction Profile

M1 (WBS v3 milestone 27-Nov-2026, Sprints 2–3; D-001) covers sign-in with demo credentials, Deal Calendar, Termsheet (workbook prefix `TAX`) and Jurisdictional Requirements Profile. Workbook-based features are Baselined from "M1 Test Scenarios and Acceptance Criteria" (120 scenarios TS-013..TS-132, 44 acceptance criteria, all Met; TS-001..TS-012 absent from the final workbook, D-002). Role used throughout: "Deal User (POV single user)"; no roles or RBAC in the POV (D-003). The final workbook is the sole authority for M1/M2 (D-006, D-007); the 13-step UI deck order applies (D-004). Priority mapping: P1=Must, P2=Should, P3=Could.

#### Modules

- M1-MOD-01 Deal Calendar — M1-F01, M1-F02
- M1-MOD-02 Termsheet — M1-F03, M1-F04, M1-F05, M1-F06, M1-F07, M1-F08
- M1-MOD-03 Jurisdictional Requirements Profile — M1-F09, M1-F10
- M1-MOD-04 Platform Foundation (derived; no workbook ACs) — M1-F11, M1-F12, M1-F13, M1-F14

##### MODULE M1-MOD-01 — Deal Calendar

#### M1-F01 — Deal Calendar browse
| Attribute | Value |
|---|---|
| Module | M1-MOD-01 Deal Calendar |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M1 Test Scenarios and Acceptance Criteria › Acceptance Criteria / Test Scenarios › CAL-01..08, CAL-11, CAL-12 (TS-013..025, TS-029..041); WBS v3 › Sprint 2 |
| Depends on | — |
| Status | Baselined – final workbook (D-006) |

**Business objective.** Give the Deal User a single landing list of all deals that can be searched, filtered, sorted and paged, so that an existing deal is found quickly.
**Description & scope.** Landing screen "Deal Calendar" with heading, sub-heading, result count, search, Status and Governing Law dropdowns, Clear filters, Create New Deal, deal table and pagination, including no-match and empty-calendar states. WBS Sprint 2 additionally names search by deal, issuer and ISIN. Out of scope: deal history and holistic view (Scope D-03, not in M1 workbook; not specified in the final workbook, D-007); role-based view-only access (not applicable, D-003).
**Sub-features.**
- M1-F01-SF01 List display – heading, sub-heading, count, columns, badges, Not provided
- M1-F01-SF02 Search – narrowing by text, count form, restore
- M1-F01-SF03 Status filter – All / DRAFT / SIGNED
- M1-F01-SF04 Governing Law filter – disabled, default German Law
- M1-F01-SF05 No-match state and Show all button
- M1-F01-SF06 Clear filters link
- M1-F01-SF07 Sorting – asc / desc / unsorted
- M1-F01-SF08 Pagination
- M1-F01-SF09 Empty calendar state

**User stories.**
- M1-F01-US01: As a Deal User (POV single user), I want to see all deals with their stage and status, so that I can choose which to open.
- M1-F01-US02: As a Deal User (POV single user), I want to search, filter and sort the list, so that I can find a deal without scanning every row.
- M1-F01-US03: As a Deal User (POV single user), I want clear empty and no-match states, so that I know whether filters or lack of data are hiding deals.

**Functional requirements.**
- FR-001 (SF01) On landing the system shall display heading 'Deal Calendar', sub-heading 'Open existing deals or start a new issuance workflow.', result count 'N deals', columns Deal, Issuer, Stage, Status, Updated, Action, one row per deal with an Open button in the Action cell, and a Create New Deal button; Clear filters is not displayed.
- FR-002 (SF02) Search shall narrow the list to deals matching the text, update the count to '<n> of N deals' and reveal the Clear filters link; clearing the text shall restore all N deals and the 'N deals' count.
- FR-003 (SF02) Searchable fields: deal name and issuer (workbook); Deal Id/ISIN per scenario title TS-016 and WBS Sprint 2. Exact field list and placeholder text 'Deal name, issuer,...' truncated in source: baselined as written in the final workbook (D-006).
- FR-004 (SF03) Status dropdown shall offer exactly All, DRAFT, SIGNED with All default; selecting a value lists only deals with that badge and sets count '<n> of N deals'; selecting All restores the list.
- FR-005 (SF04) Governing Law dropdown shall be disabled with default German Law. Source text truncated: baselined as written in the final workbook (D-006).
- FR-006 (SF05) When no deal matches, the system shall list no rows, show 'No deals match these filters', a detail line naming the search text and the active Status and Governing Law filters, count '0 of N deals', and a 'Show all N deals' button.
- FR-007 (SF06) Clear filters shall be shown only while a filter/search is active, and in one action clear search, reset both dropdowns to All, restore all N deals and the 'N deals' count and hide itself. Source wording garbled: baselined as written in the final workbook (D-006).
- FR-008 (SF07) Sortable headers (Deal, Issuer, Governing Law, Stage, Status, Updated) shall cycle ascending, descending, unsorted on successive clicks with a matching sort indicator, applied on top of active filters.
- FR-009 (SF08) The table shall paginate (page 1 default; control; 'Showing x-y of N deals'; Previous/Next enabled/disabled at boundaries; direct page selection; rows-per-page change), return to page 1 when the result set narrows, sort the whole result set across pages, show no deal on two pages, retain the current page after a deal is opened and closed, and show no pagination control when all matches fit one page or the calendar is empty.
- FR-010 (SF09) With no deals the calendar shall show heading, sub-heading, an empty body with all column headers and no Open button, count '0 deals', empty Search, dropdowns on All, no Clear filters link, no filter-implying message, raise no error on sort/search/filter, and keep Create New Deal displayed and enabled.

**Business rules.**
- BR-001 Deal Status values are DRAFT and SIGNED; Stage values are TERMS, OBLIGATIONS and SETTLEMENT (M1-F09 source expects 'Jurisdictional'/'Draft': baselined as written in the final workbook (D-007)).
- BR-002 Where Issuer (or the sorted column value) is missing the row shows 'Not provided'; in sorting such rows are placed after all rows with a value.
- BR-003 Search is case insensitive.
- BR-004 Search, Status and Governing Law filters apply together; sorting applies on top of them.
- BR-005 Column count: six columns (landing) vs seven column headers (empty state) and Governing Law as sortable but not among the six: baselined as written in the final workbook (D-007).

**Inputs / outputs.** Input: search text, Status, Governing Law, sort header, page, rows-per-page. Output: filtered, sorted, paged list; counts.
**Validations.** Message strings: 'No deals match these filters'; 'Show all N deals'; 'Showing x-y of N deals'; count forms 'N deals', '<n> of N deals', '0 deals', '0 of N deals'.
**Error handling & edge cases.** Empty calendar and no-match states as above; sorting, searching or filtering an empty calendar raises no error; rows with 'Not provided' sorted last; paging boundaries (first/last page).
**UI/UX expectations.** Sort indicator per header; row clickable (see M1-F02); layout per the UI deck of 18-Nov (D-005); where it differs from the final workbook, the workbook wins.
**API / backend.** Not specified in the final workbook (D-007); Scope D-03 requires deal persisted, validated, deal events audited.
**Data.** Deal list attributes: Deal, Issuer, Stage, Status, Updated, Governing Law.
**Security & permissions.** Deal User (POV single user) only; no roles or role matrix (D-003).
**Acceptance criteria.**
- M1-F01-AC01 (src AC-CAL-01; P1; TS-013): Given deals exist When the Deal Calendar loads Then it shows the heading, sub-heading, 'N deals', the six columns, every row with DRAFT or SIGNED badge and Stage TERMS/OBLIGATIONS/SETTLEMENT, 'Not provided' where issuer is missing, an Open button per row, Create New Deal, and no Clear filters link.
- M1-F01-AC02 (src AC-CAL-02; P1; TS-014, TS-015): Given the list is shown When the user searches on deal name or issuer (any case) Then only matching deals are listed, the count reads '<n> of N deals' and Clear filters appears; and when the text is cleared all N deals and 'N deals' are restored.
- M1-F01-AC03 (src AC-CAL-03; P2; TS-016): Given the placeholder 'Deal name, issuer,...' When an existing issuer is entered Then the deal carrying it is listed and the count reads '1 of N deals'. baselined as written in the final workbook (D-006): source text garbled; remaining searchable fields unconfirmed.
- M1-F01-AC04 (src AC-CAL-04; P1; TS-017..019): Given the list is shown When the user opens Status Then exactly All, DRAFT, SIGNED are offered with All selected; selecting DRAFT or SIGNED lists only those deals with the selected badge and '<n> of N deals'; selecting All restores all N deals and 'N deals'.
- M1-F01-AC05 (src AC-CAL-05; P1; TS-020): Given the Deal Calendar When the Governing Law dropdown is viewed Then it is disabled with German Law as default. baselined as written in the final workbook (D-006): source text truncated.
- M1-F01-AC06 (src AC-CAL-06; P2; TS-021): Given active search text and filters match no deal When the list refreshes Then no rows are listed, 'No deals match these filters' shows with a detail line naming the search text and active Status and Governing Law filters, count '0 of N deals'; and pressing 'Show all N deals' restores all N deals, 'N deals', empty Search and both dropdowns on All.
- M1-F01-AC07 (src AC-CAL-07; P2; TS-022): Given a search or filter is active When the user presses Clear filters Then, in one action, search is cleared, dropdowns reset to All, all N deals and 'N deals' are restored and the link is no longer displayed. baselined as written in the final workbook (D-006): source says displayed "only while no filter result is displayed" [sic].
- M1-F01-AC08 (src AC-CAL-08; P2; TS-023..025): Given the list is shown When a sortable header (Deal, Issuer, Governing Law, Stage, Status, Updated) is clicked repeatedly Then it cycles ascending, descending, unsorted with the matching indicator, 'Not provided' rows are placed after rows with values, and sorting applies on top of active filters.
- M1-F01-AC09 (src AC-CAL-11; P2; TS-029..032): Given no deals exist When the calendar loads Then heading and sub-heading show, the empty table keeps all seven column headers with no Open button, count '0 deals', empty Search, dropdowns on All, no Clear filters link, no filter-implying message; sort/search/filter raise no error; Create New Deal stays displayed and enabled.
- M1-F01-AC10 (src AC-CAL-12; P2; TS-033..041): Given more deals than one page When the user pages, selects a page, changes rows-per-page, narrows results, sorts or opens and closes a deal Then page 1 is default with a control and 'Showing x-y of N deals', Previous/Next are enabled/disabled correctly at boundaries, narrowing returns to page 1, sort orders the whole set with no deal on two pages, the current page is retained after open/close, and no control shows when all matches fit one page or the calendar is empty.

**Definition of Done.** Global DoD (PRD §5.0) plus: TS-013..025 and TS-029..041 pass on dev; garbled ACs baselined as written in the final workbook (D-006).

**Discussion items.** None adopted (see CR outcome table; CR-05 not adopted, D-009).

#### M1-F02 — Open existing deal & create new deal
| Attribute | Value |
|---|---|
| Module | M1-MOD-01 Deal Calendar |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M1 Test Scenarios and Acceptance Criteria › CAL-09, CAL-10 (TS-026..028); WBS v3 › Sprint 2 (Create New Deal -> draft) |
| Depends on | M1-F01 |
| Status | Baselined – finalized workbook |

**Business objective.** Let the Deal User continue an existing deal or start a new issuance workflow.
**Description & scope.** Open from the Action cell Open button or by clicking the row; Create New Deal creates a draft on the Termsheet step; breadcrumb back to the calendar. Out of scope: opening at the deal's last stage (05 acceptance pack only; not baselined, D-025); blocking blank drafts (not baselined, D-025).
**Sub-features.**
- M1-F02-SF01 Open deal (button or row)
- M1-F02-SF02 Breadcrumb return
- M1-F02-SF03 Create New Deal

**User stories.**
- M1-F02-US01: As a Deal User (POV single user), I want to open a deal by clicking its row or Open, so that I can work on its terms.
- M1-F02-US02: As a Deal User (POV single user), I want to create a new deal, so that I can start an issuance workflow.

**Functional requirements.**
- FR-011 (SF01) Opening a deal from Open or from any point on its row shall open the deal workflow on the Termsheet step showing breadcrumb 'Deal Calendar / Deal <code>' and deal context with the correct Issuer, Governing Law and Status.
- FR-012 (SF02) Clicking 'Deal Calendar' in the breadcrumb shall return to the calendar listing all N deals.
- FR-013 (SF03) Create New Deal shall open a new draft on the Termsheet step with mandatory fields empty and Continue disabled; returning through the breadcrumb shall show 'N deals' unchanged.

**Business rules.**
- BR-006 A newly created draft has all mandatory fields empty and Continue disabled.
- BR-007 Opening an existing deal lands on the Termsheet step (workbook); resume-at-stage behaviour is not baselined.

**Inputs / outputs.** Input: row/Open click, Create New Deal click. Output: deal workflow on Termsheet step; breadcrumb.
**Validations.** Breadcrumb string 'Deal Calendar / Deal <code>'.
**Error handling & edge cases.** After create then breadcrumb return, count 'N deals' is unchanged (no count increase observed in workbook; persistence of an untouched draft not specified in the final workbook, D-007).
**UI/UX expectations.** Entire row clickable; Open button in every Action cell.
**API / backend.** Draft deal persisted (Scope D-03); contract not specified in workbook.
**Data.** Deal code, Issuer, Governing Law, Status.
**Security & permissions.** Single POV user.
**Acceptance criteria.**
- M1-F02-AC01 (src AC-CAL-09; P1; TS-026, TS-027): Given the calendar lists deals When the user clicks Open or anywhere on a row Then the workflow opens on the Termsheet step with breadcrumb 'Deal Calendar / Deal <code>' and the correct Issuer, Governing Law and Status; and clicking Deal Calendar in the breadcrumb returns to the calendar with all N deals.
- M1-F02-AC02 (src AC-CAL-10; P1; TS-028): Given the calendar When the user presses Create New Deal Then a new draft opens on the Termsheet step with mandatory fields empty and Continue disabled; and returning via the breadcrumb shows the Deal Calendar with 'N deals' unchanged.

**Definition of Done.** Global DoD (PRD §5.0) plus: TS-026..028 pass on dev.

##### MODULE M1-MOD-02 — Termsheet

#### M1-F03 — Termsheet workspace, auto-generated values & step gating
| Attribute | Value |
|---|---|
| Module | M1-MOD-02 Termsheet |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M1 Test Scenarios and Acceptance Criteria › TAX-01, TAX-02, TAX-13, TAX-21, TAX-22, TAX-23 (TS-042..045, TS-081..084, TS-107..112); WBS v3 › Sprint 2–3 |
| Depends on | M1-F02 |
| Status | Baselined – final workbook (D-006) |

**Business objective.** Provide Step 1 (Termsheet, single tranche) where the Deal User captures terms, with auto-generated values and a gate that prevents advancing with invalid data.
**Description & scope.** Termsheet screen structure, header, auto-generated read-only fields, Blocking errors gating, section retention, Derived instrument name, Load Test Data, advance on a valid deal. The screen was formerly named 'Taxonomy Standardization' (renamed 'Termsheet', CR-07, already reflected). Out of scope: Save Draft action (not offered in workbook); multi-tranche.
**Sub-features.**
- M1-F03-SF01 Screen structure and header
- M1-F03-SF02 Auto-generated read-only values (Deal ID, Tranche ID, Trade Date, Settlement Date)
- M1-F03-SF03 Continue gating and Blocking errors counter
- M1-F03-SF04 Derived instrument name
- M1-F03-SF05 Load Test Data
- M1-F03-SF06 Complete-step behaviour

**User stories.**
- M1-F03-US01: As a Deal User (POV single user), I want a structured termsheet with auto-generated identifiers and dates, so that I only enter commercial terms.
- M1-F03-US02: As a Deal User (POV single user), I want Continue disabled until terms are valid, so that invalid data cannot reach the jurisdictional step.
- M1-F03-US03: As a Deal User (POV single user), I want to load a reference deal, so that I can demonstrate the flow quickly.

**Functional requirements.**
- FR-014 (SF01) A new draft shall open on Termsheet showing the single-tranche prototype banner, the '* Mandatory fields' legend, six sections (Identifiers, Instrument & issuer, Economics, Dates, Legal & distribution, DLT / Tokenised Issuance) with their documented fields and an asterisk against every mandatory field.
- FR-015 (SF01) The header shall show Issuer, Governing Law and Update; actions are Load Test Data and Continue; no Save Draft action is offered.
- FR-016 (SF02) Deal ID, Tranche ID, Trade Date and Settlement Date shall hold auto-generated read-only values; Maturity Date shall be empty and editable.
- FR-017 (SF02) Trade Date and Settlement Date shall be auto-generated with the current date at draft creation, stay read-only (typing leaves the current date), raise no 'Required' error, not count toward Blocking errors, and be retained when the user returns via the workflow rail.
- FR-018 (SF03) While mandatory fields are empty Continue shall be disabled and Blocking errors > 0; clicking Continue leaves the user on the step and the Jurisdictional Profile step is not displayed.
- FR-019 (SF03) Entered values shall be retained when the user moves between sections.
- FR-020 (SF04) Derived instrument name (read-only) shall show '-' until Issuer Name, Fixed Coupon Rate and Maturity Date are all present, then compose from the three and recompose immediately when a contributing field changes. Composition format not stated in workbook: baselined as written in the final workbook (D-006).
- FR-021 (SF05, SF06) Load Test Data shall populate every mandatory field from the built-in reference deal (alphanumeric Deal ID and Tranche ID, permitted Product Type, ISIN with status 'Normalized', whole-digit issuance amount, Minimum and Multiple in whole thousands, Reoffer Price as % of par, Maturity Date at least 1 year after the Trade Date, Fixed Coupon Rate normalized to decimal, both Bill & Deliver Agent fields), giving Blocking errors 0 and Continue enabled; a valid deal advances on Continue with data retained on return; an invalid reference deal shows blocking errors on screen, drives the counter and disables Continue. [Amended: product owner, spec-m1-f06]

**Business rules.**
- BR-008 Deal ID and Tranche ID are system-generated (creative liberty for ID generation, V2 Implemented); Correlation ID format and visibility as in the final workbook (D-011).
- BR-009 Trade Date = current date at draft creation; Settlement Date = Trade Date.
- BR-010 Continue is enabled only when Blocking errors = 0.
- BR-011 The Termsheet has no Save Draft action; draft persistence via Continue (TS-111); how WBS "save/resume drafts" is realised: see M1-F12 (mechanism not specified in the final workbook, D-007).

**Inputs / outputs.** Input: termsheet fields; Output: validated draft termsheet, Blocking errors count, Derived instrument name.
**Validations.** Legend '* Mandatory fields'; Derived name placeholder '-'; validation vocabulary per M1-F04..F08.
**Error handling & edge cases.** Date fields reject typing; baselined as written in the final workbook (D-006) for garbled wording on test-data Maturity Date ("later a year") and the counter wording ("to x") in the invalid-deal scenario.
**UI/UX expectations.** Workflow rail navigation; right-hand BDT panel (M1-F08); layout per the UI deck (D-005).
**API / backend.** Server-side validation of all fields (Scope D-04); WBS Sprint 2 deal/termsheet data model and APIs; contract not specified.
**Data.** Termsheet attributes per M1-F04..F07.
**Security & permissions.** Single POV user; synthetic test data only (S-01).
**Acceptance criteria.**
- M1-F03-AC01 (src AC-TAX-01; P1; TS-042, TS-043): Given a new draft When Termsheet opens Then it shows the prototype banner, '* Mandatory fields' legend, six sections with documented fields and asterisks on mandatory fields, header Issuer / Governing Law / Update, Load Test Data and Continue with no Save Draft; Deal ID, Tranche ID, Trade Date, Settlement Date are auto-generated read-only and Maturity Date is empty and editable.
- M1-F03-AC02 (src AC-TAX-02; P1; TS-044, TS-045): Given mandatory fields are empty When the user clicks Continue Then Continue is disabled, Blocking errors > 0, the user stays on the step, the Jurisdictional Profile step is not displayed, and values already entered are retained across sections.
- M1-F03-AC03 (src AC-TAX-13; P1; TS-081..084): Given a draft is created When Trade Date and Settlement Date are shown Then both hold the current date, are read-only, raise no required error, do not add to Blocking errors, Settlement Date equals Trade Date, and both are retained on return via the workflow rail.
- M1-F03-AC04 (src AC-TAX-21; P2; TS-107, TS-108): Given Derived instrument name is read-only When Issuer Name, Fixed Coupon Rate and Maturity Date are all present Then the name is composed from them and recomposes immediately on a change; until then it shows '-'.
- M1-F03-AC05 (src AC-TAX-22; P2; TS-109): Given an empty termsheet When Load Test Data is used Then every mandatory field is populated from the reference deal (ISIN status 'Normalized', Fixed Coupon Rate normalized to decimal, both Bill & Deliver Agent fields filled), Blocking errors is 0 and Continue is enabled. baselined as written in the final workbook (D-006): Maturity Date wording garbled in source.
- M1-F03-AC06 (src AC-TAX-23; P1; TS-110..112): Given a complete reference deal When it is valid and Continue is pressed Then step 1 completes, advances and data is retained on return; and When an invalid reference deal is entered Then blocking errors show on screen, the Blocking errors counter reflects them and Continue is disabled. baselined as written in the final workbook (D-006): source truncated ("counter to x").

**Definition of Done.** Global DoD (PRD §5.0) plus: TS-042..045, TS-081..084, TS-107..112 pass on dev; server-side validation confirmed for every field.

#### M1-F04 — Identifier, ISIN & LEI validation
| Attribute | Value |
|---|---|
| Module | M1-MOD-02 Termsheet |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M1 Test Scenarios and Acceptance Criteria › TAX-04, TAX-05, TAX-06, TAX-07 (TS-046..063) |
| Depends on | M1-F03 |
| Status | Baselined – finalized workbook |

**Business objective.** Ensure identifiers, ISIN and LEIs are well-formed before the deal advances.
**Description & scope.** Alphanumeric rule for Deal ID, Tranche ID and Correlation ID; ISIN structure and check digit; Issuer LEI; optional Bill & Deliver Agent LEI. Out of scope: LEI checksum (05 pack Q9; not required, D-024); ISIN existence lookup.
**Sub-features.**
- M1-F04-SF01 Identifier format (Deal ID, Tranche ID, Correlation ID)
- M1-F04-SF02 ISIN validation
- M1-F04-SF03 Issuer LEI validation
- M1-F04-SF04 Bill & Deliver Agent LEI (optional)

**User stories.**
- M1-F04-US01: As a Deal User (POV single user), I want immediate feedback on malformed ISIN and LEI, so that I fix them before continuing.
- M1-F04-US02: As a Deal User (POV single user), I want optional agent LEI validated only if supplied, so that omission does not block me.

**Functional requirements.**
- FR-022 (SF01) Deal ID, Tranche ID and Correlation ID shall be system-generated in an incrementing sequence at draft creation and shall be read-only (not user-entered); the server shall accept only unique ids and shall reject any id containing a space, separator or symbol if one reaches it through the API. [Amended: product owner, spec-m1-f04]
- FR-023 (SF02) ISIN shall be exactly 12 characters: 2 upper-case letters followed by 10 digits, with no modulus-10 check-digit step; conforming input shall show no error, status 'Valid' and note 'Valid ISIN format'; a lower-case value that is otherwise valid shall show status 'Pending Normalisation' without blocking Continue and shall be rewritten to upper case with status 'Normalized' when Continue is pressed. [Amended: product owner, spec-m1-f04]
- FR-024 (SF03) Issuer LEI shall be exactly 20 characters: 18 alphanumeric followed by 2 digits, no spaces, hyphens or punctuation; conforming input shall show note 'LEI format appears valid'.
- FR-025 (SF04) Bill & Deliver Agent LEI shall be optional; when supplied it shall satisfy the 20-character LEI rule; an invalid supplied value shall set Blocking errors to 1 and disable Continue; clearing it removes the error and returns the counter to 0.

**Business rules.**
- BR-012 Lower-case ISIN is normalized to upper case; lower-case Issuer LEI is normalized to upper case with status 'Normalized' (shown as 'Pending Normalisation' until Continue is pressed, without blocking Continue; see M1-F08). [Amended: product owner, spec-m1-f04]
- BR-013 ISIN and Issuer LEI are mandatory; empty shows 'Required field'.
- BR-014 Bill & Deliver Agent LEI is optional but blocking when supplied invalid.
- BR-015 Bill & Deliver Agent name mandatory and Correlation ID format/visibility stay as in the final workbook (CR-08, CR-09 not adopted, D-011).

**Inputs / outputs.** Input: identifier strings; Output: validation status, notes, Blocking errors counter.
**Validations.** 'Invalid ISIN'; 'Invalid LEI format'; 'Required field'; 'Valid ISIN format'; 'LEI format appears valid'; status 'Valid' / 'Pending Normalisation' / 'Normalized'. Identifier format-error text is not applicable because identifiers are system-generated. [Amended: product owner, spec-m1-f04]
**Error handling & edge cases.** ISIN with wrong length, a non-letter in the first two positions, a non-digit in the last ten, or a separator is invalid; LEI with wrong length, non-numeric final two characters, hyphen, space or symbol is invalid.
**UI/UX expectations.** Field marked invalid; results also surfaced in the BDT panel (M1-F08).
**API / backend.** Server-side validation (Scope D-04).
**Data.** dealId, trancheId, correlationId, isin, issuerLei, billDeliverAgentLei.
**Security & permissions.** Input validation on server side (S-08 pattern).
**Acceptance criteria.**
- M1-F04-AC01 (src AC-TAX-04; P1; TS-046..049): Given a new draft When it is created Then Deal ID, Tranche ID and Correlation ID are generated in an incrementing sequence and are read-only; the server accepts only unique ids and rejects any id containing a space, separator or symbol if one reaches it through the API. [Amended: product owner, spec-m1-f04]
- M1-F04-AC02 (src AC-TAX-05; P1; TS-050..054): Given the ISIN field When a 12-character value with 2 upper-case letters followed by 10 digits is entered (no modulus-10 check digit) Then no error shows, status 'Valid' and note 'Valid ISIN format'; wrong length, a non-letter in the first two positions, a non-digit in the last ten, or a separator gives 'Invalid ISIN', field invalid, Continue disabled; an otherwise valid lower-case value shows status 'Pending Normalisation' without blocking Continue and is rewritten to upper case with status 'Normalized' when Continue is pressed; empty gives 'Required field'. The check-digit cases of TS-050..054 no longer apply. [Amended: product owner, spec-m1-f04]
- M1-F04-AC03 (src AC-TAX-06; P1; TS-055..059): Given the Issuer LEI field When a 20-character value (18 alphanumeric, last 2 digits, no punctuation) is entered Then no error and note 'LEI format appears valid'; otherwise 'Invalid LEI format', invalid, Continue disabled; an otherwise valid lower-case value shows status 'Pending Normalisation' without blocking Continue and is rewritten to upper case with status 'Normalized' when Continue is pressed; empty gives 'Required field'. [Amended: product owner, spec-m1-f04]
- M1-F04-AC04 (src AC-TAX-07; P1; TS-060..063): Given the Bill & Deliver Agent LEI When empty Then no error; When a valid value is supplied Then note 'LEI format appears valid'; When an invalid value is supplied Then 'Invalid LEI format', Blocking errors = 1 and Continue disabled; When cleared Then the error is removed, the counter returns to 0 and Continue is enabled.

**Definition of Done.** Global DoD (PRD §5.0) plus: TS-046..063 pass; negative tests for each rejected pattern.

#### M1-F05 — Economic terms validation
| Attribute | Value |
|---|---|
| Module | M1-MOD-02 Termsheet |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M1 Test Scenarios and Acceptance Criteria › TAX-08..TAX-12 (TS-064..080); Discussions › V2 (Implemented items) |
| Depends on | M1-F03 |
| Status | Baselined – final workbook (D-006) |

**Business objective.** Capture issuance amount, denominations, price and coupon in unambiguous formats.
**Description & scope.** Expected Tranche Issuance Amount (whole digits), Minimum and Multiple (in thousands), Reoffer Price (% of par), Fixed Coupon Rate (numeric or percentage normalized to decimal). Currency supports EUR and USD only (V2 Implemented). Out of scope: floating coupon terms (rejected by the fixed-rate field, TS-080); Minimum/Multiple shorthand k/m (not accepted).
**Sub-features.**
- M1-F05-SF01 Expected Tranche Issuance Amount
- M1-F05-SF02 Minimum and Multiple (thousands)
- M1-F05-SF03 Reoffer Price (% of par)
- M1-F05-SF04 Fixed Coupon Rate

**User stories.**
- M1-F05-US01: As a Deal User (POV single user), I want amounts accepted only as whole digits, so that there is no shorthand ambiguity.
- M1-F05-US02: As a Deal User (POV single user), I want percentage coupons converted to decimal, so that the stored rate is consistent.

**Functional requirements.**
- FR-026 (SF01) Expected Tranche Issuance Amount shall be captured as a whole amount in digits (e.g. 500000000, 750000000, 400000000, 5000000), retained as entered with no normalization (zero is accepted); shorthand 5m, 5mm, 5000k, 0.5b, 0.5bn shall be rejected with 'Amount must be numeric', field invalid, Continue disabled. [Amended: product owner, spec-m1-f05]
- FR-027 (SF01) Empty amount shall show 'Amount is required'; negative 'Amount cannot be negative'; words, thousands separators or a currency prefix 'Amount must be numeric'; Continue disabled in every case.
- FR-028 (SF02) Minimum and Multiple shall both be mandatory and captured in thousands and each shall be at least 1000; whole thousands of at least 1000 (e.g. 100000, 1000, 200000) accepted and retained; a value that is not a whole number of thousands (including decimals such as 1000.5) shall be rejected with 'Value must be in thousands'; a value below 1000, including zero, shall be rejected with 'Minimum value is 1000' (which takes precedence for values below 1000). [Amended: product owner, spec-m1-f05]
- FR-029 (SF03) Reoffer Price shall be captured as percentage of par and the field shall indicate so; 98, 99 and 99.9 are accepted as entered; a value with a trailing percent sign shows status 'Pending Normalisation' without blocking Continue and is reduced to the numeric value when Continue is pressed; non-decimal input (non-numeric text other than a trailing %) shows 'Enter a decimal price as % of par', the field is invalid and Continue is disabled. [Amended: product owner, spec-m1-f05]
- FR-030 (SF04) Fixed Coupon Rate shall be required (empty shows 'Required field'); numeric rates (3.93, 3.375) accepted with note 'Numeric rate'; percentage form shows status 'Pending Normalisation' without blocking Continue and is normalized to decimal when Continue is pressed (3.93% -> 0.0393, 3.375% -> 0.03375) with note 'Coupon normalized to decimal'. [Amended: product owner, spec-m1-f05] Rejection behaviour for non-numeric/floating input: source truncated: baselined as written in the final workbook (D-006).

**Business rules.**
- BR-016 Amount fields (Expected Tranche Issuance Amount, Minimum, Multiple) are never normalized; no M, K or B shorthand.
- BR-017 Minimum and Multiple are expressed in thousands and each must be at least 1000. [Amended: product owner, spec-m1-f05]
- BR-018 Reoffer Price is a percentage of par; Reoffer Price empty gives 'Required field'; Fixed Coupon Rate empty gives 'Required field'. [Amended: product owner, spec-m1-f05]
- BR-019 Currency supports EUR and USD only (V2 Implemented, D-008). Currency mandatory and EUR default removed (CR-01, CR-02) are not adopted (D-008).

**Inputs / outputs.** Input: numeric strings; Output: validity, normalized coupon/price, counter.
**Validations.** 'Amount is required'; 'Amount cannot be negative'; 'Amount must be numeric'; 'Required field'; 'Enter a decimal price as % of par'; 'Numeric rate'; 'Coupon normalized to decimal'; 'Value must be in thousands'; 'Minimum value is 1000'. [Amended: product owner, spec-m1-f05]
**Error handling & edge cases.** Negative, non-numeric, comma separated and prefixed values; example floating coupon terms rejected (TS-080).
**UI/UX expectations.** Reoffer Price field indicates '% of par'; normalizable values handled via BDT panel (M1-F08).
**API / backend.** Server-side validation (Scope D-04).
**Data.** expectedTrancheIssuanceAmount, minimum, multiple, reofferPrice, fixedCouponRate, currency.
**Security & permissions.** Server-side validation.
**Acceptance criteria.**
- M1-F05-AC01 (src AC-TAX-08; P1; TS-064, TS-065): Given Expected Tranche Issuance Amount When a whole amount in digits is entered Then it is retained with no normalization; When 5m, 5mm, 5000k, 0.5b or 0.5bn (or a decimal amount) is entered Then 'Amount must be numeric' shows, the field is invalid and Continue is disabled; zero is accepted. [Amended: product owner, spec-m1-f05]
- M1-F05-AC02 (src AC-TAX-09; P1; TS-066, TS-067): Given the amount field When empty Then 'Amount is required'; negative 'Amount cannot be negative'; words, thousands separators or currency prefix 'Amount must be numeric'; field invalid and Continue disabled in every case.
- M1-F05-AC03 (src AC-TAX-10; P1; TS-068..072): Given Minimum and Multiple When empty Then 'Amount is required'; When whole thousands of at least 1000 are entered Then they are accepted and retained; When not a whole number of thousands Then 'Value must be in thousands' shows and the field is invalid; a value below 1000, including zero, gives 'Minimum value is 1000'; shorthand or words give 'Amount must be numeric'; negative gives 'Amount cannot be negative'; Continue stays disabled while any is invalid. [Amended: product owner, spec-m1-f05]
- M1-F05-AC04 (src AC-TAX-11; P1; TS-073..076): Given Reoffer Price When 98, 99 or 99.9 is entered Then it is accepted as entered and the field indicates % of par; a trailing percent sign shows 'Pending Normalisation' without blocking Continue and is reduced to the numeric value when Continue is pressed; empty gives 'Required field'; non-decimal input shows 'Enter a decimal price as % of par', field invalid; Continue disabled while invalid. [Amended: product owner, spec-m1-f05]
- M1-F05-AC05 (src AC-TAX-12; P1; TS-077..080): Given Fixed Coupon Rate When empty Then 'Required field' shows; When 3.93 or 3.375 is entered Then it is accepted with note 'Numeric rate'; When 3.93% or 3.375% is entered Then it shows 'Pending Normalisation' without blocking Continue and is normalized to 0.0393 / 0.03375 with note 'Coupon normalized to decimal' when Continue is pressed; and 'Coupon rate must be numeric' keeps Continue disabled for non-numeric input. [Amended: product owner, spec-m1-f05]

**Definition of Done.** Global DoD (PRD §5.0) plus: TS-064..080 pass; boundary tests for each shorthand and malformed pattern.

#### M1-F06 — Maturity, classification & enumerated fields
| Attribute | Value |
|---|---|
| Module | M1-MOD-02 Termsheet |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M1 Test Scenarios and Acceptance Criteria › TAX-14, TAX-15, TAX-16, TAX-24 (TS-085..099, TS-113..118); Discussions › V2 (Implemented) |
| Depends on | M1-F03 |
| Status | Baselined – final workbook (D-006) |

**Business objective.** Constrain date and classification inputs to permitted values.
**Description & scope.** Maturity Date; Offering Type; Product Type; Use of Proceeds; Day Count Convention and Coupon Frequency enumerations; Governing Law fixed at German law. Out of scope: free-text use of proceeds; additional product types (SSA/ABS in 05 pack, not baselined, D-025).
**Sub-features.**
- M1-F06-SF01 Maturity Date
- M1-F06-SF02 Offering Type and Governing Law
- M1-F06-SF03 Product Type
- M1-F06-SF04 Use of Proceeds
- M1-F06-SF05 Day Count Convention and Coupon Frequency enums

**User stories.**
- M1-F06-US01: As a Deal User (POV single user), I want maturity validated against today, so that no past-dated bond is created.
- M1-F06-US02: As a Deal User (POV single user), I want classification fields as fixed dropdowns, so that values are standardized.

**Functional requirements.**
- FR-031 (SF01) Maturity Date shall be mandatory and at least 1 year after the Trade Date (a date on or after the Trade Date plus one calendar year is accepted); empty gives 'Required field'; an earlier date is rejected with 'Maturity date must be at least 1 year after the trade date' (field invalid, Continue disabled); correcting reduces Blocking errors by 1. [Amended: product owner, spec-m1-f06]
- FR-032 (SF02) Offering Type shall offer exactly Domestic and Regulation S and Governing Law exactly German law; a permitted option is selectable, raises no error and is retained after navigating to another section and back; Offering Type is non-mandatory (TS-091).
- FR-033 (SF03) Product Type shall be displayed in Instrument & issuer, mandatory, with exactly Corporate Bonds, Structured Notes, Syndicated Loan; empty gives 'Required field', invalid, Continue disabled; each option is selectable, retained across section navigation, replaceable, and releases the blocking error.
- FR-034 (SF04) Use of Proceeds shall offer exactly nine categories (below), each selectable, retained across section navigation and after Continue, replaceable, shown as written (underscored) with Energy_Efficiency selected by default; optional (no Blocking errors contribution); no free-text statement. [Amended: product owner, spec-m1-f06]
- FR-035 (SF05) Day Count Convention shall be an enumeration: 30/360 method, 30/365 method, Act/Act ICMA method, Actual/360 method, Actual/365 method, Actual/Actual method, with 30/360 method as the default; Coupon Frequency: Annually, Semi-Annually, Quarterly, Monthly, Bi-Weekly, Weekly, Daily, with Annually as the default; both always have a value and the server rejects any value outside the lists (Discussions V2 Implemented; no workbook AC). [Amended: product owner, spec-m1-f06]

**Business rules.**
- BR-020 Maturity Date must be at least 1 year after the Trade Date. [Amended: product owner, spec-m1-f06]
- BR-021 Offering Type options are only Domestic and Regulation S; Governing Law only German law, read-only (V2 Implemented).
- BR-022 Product Type has exactly three options.
- BR-023 Use of Proceeds categories: Renewable_Energy, Energy_Efficiency, Pollution_Prevention_Control, Sustainable_Water_Wastewater, Clean_Transportation, Green_Buildings, Sustainable_Land_Use_Biodiversity, Climate_Change_Adaptation, Circular_Economy.
- BR-024 Governing Law position (CR-05) and a Germany-only Listing Venue (CR-03, CR-04) are not adopted; all venues are offered (D-009).

**Inputs / outputs.** Input: date and dropdown selections; Output: validity, Blocking errors counter.
**Validations.** 'Required field'; 'Maturity date must be at least 1 year after the trade date'. [Amended: product owner, spec-m1-f06]
**Error handling & edge cases.** Withdrawn option values not offered (TS-092); selection retained on section navigation and Continue.
**UI/UX expectations.** Dropdowns with only the permitted options; Product Type shown with asterisk.
**API / backend.** Server-side validation of enumerations (Scope D-04).
**Data.** maturityDate, offeringType, governingLaw, productType, useOfProceeds, dayCountConvention, couponFrequency.
**Security & permissions.** Server-side enumeration validation.
**Acceptance criteria.**
- M1-F06-AC01 (src AC-TAX-14; P1; TS-085..088): Given Maturity Date When empty Then 'Required field'; When a date at least 1 year after the Trade Date is entered Then it is accepted; When an earlier date is entered Then 'Maturity date must be at least 1 year after the trade date' shows, the field is invalid and Continue disabled; correcting clears the error and Blocking errors decreases by 1. [Amended: product owner, spec-m1-f06]
- M1-F06-AC02 (src AC-TAX-15; P1; TS-089..092): Given Offering Type When opened Then exactly Domestic and Regulation S are offered (Governing Law exactly German law); a permitted option is selectable, raises no error and is retained after navigating away and back; withdrawn values are not offered; Offering Type does not block. baselined as written in the final workbook (D-006): source wording garbled; Governing Law element not covered by scenarios.
- M1-F06-AC03 (src AC-TAX-16; P1; TS-093..099): Given Product Type in Instrument & issuer When viewed Then it is mandatory with exactly Corporate Bonds, Structured Notes, Syndicated Loan; empty gives 'Required field', invalid, Continue disabled; each option is selectable and retained, selecting releases the blocking error and lowers Blocking errors, and the selection is replaceable and carried into the drafted deal.
- M1-F06-AC04 (src AC-TAX-24; P1; TS-113..118): Given Use of Proceeds When opened Then exactly the nine categories are offered with no other option and Energy_Efficiency is selected by default; each is selectable, retained across navigation and after Continue, replaceable and carried into the drafted deal; empty raises no error and does not count in Blocking errors; free text cannot be entered. [Amended: product owner, spec-m1-f06]

**Definition of Done.** Global DoD (PRD §5.0) plus: TS-085..099 and TS-113..118 pass; server rejects out-of-list values.

#### M1-F07 — DLT / tokenised-issuance section
| Attribute | Value |
|---|---|
| Module | M1-MOD-02 Termsheet |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M1 Test Scenarios and Acceptance Criteria › TAX-17, TAX-18 (TS-100..103); WBS v3 › Sprint 3 (DLT/tokenised-issuance sections) |
| Depends on | M1-F03 |
| Status | Baselined – final workbook (D-006) |

**Business objective.** Record the DLT information block that describes the tokenised issuance.
**Description & scope.** Blockchain / Platform, Network, platform operator name, and read-only descriptors (issuance and settlement, Smart Contract Type, Token Type). Post-deployment fields (contract address, DTI) are read-only in M1 (WBS Sprint 3; see M1-F12). Out of scope: mainnet networks.
**Sub-features.**
- M1-F07-SF01 Blockchain / Platform
- M1-F07-SF02 Network
- M1-F07-SF03 Platform operator name
- M1-F07-SF04 Read-only issuance descriptors

**User stories.**
- M1-F07-US01: As a Deal User (POV single user), I want DLT attributes pre-fixed to the pilot setup, so that I cannot select an unsupported network.

**Functional requirements.**
- FR-036 (SF01) Blockchain / Platform shall be displayed read-only with tag 'EVM'.
- FR-037 (SF02) Network shall be fixed to 'TestNet (Amoy)', disabled and non-editable (asterisk kept, always satisfied), show no error and add nothing to Blocking errors; the server shall reject any other network value. The initial-value conflict between AC and TS-101 is resolved as a fixed value. [Amended: product owner, spec-m1-f07]
- FR-038 (SF03) Platform operator name shall be disabled and hold a fixed, non-empty value set by the system, which cannot be changed; if a blank name reaches the server while Network is 'TestNet (Amoy)', the server shall reject it with 'Platform operator name is mandatory for DLT issuances'. [Amended: product owner, spec-m1-f07]
- FR-039 (SF04) The issuance descriptor shall be read-only with value 'Issuance and Settlement'; Smart Contract Type 'ERC-3643' and Token Type 'Security' shall be read-only.

**Business rules.**
- BR-025 Pilot network is TestNet (Amoy); chain selection is configuration, not user input.
- BR-026 Network naming 'Polygon' / 'Amoy Testnet' on deployment screens (CR-10, CR-12) is treated as reflected where the workbook shows it; M1 keeps 'TestNet (Amoy)' (D-033).

**Inputs / outputs.** Input: none (all DLT fields are fixed); Output: read-only DLT descriptors. [Amended: product owner, spec-m1-f07]
**Validations.** 'Platform operator name is mandatory for DLT issuances' (server side only). [Amended: product owner, spec-m1-f07]
**Error handling & edge cases.** Non-editable fields cannot be changed; Network is always satisfied and never adds a Blocking error. [Amended: product owner, spec-m1-f07]
**UI/UX expectations.** 'EVM' tag.
**API / backend.** Server-side validation (Scope D-04).
**Data.** blockchainPlatform, network, platformOperatorName, smartContractType, tokenType.
**Security & permissions.** Testnet only (S-02 intent; enforcement in M2).
**Acceptance criteria.**
- M1-F07-AC01 (src AC-TAX-17; P1; TS-100, TS-101): Given DLT / Tokenised Issuance When viewed Then Blockchain / Platform is read-only with tag 'EVM'; Network is fixed to 'TestNet (Amoy)', disabled and non-editable, no error shown against it and nothing added to Blocking errors; the server rejects any other network. [Amended: product owner, spec-m1-f07]
- M1-F07-AC02 (src AC-TAX-18; P2; TS-102, TS-103): Given Network is TestNet (Amoy) When the DLT section is viewed Then Platform operator name is disabled with a fixed non-empty system value that cannot be changed (a blank name reaching the server is rejected with 'Platform operator name is mandatory for DLT issuances'); the issuance descriptor ('Issuance and Settlement'), Smart Contract Type ('ERC-3643') and Token Type ('Security') are read-only. [Amended: product owner, spec-m1-f07]

**Definition of Done.** Global DoD (PRD §5.0) plus: TS-100..103 pass.

#### M1-F08 — BDT validation & normalization panel
| Attribute | Value |
|---|---|
| Module | M1-MOD-02 Termsheet |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M1 Test Scenarios and Acceptance Criteria › TAX-19, TAX-20 (TS-104..106); WBS v3 › Sprint 2–3 (BDT normalization service, panel) |
| Depends on | M1-F03, M1-F04, M1-F05 |
| Status | Baselined – finalized workbook |

**Business objective.** Show validation outcomes and let the Deal User apply normalizations in one action.
**Description & scope.** Right-hand 'BDT Step in Action' panel: hint, Checks run, Normalized fields, Blocking errors, per-field result cards; pending normalizations are applied when Continue is pressed (no bulk-normalize button, product owner decision). Out of scope: normalization of whole-amount fields. [Amended: product owner, spec-m1-f08]
**Sub-features.**
- M1-F08-SF01 Panel summary and result cards
- M1-F08-SF02 Status transition on normalization
- M1-F08-SF03 Normalize on Continue [Amended: product owner, spec-m1-f08]

**User stories.**
- M1-F08-US01: As a Deal User (POV single user), I want to see which fields fail or are normalized, so that I understand why Continue is disabled.
- M1-F08-US02: As a Deal User (POV single user), I want pending normalizations applied automatically when I continue, so that I save effort. [Amended: product owner, spec-m1-f08]

**Functional requirements.**
- FR-040 (SF01) The panel shall display hint 'Blur any field to reveal validation and normalization outcomes. Only blocking errors and changes are shown.', Checks run equal to the total validated fields, Normalized fields = 0 on an empty form, and a result card per validated field (title, severity, rule, current value, status, validation note).
- FR-041 (SF02) A value that needs normalizing (a lower-case ISIN, Issuer LEI or agent LEI; a percentage Fixed Coupon Rate; a percent-signed Reoffer Price) shall show status 'Pending Normalisation' on its card, add nothing to Blocking errors and not disable Continue; the status changes to 'Normalized' when Continue is pressed. [Amended: product owner, spec-m1-f08]
- FR-042 (SF03) Normalization shall be applied automatically when Continue is pressed (there is no bulk-normalize button): the server rewrites every pending field (ISIN and LEIs to upper case, percentage Fixed Coupon Rate to decimal, percent-signed Reoffer Price to numeric), statuses become 'Normalized' and Normalized fields counts them; Currency is a fixed dropdown and is not normalized. If the server cannot normalize, the user stays on the Termsheet, the fields stay 'Pending Normalisation' and the response's error message is shown in a toaster. Rewritten values and statuses are retained when the user returns. [Amended: product owner, spec-m1-f08]

**Business rules.**
- BR-027 Whole-amount fields (Expected Tranche Issuance Amount, Minimum, Multiple) are never offered for normalization.
- BR-028 Blocking errors counter = number of fields in blocking error; Continue (M1-F03) depends on it.

**Inputs / outputs.** Input: field blur events; Output: panel counters and cards; rewritten fields.
**Validations.** Hint string above; statuses 'Valid', 'Pending Normalisation', 'Normalized'. [Amended: product owner, spec-m1-f08]
**Error handling & edge cases.** Normalization on Continue updates counters; no success message is shown, only a failure shows the response's error message in a toaster. [Amended: product owner, spec-m1-f08]
**UI/UX expectations.** Panel to the right of the form; cards per field.
**API / backend.** Normalization service (WBS Sprint 2); contract not specified.
**Data.** Per-field validation result: title, severity, rule, value, status, note.
**Security & permissions.** Single POV user.
**Acceptance criteria.**
- M1-F08-AC01 (src AC-TAX-19; P1; TS-104): Given the BDT panel When the form is empty Then the hint is shown, Checks run equals the validated field count, Normalized fields is 0 and each validated field has a result card; and When a value needs normalizing Then its status is 'Pending Normalisation', it adds nothing to Blocking errors and Continue is not disabled. [Amended: product owner, spec-m1-f08]
- M1-F08-AC02 (src AC-TAX-20; P1; TS-105, TS-106): Given pending normalizable values When Continue is pressed Then the server rewrites ISIN and LEIs to upper case, percentage Fixed Coupon Rate to decimal and percent-signed Reoffer Price to numeric, statuses become 'Normalized' and Normalized fields counts them (no bulk-normalize button); whole-amount fields are never offered; if normalization fails the user stays on the Termsheet, fields stay 'Pending Normalisation' and the error message is shown in a toaster. [Amended: product owner, spec-m1-f08]

**Definition of Done.** Global DoD (PRD §5.0) plus: TS-104..106 pass.

##### MODULE M1-MOD-03 — Jurisdictional Requirements Profile

#### M1-F09 — Jurisdictional profile questionnaire & DLT gating
| Attribute | Value |
|---|---|
| Module | M1-MOD-03 Jurisdictional Requirements Profile |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M1 Test Scenarios and Acceptance Criteria › JUR-01, JUR-02, JUR-03, JUR-06, JUR-07, JUR-09 (TS-119..124, TS-128..130, TS-132); WBS v3 › Sprint 3 |
| Depends on | M1-F03, M1-F13 |
| Status | Baselined – final workbook (D-006) |

**Business objective.** Collect the jurisdiction answers that drive obligations for the deal.
**Description & scope.** Step 2: read-only Governing law, Issuer, Update; radio 'Tokenized / DLT Bond' (Yes/No); dropdowns Token Representation Model, Register Type, Transferability Model; Continue; Back to Terms. Out of scope: Electronic Security and Investor Market options (removed, V2 Implemented); Stakeholders step (M2).
**Sub-features.**
- M1-F09-SF01 Profile layout and initial state
- M1-F09-SF02 Tokenized / DLT Bond gating
- M1-F09-SF03 Dropdown options and descriptions
- M1-F09-SF04 Continue, advance and Back to Terms
- M1-F09-SF05 Unanswered-control handling
- M1-F09-SF06 End-to-end happy flow

**User stories.**
- M1-F09-US01: As a Deal User (POV single user), I want to answer the jurisdiction questions, so that the platform can derive obligations.
- M1-F09-US02: As a Deal User (POV single user), I want to be blocked if I decline DLT tokenization, so that I do not continue a non-tokenized deal.

**Functional requirements.**
- FR-043 (SF01) On load the step shall display Governing law, Issuer and Update read-only with values carried from the termsheet, the Tokenized / DLT Bond radio (Yes/No), exactly three dropdowns with no selection, all three dropdowns and Continue disabled, the Obligations preview (Total obligations, Blocking obligations) and note 'This profile drives the obligations reviewed in Step 6.' [Amended: product owner, spec-m3-f01 step order]
- FR-044 (SF02) Answering No shall raise the popup "Bonds for this transaction will be minted on the blockchain. Therefore, DLT Tokenization is mandatory and cannot be set to No. Please select Yes to continue.", disable the three dropdowns and Continue, prevent disabled dropdowns opening and keep the Stakeholders step unreachable.
- FR-045 (SF02) Acknowledging with OK shall clear the popup, set the radio to Yes and enable the three dropdowns; every enabled dropdown opens on click; Continue stays disabled until every jurisdiction control is answered; switching a completed profile back to No shall raise the popup again and re-disable all controls.
- FR-046 (SF03) Token Representation Model shall offer exactly 'Legally authoritative security' and 'Digital representation'; Register Type exactly 'Central Registrar' and 'Crypto Securities Registrar'; Transferability Model exactly 'Unrestricted' and 'Whitelist Only'; each option shows its description, is selectable, shown in the closed dropdown and closes the list on selection. Descriptions (asserted verbatim): 'Legally authoritative security' - Native bond token security; 'Digital representation' - Representation token as a TradFI security; 'Central Registrar' - The security is recorded in a conventional central securities register model (non-crypto register path); 'Crypto Securities Registrar' - The security is recorded in a crypto securities register model; 'Unrestricted' - No restrictions on transactions; 'Whitelist Only' - Only whitelist restriction based on pre-defined list. [Amended: product owner, spec-m1-f09]
- FR-047 (SF04) A valid four-answer profile shall enable Continue, advance to the Stakeholders step and mark Jurisdictional Profile 'Complete'; re-selecting the step in the rail redisplays every selection with the preview still 2; Back to Terms returns to Termsheet with previously entered terms present.
- FR-048 (SF05) If any one of the three dropdowns is unanswered the preview shall stay unresolved for both metrics, Continue disabled and Stakeholders unreachable.
- FR-049 (SF06) After saving the profile the record shall be visible on the Deal Calendar listing for the issuer. Stage 'Jurisdictional' and status 'Draft' in source conflict with BR-001: baselined as written in the final workbook (D-007).

**Business rules.**
- BR-029 Tokenized / DLT Bond must be Yes; No is blocked by popup.
- BR-030 Options per control are exactly as listed in FR-046; withdrawn options are not offered (Register Type 'Others' removed, V2 Implemented).
- BR-031 Continue is enabled only when Tokenized / DLT Bond = Yes, all three dropdowns are answered and the transferability answer is permitted (M1-F10).
- BR-032 Central Registrar stays as in the final workbook (CR-06 not adopted, D-010).

**Inputs / outputs.** Input: radio and three dropdown answers. Output: persisted profile, obligations preview, step status 'Complete'.
**Validations.** Popup strings above.
**Error handling & edge cases.** Switching back to No after completion; unanswered dropdown; TS-129 is linked to a different AC than its test case (recorded as written, D-007); the 'Step 6' reference is Obligations in the 13-step order (D-004 superseded on step order). [Amended: product owner, spec-m3-f01 step order]
**UI/UX expectations.** Disabled dropdowns cannot open; popup blocks further interaction.
**API / backend.** Profile evaluated by the German-law obligations logic (M1-F13); contract not specified.
**Data.** tokenizedDltBond, tokenRepresentationModel, registerType, transferabilityModel.
**Security & permissions.** Single POV user.
**Acceptance criteria.**
- M1-F09-AC01 (src AC-JUR-01; P1; TS-119): Given the step opens When it loads Then Governing law, Issuer and Update are read-only with carried values, the Yes/No radio is shown, exactly three dropdowns have no value, the dropdowns and Continue are disabled, the Obligations preview shows Total obligations and Blocking obligations, and the note 'This profile drives the obligations reviewed in Step 6.' is displayed. [Amended: product owner, spec-m3-f01 step order]
- M1-F09-AC02 (src AC-JUR-02; P1; TS-120..122): Given the profile When No is selected Then the DLT popup appears, the dropdowns and Continue are disabled and Stakeholders is unreachable; When OK is acknowledged Then the radio is Yes, the dropdowns are enabled and open on click, and Continue is disabled until all controls are answered; switching a completed profile back to No raises the popup and re-disables every control.
- M1-F09-AC03 (src AC-JUR-03; P1; TS-123, TS-124): Given the three dropdowns When opened Then each offers exactly its retained options and no withdrawn option; each option shows its documented description, is selectable, shown in the closed dropdown and closes the list on selection.
- M1-F09-AC04 (src AC-JUR-06; P1; TS-128, TS-129): Given Yes / Legally authoritative security / Crypto Securities Registrar / Whitelist Only When complete Then Continue is enabled and advances to Stakeholders, Jurisdictional Profile is marked 'Complete', re-selecting the step shows every selection with the preview still 2, and Back to Terms returns to Termsheet with terms present.
- M1-F09-AC05 (src AC-JUR-07; P1; TS-130): Given one of the three dropdowns is unanswered When the preview is read Then both metrics are unresolved, Continue is disabled and Stakeholders is unreachable.
- M1-F09-AC06 (src AC-JUR-09; P1; TS-132): Given the Deal Calendar When the user creates a deal, completes the termsheet and saves the jurisdictional profile Then the issuer can view the record on the calendar listing with stage 'Jurisdictional' and status 'Draft'. baselined as written in the final workbook (D-007): stage/status values conflict with TERMS/OBLIGATIONS/SETTLEMENT and DRAFT/SIGNED.

**Definition of Done.** Global DoD (PRD §5.0) plus: TS-119..124, TS-128..130, TS-132 pass; stage/status values as written in the final workbook (D-007).

#### M1-F10 — Transferability rule & obligations preview
| Attribute | Value |
|---|---|
| Module | M1-MOD-03 Jurisdictional Requirements Profile |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M1 Test Scenarios and Acceptance Criteria › JUR-04, JUR-05, JUR-08 (TS-125..127, TS-131); WBS v3 › Sprint 3 |
| Depends on | M1-F09, M1-F13 |
| Status | Baselined – finalized workbook |

**Business objective.** Show the live obligations count and prevent the unrestricted transferability model, which is not permitted.
**Description & scope.** Transferability popup, preview resolution (total and blocking), consistent counts across answer combinations. Out of scope: obligation detail list (Step 6, M3), overrides. [Amended: product owner, spec-m3-f01 step order]
**Sub-features.**
- M1-F10-SF01 Unrestricted transferability block
- M1-F10-SF02 Obligations preview resolution
- M1-F10-SF03 Combination consistency

**User stories.**
- M1-F10-US01: As a Deal User (POV single user), I want to see how many obligations my answers create, so that I know the effort ahead.

**Functional requirements.**
- FR-050 (SF01) Selecting Transferability = Unrestricted shall raise the popup 'Unrestricted transferability is not permitted. Please select "Whitelist Only" to proceed.', set Total obligations to '-' while the popup is open, disable Continue and keep Stakeholders unreachable; after OK the dropdown stays on Unrestricted and the preview shows 'Blocked' and 'All'; correcting to Whitelist Only shall resolve the preview to 2 total obligations and enable Continue (once the other two answers are given, otherwise the M1-F09 unresolved state applies); the server shall reject a profile saved with Unrestricted and store nothing. [Amended: product owner, spec-m1-f10]
- FR-051 (SF02) With Whitelist Only the preview shall show 2 total and 2 blocking obligations and Continue enabled; with Unrestricted it shall show 'Blocked' and 'All' (after the popup is acknowledged) with Continue disabled regardless of the other two answers, including when they are unanswered (the Blocked state takes precedence over the unresolved state); the step note shall be displayed throughout. [Amended: product owner, spec-m1-f10]
- FR-052 (SF03) Whitelist Only shall give 2 total / 2 blocking and Continue enabled for either Token Representation Model and either Register Type; Unrestricted shall give Blocked / all blocked and Continue disabled.

**Business rules.**
- BR-033 Obligation contributions: Token Representation Model 0; Register Type 1 (either option); Whitelist Only 1; total 2, all blocking.
- BR-034 Unrestricted transferability is not permitted (V2 Implemented; the Discussions V2 popup wording differs from the workbook string; workbook baselined; D-033).
- BR-035 Step reference 'Step 6' in the note is Obligations in the 13-step order (D-004 superseded on step order); CR-13 (Obligations before Review) is adopted. [Amended: product owner, spec-m3-f01 step order]

**Inputs / outputs.** Input: Transferability answer plus other answers. Output: preview totals and Continue state.
**Validations.** Popup string above; preview values '-', 'Blocked', 'All'.
**Error handling & edge cases.** Correcting from Unrestricted to Whitelist Only resolves the preview; counts identical across the four Representation/Register combinations.
**UI/UX expectations.** Preview panel on the profile step.
**API / backend.** Counts from the German-law obligations logic (M1-F13); persisted (WBS Sprint 3).
**Data.** obligationsTotal, obligationsBlocking.
**Security & permissions.** Single POV user.
**Acceptance criteria.**
- M1-F10-AC01 (src AC-JUR-04; P1; TS-125, TS-126): Given Transferability = Unrestricted When selected Then the popup appears, Total obligations shows '-' while the popup is open, Continue is disabled and Stakeholders unreachable; When OK is acknowledged Then the dropdown stays on Unrestricted, the preview shows 'Blocked' and 'All' and Continue stays disabled; When corrected to Whitelist Only Then the preview resolves to 2 total obligations and Continue is enabled. [Amended: product owner, spec-m1-f10]
- M1-F10-AC02 (src AC-JUR-05; P1; TS-127): Given the four answer combinations When evaluated Then Whitelist Only shows 2 total with Continue enabled and Unrestricted shows 'Blocked' and 'All' (after the popup is acknowledged) with Continue disabled regardless of the other two answers, including when unanswered; the note is displayed throughout. [Amended: product owner, spec-m1-f10]
- M1-F10-AC03 (src AC-JUR-08; P1; TS-131): Given any Token Representation Model and Register Type When Whitelist Only is selected Then 2 total and 2 blocking with Continue enabled; When Unrestricted is selected Then Blocked, all blocked, Continue disabled; the note is displayed.

**Definition of Done.** Global DoD (PRD §5.0) plus: TS-125..127, TS-131 pass.

##### MODULE M1-MOD-04 — Platform Foundation (derived)

#### M1-F11 — Sign-in with demo credentials & session audit
| Attribute | Value |
|---|---|
| Module | M1-MOD-04 Platform Foundation |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | WBS v3 › Sprint 2 (sign in with demo credentials, no Okta; session audit); Scope Report › D-02, T1, S-06; M1 workbook Dashboard subtitle (D-002) |
| Depends on | M1-F14 |
| Status | Derived – non-workbook sources |

**Business objective.** Let the Deal User sign in to the demo environment with a session recorded in the audit trail, ahead of Okta SSO in M2.
**Description & scope.** Sign-in with demo credentials, session events audited, unauthenticated requests refused. Out of scope: Okta SSO (M2, D-014) and role management (not applicable, D-003).
**Sub-features.**
- M1-F11-SF01 Demo-credential sign-in
- M1-F11-SF02 Session event audit
- M1-F11-SF03 Refusal of unauthenticated access

**User stories.**
- M1-F11-US01: As a Deal User (POV single user), I want to sign in with demo credentials, so that I can use the application on the demo environment.

**Functional requirements.**
- FR-053 (SF01) The system shall authenticate the user with demo credentials (a sign-in form with a username field, a password field and a Sign in button, for one shared demo user) and always open the Deal Calendar after sign-in, never the last visited page. Credential values are not specified in any source. [Amended: product owner, spec-m1-f11]
- FR-054 (SF02) The system shall record session events (sign-in, failed sign-in attempt and sign-out) in the audit trail under the acting user, with user, event and timestamp (WBS Sprint 2–3; Scope D-02: "session events audited"); a failed attempt is audited with the entered username, never the password. [Amended: product owner, spec-m1-f11]
- FR-055 (SF03) An unauthenticated call shall be refused (Scope D-02 done-when); a page opened without a valid session, or a session that is no longer valid, shall send the user to the sign-in screen; Sign out (in the user avatar menu in the header) ends the session and returns to the sign-in screen. Session timeout and token lifetime are not specified in any source; set during build (D-014). [Amended: product owner, spec-m1-f11]

**Business rules.**
- BR-036 M1 authentication uses demo credentials, not Okta (WBS Sprint 2, Revision Notes); Okta SSO is committed for M2.
- BR-037 A single POV user; no role management (D-003).

**Inputs / outputs.** Input: username/password (demo). Output: session; audit record.
**Validations.** 'Invalid username or password'. [Amended: product owner, spec-m1-f11]
**Error handling & edge cases.** Invalid credentials show 'Invalid username or password' on the sign-in screen, the form stays and no session is created. [Amended: product owner, spec-m1-f11] Note: Scope Report D-02/M1 gate assumes Okta; WBS v3 wins (D-001, D-014).
**UI/UX expectations.** Per the UI deck header (user avatar, search, Deal Calendar landing) (D-005); the sign-in screen is a username, a password and a Sign in button; the Sign out action is in the user avatar menu in the header. [Amended: product owner, spec-m1-f11]
**API / backend.** Deny-by-default on every endpoint (Scope D-02); contract not specified.
**Data.** Session audit record: user, event, timestamp (fields set during build, D-002).
**Security & permissions.** Demo credentials stored in Secrets Manager only, not in repo (S-05); short-lived tokens intent (S-06).
**Acceptance criteria.**
- M1-F11-AC01 (src derived: WBS v3 Sprint 2 and Sprint 3 evidence "recorded demo (sign-in -> Deal Calendar ...)"; P1): Given demo credentials When the user signs in Then the Deal Calendar is displayed, whichever page the user last visited. [Amended: product owner, spec-m1-f11]
- M1-F11-AC02 (src derived: Scope D-02 done-when "session events audited"; P1): Given a sign-in, a failed sign-in attempt or a sign-out When it occurs Then an audit record exists under the acting user with user, event and timestamp. [Amended: product owner, spec-m1-f11]
- M1-F11-AC03 (src derived: Scope D-02 done-when "unauthenticated ... call is refused"; P1): Given no valid session When any endpoint is called Then the call is refused; and When a page is opened without a valid session or the session ends Then the user is sent to the sign-in screen. [Amended: product owner, spec-m1-f11]
- M1-F11-AC04 (src derived: D-002; P1): Given invalid credentials When sign-in is attempted Then sign-in is refused with 'Invalid username or password' and no session and the attempt is audited; and When the user chooses Sign out in the avatar menu Then the session ends, the sign-in screen is shown with empty fields and no message, and the sign-out is audited. [Amended: product owner, spec-m1-f11]

**Definition of Done.** Global DoD (PRD §5.0) plus: negative tests per endpoint for unauthenticated calls; TS-001..012 are not part of the final workbook (D-002).

#### M1-F12 — Workflow navigation, deal header & draft save/resume
| Attribute | Value |
|---|---|
| Module | M1-MOD-04 Platform Foundation |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | WBS v3 › Sprint 3 (workflow navigation, deal header, save/resume drafts, deal audit; post-deployment fields read-only); M1 workbook › TAX-01, JUR-06 context |
| Depends on | M1-F02, M1-F03 |
| Status | Derived – non-workbook sources |

**Business objective.** Let the Deal User move through the workflow steps and leave and resume a draft deal.
**Description & scope.** Workflow rail (phases, step status, Back/Continue), deal header, save and resume of drafts, deal-level audit. Post-deployment fields (contract address, DTI) are shown read-only in M1. Out of scope: steps beyond Jurisdictional Profile (M2/M3); step numbering follows the 13-step UI deck (D-004).
**Sub-features.**
- M1-F12-SF01 Workflow rail and step status
- M1-F12-SF02 Back/Continue navigation
- M1-F12-SF03 Deal header
- M1-F12-SF04 Draft save and resume
- M1-F12-SF05 Read-only post-deployment fields
- M1-F12-SF06 Deal audit

**User stories.**
- M1-F12-US01: As a Deal User (POV single user), I want to see my progress and return to earlier steps, so that I can correct my entries.
- M1-F12-US02: As a Deal User (POV single user), I want to resume a draft, so that I need not re-enter terms.

**Functional requirements.**
- FR-056 (SF01) The workflow rail shall show all 13 steps in 3 phases and step status (e.g. 'Complete') and allow returning to a completed step; steps beyond the Jurisdictional Profile are shown but not reachable, and a gated or unfinished step cannot be reached via the rail. [Amended: product owner, spec-m1-f12]
- FR-057 (SF02) Back and Continue shall navigate between steps, retaining entered data (workbook: Back to Terms).
- FR-058 (SF03) A deal header shall show Issuer, Governing Law, Update, Deal ID, Tranche ID and deal Status, all read-only, on every step of an opened deal. [Amended: product owner, spec-m1-f12]
- FR-059 (SF04) A draft deal shall be saved automatically as the user moves between fields and steps (the server persists the draft) and shall be resumable from the Deal Calendar, reopening at the last step reached with every entered value present; Termsheet has no Save Draft action. If an auto-save fails the user stays on the current step and the response's error message is shown in a toaster. [Amended: product owner, spec-m1-f12]
- FR-060 (SF05) Post-deployment fields (contract address, DTI) shall be read-only in M1, shown in the DLT section of the Termsheet and empty until deployment. [Amended: product owner, spec-m1-f12]
- FR-061 (SF06) Deal events (create, step completion) shall be audited under the acting user (Scope D-03; WBS Sprint 3 "session + deal audit on frontend"); there is no screen to view the audit records in M1. Event list beyond create and step completion is not specified in the final workbook (D-007). [Amended: product owner, spec-m1-f12]

**Business rules.**
- BR-038 Step order and numbering follow the 13-step UI deck (D-004): Obligations is Step 6 and Review is Step 7; 'Obligations before Review' is adopted (CR-13). [Amended: product owner, spec-m3-f01 step order]
- BR-039 Contract address and DTI are not editable in M1.

**Inputs / outputs.** Input: navigation actions. Output: step state, persisted draft, audit records.
**Validations.** Step Continue gating per M1-F03 and M1-F09.
**Error handling & edge cases.** Unfinished step cannot be skipped via the rail (gated steps unreachable per workbook).
**UI/UX expectations.** Per the UI deck (18-Nov, 13 steps in 3 phases: Deal Setup 1–5, Review and Authorization 6–9, Execution and Settlement 10–13) (D-004, D-005).
**API / backend.** Deal persistence and audit (Scope D-03); contract not specified.
**Data.** Deal draft, step status, audit rows.
**Security & permissions.** Single POV user; pending audit row in the same commit as each state change (Global DoD).
**Acceptance criteria.**
- M1-F12-AC01 (src derived: WBS v3 Sprint 3 "workflow navigation (phases, step status, Back/Continue)"; P1): Given a deal in progress When the user uses the rail or Back/Continue Then the step changes, step status is shown and entered data is retained.
- M1-F12-AC02 (src derived: WBS v3 Sprint 3 "deal header"; P1): Given an opened deal When any step shows Then the deal header displays Issuer, Governing Law, Update, Deal ID, Tranche ID and deal Status, read-only. [Amended: product owner, spec-m1-f12]
- M1-F12-AC03 (src derived: WBS v3 Sprint 3 "save/resume drafts"; P1): Given a draft When the user leaves and reopens it from the Deal Calendar Then it opens at the last step reached and data entered (saved automatically) is present. [Amended: product owner, spec-m1-f12]
- M1-F12-AC04 (src derived: WBS v3 Sprint 3 note "post-deployment fields (contract address, DTI) read-only in M1"; P2): Given those fields are displayed in the DLT section of the Termsheet, empty until deployment, When the user attempts to edit Then they cannot be changed. [Amended: product owner, spec-m1-f12]
- M1-F12-AC05 (src derived: WBS v3 Sprint 3 evidence "audit records"; Scope T1 "deal events audited"; P1): Given a deal is created or a step completed When the action commits Then an audit record exists under the acting user.

**Definition of Done.** Global DoD (PRD §5.0) plus: recorded demo sign-in -> Deal Calendar -> Create Deal -> Termsheet -> Jurisdictional Profile; M1 UI automation passes.

#### M1-F13 — German-law obligations derivation (no rule engine)
| Attribute | Value |
|---|---|
| Module | M1-MOD-04 Platform Foundation |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | WBS v3 › Sprint 2–3 (obligations from eWpG/BaFin; obligations preview persisted); Scope Report › D-05, T2 |
| Depends on | M1-F14 |
| Status | Derived – non-workbook sources; Confirmed (D-038) |

**Business objective.** Derive the obligations for a deal from the Jurisdictional Profile under German law (eWpG, BaFin), so the obligations preview and later review steps are explainable.
**Description & scope.** German law is the only jurisdiction (D-038). There is no rule engine, no configurable rule packs and no generic default; the obligations for the German-law profile are a fixed set loaded from a static extract by the seed script. Evaluation of the profile answers returns Total and Blocking obligations, persisted with the deal. Out of scope: rule engine, rule-pack authoring or configuration, other jurisdictions, overrides (M3).
**Sub-features.**
- M1-F13-SF01 German-law obligation set (static extract)
- M1-F13-SF02 Profile evaluation
- M1-F13-SF03 Obligations total/blocking persistence

**User stories.**
- M1-F13-US01: As a Deal User (POV single user), I want my profile evaluated against German law, so that required obligations are known.

**Functional requirements.**
- FR-062 (SF01) Obligations shall be derived from German law (eWpG/BaFin) as a fixed obligation set loaded from a static extract; there is no rule engine, no rule packs and no generic default (D-038).
- FR-063 (SF02) The system shall evaluate the jurisdiction profile answers (M1-F09) against the German-law obligation set and return Total and Blocking obligations consistent with BR-033.
- FR-064 (SF03) Obligations total and blocking shall be persisted with the deal and computed again each time a profile answer changes, so the preview is live; reopening a deal shows the stored counts, which match the preview. [Amended: product owner, spec-m1-f13]
- FR-065 (SF02) Each obligation shall carry its source rule (the German-law provision), a status taken from the static extract (the status is carried in M1; all obligations can be overridden per BR-040 and the override action is in M3) and a reason (Scope D-05, T2, "100% of obligations explained"); M1 UI only shows counts; the V3 "remove rule source" request is not adopted (D-012). [Amended: product owner, spec-m1-f13]

**Business rules.**
- BR-040 All obligations can be overridden (the override action is in M3; in M1 each obligation only carries its status from the extract) and only the Issuer can write obligation content (D-023); reference data comes from a static extract loaded by the seed script (D-023). [Amended: product owner, spec-m1-f13]
- BR-041 Withdrawn (D-038): the "rule content changes without a code release" rule applied to a rule engine, which is not built.

**Inputs / outputs.** Input: profile answers. Output: obligations total/blocking (with explanation data).
**Validations.** Profile answers are validated by M1-F09; details set during build.
**Error handling & edge cases.** Missing or invalid obligation extract is rejected at load with a specific reason; wording set during build.
**API / backend.** Obligations module in api role (Scope §2.1); contract not specified.
**Data.** Obligation (source rule, status, reason), counts.
**Security & permissions.** Obligation content change is a seed-script load; access by the single Issuer user only (D-003, D-023).
**Acceptance criteria.**
- M1-F13-AC01 (Withdrawn, D-038; src derived: Scope D-06 "rule content changes without a code release"): not applicable because no rule engine or rule packs are built.
- M1-F13-AC02 (src derived: WBS v3 Sprint 3 "evaluated by eWpG/BaFin v1 rules, obligations preview (total/blocking) persisted"; P1): Given a complete profile When evaluated Then Total and Blocking obligations are returned and persisted, are computed again on each change of a profile answer and match the preview (2 / 2 for Whitelist Only). [Amended: product owner, spec-m1-f13]
- M1-F13-AC03 (src derived: Scope D-05 done-when and T2; P2): Given an obligation When it is returned Then it carries source rule, a status from the extract and a reason. Source rule is shown with the explanation (D-012). [Amended: product owner, spec-m1-f13]

**Definition of Done.** Global DoD (PRD §5.0) plus: unit tests on the obligations logic and validators; German-law obligation extract loaded by seed script.

#### M1-F14 — Environments, CI/CD & key vault baseline
| Attribute | Value |
|---|---|
| Module | M1-MOD-04 Platform Foundation |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | Scope Report › D-01, S-01, S-05, S-06, S-09, S-13, §6; WBS v3 › Sprint 2 (dev env, CI/CD in S&P env, key vault dev) |
| Depends on | — |
| Status | Derived – non-workbook sources |

**Business objective.** Provide a working, secure dev environment and pipeline so M1 is demonstrable and every later item can be delivered.
**Description & scope.** Repository, GitHub Actions pipeline (completed, D-041), dev environment (QA and UAT per D-01) in the client tenant, key vault (dev), secret handling, edge/transport controls, dependency hygiene. Out of scope: KMS signing keys and chain adapter (M2), production deployment.
**Sub-features.**
- M1-F14-SF01 Environments and pipeline
- M1-F14-SF02 Secrets and key vault (dev)
- M1-F14-SF03 Synthetic data control
- M1-F14-SF04 Transport and edge controls
- M1-F14-SF05 Dependency and supply-chain checks

**User stories.**
- M1-F14-US01: As a delivery engineer, I want a pipeline that deploys the application image and Angular shell, so that each commit is testable on dev.
- M1-F14-US02: As an InfoSec reviewer, I want secrets and dependencies controlled in CI, so that M2 review evidence exists.

**Functional requirements.**
- FR-066 (SF01) The pipeline shall deploy the sco-app image in both roles (api, worker) and the Angular shell (D-01 done-when) to the dev environment in the client tenant.
- FR-067 (SF01) QA and UAT environments shall exist per D-01; hosting is ECS, runtime Java 21, container registry IHS Markit Artifactory, static analysis Checkmarx, IaC Terraform, internal ALB (D-031).
- FR-068 (SF02) Secrets shall be kept in Secrets Manager (KMS-encrypted, read at startup) and none in repo, images, env files or CI logs; a secret scan in CI shall block the build (S-05); key vault (dev) established (WBS Sprint 2).
- FR-069 (SF03) The data-load script shall reject non-synthetic fixtures (S-01): a fixture is judged synthetic by a synthetic marker it carries, and a fixture without the marker is rejected with a message that names the file. [Amended: product owner, spec-m1-f14]
- FR-070 (SF04) TLS everywhere, only CloudFront public behind WAF, app and database in private subnets (S-09; verified by Terraform review).
- FR-071 (SF05) Dependencies shall be pinned, an SBOM generated, Dependabot enabled for Java, Angular and contracts, and a known-vulnerability scan shall fail the build at High or Critical severity (S-13). [Amended: product owner, spec-m1-f14]

**Business rules.**
- BR-042 Only synthetic or masked data is used (S-01).
- BR-043 Configuration via environment variables and Secrets Manager only (Scope §6.2).
- BR-044 Okta authentication control S-06 is allocated to M1 by Scope Report but sign-in in M1 uses demo credentials (WBS v3 wins; D-001, D-014).

**Inputs / outputs.** Input: commits. Output: deployed dev environment, CI reports.
**Validations.** Secret scan, image scan, vulnerability scan, lint.
**Error handling & edge cases.** Late tenant/access onboarding is the critical path; local Docker Compose fallback (Scope §8.4). Severity threshold: the vulnerability scan fails the build at High or Critical. [Amended: product owner, spec-m1-f14] From M2 onwards a security report pack generated via Wiz, Checkmarx, Dependabot and CodeQL is submitted at each milestone (D-035).
**API / backend.** Not applicable (infrastructure).
**Data.** Seed script and demo deal dataset (dependency on client test data).
**Security & permissions.** Least-privilege roles; tenant access review (S-01).
**Acceptance criteria.**
- M1-F14-AC01 (src derived: Scope D-01 done-when; P1): Given a commit When the pipeline runs Then the sco-app image in both roles and the Angular shell are deployed to dev; QA and UAT environments exist; a documented environment reset runbook exists and a demo environment is live for the M1 review. [Amended: product owner, spec-m1-f14]
- M1-F14-AC02 (src derived: Scope S-05 verified-by; P1): Given a secret in code or CI logs When the secret scan runs Then the build is blocked.
- M1-F14-AC03 (src derived: Scope S-01 verified-by; P1): Given a fixture without the synthetic marker When the data-load script runs Then it is rejected and the message names the file. [Amended: product owner, spec-m1-f14]
- M1-F14-AC04 (src derived: Scope S-09 verified-by; P2): Given the environment When the Terraform is reviewed Then TLS, WAF-fronted CloudFront and private subnets are confirmed.
- M1-F14-AC05 (src derived: Scope S-13 verified-by; P2): Given a dependency with a High or Critical vulnerability When the vulnerability scan runs Then the build fails; and an SBOM is generated. [Amended: product owner, spec-m1-f14]

**Definition of Done.** Global DoD (PRD §5.0) plus: runbook for environment reset documented; demo environment live for M1 review (27-Nov or 30-Nov, WBS).

#### Discussion items reviewed – outcome (M1)

Source: Discussions log (V2/V3/V4-DemoCall). The final M1/M2 workbooks are authoritative (D-006, D-007): items that differ from them are not adopted and no baselined AC changes. Items already shown in the workbook are treated as reflected (D-033). V4 is dated 2026-02-12 in the source; dates are kept as stated (D-029). Former statuses 'to be Implemented / Pending' are replaced by the outcome below.

| CR id | Affected feature | Source sheet / row text | Outcome | Decision |
|---|---|---|---|---|
| CR-01 | M1-F05 | V4-DemoCall › Termsheet: "Currency needs to be mandatory field" | Not adopted – currency options EUR and USD only | D-008 |
| CR-02 | M1-F05 | V4-DemoCall › "Currency Default - EUR to be removed" | Not adopted – baseline unchanged | D-008 |
| CR-03 | M1-F06 | V4-DemoCall › "Listing Venue will be only restricted to Germany" | Not adopted – all venues offered | D-009 |
| CR-04 | M1-F06 | V4-DemoCall › "Dependent Dropdown of Listing Venue need to confirm" | Not adopted – all venues offered | D-009 |
| CR-05 | M1-F06 | V4-DemoCall › "Change the position of Governing Law, keep before listing venue" | Not adopted – workbook field order stands | D-009 |
| CR-06 | M1-F09 | V4-DemoCall › "Registrar type will not have Central Registrar option -- In discussion" | Not adopted – Central Registrar stays per workbooks | D-010 |
| CR-07 | M1-F03 | V3 › Taxonomy Standardization: "Change name from Taxonomy Standardisation to - Termsheet" | Already reflected in the M1 workbook (screen named Termsheet) | D-033 |
| CR-08 | M1-F04 | V2 › "Bill Delivery Agent name should be Mandatory Field. However the value for this field is still in discussion" | Not adopted – workbook baseline (B&D Agent LEI optional) | D-011 |
| CR-09 | M1-F03, M1-F04 | V2 › "Correlation Id format and visibility - in discussion" | Not adopted – workbook baseline | D-011 |
| CR-10 | M1-F07 | V3 › Code Deployment: "Netwok name needs to be changed to Polygon"; M1 shows 'TestNet (Amoy)' | Treated as reflected where the workbook shows it; M1 keeps 'TestNet (Amoy)' | D-033 |
| CR-11 | M3 (Code Deployment); noted for M1-F07 consistency | V3 › "EtherScan link name changes to PolygonScan" | Treated as reflected where shown; applies to M3 Code Deployment | D-033 |
| CR-12 | M1-F07 | V3 › "Sepolia Testnet needs to be renamed to AmoyTestnet"; target label 'Amoy Testnet' | Treated as reflected where the workbook shows it | D-033 |
| CR-13 | M1-F09, M1-F10, M1-F12 | V3 › Review Page: "Obligation step screen to be prior Review step screen"; affects 'Step 7' wording in profile note | Adopted – Obligations is Step 6, Review Step 7 | D-004 [Amended: product owner, spec-m3-f01 step order] |
| CR-14 | M1-F10, M1-F13 | V3 › Obligation Page: "Heading for each obligation needs to be mapped to the Jurisdictional dropdown selections" | Not adopted – workbook/Scope baseline | D-012 |
| CR-15 | M1-F13 | V3 › Obligation Page: "Need to remove rule source" vs Scope D-05/T2 | Not adopted – source rule stays shown | D-012 |
| CR-16 | M1-F12 | V3 › Review Page: remove 'Smart Contract Address field', 'Smart contract Public key field', 'DTI field'; relates to post-deployment fields read-only in M1 | Not adopted – Review page fields unchanged | D-013 |

---

### M2 — Identity, Stakeholders, Transfer Controls, Allocation & Deployment

Milestone M2 closes at Sprint 5 on 11-Dec-2026 (WBS v3 rebaseline; D-001). Workbook scope (finalized "M2 Test Scenarios and Acceptance Criteria": 104 scenarios TS-001..TS-104, 48 ACs) covers Okta Login, Stakeholders, Transfer Controls and Allocation & Issuance Preparation. Scope Report v1.0 (D-07, D-08, D-12, D-18, S-02..S-04, S-16, T7, T8) and WBS Sprint 4–5 add contract configuration, pre-deployment validation, ERC-3643 deployment to Polygon Amoy, investor on-chain registration and the InfoSec review gate. The worker signing policy and ChainInstruction processing (formerly M2-F16) moved to M3 as M3-F15 (D-015); M2-F13, M2-F15 and M2-F17 depend on it (see §9). Role convention: "Deal User (POV single user)"; no role matrix (D-003). All workbook scenarios are Not Executed and all ACs Pending Execution at drafting.

#### Modules

- M2-MOD-01 Authentication (Okta): M2-F01, M2-F02
- M2-MOD-02 Stakeholders: M2-F03, M2-F04, M2-F05
- M2-MOD-03 Transfer Controls: M2-F06, M2-F07
- M2-MOD-04 Allocation & Issuance Preparation: M2-F08, M2-F09, M2-F10
- M2-MOD-05 End-to-end journeys: M2-F11
- M2-MOD-06 Contract configuration & deployment (Derived – non-workbook sources): M2-F12, M2-F13, M2-F14, M2-F15 (M2-F16 moved to M3 as M3-F15)
- M2-MOD-07 Security gate: M2-F17

#### M2-F01 — Okta sign-in redirect & SSO session establishment

| Attribute | Value |
|---|---|
| Module | M2-MOD-01 Authentication (Okta) |
| Type | Enhancement of M1-F11 |
| Priority (MoSCoW) | Must |
| Source | M2 workbook › Acceptance Criteria / Test Scenarios › OKTA-01..06 (TS-001..TS-020); WBS Sprint 4; Scope D-02, S-06 |
| Depends on | M1-F11 |
| Status | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) |

**Business objective.** Replace the M1 demo-credential sign-in with S&P Global Okta single sign-on so that a Deal User reaches the Deal Calendar through the corporate identity provider.
**Description & scope.** In scope: redirect of an unauthenticated user to the Okta Sign In page, username-first screen, SSO service hand-off, "Verifying your identity" screen, return to the application sign-in return address, session establishment, landing on Deal Calendar, session survival on refresh, continued session audit. Out of scope: password and Okta Verify steps (M2-F02), roles and role management (D-003), Okta tenant/clientID provisioning details (not specified in the final workbook; D-014). Demo-credential fallback is named in WBS Sprint 4 only; the final workbook does not retain it (D-014).
**Sub-features.**
- M2-F01-SF01 Redirect and username screen – Okta Sign In card, username-only first screen, remembered username
- M2-F01-SF02 Username submission and provisioning check – Next, unprovisioned username rejection
- M2-F01-SF03 SSO redirect and identity verification – SSO page, "Verifying your identity", Back to sign in
- M2-F01-SF04 Return and session establishment – "Signing in to SPGlobal", "Completing sign-in..."
- M2-F01-SF05 Landing on Deal Calendar and session persistence

**User stories.**
- M2-F01-US01: As an unauthenticated Deal User, I want to be redirected to the Okta Sign In page when I open the application URL, so that I sign in with my S&P Global identity.
- M2-F01-US02: As a returning Deal User, I want my work email pre-filled when I chose 'Keep me signed in', so that sign-in is faster.
- M2-F01-US03: As a Deal User, I want to land on the Deal Calendar after SSO and stay signed in on refresh, so that I can continue my deals.

**Functional requirements.**
- FR-200 (SF01): An unauthenticated user with no active Okta session opening the Application URL is redirected to the S&P Global Okta Sign In page showing a Sign In card.
- FR-201 (SF01): The first Okta screen shows a Username field, a 'Keep me signed in' check box and a red Next button, and no Password field.
- FR-202 (SF01): For a returning user who selected 'Keep me signed in', Username is pre-filled with the work email and remains editable.
- FR-203 (SF01): Next with Username cleared keeps the user on the Sign In page and shows a required-field validation error (wording not asserted). [Amended: product owner, spec-m2-f01]
- FR-204 (SF02): Next with a valid work email sends the username to Okta for verification; the value is unchanged on screen.
- FR-205 (SF02): A username not provisioned in Okta raises an authentication error, keeps the user on the Okta Sign In page and never redirects to the SSO page (error wording not asserted). [Amended: product owner, spec-m2-f01]
- FR-206 (SF03): After an Okta-provisioned username is accepted, the browser is redirected to the SSO service; a brief blank white page (about 1 second) is expected and the flow continues without error.
- FR-207 (SF03): The SSO page loads showing 'Sign in with your account to access SPGlobal', the S&P Global header, and a card with the S&P Global logo and a spinner.
- FR-208 (SF03): After the SSO page contacts the identity provider, the card shows the Okta check icon, 'Verifying your identity', a spinner and a 'Back to sign in' link.
- FR-209 (SF03): With a valid existing Okta session the check completes on its own within 5 seconds (configurable product owner threshold) with no one-time passcode field and no code required. [Amended: product owner, spec-m2-f01]
- FR-210 (SF03): 'Back to sign in' returns to the Okta Sign In page without signing the user in.
- FR-211 (SF03): A failed identity check shows an error message (wording not asserted), does not redirect to Deal Calendar, and lets the user return to the Okta Sign In page. [Amended: product owner, spec-m2-f01]
- FR-212 (SF04): On successful verification the card text changes to 'Signing in to SPGlobal' with a spinner and the browser is sent to the application's configured sign-in return address (an empty card on the S&P Global page during redirect is expected).
- FR-213 (SF04): On return, the card shows 'Completing sign-in...' on a light grey background while the application establishes the session; if the session cannot be established, an error with a link back to the Okta Sign In page is shown and never the Deal Calendar. [Amended: product owner, spec-m2-f01]
- FR-214 (SF04): The whole automatic flow from Next to Deal Calendar completes within 15 seconds (configurable product owner threshold) with no screen stuck on a spinner. [Amended: product owner, spec-m2-f01]
- FR-215 (SF05): Completed sign-in lands on Deal Calendar showing header 'Smart Contracts for Fixed Income Bond Issuance', title 'Deal Calendar', the signed-in user's avatar top right, the user's deals in Draft/Signed status and a Create New Deal button.
- FR-216 (SF05): A browser refresh leaves the user signed in on Deal Calendar. Sign out ends the application session, returns the user to the Okta Sign In page and is audited. [Amended: product owner, spec-m2-f01]
- FR-217 (SF04): Session events (sign-in) are audited under the acting user and every endpoint refuses unauthenticated calls (deny-by-default) (Scope D-02, S-06; session audit continues from M1-F11).

**Business rules.**
- BR-100: The POV has a single user and no role management; roles Admin/Syndicate/B&D operator/Investor are out of POV (D-003).
- BR-101: Authentication is by Okta (OIDC) with short-lived tokens (Scope S-06).
- BR-102: Okta sign-in supersedes the M1 demo-credential sign-in (M1-F11); demo credentials are not retained as a fallback and the M1 username and password screen no longer exists (the final workbook is authoritative; D-014). Doc 04 states "Okta not part of POV"; WBS v3 (Okta committed in M2) and the final workbook prevail (D-014). [Amended: product owner, spec-m2-f01]
- BR-103: With a valid existing Okta session the password step is skipped; session lifetime and 'Keep me signed in' duration are not specified in the final workbook (D-014).

**Inputs / outputs.** In: work email username, 'Keep me signed in' choice. Out: authenticated application session, Deal Calendar landing, session audit record.
**Validations.** Required-field error on empty Username; authentication error for unprovisioned username (wording not asserted). [Amended: product owner, spec-m2-f01]
**Error handling & edge cases.** Blank white page ~1 s during redirect tolerated (TS-007); failed identity check keeps user out (TS-012); Back to sign in cancels (TS-011); no stuck spinner (TS-016).
**UI/UX expectations.** Okta-hosted screens and SSO card strings as quoted above; Deal Calendar header per FR-215.
**API / backend.** Okta OIDC resource-server token validation by the api role (ARCH §3, doc 04 §5); tenant, clientID and redirect configuration are environment configuration, not specified in the final workbook (D-014).
**Security & permissions.** Deny-by-default on every endpoint; acting user recorded on every write and audit entry (FR-19 / S-07); no tokens in local storage (S-10).
**Acceptance criteria.**
- M2-F01-AC01 (src AC-OKTA-01; P1; TS-001..004): Given an unauthenticated user with no active Okta session, When they open the Application URL, Then they are redirected to the S&P Global Okta Sign In page with a Sign In card whose first screen asks username only (Username, 'Keep me signed in', red Next, no Password field); And a returning user who selected 'Keep me signed in' sees Username pre-filled with the work email and editable; And Next with Username cleared keeps the user on the page with a required-field validation message.
- M2-F01-AC02 (src AC-OKTA-02; P1; TS-005..006): Given the Okta Sign In page, When the user clicks Next with a valid work email, Then the username is sent to Okta unchanged on screen; And a username not provisioned in Okta raises an authentication error, keeps the user on the Okta Sign In page and never redirects to the SSO page.
- M2-F01-AC03 (src AC-OKTA-03; P1; TS-007..008): Given an Okta-provisioned username is accepted, When the browser is redirected to the SSO service, Then a brief blank white page (~1 second) is expected and the flow continues with no error; And the SSO page shows 'Sign in with your account to access SPGlobal', the S&P Global header, and a card with the S&P Global logo and spinner.
- M2-F01-AC04 (src AC-OKTA-04; P1; TS-009..012): Given the SSO page has contacted the identity provider, When verification runs, Then the card shows the Okta check icon, 'Verifying your identity', a spinner and a 'Back to sign in' link; And with a valid existing Okta session the check completes on its own within 5 seconds with no one-time passcode and no code required; And 'Back to sign in' returns to the Okta Sign In page without signing in; And a failed identity check shows an error message, does not redirect to Deal Calendar and lets the user return to Okta Sign In. [Amended: product owner, spec-m2-f01]
- M2-F01-AC05 (src AC-OKTA-05; P1; TS-013..016): Given successful verification, When Okta confirms the sign-in, Then the card text changes to 'Signing in to SPGlobal' with a spinner and the browser is sent to the application's configured sign-in return address; And on return the card shows 'Completing sign-in...' on a light grey background while the session is established; And the whole automatic flow from Next to Deal Calendar completes within 15 seconds with no screen stuck on a spinner. [Amended: product owner, spec-m2-f01]
- M2-F01-AC06 (src AC-OKTA-06; P1; TS-017..020): Given a completed sign-in, When the application loads, Then the Deal Calendar shows header 'Smart Contracts for Fixed Income Bond Issuance', title 'Deal Calendar', the signed-in user's avatar top right, the user's deals in Draft/Signed status and a Create New Deal button; And a browser refresh leaves the user signed in on Deal Calendar.

**Definition of Done.** Global DoD (PRD §5.0) plus: auth negative tests (unauthenticated and unmapped calls refused); session-audit record verified; Okta tenant/clientID configured (D-014).

#### M2-F02 — Okta password & Okta Verify MFA authentication

| Attribute | Value |
|---|---|
| Module | M2-MOD-01 Authentication (Okta) |
| Type | Enhancement of M1-F11 |
| Priority (MoSCoW) | Must |
| Source | M2 workbook › Acceptance Criteria / Test Scenarios › OKTA-07..10 (TS-021..TS-036); WBS Sprint 4 |
| Depends on | M2-F01 |
| Status | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) |

**Business objective.** Ensure a user with no active Okta session authenticates with password and a second factor (Okta Verify) before reaching the application.
**Description & scope.** In scope: Okta password screen, security method selection, Okta Verify code entry and push approval, end-to-end journey to Deal Calendar. Out of scope: Okta enrolment, account provisioning, any other factor types, error message wording (not asserted), retry and lock-out limits (left to Okta policy). Okta performs all authentication and the application builds nothing for this feature. [Amended: product owner, spec-m2-f02]
**Sub-features.**
- M2-F02-SF01 Password screen – masked password, Verify
- M2-F02-SF02 Security method selection – Okta Verify code or push
- M2-F02-SF03 Okta Verify code verification – 6-digit rotating code
- M2-F02-SF04 Okta Verify push verification – approve/deny
- M2-F02-SF05 Full sign-in journey – username, password, Okta Verify to Deal Calendar

**User stories.**
- M2-F02-US01: As a Deal User with no active Okta session, I want to enter my password and complete Okta Verify, so that only I can access the application.
- M2-F02-US02: As a Deal User, I want to choose code or push verification, so that I can use whichever is convenient.

**Functional requirements.**
- FR-218 (SF01): A user with no active Okta session submitting a valid username is shown the Okta password screen with a Password field and a Verify button; typed characters are masked as dots.
- FR-219 (SF01): A correct password and Verify moves the user to the multi-factor authentication screen.
- FR-220 (SF01): An incorrect password shows an error (wording not asserted), keeps the user on the password screen and allows re-entry. [Amended: product owner, spec-m2-f02]
- FR-221 (SF01): Verify with an empty Password shows a required-field message and keeps the user on the screen.
- FR-222 (SF02): After the correct password the screen 'Verify it is you with a security method' offers 'Okta Verify: enter a code' and 'Okta Verify: get a push notification', each with a Select button.
- FR-223 (SF02): Selecting the code option opens the 'Enter the code from Okta Verify' screen with a Code field and a Verify button.
- FR-224 (SF02): Selecting the push option sends a push to the registered Okta Verify device and waits for approval on the phone.
- FR-225 (SF02): Attempting to reach the application without choosing a method leaves the user unsigned-in on the security method screen.
- FR-226 (SF03): The Okta Verify app on the registered mobile lists the SPGlobal account against the user's work email and displays a 6-digit code refreshing every 30 seconds.
- FR-227 (SF03): The current code plus Verify succeeds and shows 'Signing in to SPGlobal'.
- FR-228 (SF03): An invalid code, expired code, fewer than 6 digits, or non-numeric characters each show an error (wording not asserted; retry and lock-out limits are Okta policy), keep the user on the code entry screen and let the user enter the next code. [Amended: product owner, spec-m2-f02]
- FR-229 (SF03): The next rotated code after an expired one verifies successfully.
- FR-230 (SF04): Approving the push on the registered phone completes verification with no code typed in the browser and shows 'Signing in to SPGlobal'.
- FR-231 (SF04): Denying the push fails verification and the user cannot reach Deal Calendar.
- FR-232 (SF05): Valid username, correct password and Okta Verify with a valid code or approved push take the user through the 'Signing in to SPGlobal' and 'Completing sign-in...' cards to Deal Calendar with the avatar top right.

**Business rules.**
- BR-104: The second factor cannot be bypassed; the application is unreachable until Okta Verify succeeds.
- BR-105: Okta Verify (code or push) are the only second-factor methods in scope.

**Inputs / outputs.** In: password, 6-digit code or push approval. Out: authenticated session (see M2-F01), Deal Calendar.
**Validations.** Required-field message on empty Password; errors for wrong password and invalid/expired/short/non-numeric codes (wording not asserted; retry and lock-out limits are Okta policy). [Amended: product owner, spec-m2-f02]
**Error handling & edge cases.** Wrong password allows re-entry (TS-024); invalid/expired/short/non-numeric codes rejected with retry (TS-032, Outline of 4 examples); denied push keeps user out (TS-035).
**UI/UX expectations.** Okta-hosted screens with strings as quoted.
**API / backend.** Authentication performed entirely by Okta; the application builds no screen, field or validation for these steps and receives only the OIDC result (see M2-F01). [Amended: product owner, spec-m2-f02]
**Security & permissions.** No second-factor bypass (TS-029); password masked (TS-022).
**Acceptance criteria.**
- M2-F02-AC01 (src AC-OKTA-07; P1; TS-021..025): Given a user with no active Okta session, When they submit a valid username, Then the Okta password screen shows a Password field and Verify button with typed characters masked as dots; And a correct password plus Verify goes to the multi-factor authentication screen; And an incorrect password shows an error, stays on the password screen and allows re-entry; And Verify with an empty Password shows a required-field message and stays on the screen.
- M2-F02-AC02 (src AC-OKTA-08; P1; TS-026..029): Given the correct password was entered, When the next screen loads, Then 'Verify it is you with a security method' offers 'Okta Verify: enter a code' and 'Okta Verify: get a push notification' each with a Select button; And the code option opens 'Enter the code from Okta Verify' with a Code field and Verify button; And the push option sends a push to the registered Okta Verify device and waits for approval; And attempting to reach the application without choosing a method leaves the user unsigned-in on the security method screen.
- M2-F02-AC03 (src AC-OKTA-09; P1; TS-030..033): Given the code option is chosen, When the user reads the Okta Verify app, Then it lists the SPGlobal account against the work email and shows a 6-digit code refreshing every 30 seconds; And the current code plus Verify succeeds and shows 'Signing in to SPGlobal'; And an invalid code, expired code, fewer than 6 digits or non-numeric characters each show an error, keep the user on the code entry screen and let them enter the next code; And the next rotated code after an expired one verifies successfully.
- M2-F02-AC04 (src AC-OKTA-10; P1; TS-034..036): Given the push option is chosen, When the user approves the push on the registered phone, Then verification completes with no code typed in the browser and shows 'Signing in to SPGlobal'; And denying the push fails verification and the user cannot reach Deal Calendar; And a user with no active Okta session entering a valid username, correct password and completing Okta Verify with a valid code or approved push is taken through 'Signing in to SPGlobal' and 'Completing sign-in...' to Deal Calendar with the avatar top right.

**Definition of Done.** Global DoD (PRD §5.0) plus: negative tests for bypass attempts; Okta test accounts and registered Okta Verify devices available in dev/QA (WBS Sprint 4 dependency).

#### M2-F03 — Stakeholder role cards & derived registrar

| Attribute | Value |
|---|---|
| Module | M2-MOD-02 Stakeholders |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M2 workbook › Acceptance Criteria / Test Scenarios › STK-01, STK-02, STK-03 (TS-037..TS-043); Discussions V2 (Stakeholder Page), V4 |
| Depends on | M1-F09, M1-F03, M2-F01 |
| Status | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) |

**Business objective.** Present the full set of deal stakeholder roles, with the Issuer prefilled from the Termsheet and the registrar derived from the Jurisdictional Profile, so every role that needs an on-chain wallet is captured.
**Description & scope.** In scope: deal header, Issuer card auto-fetch, EVM wallet banner and counter, seven role cards (six fixed roles plus a derived registrar), reason text per role, derived registrar card replacement on Register Type change. Out of scope: field validation (M2-F04), uniqueness and progression (M2-F05), Register Type options themselves (defined in Jurisdictional Profile, M1). Role names are not enumerated in the workbook; names follow D-032 (see BR-106). V2 request to remove the Euroclear and Common Safekeeper sections is treated as reflected in the workbook (D-033), but the workbook count of seven stands and no card is hidden: all seven cards show whatever the bond type. The V4 request to remove Central Registrar is not adopted: Central Registrar stays as in the workbooks (D-010). [Amended: product owner, spec-m2-f03]
**Sub-features.**
- M2-F03-SF01 Deal header and Issuer card – auto-fetched from Termsheet, disabled
- M2-F03-SF02 Wallet mode banner, counter and seven cards
- M2-F03-SF03 Derived registrar card – Central Registrar or Crypto Securities Registrar

**User stories.**
- M2-F03-US01: As a Deal User, I want the Issuer name and LEI fetched from the Termsheet, so that I do not re-enter them.
- M2-F03-US02: As a Deal User, I want one card per required role stating why it is required, so that I know what to capture.
- M2-F03-US03: As a Deal User, I want the registrar card to follow my Register Type choice, so that the stakeholder set matches the jurisdiction profile.

**Functional requirements.**
- FR-233 (SF01): When the user reaches the Stakeholders step, the deal header shows the issuer, governing law and today's date (YYYY-MM-DD) against Updated, as recorded on the Termsheet. [Amended: product owner, spec-m2-f03]
- FR-234 (SF01): The Issuer card holds Stakeholder Name and LEI auto-fetched from the Termsheet, both disabled with no validation error, and both remain present and disabled when the deal is reopened from Deal Calendar.
- FR-235 (SF02): The step shows the banner 'Wallet mode: EVM. Expected format: 0x + 40 hexadecimal characters.' and the counter 'Wallets captured: 0 / 7' on first load.
- FR-236 (SF02): Exactly seven cards are shown (six fixed roles plus the registrar derived from Register Type), each stating the reason the role is required (wording set during the build, not asserted) and carrying a 'Wallet mode: EVM' tag. [Amended: product owner, spec-m2-f03]
- FR-237 (SF02): Stakeholder Name, Stakeholder LEI and Wallet Address are marked mandatory with an asterisk on every card; all fields are empty (except the Issuer card) and Continue is disabled.
- FR-238 (SF03): The Register Type on the Jurisdictional Requirements Profile is reflected as the seventh card, Central Registrar or Crypto Securities Registrar, never both, with Name, LEI and Wallet Address.
- FR-239 (SF03): Changing Register Type replaces the card with the other registrar as an empty card and the card count stays seven. [Amended: product owner, spec-m2-f03]
- FR-240 (SF03): The derived registrar card is mandatory: while incomplete the counter reads 'Wallets captured: 6 / 7', Continue is disabled and the blocking reason 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed.

**Business rules.**
- BR-106: The stakeholder set is always seven roles: six fixed roles plus one derived registrar. Role names (D-032, as shown in the UI deck and 05_AC): Issuer; Lead Manager / Joint Bookrunner; Bill & Deliver Agent; Listing Agent; Common Safekeeper; Tokenisation Registrar (the derived registrar card); Platform Operator. All seven cards show whatever the bond type; the conditional qualifiers (listed bonds, NGN only, DLT issuances) do not hide a card. The workbook counts seven cards without naming them; the workbook count stands. [Amended: product owner, spec-m2-f03]
- BR-107: The Issuer card values come from the Termsheet and are not editable on this step.
- BR-108: Exactly one registrar card is shown; Register Type options are owned by the Jurisdictional Profile (M1); Central Registrar is retained as in the final workbooks (D-010).

**Inputs / outputs.** In: Termsheet issuer name/LEI/governing law, Register Type. Out: seven stakeholder cards with counter.
**Validations.** See M2-F04 and M2-F05.
**Error handling & edge cases.** The 6 / 7 counter assumes the other six roles are complete (TS-043); TS-040 has 8 examples although there are seven roles (workbook anomaly recorded as written; D-007).
**UI/UX expectations.** Banner, counter, tag and asterisk strings as quoted; each card shows its reason text.
**Data.** Per stakeholder: Name, LEI, Wallet Address; role; derived-registrar type.
**Security & permissions.** Single POV user (BR-100); wallet addresses are public identifiers; synthetic data only (S-01).
**Acceptance criteria.**
- M2-F03-AC01 (src AC-STK-01; P1; TS-037..038): Given issuer name, issuer LEI and governing law recorded on the Termsheet, When the user reaches the Stakeholders step, Then the deal header shows that issuer, governing law and today's date (YYYY-MM-DD) against Updated; And the Issuer card holds Stakeholder Name and LEI auto-fetched from the Termsheet, both disabled with no validation error; And both are still present and disabled when the deal is reopened from Deal Calendar. [Amended: product owner, spec-m2-f03]
- M2-F03-AC02 (src AC-STK-02; P1; TS-039..040): Given the user opens the Stakeholders step, When it loads, Then the banner reads 'Wallet mode: EVM. Expected format: 0x + 40 hexadecimal characters.' and the counter reads 'Wallets captured: 0 / 7'; And exactly seven cards are shown (six fixed roles plus the registrar derived from Register Type), each stating the reason the role is required (wording not asserted) and carrying a 'Wallet mode: EVM' tag; And Stakeholder Name, Stakeholder LEI and Wallet Address are marked mandatory with an asterisk; And all fields are empty and Continue is disabled. [Amended: product owner, spec-m2-f03]
- M2-F03-AC03 (src AC-STK-03; P1; TS-041..043): Given a Register Type on the Jurisdictional Requirements Profile, When the Stakeholders step is shown, Then it appears as the seventh card (Central Registrar or Crypto Securities Registrar, never both) with Name, LEI and Wallet Address; And changing Register Type replaces the card with the other registrar as an empty card and the count stays seven; And while the derived registrar card is incomplete the counter reads 'Wallets captured: 6 / 7', Continue is disabled and the blocking reason 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed. [Amended: product owner, spec-m2-f03]

**Definition of Done.** Global DoD (PRD §5.0) plus: role names applied per D-032.

#### M2-F04 — Stakeholder field validation

| Attribute | Value |
|---|---|
| Module | M2-MOD-02 Stakeholders |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M2 workbook › Acceptance Criteria / Test Scenarios › STK-04, STK-05, STK-06 (TS-044..TS-053) |
| Depends on | M2-F03 |
| Status | Baselined – finalized workbook |

**Business objective.** Guarantee that every stakeholder Name, LEI and Wallet Address is present and well formed before it can be used on chain.
**Description & scope.** In scope: required-field errors, whitespace handling, LEI format and normalisation, EVM wallet format, whitespace stripping, Copy action. Out of scope: cross-card uniqueness (M2-F05), ISO 17442 checksum and EIP-55 checksum (not in workbook; candidate enhancement, not baselined; D-025).
**Sub-features.**
- M2-F04-SF01 Required-field validation – Name, LEI, Wallet Address
- M2-F04-SF02 LEI format validation and normalisation
- M2-F04-SF03 EVM wallet format validation, whitespace stripping and Copy action

**User stories.**
- M2-F04-US01: As a Deal User, I want clear errors on each empty or malformed field, so that I can fix them quickly.
- M2-F04-US02: As a Deal User, I want pasted values cleaned of stray whitespace, so that copy-paste mistakes do not fail validation.

**Functional requirements.**
- FR-241 (SF01): Each of the seven cards raises 'Required field' for an empty Name and an empty LEI, and 'Wallet address is required for DLT issuances.' for an empty Wallet Address.
- FR-242 (SF01): Entering a value clears only that field's error.
- FR-243 (SF01): A whitespace-only value is treated as missing, the error stays and Continue is disabled; leading and trailing whitespace on a non-empty Name is trimmed before storing. [Amended: product owner, spec-m2-f04]
- FR-244 (SF02): An LEI is accepted only if it is 20 characters made of 18 alphanumeric characters followed by 2 digits.
- FR-245 (SF02): A wrong length, non-numeric trailing characters, a hyphen, space or special character, or placeholder text is marked invalid with '20-char LEI: 18 alphanumeric + 2 digits' and Continue is disabled.
- FR-246 (SF02): Surrounding whitespace is trimmed and lower case is normalised to upper case when the user leaves the field, immediately and with no pending status, before validation and storage. [Amended: product owner, spec-m2-f04]
- FR-247 (SF03): A wallet is accepted only if it is 0x followed by 40 hexadecimal characters in lower, upper or mixed case; each accepted address increments the counter.
- FR-248 (SF03): A wallet that is shorter or longer than 40 characters after the prefix, has a missing prefix, a capital X, a non-hex character, is the prefix alone, or is the zero address is invalid with 'Wallet address must be an EVM address (0x + 40 hex chars).', the counter is unchanged and Continue is disabled.
- FR-249 (SF03): Whitespace pasted into the wallet field is stripped before validation and storage.
- FR-250 (SF03): The Copy action reports either that the wallet address was copied or that there is no wallet address to copy (message wording not asserted; the product owner will supply it later; D-024). [Amended: product owner, spec-m2-f04]

**Business rules.**
- BR-109: LEI rule is "20 chars = 18 alphanumeric + 2 digits"; it is not an ISO 17442 checksum rule and "placeholder text" is not further defined in the workbook.
- BR-110: EVM wallet rule is 0x + 40 hex; the zero address is rejected; EIP-55 checksum is not mentioned although mixed case is accepted (checksum validation is Scope S-08 for allocation files, a candidate enhancement not baselined in M2; D-025).

**Inputs / outputs.** In: Name, LEI, Wallet Address per card. Out: validity state, counter value, error messages.
**Validations.** 'Required field'; 'Wallet address is required for DLT issuances.'; '20-char LEI: 18 alphanumeric + 2 digits'; 'Wallet address must be an EVM address (0x + 40 hex chars).'
**Error handling & edge cases.** Outline coverage: untouched role cards (7 examples, TS-044), LEI breaking format (8 examples, TS-048), wallet breaking format (8 examples, TS-051).
**UI/UX expectations.** Errors shown against the offending field only; Continue disabled while any error stands.
**Security & permissions.** Server-side validation is the control; Angular validators are a convenience (Scope §3.3).
**Acceptance criteria.**
- M2-F04-AC01 (src AC-STK-04; P1; TS-044..046): Given the Stakeholders step, When a role card is untouched, Then each of the seven cards raises 'Required field' for empty Name and empty LEI and 'Wallet address is required for DLT issuances.' for empty Wallet Address; And entering a value clears only that field's error; And whitespace-only input is treated as missing, the error stays and Continue is disabled; And leading and trailing whitespace on a non-empty Name is trimmed before storing. [Amended: product owner, spec-m2-f04]
- M2-F04-AC02 (src AC-STK-05; P1; TS-047..049): Given an LEI is entered, When it is validated, Then it is accepted only if 20 characters made of 18 alphanumeric + 2 digits; And a wrong length, non-numeric trailing characters, hyphen/space/special character or placeholder text is marked invalid with '20-char LEI: 18 alphanumeric + 2 digits' and Continue is disabled; And surrounding whitespace is trimmed and lower case normalised to upper case when the user leaves the field (no pending status), before validation and storage. [Amended: product owner, spec-m2-f04]
- M2-F04-AC03 (src AC-STK-06; P1; TS-050..053): Given a wallet address is entered, When it is validated, Then it is accepted only if 0x + 40 hex characters (lower, upper or mixed case) and each accepted address increments the counter; And shorter/longer than 40 after the prefix, missing prefix, capital X, non-hex character, prefix alone or zero address is invalid with 'Wallet address must be an EVM address (0x + 40 hex chars).', the counter unchanged and Continue disabled; And pasted whitespace is stripped before validation and storage; And the Copy action reports either that the wallet address was copied or that there is no wallet address to copy.

**Definition of Done.** Global DoD (PRD §5.0) plus: server-side validation with negative tests for every Outline example.

#### M2-F05 — Uniqueness, wallet counter & step progression

| Attribute | Value |
|---|---|
| Module | M2-MOD-02 Stakeholders |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M2 workbook › Acceptance Criteria / Test Scenarios › STK-07..STK-12 (TS-054..TS-070) |
| Depends on | M2-F03, M2-F04 |
| Status | Baselined – finalized workbook |

**Business objective.** Ensure the seven stakeholders are distinct parties with distinct wallets and that the step only completes when the whole set is valid.
**Description & scope.** In scope: Name, LEI and Wallet uniqueness across seven roles, wallet counter behaviour, Continue gating with blocking reason, advancing to Transfer Controls, retention of values on return. Out of scope: field format rules (M2-F04), copy from previous draft (WBS Sprint 4 mentions it; no workbook AC; not baselined in M2; D-025).
**Sub-features.**
- M2-F05-SF01 Name, LEI and Wallet uniqueness across all roles
- M2-F05-SF02 Wallets-captured counter
- M2-F05-SF03 Continue gating and blocking reason
- M2-F05-SF04 Step completion and value retention

**User stories.**
- M2-F05-US01: As a Deal User, I want duplicate names, LEIs or wallets flagged on the card I edit, so that each stakeholder is distinct.
- M2-F05-US02: As a Deal User, I want the counter to show only valid unique wallets, so that I can see my progress.
- M2-F05-US03: As a Deal User, I want Continue enabled only when the whole set is valid, so that I cannot proceed with incomplete stakeholders.

**Functional requirements.**
- FR-251 (SF01): Stakeholder Name is unique across all seven roles, ignoring case and surrounding whitespace only (spaces inside a name make names different); a duplicate is marked invalid on the edited card with 'Stakeholder name must be unique across all stakeholders.', the original card remains untouched and error-free, and Continue is disabled. [Amended: product owner, spec-m2-f05]
- FR-252 (SF01): Stakeholder LEI is unique across all seven roles including the derived registrar card, case-insensitive; a duplicate shows 'Stakeholder LEI must be unique across all stakeholders.', the original card remains untouched and Continue is disabled.
- FR-253 (SF01): Wallet Address is unique across the seven roles, case-insensitive, after whitespace is stripped; a duplicate shows 'Wallet address must be unique across all stakeholders.', with no counter increment and Continue disabled.
- FR-254 (SF01): A malformed wallet raises the EVM format error, not the uniqueness error; correcting a duplicate clears its error and retains the value (and increments the counter for wallets).
- FR-255 (SF02): The counter tracks only unique, format-valid wallets out of seven; a malformed or already-used address is not counted and each raises its own error.
- FR-256 (SF02): Correcting a malformed wallet increments the counter; clearing a captured address decrements it and raises 'Wallet address is required for DLT issuances.'; distinct valid addresses on all seven roles read 'Wallets captured: 7 / 7'.
- FR-257 (SF03): Continue stays disabled, the step is not marked Complete and 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed while any role is missing Name, LEI or Wallet, breaks the LEI or EVM format rule, or duplicates another role's name, LEI or wallet.
- FR-258 (SF04): A complete, valid, unique set of seven enables Continue, advances to Transfer Controls and marks the Stakeholders step 'Complete', for either registrar type.
- FR-259 (SF04): Reselecting Stakeholders in the workflow rail redisplays every captured value including the derived registrar card, the counter 'Wallets captured: 7 / 7', no uniqueness error and Continue enabled. Editing a Complete step into an invalid or duplicate value takes it back to incomplete with Continue disabled. [Amended: product owner, spec-m2-f05]

**Business rules.**
- BR-111: Name uniqueness ignores case and surrounding whitespace only across all seven roles; spaces inside a name make names different. [Amended: product owner, spec-m2-f05]
- BR-112: LEI uniqueness is case-insensitive across all seven roles including the derived registrar.
- BR-113: Wallet uniqueness is case-insensitive after whitespace stripping; a duplicate error applies only to a format-valid wallet.
- BR-114: The Stakeholders step is Complete only when all seven roles are complete, valid and unique.

**Inputs / outputs.** In: seven Name/LEI/Wallet triples. Out: counter, error states, Complete status, hand-off to Transfer Controls.
**Validations.** 'Stakeholder name must be unique across all stakeholders.'; 'Stakeholder LEI must be unique across all stakeholders.'; 'Wallet address must be unique across all stakeholders.'; 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles'; 'Wallets captured: 7 / 7'.
**Error handling & edge cases.** Duplicate on second card leaves original untouched (TS-054, 5 examples); blocking while a single value is missing, malformed or duplicated (TS-068, 7 examples).
**UI/UX expectations.** Counter and blocking reason beside Continue.
**Security & permissions.** Server-side enforcement across all seven roles: a save with a duplicate is rejected with the same message and nothing is stored; any other failure shows the response's error message in a toaster; acting user recorded on write. [Amended: product owner, spec-m2-f05]
**Acceptance criteria.**
- M2-F05-AC01 (src AC-STK-07; P1; TS-054..056): Given seven roles, When a Stakeholder Name duplicates another (ignoring case and surrounding whitespace only), Then the edited card is marked invalid with 'Stakeholder name must be unique across all stakeholders.', the original card is untouched and error-free, and Continue is disabled; And correcting it clears the error and retains the value; And distinct names on all seven are accepted. [Amended: product owner, spec-m2-f05]
- M2-F05-AC02 (src AC-STK-08; P1; TS-057..059): Given seven roles, When an LEI duplicates another including the derived registrar card (case-insensitive), Then 'Stakeholder LEI must be unique across all stakeholders.' is shown, the original is untouched and Continue is disabled; And correcting clears the error; And distinct format-valid LEIs are accepted.
- M2-F05-AC03 (src AC-STK-09; P1; TS-060..063): Given seven roles, When a wallet duplicates another (case-insensitive, after whitespace stripped), Then 'Wallet address must be unique across all stakeholders.' is shown, the counter does not increment and Continue is disabled; And a malformed value raises the EVM format error, not uniqueness; And correcting a duplicate clears the error and increments the counter; And a distinct valid address on every role shows 'Wallets captured: 7 / 7'.
- M2-F05-AC04 (src AC-STK-10; P1; TS-064..066): Given the wallet counter, When wallets are entered, Then it counts only unique, format-valid wallets out of seven; a malformed or already-used address is not counted and each raises its own error; And correcting a malformed address increments the counter; And clearing a captured address decrements the counter and raises 'Wallet address is required for DLT issuances.'
- M2-F05-AC05 (src AC-STK-11; P1; TS-067..068): Given the Stakeholders step, When any role is missing Name/LEI/Wallet, breaks the LEI or EVM format rule, or duplicates another role's name, LEI or wallet, Then Continue stays disabled, the step is not marked Complete and 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed.
- M2-F05-AC06 (src AC-STK-12; P1; TS-069..070): Given a complete, valid, unique set of seven, When the user continues, Then Continue is enabled, the app advances to Transfer Controls and marks the Stakeholders step 'Complete' for either registrar type; And reselecting Stakeholders in the workflow rail redisplays every captured value including the derived registrar card, the counter 'Wallets captured: 7 / 7', no uniqueness error and Continue enabled; And editing a Complete step into an invalid or duplicate value takes it back to incomplete with Continue disabled. [Amended: product owner, spec-m2-f05]

**Definition of Done.** Global DoD (PRD §5.0) plus: uniqueness verified server-side across all seven roles.

#### M2-F06 — Eligibility policy & lock-up controls

| Attribute | Value |
|---|---|
| Module | M2-MOD-03 Transfer Controls |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M2 workbook › Acceptance Criteria / Test Scenarios › TRC-01..TRC-04 (TS-071..TS-076); Discussions V2, V3 (Transfer Control Page) |
| Depends on | M2-F05 |
| Status | Baselined – finalized workbook |

**Business objective.** Present fixed, non-editable eligibility and lock-up settings that reflect an atomic Delivery-versus-Payment transaction.
**Description & scope.** In scope: Transfer Controls deal header, Eligibility Policy fixed to Professional Only, Lock-up Days fixed to 0, trade date equals settlement date, explanatory tooltip. Out of scope: notes and compliance switches (M2-F07); Transfer Model field and KYC/AML check boxes (removed per Discussions V2; stored KYC/AML flags are out of scope, D-026). Pending change request (V3, Lock-up default 0): already reflected in the workbook (D-033).
**Sub-features.**
- M2-F06-SF01 Deal header carried from Termsheet
- M2-F06-SF02 Eligibility Policy fixed value
- M2-F06-SF03 Lock-up Days fixed value, trade date equals settlement date and tooltip

**User stories.**
- M2-F06-US01: As a Deal User, I want the deal header carried over, so that I know which deal I am configuring.
- M2-F06-US02: As a Deal User, I want Eligibility Policy and Lock-up Days shown as fixed values, so that I cannot set a policy the atomic settlement does not support.

**Functional requirements.**
- FR-260 (SF01): When the user reaches Transfer Controls by continuing or by reopening a saved deal from Deal Calendar and opening the step, the deal header shows issuer, governing law and today's date (YYYY-MM-DD) against Updated, as recorded on the Termsheet. [Amended: product owner, spec-m2-f06]
- FR-261 (SF02): Eligibility Policy is pre-selected with the only value Professional Only and is disabled; an attempt to change or clear it leaves it Professional Only and raises no validation error; the server rejects any other value. [Amended: product owner, spec-m2-f06]
- FR-262 (SF03): Lock-up Days displays default 0 and is disabled; a read-only Settlement date equal to the Termsheet Trade Date is shown beside it; no validation error appears on Lock-up Days; the server rejects any non-zero Lock-up Days and the fixed values are stored with the deal when the user first continues into the step. [Amended: product owner, spec-m2-f06]
- FR-263 (SF03): A whole number, a cleared value or letters entered into Lock-up Days are each refused; the field stays 0, no validation error is raised and Continue stays enabled.
- FR-264 (SF03): An info tooltip icon beside Lock-up Days shows 'As this is an atomic transaction, lock-up days are locked to the default of 0.' on hover or keyboard focus and hides it when the pointer or the focus leaves. [Amended: product owner, spec-m2-f06]

**Business rules.**
- BR-115: Eligibility Policy has a single value, Professional Only, and cannot be edited.
- BR-116: Lock-up Days is fixed at 0 because the deal settles as an atomic transaction; trade date equals settlement date. Lock-up is configuration only; no on-chain enforcement (D-026).

**Inputs / outputs.** In: Termsheet header values. Out: fixed Eligibility Policy and Lock-up Days values stored as configuration.
**Validations.** None raised; fields are refused on edit.
**Error handling & edge cases.** "Updated" shows today's date (YYYY-MM-DD) even on reopen (TS-072; workbook observation). If saving or loading the step fails, the user stays on the step and the error message from the response is shown in a toaster. [Amended: product owner, spec-m2-f06]
**UI/UX expectations.** Tooltip text as quoted.
**Data.** Eligibility Policy = Professional Only; Lock-up Days = 0.
**Security & permissions.** Values are not user-editable; server must reject tampered values.
**Acceptance criteria.**
- M2-F06-AC01 (src AC-TRC-01; P1; TS-071..072): Given issuer name and governing law recorded on the Termsheet, When the user reaches Transfer Controls by continuing or by reopening a saved deal from Deal Calendar and opening the step, Then the deal header shows issuer, governing law and today's date (YYYY-MM-DD) against Updated. [Amended: product owner, spec-m2-f06]
- M2-F06-AC02 (src AC-TRC-02; P1; TS-073): Given the Transfer Controls step, When it loads, Then Eligibility Policy is pre-selected with only the value Professional Only and disabled; And an attempt to change or clear it leaves it Professional Only with no validation error.
- M2-F06-AC03 (src AC-TRC-03; P1; TS-074): Given the deal settles as an atomic transaction, When the step loads, Then Lock-up Days displays default 0 and disabled; And a read-only Settlement date equal to the Termsheet Trade Date is shown beside it; And no validation error appears on Lock-up Days; And the fixed values are stored when the user first continues into the step. [Amended: product owner, spec-m2-f06]
- M2-F06-AC04 (src AC-TRC-04; P1; TS-075..076): Given Lock-up Days is pre-filled 0 and disabled, When a whole number, a cleared value or letters are attempted, Then each is refused, the field stays 0, no validation error is raised and Continue stays enabled; And the info tooltip icon beside the field shows 'As this is an atomic transaction, lock-up days are locked to the default of 0.' on hover or keyboard focus and hides it when the pointer or the focus leaves. [Amended: product owner, spec-m2-f06]

**Definition of Done.** Global DoD (PRD §5.0) plus: server rejects non-default Eligibility Policy and Lock-up Days values.

#### M2-F07 — Transfer notes, compliance controls & step completion

| Attribute | Value |
|---|---|
| Module | M2-MOD-03 Transfer Controls |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M2 workbook › Acceptance Criteria / Test Scenarios › TRC-05..TRC-07 (TS-077..TS-083); WBS Sprint 4 note |
| Depends on | M2-F06 |
| Status | Baselined – finalized workbook |

**Business objective.** Capture transfer notes and compliance enforcement switches as configuration and complete the Transfer Controls step.
**Description & scope.** In scope: Transfer Notes (max 128 characters), three independent compliance controls (switches default Off), optional note, step completion, persistence, read-only after sign-off. Out of scope: on-chain enforcement of freeze, forced transfer and lock-up (out of scope; stored as configuration only; D-026, D-028), KYC/AML (out of scope, D-026), the sign-off transition itself (later step), Review step content. [Amended: product owner, spec-m2-f07]
**Sub-features.**
- M2-F07-SF01 Transfer Notes with 128-character limit
- M2-F07-SF02 Compliance enforcement controls – Wallet Registration Required, Freeze Wallet Capability, Forced Transfer Capability
- M2-F07-SF03 Step completion, persistence and post-sign-off lock

**User stories.**
- M2-F07-US01: As a Deal User, I want to add a short transfer note, so that transfer context is recorded with the deal.
- M2-F07-US02: As a Deal User, I want to switch each compliance control on or off, so that the deal configuration reflects the required enforcement.
- M2-F07-US03: As a Deal User, I want saved controls to survive navigation and appear on Review, so that nothing is lost.

**Functional requirements.**
- FR-265 (SF01): Transfer Notes is optional and accepts 0, 1, 127 or 128 characters, the counter shows the length out of 128 and no error is raised. [Amended: product owner, spec-m2-f07]
- FR-266 (SF01): A typed 129th character and a pasted 500-character note are capped at 128, the counter shows '128 / 128' and the message 'Transfer notes cannot exceed 128 characters.' is shown.
- FR-267 (SF01): A saved note is redisplayed after reload exactly as typed, as plain text, with no script run and no popup.
- FR-268 (SF02): Three compliance enforcement controls, Wallet Registration Required, Freeze Wallet Capability and Forced Transfer Capability, each start Off, switch on and off independently and are shown in the state selected with no validation error. [Amended: product owner, spec-m2-f07]
- FR-269 (SF03): A transfer note (optional), the compliance controls and the locked Lock-up Days of 0 complete the step, move to the next step in the workflow rail, mark the step 'Complete' and raise no validation error; completing the step writes the step-completion audit record of M1-F12 and no other audit record is written when the transfer controls are saved. [Amended: product owner, spec-m2-f07]
- FR-270 (SF03): Captured values survive navigating away, returning and reloading (Lock-up still 0 and disabled, counter restored). [Amended: product owner, spec-m2-f07]
- FR-271 (SF03): Once the deal is signed off, every field and control is read-only with the message 'This step is locked after the deal is signed off.' [Amended: product owner, spec-m2-f07]

**Business rules.**
- BR-117: Transfer Notes are limited to 128 characters and stored and displayed as plain text; never executed.
- BR-118: Freeze Wallet Capability and Forced Transfer Capability switches are stored as configuration; there is no on-chain enforcement (configuration only; D-026, D-028). KYC Required and AML Required controls are not in the finalized workbook (removed per Discussions V2).
- BR-119: The Transfer Controls step is read-only after sign-off.

**Inputs / outputs.** In: note text, three switch states. Out: stored configuration, step Complete status.
**Validations.** 'Transfer notes cannot exceed 128 characters.'
**Error handling & edge cases.** Note at 128 characters accepted (TS-077, 4 examples); paste of 500 characters capped (TS-078); script-like text stored as plain text (TS-079, 3 examples).
**UI/UX expectations.** Character counter 'n / 128'; locked-state message as quoted.
**Data.** Transfer Notes text; three Boolean controls; step status.
**Security & permissions.** Output encoding to prevent script execution; server-side length enforcement; configuration audited by the step-completion record only (no extra audit record on save). [Amended: product owner, spec-m2-f07]
**Acceptance criteria.**
- M2-F07-AC01 (src AC-TRC-05; P2; TS-077..079): Given the Transfer Notes field, When 0, 1, 127 or 128 characters are entered, Then the counter shows length out of 128 with no error; And a typed 129th character or a pasted 500-character note is capped at 128, the counter reads '128 / 128' and 'Transfer notes cannot exceed 128 characters.' is shown; And a saved note is redisplayed after reload exactly as typed, as plain text, with no script run and no popup.
- M2-F07-AC02 (src AC-TRC-06; P1; TS-080): Given the compliance enforcement controls, When the user toggles Wallet Registration Required, Freeze Wallet Capability and Forced Transfer Capability, Then each starts Off, switches on and off independently and is shown in the state selected with no validation error. [Amended: product owner, spec-m2-f07]
- M2-F07-AC03 (src AC-TRC-07; P1; TS-081..083): Given a transfer note (optional), compliance controls and locked Lock-up Days 0, When the user continues, Then the step completes, moves to the next step in the workflow rail, is marked 'Complete', writes the step-completion audit record and shows no validation error; And captured values survive navigating away, returning and reloading (Lock-up still 0 and disabled, counter restored); And once the deal is signed off every field and control is read-only with the message 'This step is locked after the deal is signed off.' [Amended: product owner, spec-m2-f07]

**Definition of Done.** Global DoD (PRD §5.0) plus: XSS negative test on Transfer Notes; configuration persisted and audited by the step-completion record. [Amended: product owner, spec-m2-f07]

#### M2-F08 — Allocation record & system-generated fields

| Attribute | Value |
|---|---|
| Module | M2-MOD-04 Allocation & Issuance Preparation |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M2 workbook › Acceptance Criteria / Test Scenarios › ALLOC-01..ALLOC-06 (TS-084..TS-089); Discussions V2 (Allocation Page) |
| Depends on | M1-F03, M2-F07 |
| Status | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) |

**Business objective.** Open the Allocation & Issuance Preparation step with a system-generated, tamper-resistant allocation record and an action bar for the step.
**Description & scope.** In scope: page title/description, four sections, action bar, system-generated identifiers, Allocation Version, Allocation Source, Allocation Date & Time, Pricing/Trade/Settlement dates. Out of scope: rows, validation and reconciliation (M2-F09), file upload and drafts (M2-F10). Pending change requests (V2 "Pending", reflected in workbook, confirmed as reflected, D-033): Allocation Version default 1; Allocation ID auto-generated; Allocation Source IssueBook non-editable; Pricing date same as Trade date; remove Blocking Issues card, Warning card and Settlement Venue option. The workbook does not specify a value for Allocation Version; it is system-generated and incremental from 1 (product owner; D-007). Its later increments on a new allocation file version belong to M2-F10. [Amended: product owner, spec-m2-f08]
**Sub-features.**
- M2-F08-SF01 Page frame – title, description, four sections, action bar (Back, Load Test Data, Continue) [Amended: product owner, spec-m2-f08]
- M2-F08-SF02 System identifiers – Deal ID, Tranche ID, Correlation ID, Allocation ID
- M2-F08-SF03 Allocation Version and Allocation Source
- M2-F08-SF04 Allocation Date & Time and Pricing/Trade/Settlement dates

**User stories.**
- M2-F08-US01: As a Deal User, I want system-generated record fields I cannot edit, so that allocation identity and provenance are reliable.
- M2-F08-US02: As a Deal User, I want dates auto-populated, so that I do not mis-enter them.

**Functional requirements.**
- FR-272 (SF01): The step opens with title 'Allocation & Issuance Preparation', description 'Capture final issuance inputs and investor allocations for review and downstream readiness checks.', four sections (Allocation record, Issuance inputs, Reconciliation, Allocation File Upload) and an action bar with Back, Load Test Data and Continue; Back returns to Transfer Controls with its values kept. Load Test Data is shown only in non-production environments, makes one API call that fills the editable Issuance inputs and allocation rows with synthetic demo data from the server (editable afterwards, system-generated record fields untouched), and the server rejects the call in production. [Amended: product owner, spec-m2-f08]
- FR-273 (SF02): Deal ID, Tranche ID, Correlation ID and Allocation ID are system-generated in an incremental format, non-empty under Allocation record and disabled; change attempts are refused and the value is unchanged; the record is created the first time the user continues from Transfer Controls into the step and is kept, so reopening shows the same values. [Amended: product owner, spec-m2-f08]
- FR-274 (SF03): Allocation Version is system-generated and incremental, starting at 1, non-empty, disabled and refuses edits; no validation message is ever shown against it. [Amended: product owner, spec-m2-f08]
- FR-275 (SF03): Allocation Source is auto-generated as IssueBook (the only source in scope for this release), non-empty, disabled and refuses edits.
- FR-276 (SF04): Allocation Date & Time holds a system-generated ISO 8601 timestamp in UTC shown as YYYY-MM-DDThh:mm matching the system date and time of record creation within a 60 second tolerance, disabled, with no back- or forward-dating. [Amended: product owner, spec-m2-f08]
- FR-277 (SF04): Pricing Date and Trade Date equal the Termsheet Trade Date and Settlement Date equals the Termsheet Settlement Date, in format YYYY-MM-DD, disabled; change is refused; they do not use today's date. [Amended: product owner, spec-m2-f08]

**Business rules.**
- BR-120: System-generated allocation record fields are never user-editable; the server rejects tampered values.
- BR-121: IssueBook is the only Allocation Source in this release; no other allocation sources are offered (D-024).

**Inputs / outputs.** In: none (system-generated). Out: allocation record fields carried to Review with Deal ID, Tranche ID, Correlation ID unchanged.
**Validations.** None shown against system-generated fields.
**Error handling & edge cases.** Correlation Id follows the workbook (D-011); Allocation Version is incremental from 1 (product owner answer; D-007). If Load Test Data fails, the user stays on the step and the response's error message is shown in a toaster. [Amended: product owner, spec-m2-f08]
**UI/UX expectations.** Strings as quoted; disabled fields.
**Data.** Allocation record: dealId, trancheId, correlationId, allocationId, allocationVersion, allocationSource, allocationDateTime, pricingDate, tradeDate, settlementDate.
**Security & permissions.** Server-side generation and rejection of client-supplied values.
**Acceptance criteria.**
- M2-F08-AC01 (src AC-ALLOC-01; P1; TS-084): Given the user opens the step, When it loads, Then it shows title 'Allocation & Issuance Preparation', description 'Capture final issuance inputs and investor allocations for review and downstream readiness checks.', four sections (Allocation record, Issuance inputs, Reconciliation, Allocation File Upload) and an action bar with Back, Load Test Data and Continue. [Amended: product owner, spec-m2-f08]
- M2-F08-AC02 (src AC-ALLOC-02; P1; TS-085): Given record creation, When the Allocation record section is shown, Then Deal ID, Tranche ID, Correlation ID and Allocation ID are system-generated in an incremental format, non-empty and disabled; And change attempts are refused with the value unchanged; And the record is created on the first continue from Transfer Controls into the step and kept. [Amended: product owner, spec-m2-f08]
- M2-F08-AC03 (src AC-ALLOC-03; P2; TS-086): Given the Allocation record, When Allocation Version is shown, Then it is system-generated and incremental, starting at 1, non-empty, disabled and refuses edits; And no validation message is ever shown against it. [Amended: product owner, spec-m2-f08]
- M2-F08-AC04 (src AC-ALLOC-04; P2; TS-087): Given the Allocation record, When Allocation Source is shown, Then it is auto-generated as IssueBook (the only source in scope for this release), non-empty, disabled and refuses edits.
- M2-F08-AC05 (src AC-ALLOC-05; P2; TS-088): Given record creation, When Allocation Date & Time is shown, Then it holds a system-generated ISO 8601 UTC timestamp shown as YYYY-MM-DDThh:mm matching the system date and time of creation within a 60 second tolerance, disabled, with no back- or forward-dating. [Amended: product owner, spec-m2-f08]
- M2-F08-AC06 (src AC-ALLOC-06; P1; TS-089): Given the Allocation record, When the dates are shown, Then Pricing Date and Trade Date equal the Termsheet Trade Date and Settlement Date equals the Termsheet Settlement Date, in format YYYY-MM-DD, disabled, and change is refused. [Amended: product owner, spec-m2-f08]

**Definition of Done.** Global DoD (PRD §5.0) plus: Allocation Version incremental from 1 verified (D-007). [Amended: product owner, spec-m2-f08]

#### M2-F09 — Allocation rows, validation & reconciliation

| Attribute | Value |
|---|---|
| Module | M2-MOD-04 Allocation & Issuance Preparation |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M2 workbook › Acceptance Criteria / Test Scenarios › ALLOC-07, 08, 09, 10, 12 (TS-090..TS-093, TS-095); Scope D-11, S-08 |
| Depends on | M2-F08 |
| Status | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) |

**Business objective.** Capture investor allocations row by row, validate them and reconcile the total to the final issuance amount before the user can proceed.
**Description & scope.** In scope: Final Issuance Amount input, reconciliation MATCH/MISMATCH with signed difference, add/remove rows, empty state, row validation, Continue gating with reason (the PRD's Next is Continue; action bar is Back, Load Test Data and Continue, M2-F08). Out of scope: file upload (M2-F10). Final Issuance Amount is required, greater than 0, shown with the Termsheet currency beside it and empty until filled; Allocation Amount is a number greater than 0 and decimals are allowed (product owner answers; D-007). Formats of Investor ID beyond required are not specified in the final workbook (D-007). Server-side checks in Scope D-11 and S-08 (whole units, checksummed wallets, row-level errors, formula injection) exceed the workbook and are candidate enhancements (D-025); not added to ACs. [Amended: product owner, spec-m2-f09]
**Sub-features.**
- M2-F09-SF01 Reconciliation – total vs Final Issuance Amount
- M2-F09-SF02 Allocation rows – add, remove, empty state
- M2-F09-SF03 Row validation messages
- M2-F09-SF04 Continue gating with stated reason [Amended: product owner, spec-m2-f09]

**User stories.**
- M2-F09-US01: As a Deal User, I want to see whether my allocations match the final issuance amount, so that I can fix differences.
- M2-F09-US02: As a Deal User, I want per-row errors and a clear reason why Next is blocked, so that I can correct rows.

**Functional requirements.**
- FR-278 (SF01): The Issuance inputs section holds the Final Issuance Amount: required, greater than 0, with the Termsheet currency shown beside it, and empty until filled. When the sum of the Allocation Amount column equals Final Issuance Amount, Reconciliation reports the allocation total and the final issuance target as the same figure with a MATCH badge and no difference text. [Amended: product owner, spec-m2-f09]
- FR-279 (SF01): When the allocated total diverges from Final Issuance Amount, Reconciliation shows a MISMATCH badge and a signed difference equal to allocation total minus issuance target (over-allocation positive, under-allocation negative).
- FR-280 (SF02): The rows table is empty on load with the message 'No allocation rows. Add a row, or use Load Test Data to load test allocation data.' where Load Test Data is shown (non-production), and 'No allocation rows. Add a row.' in production. [Amended: product owner, spec-m2-f09]
- FR-281 (SF02): + Add Allocation Row appends one row with all editable columns empty and removes the empty message; per-row Remove deletes the row and the last removal returns to the empty-state message, not an empty grid.
- FR-282 (SF03): Row validation shows 'Required field' for an empty Investor ID, Investor Name, Allocation Amount or Investor Wallet Address.
- FR-283 (SF03): Row validation shows 'Numeric amount' for a non-numeric Allocation Amount, 'Amount must be greater than 0' for an amount of 0 or less (decimals allowed), '0x + 40 hexadecimal characters' for a malformed or unprefixed Investor Wallet Address, and 'Invalid LEI format' for a malformed Investor LEI. [Amended: product owner, spec-m2-f09]
- FR-284 (SF03): Continue is disabled while any row error stands; Investor LEI is the only optional column (a format error is possible, never a required error). [Amended: product owner, spec-m2-f09]
- FR-285 (SF04): Continue is gated on row quality with the reason shown: a missing required value disables Continue with 'Complete required fields in every allocation row' beside it. [Amended: product owner, spec-m2-f09]
- FR-286 (SF04): A malformed wallet or an invalid amount disables Continue with 'Fix invalid allocation row values'; a MISMATCH disables Continue with 'Allocation total must equal the final issuance amount'; entering a valid value in the same column re-enables Continue and clears the reason. [Amended: product owner, spec-m2-f09]

**Business rules.**
- BR-122: Reconciliation difference = allocation total minus Final Issuance Amount (signed).
- BR-123: Investor LEI is the only optional allocation row column.
- BR-124: Continue is blocked until every row is complete and valid and the total equals the Final Issuance Amount, so a MISMATCH blocks Continue (product owner; the workbook did not state it; D-007); Scope D-11 and WBS require reconciliation before deployment (see M2-F13). [Amended: product owner, spec-m2-f09]

**Inputs / outputs.** In: Final Issuance Amount, rows (Investor ID, Investor Name, Allocation Amount, Investor Wallet Address, Investor LEI). Out: reconciliation result, row validation state.
**Validations.** 'Required field'; 'Numeric amount'; '0x + 40 hexadecimal characters'; 'Invalid LEI format'; 'Complete required fields in every allocation row'; 'Fix invalid allocation row values'; 'Amount must be greater than 0'; 'Allocation total must equal the final issuance amount'. [Amended: product owner, spec-m2-f09]
**Error handling & edge cases.** Errors on every editable column (TS-093, 8 examples); Continue blocked for 3 examples (TS-095). [Amended: product owner, spec-m2-f09]
**UI/UX expectations.** MATCH/MISMATCH badge, signed difference, empty-state message as quoted.
**Data.** Allocation rows persisted with the allocation record.
**Security & permissions.** Server-side validation; plain-text rendering of row values.
**Acceptance criteria.**
- M2-F09-AC01 (src AC-ALLOC-07; P1; TS-090): Given allocation rows, When the sum of the Allocation Amount column equals Final Issuance Amount, Then Reconciliation reports the allocation total and the final issuance target as the same figure with a MATCH badge and no difference text; And the Final Issuance Amount is required, greater than 0, shown with the Termsheet currency and empty until filled. [Amended: product owner, spec-m2-f09]
- M2-F09-AC02 (src AC-ALLOC-08; P1; TS-091): Given allocation rows, When the allocated total diverges from Final Issuance Amount, Then Reconciliation shows a MISMATCH badge and a signed difference equal to allocation total minus issuance target (over-allocation positive, under-allocation negative).
- M2-F09-AC03 (src AC-ALLOC-09; P1; TS-092): Given the rows table, When the step loads, Then it is empty with the message 'No allocation rows. Add a row, or use Load Test Data to load test allocation data.' (in production 'No allocation rows. Add a row.'); And + Add Allocation Row appends one row with all editable columns empty and removes the empty message; And per-row Remove deletes the row and the last removal returns to the empty-state message, not an empty grid. [Amended: product owner, spec-m2-f09]
- M2-F09-AC04 (src AC-ALLOC-10; P1; TS-093): Given allocation rows, When row values are invalid, Then 'Required field' appears for empty Investor ID, Investor Name, Allocation Amount and Investor Wallet Address; 'Numeric amount' for a non-numeric Allocation Amount; 'Amount must be greater than 0' for an amount of 0 or less (decimals allowed); '0x + 40 hexadecimal characters' for a malformed or unprefixed Investor Wallet Address; 'Invalid LEI format' for a malformed Investor LEI; And Continue is disabled while any error stands; And Investor LEI is the only optional column (format error, never required error). [Amended: product owner, spec-m2-f09]
- M2-F09-AC05 (src AC-ALLOC-12; P1; TS-095): Given allocation rows, When a required value is missing, Then Continue is disabled with 'Complete required fields in every allocation row' beside it; And when a wallet is malformed or an amount is invalid, Continue is disabled with 'Fix invalid allocation row values'; And on a MISMATCH Continue is disabled with 'Allocation total must equal the final issuance amount'; And a valid value in the same column re-enables Continue and clears the reason. [Amended: product owner, spec-m2-f09]

**Definition of Done.** Global DoD (PRD §5.0) plus: Final Issuance Amount rules (required, greater than 0, Termsheet currency) verified (D-007). [Amended: product owner, spec-m2-f09]

#### M2-F10 — Allocation file upload & draft persistence

| Attribute | Value |
|---|---|
| Module | M2-MOD-04 Allocation & Issuance Preparation |
| Type | New |
| Priority (MoSCoW) | Should |
| Source | M2 workbook › Acceptance Criteria / Test Scenarios › ALLOC-11, ALLOC-13 (TS-094, TS-096); WBS Sprint 5 |
| Depends on | M2-F08, M2-F09 |
| Status | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) |

**Business objective.** Let the user upload an allocation file that replaces the rows, and keep the allocation draft (saved automatically) without losing data. [Amended: product owner, spec-m2-f10]
**Description & scope.** In scope: Allocation File Upload control (CSV/XLSX), file-name display and toast, import mode as a disabled field reading 'Replace existing rows', whole-file rejection with an error list, versioning of each upload, automatic draft save in place of Save Draft, row and amount preservation across Back and Continue. Import mode: an upload replaces all existing investors; there is no append mode (D-027). Out of scope: toast wording and size limits, which are not specified (D-007). An upload extracts the data and replaces all rows (the workbook said rows untouched); the server does not store the file. The template is the first sheet of the file, or the CSV, with a header row of Investor ID, Investor Name, Allocation Amount, Investor Wallet Address and Investor LEI in that order; Investor LEI values may be empty; a file with no data rows is rejected; there is no template download. WBS describes "CSV/XLSX upload (replace mode) + manual rows". Pending change request (V2, reflected): remove Settlement Venue option under the upload table (D-033). [Amended: product owner, spec-m2-f10]
**Sub-features.**
- M2-F10-SF01 File selection – .csv/.xlsx, file name, import mode default
- M2-F10-SF02 Automatic draft save and Back preservation [Amended: product owner, spec-m2-f10]

**User stories.**
- M2-F10-US01: As a Deal User, I want to choose a CSV or XLSX allocation file, so that I can prepare allocations from a file.
- M2-F10-US02: As a Deal User, I want the automatic draft save and Back to keep my rows, so that I can resume later. [Amended: product owner, spec-m2-f10]

**Functional requirements.**
- FR-287 (SF01): Allocation File Upload shows Choose File with 'No file chosen' and accepts only .csv and .xlsx files.
- FR-288 (SF01): Import mode is a disabled field reading 'Replace existing rows'. [Amended: product owner, spec-m2-f10]
- FR-289 (SF01): Selecting a file shows the file name beside Choose File and confirms by toast; a valid upload replaces all existing rows with the rows of the file, the server extracts the data and does not save the file, a new allocation version is created and Allocation Version increases by 1 (toast wording not asserted; D-007, D-027). A file that does not follow the template, has no data rows, is not a .csv or .xlsx, or holds any value failing the M2-F09 row validation is rejected as a whole: nothing is replaced, Allocation Version is unchanged, and the user sees a toaster with the response's error message and an error list under the upload control naming the row number, the column and the M2-F09 message (one entry for a template problem). [Amended: product owner, spec-m2-f10]
- FR-290 (SF02): Rows and the Final Issuance Amount are saved automatically (the automatic draft save of M1-F12 replaces the Save Draft button, because the action bar is Back, Load Test Data and Continue). [Amended: product owner, spec-m2-f10]
- FR-291 (SF02): Back then Continue preserves rows and Final Issuance Amount exactly, with Allocation ID and Allocation Source still the system-generated values. [Amended: product owner, spec-m2-f10]

**Business rules.**
- BR-125: Only .csv and .xlsx are accepted; the import mode is 'Replace existing rows' (disabled field; no append mode). [Amended: product owner, spec-m2-f10]
- BR-126: Re-uploads replace the list until the allocation is confirmed final (Scope D-11, T6); an upload replaces all existing investors (D-027); the confirm-final action is not defined in the workbook (D-007; see M2-F15).

**Inputs / outputs.** In: CSV/XLSX file, import mode. Out: file name recorded, saved draft.
**Validations.** File type restriction (.csv, .xlsx); template and row validation with whole-file rejection, reusing the M2-F09 messages; the server enforces file type and content validation. Safe parsing, size/type limits and formula-injection neutralisation (Scope S-08, malformed-file pack T5) are candidate enhancements (D-025). [Amended: product owner, spec-m2-f10]
**Error handling & edge cases.** A rejected file changes nothing: existing rows, Final Issuance Amount and Allocation Version stay as they were; the user sees the response's error message in a toaster and the error list; toast wording is not asserted (D-007). [Amended: product owner, spec-m2-f10]
**UI/UX expectations.** 'No file chosen' text, file name beside Choose File, toast confirmations.
**Security & permissions.** Files limited by size and type and parsed safely (Scope S-08; M3 owner per Scope).
**Acceptance criteria.**
- M2-F10-AC01 (src AC-ALLOC-11; P2; TS-094): Given the Allocation File Upload section, When it loads, Then it shows Choose File with 'No file chosen' and accepts only .csv and .xlsx; And Import mode is a disabled field reading 'Replace existing rows'; And selecting a file shows the file name beside Choose File and confirms by toast; And a valid upload replaces all existing rows with the rows of the file and increases Allocation Version by 1; And a file that fails the template or any M2-F09 row validation is rejected as a whole with nothing replaced, an error toast and an error list of row number, column and message. [Amended: product owner, spec-m2-f10]
- M2-F10-AC02 (src AC-ALLOC-13; P2; TS-096): Given rows and a Final Issuance Amount, When rows and the Final Issuance Amount are entered, Then they are saved automatically; And Back then Continue preserves rows and Final Issuance Amount exactly, with Allocation ID and Allocation Source still the system-generated values. [Amended: product owner, spec-m2-f10]

**Definition of Done.** Global DoD (PRD §5.0) plus: upload replace-all behaviour (D-027), whole-file rejection and versioning covered by tests. [Amended: product owner, spec-m2-f10]

#### M2-F11 — Cross-step journey integrity Deal Calendar→Allocation→Review

| Attribute | Value |
|---|---|
| Module | M2-MOD-05 End-to-end journeys |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | M2 workbook › Acceptance Criteria / Test Scenarios › STK-E2E-01/02, TRC-E2E-01/02, ALLOC-E2E-01/02 (TS-097..TS-104) |
| Depends on | M1-F10, M1-F01, M2-F05, M2-F07, M2-F09 |
| Status | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) |

**Business objective.** Prove that a deal moves intact from Deal Calendar through Termsheet, Jurisdictional Profile, Stakeholders, Transfer Controls and Allocation to the Review step, and that invalid input blocks progress until corrected.
**Description & scope.** In scope: the six End-to-End ACs (Test Type End-to-End, all P1). Out of scope: Review step content (M3), Termsheet and Jurisdictional field rules (M1; the ISIN and transferability error texts belong to M1). "Both test data sets" are two synthetic data sets, one per registrar type (Central Registrar and Crypto Securities Registrar), each a full set of Termsheet, Jurisdictional Profile, Stakeholders, Transfer Controls and Allocation values. The journeys are automated with Playwright in Java and BDD (Given, When, Then) on the QA environment. The Register Type case is the only upstream-change invalidation asserted here; other links stay with the step specs. [Amended: product owner, spec-m2-f11]
**Sub-features.**
- M2-F11-SF01 Stakeholder chain journey (STK-E2E)
- M2-F11-SF02 Transfer Controls chain journey (TRC-E2E)
- M2-F11-SF03 Allocation journey and tamper resistance (ALLOC-E2E)

**User stories.**
- M2-F11-US01: As a Deal User, I want values carried from step to step, so that I do not re-enter data.
- M2-F11-US02: As a Deal User, I want invalid input to stop the journey until corrected, so that bad data never reaches Review.

**Functional requirements.**
- FR-292 (SF01): A deal created from Deal Calendar carries Termsheet values through the Jurisdictional Requirements Profile to a complete seven-card stakeholder set, with each of Termsheet, Jurisdictional Profile and Stakeholders marked 'Complete' on hand-off to Transfer Controls.
- FR-293 (SF01): Changing Register Type after Stakeholders is complete replaces the registrar card with an empty one, drops the counter to 'Wallets captured: 6 / 7', disables Continue and removes the 'Complete' marking; the other six cards keep their values.
- FR-294 (SF02): A new deal passes Termsheet, Jurisdictional Requirements Profile and Stakeholders and reaches Transfer Controls with Eligibility Policy Professional Only (disabled), Lock-up Days 0 (disabled) and the settlement date shown; entering a transfer note and switching all three compliance controls on completes the step. [Amended: product owner, spec-m2-f11]
- FR-295 (SF02): Invalid input on Termsheet and Stakeholders holds the user on the step with the stated field error and makes the next step unreachable until a valid value is entered.
- FR-296 (SF02): Selecting Unrestricted for Transferability Model on the Jurisdictional Requirements Profile raises an error popup, disables Continue and leaves Transfer Controls unreachable until changed to Whitelist Only (popup text: see the note under this feature's acceptance criteria, D-007).
- FR-297 (SF03): A complete pass through Allocation (all record fields auto-generated and disabled, two valid investor rows summing to the target) shows MATCH, enables Continue and advances to Review with Deal ID, Tranche ID and Correlation ID carried unchanged. [Amended: product owner, spec-m2-f11]
- FR-298 (SF03): Tampering with Allocation ID, Allocation Source or Settlement Date keeps the system values; an invalid or under-allocated row never reaches Review; a MISMATCH blocks Continue. [Amended: product owner, spec-m2-f11]

**Business rules.**
- BR-127: A downstream step is reachable only when its upstream step is valid and Complete.
- BR-128: Changing an upstream value that affects a derived downstream value invalidates the downstream Complete status.

**Inputs / outputs.** In: deal data across steps. Out: Review step reached with carried IDs.
**Validations.** Field errors originate in the owning step features (M1 and M2-F04, M2-F05, M2-F09); this feature verifies chaining.
**Error handling & edge cases.** Invalid ISIN and invalid wallet "stated errors" are not reproduced in this workbook (owned by M1 / M2-F04). Journey outlines: TS-098 four examples; TS-101 two examples.
**UI/UX expectations.** Workflow rail shows 'Complete' status per step.
**Security & permissions.** Single POV user; server-side tamper rejection of system-generated fields.
**Acceptance criteria.**
- M2-F11-AC01 (src AC-STK-E2E-01; P1; TS-097): Given a deal created from Deal Calendar, When the Termsheet is completed (0 blocking errors, Continue enabled), the governing law is shown on the Jurisdictional Requirements Profile, and Stakeholders opens with exactly seven cards including the derived registrar and the Issuer card auto-fetched and disabled, Then completing the remaining six roles with seven unique format-valid wallets shows 'Wallets captured: 7 / 7', enables Continue and hands off to Transfer Controls with Termsheet, Jurisdictional Profile and Stakeholders each 'Complete'.
- M2-F11-AC02 (src AC-STK-E2E-02; P1; TS-098..099): Given both registrar types and both test data sets, When the chain is completed, Then the chosen registrar appears as the seventh card and the other never appears, the Issuer card stays auto-fetched and disabled throughout, and the chain still completes to Transfer Controls; And changing Register Type after Stakeholders is complete replaces the registrar card with an empty one, the counter drops to 'Wallets captured: 6 / 7', Continue is disabled and the 'Complete' marking is removed while the other six cards keep their values.
- M2-F11-AC03 (src AC-TRC-E2E-01; P1; TS-100): Given a new deal that passes Termsheet, Jurisdictional Requirements Profile and Stakeholders (each 'Complete' in turn), When it reaches Transfer Controls, Then Eligibility Policy is Professional Only (disabled), Lock-up Days is 0 (disabled) and the settlement date is shown; And entering a transfer note and switching all three compliance controls on completes the step with every step Termsheet to Transfer Controls 'Complete' and no validation error along the journey. [Amended: product owner, spec-m2-f11]
- M2-F11-AC04 (src AC-TRC-E2E-02; P1; TS-101..102): Given an invalid ISIN on Termsheet and an invalid wallet on Stakeholders, When the user attempts to proceed, Then each shows its stated field error, holds the user on the step, and the next step is unreachable until a valid value is entered, after which the next step displays and the corrected step is 'Complete'; And selecting Unrestricted for Transferability Model on the Jurisdictional Requirements Profile raises an error popup, disables Continue and leaves Transfer Controls unreachable until changed to Whitelist Only. Popup text differs (recorded as written; D-007): between this workbook ('An unrestricted transferability model blocks all obligations. The profile cannot continue.') and the M1 Jurisdictional Profile AC-JUR-04 ('Unrestricted transferability is not permitted. Please select "Whitelist Only" to proceed.'); the Discussions log V2 records a third wording ('Selection Not Permitted ... The "Unrestricted" Transferability Model is not permitted under German regulatory requirements. Please select a different Transferability Model to proceed.'); the M1 baselined string governs the Jurisdictional Profile and the popup text is governed by M1-F10 ('Unrestricted transferability is not permitted. Please select "Whitelist Only" to proceed.'). [Amended: product owner, spec-m2-f11]
- M2-F11-AC05 (src AC-ALLOC-E2E-01; P1; TS-103): Given the syndicate manager (Deal User) opens Allocation, When every Allocation record field is auto-generated, disabled and refuses input, Pricing/Trade/Settlement Date carry the Termsheet dates and are disabled, and Final Issuance Amount is entered with two complete valid investor rows summing exactly to the target, Then no validation message is raised, total equals target with a MATCH badge, Continue is enabled and advances to the Review step with Deal ID, Tranche ID and Correlation ID carried unchanged. [Amended: product owner, spec-m2-f11]
- M2-F11-AC06 (src AC-ALLOC-E2E-02; P1; TS-104): Given the Allocation step, When Allocation ID, Allocation Source and Settlement Date are tampered with, Then they keep their system values; And an incomplete row with a malformed wallet raises '0x + 40 hexadecimal characters' and 'Required field', Continue is disabled, the user stays on Allocation and Review is never displayed; And a malformed Investor LEI raises 'Invalid LEI format' with 'Fix invalid allocation row values' beside Continue; And once the row is corrected but still under-allocated, Reconciliation ends on MISMATCH with the signed difference shown and Continue disabled. [Amended: product owner, spec-m2-f11]

**Definition of Done.** Global DoD (PRD §5.0) plus: automated end-to-end journeys (Playwright in Java with BDD) on the QA environment covering TS-097..TS-104 green, run on the two synthetic data sets. [Amended: product owner, spec-m2-f11]

#### M2-F12 — Rule-to-capability mapping & token configuration assembly

| Attribute | Value |
|---|---|
| Module | M2-MOD-06 Contract configuration & deployment |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | Scope Report › D-07, §2.2, §3.2; Architecture doc › FR-04, FR-06; WBS Sprint 4 |
| Depends on | M1-F13, M2-F07 |
| Status | Derived – non-workbook sources |

**Business objective.** Translate jurisdiction obligations and transfer controls into a token configuration drawn only from a closed set of five capabilities.
**Description & scope.** In scope: mapping of obligations to the closed set of five capabilities (Whitelist transfer, Registrar approval, Mint authority, Transfer lock, Freeze wallet), assembly of the token configuration (capability manifest) per deal, back-end contract generation from pre-reviewed obligation-selected modules (WBS Sprint 4). Static analysis (Slither) is not run in M2 and is taken in M3; the EURD test token and test wallets are covered by the settlement specs. Out of scope: any free-form contract setting, generated Solidity beyond pre-reviewed modules, Code Preview screen (M3; contract generation is back-end in M2), obligation-content authoring (only the Issuer writes obligation content; D-023). The mapping from specific obligations and Transfer Controls switches to capabilities is fixed in the spec instead of built from a rule pack, because M1-F13 has a static extract and no rule pack (D-023, D-026). [Amended: product owner, spec-m2-f12] [Amended: product owner, cross-cutting]
**Sub-features.**
- M2-F12-SF01 Capability mapping – obligations to five capabilities
- M2-F12-SF02 Token configuration assembly – capability manifest, ABI and deploy script package
- M2-F12-SF03 Contract package generation from pre-reviewed modules [Amended: product owner, spec-m2-f12]

**User stories.**
- M2-F12-US01: As a Deal User, I want obligations mapped only to the five supported capabilities, so that the token behaves exactly as the rules require.
- M2-F12-US02: As a reviewer, I want no free-form contract settings, so that configurations stay within pre-reviewed code.

**Functional requirements.**
- FR-299 (SF01): Obligations map only to the closed set of five capabilities: Whitelist transfer, Registrar approval, Mint authority, Transfer lock, Freeze wallet. The Whitelist Only obligation maps to Whitelist transfer, the Register Type obligation to Registrar approval, Mint authority is always included, and Freeze wallet is included only when the Freeze Wallet Capability switch is On; Transfer lock is not included because Lock-up Days is fixed at 0; Wallet Registration Required and Forced Transfer Capability stay configuration only, outside the five. [Amended: product owner, spec-m2-f12]
- FR-300 (SF01): No obligation, rule or Transfer Controls value may introduce a contract setting outside the five capabilities.
- FR-301 (SF02): The system assembles one token configuration (capability manifest) per deal from the mapped capabilities and the saved Transfer Controls configuration, once the Transfer Controls step is Complete and mandatory obligations are resolved; the manifest is replaced when an input changes, one current manifest is kept per deal with a timestamp, no user action triggers it and the user sees nothing. [Amended: product owner, spec-m2-f12]
- FR-302 (SF02): The contract package (capability manifest, ABI and deploy script) is assembled once mandatory obligations are resolved and is not deployed at that point (Architecture Sequence A).
- FR-303 (SF03): Contract generation uses only pre-reviewed obligation-selected modules; no generated Solidity beyond those modules. Slither and other static analysis are not part of M2; in M3 the contract code gets a manual audit and Slither is not run in CI. [Amended: product owner, spec-m2-f12]
- FR-304 (SF03): Contract generation is back-end only in M2 and is exposed to users through the Smart Contract Code Preview screen in M3.

**Business rules.**
- BR-129: The capability set is closed at five; extending it requires a change request.
- BR-130: There are no free-form contract settings and no generated Solidity beyond pre-reviewed modules (Scope D-07).
- BR-131: Freeze, forced transfer and lock-up configured on the Transfer Controls screen are stored as configuration; there is no on-chain enforcement (configuration only; D-026, D-028).

**Inputs / outputs.** In: obligations (from the M1 Jurisdictional Profile), Transfer Controls configuration. Out: token configuration / capability manifest, contract package.
**Validations.** Mapping rejects any value outside the five capabilities (message not specified in sources; set during build; D-023).
**Error handling & edge cases.** An obligation with no capability mapping adds nothing, is listed as unmapped and stays open until resolved by override with commentary in M3 (D-023). [Amended: product owner, spec-m2-f12]
**API / backend.** Owned by the `contract` module (api role); no API contract defined in sources.
**Data.** Capability manifest, contract package (ABI, deploy script) per deal.
**Security & permissions.** Deny-by-default; acting user recorded; static analysis (Slither) is not run in M2 or in CI; the S-14 evidence is the manual audit of the contract code in M3. [Amended: product owner, spec-m2-f12]
**Acceptance criteria.**
- M2-F12-AC01 (src Scope D-07; derived): Given obligations and saved Transfer Controls for a deal, When the token configuration is assembled, Then every obligation maps only to one of the five capabilities (Whitelist transfer, Registrar approval, Mint authority, Transfer lock, Freeze wallet) And no free-form contract setting and no generated Solidity beyond pre-reviewed modules is produced.
- M2-F12-AC02 (src WBS Sprint 4 evidence; derived): Given mandatory obligations are resolved, When the contract package is generated, Then it comprises a capability manifest, ABI and deploy script, and nothing is deployed; static analysis (Slither) is not run in M2 and is taken in M3. The obligation-to-capability mapping is fixed in the spec rather than built from a rule pack (D-023). [Amended: product owner, spec-m2-f12]

**Definition of Done.** Global DoD (PRD §5.0) plus: Hardhat tests for any contract change (no Slither report; the S-14 evidence is the M3 manual audit). [Amended: product owner, spec-m2-f12]

#### M2-F13 — Pre-deployment validation (deploy gate)

| Attribute | Value |
|---|---|
| Module | M2-MOD-06 Contract configuration & deployment |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | Scope Report › D-08, T7; Architecture doc › FR-05; WBS Sprint 5 |
| Depends on | M1-F13, M2-F09, M2-F12 |
| Status | Derived – non-workbook sources |

**Business objective.** Prevent deployment of an ERC-3643 suite while the deal is not ready, with the decision naming every failed check so that M3 can tell the user why. [Amended: product owner, spec-m2-f13]
**Description & scope.** In scope: deploy gate, evaluated on the server, that blocks until the allocation reconciles and mandatory obligations are met, naming every failed check, with a read-only readiness check running the same checks. In M2 an obligation is met when the step that satisfies it is Complete (Register Type obligation: Stakeholders Complete with its registrar card; Whitelist Only obligation: Transfer Controls Complete); the user marking an obligation complete is the M3 Obligations feature. Every obligation can be overridden by the Issuer (the only role that can write; D-023); the override capture with commentary and evidence is delivered in M3 (D-10), so before then a mandatory obligation is resolved by its own resolution action. Out of scope: the override feature (M3), the deployment itself (M2-F14). The blocking reason text, its display and its ordering are not part of this feature and move to M3. Only a blocked attempt is audited here; an allowed attempt is audited by M2-F14. [Amended: product owner, spec-m2-f13]
**Sub-features.**
- M2-F13-SF01 Obligation readiness check – mandatory obligations resolved
- M2-F13-SF02 Allocation readiness check – reconciled allocation
- M2-F13-SF03 Blocking decision and audit (reason display moves to M3) [Amended: product owner, spec-m2-f13]

**User stories.**
- M2-F13-US01: As a Deal User, I want deployment blocked with a specific reason, so that I know what to fix first.

**Functional requirements.**
- FR-305 (SF01): Deployment is blocked while any mandatory obligation is open; in M2 an obligation is met when the step that satisfies it is Complete, and the mark-complete action is in M3. [Amended: product owner, spec-m2-f13]
- FR-306 (SF02): Deployment is blocked until the saved allocation reconciles: the server recomputes it from the saved rows and the total of the saved rows equals the saved Final Issuance Amount; a deal with no rows or no target is not reconciled and the client's MATCH badge is never trusted (see M2-F09). [Amended: product owner, spec-m2-f13]
- FR-307 (SF03): A blocked deployment attempt identifies every failed check in the gate decision; the blocking reason text and its display move to M3. [Amended: product owner, spec-m2-f13]
- FR-308 (SF03): A blocked deployment attempt is audited under the acting user with the failed checks and a timestamp; only blocked attempts are audited here. [Amended: product owner, spec-m2-f13]

**Business rules.**
- BR-132: The deploy gate is evaluated on the server, never on client state alone.
- BR-133: The gate opens only when the allocation reconciles and all mandatory obligations are met (WBS Sprint 5); only those two conditions are checked. [Amended: product owner, spec-m2-f13]

**Inputs / outputs.** In: obligation statuses, reconciliation result. Out: gate decision with reason.
**Validations.** Server-side gate; UI mirrors the result.
**Error handling & edge cases.** Multiple concurrent blockers: the decision names every failed check; reason text, display and ordering are M3. [Amended: product owner, spec-m2-f13]
**API / backend.** `contract` module deploy gate; no API contract defined in sources.
**Security & permissions.** Deny-by-default endpoint; negative test for unauthenticated call.
**Acceptance criteria.**
- M2-F13-AC01 (src T7, D-08; derived): Given a mandatory obligation is open, When deployment is attempted, Then it is blocked, the decision names the failed check and an audit entry is written under the acting user. [Amended: product owner, spec-m2-f13]
- M2-F13-AC02 (src WBS Sprint 5; derived): Given an allocation that does not reconcile, When deployment is attempted, Then it is blocked until the saved allocation reconciles (recomputed on the server) and all mandatory obligations are met, and the decision names every failed check. Reason wording and display are M3. [Amended: product owner, spec-m2-f13]

**Definition of Done.** Global DoD (PRD §5.0) plus: T7 passes in dev from a clean deploy.

#### M2-F14 — ERC-3643 suite deployment to Polygon Amoy via orchestrator & chain adapter

| Attribute | Value |
|---|---|
| Module | M2-MOD-06 Contract configuration & deployment |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | Scope Report › D-08, T8, S-02, §2.2, §3.3; Architecture doc › FR-06, FR-13; WBS Sprint 5; Discussions V3 (Code Deployment naming) |
| Depends on | M1-F14, M1-F07, M2-F13, M3-F15 |
| Status | Derived – non-workbook sources |

**Business objective.** Deploy one ERC-3643 (T-REX) token suite per deal to Polygon Amoy through the orchestrator and chain adapter and capture the evidence.
**Description & scope.** In scope: deployment through the T-REX factory (token, Identity Registry, claim registries, compliance modules), chain adapter isolation of network and chain id, mainnet chain-id guard, write-back of suite addresses, deployment ID, tx hash and timestamp, supply cap frozen at the Final Issuance Amount multiplied by 10^18 wei (18 decimals; M3-F06), long-running operation with progress (a status and a percentage). Out of scope: mint (M3), shared contracts beyond referencing them, production deployment. The deployment is requested by the Deal User and signed and sent by the worker (signing, sending, retry, stuck-transaction handling and alerts belong to M3-F15 and are not built here); deploying to a wrong network is blocked; the chain adapter isolates network and chain id and the worker records results. A deployment request is accepted only when the M2-F13 gate is open and the deal has no deployed suite; a second request for a deployed deal is refused. V3 display names 'Polygon', 'PolygonScan', 'Amoy Testnet' are treated as reflected where the workbook shows them (D-033). [Amended: product owner, spec-m2-f14]
**Sub-features.**
- M2-F14-SF01 Deployment request – 202 with operation id, progress via SSE with polling fallback
- M2-F14-SF02 Suite deployment through the T-REX factory
- M2-F14-SF03 Chain adapter and chain-id guard
- M2-F14-SF04 Deployment evidence write-back
- M2-F14-SF05 Supply cap freeze

**User stories.**
- M2-F14-US01: As a Deal User, I want to deploy the token suite for my deal, so that investor registration can follow.
- M2-F14-US02: As a reviewer, I want addresses, deployment ID, tx hash and timestamp recorded, so that deployment is traceable.

**Functional requirements.**
- FR-309 (SF01): A deployment request returns 202 with an operation id; progress (a status and a percentage; operation statuses queued, sending, confirmed, failed) is delivered over SSE with polling as fallback. [Amended: product owner, spec-m2-f14]
- FR-310 (SF02): The worker deploys one ERC-3643 suite per deal (token, Identity Registry, claim registries, compliance modules) through the T-REX factory, configured from the capability manifest (M2-F12).
- FR-311 (SF03): The chain adapter isolates network, RPC and chain id; no module imports a network constant; chain id, RPC endpoint and contract addresses are configuration, never constants.
- FR-312 (SF03): The chain adapter refuses a mainnet chain id, or any chain id other than the configured Amoy one, unless an explicit controlled flag is set (Scope S-02); a refused request writes nothing and is audited. [Amended: product owner, spec-m2-f14]
- FR-313 (SF04): On confirmation the suite addresses, deployment ID, tx hash and timestamp are written back to the deal.
- FR-314 (SF05): The supply cap is frozen at the Final Issuance Amount multiplied by 10^18 wei (18 decimals), equal to the supply to mint (M3-F06), and cannot be changed afterwards; the notional-divided-by-Multiple-denomination rule is superseded. [Amended: product owner, spec-m2-f14]
- FR-315 (SF01): The business change, the Queued ChainInstruction and the pending audit row are written in one database transaction (see M3-F15).

**Business rules.**
- BR-134: Testnet only; pilot tokens are labelled testnet (Scope S-02, S-19).
- BR-135: One ERC-3643 suite per deal; supply fixed at deployment (Scope §2.2).
- BR-136: Deployment is not attempted while the deploy gate (M2-F13) is closed.

**Inputs / outputs.** In: deal configuration, allocation total. Out: suite addresses, deployment ID, tx hash, timestamp, ChainInstruction status.
**Validations.** Chain-id guard; gate precondition.
**Error handling & edge cases.** Signing, sending, retry (at most 3 on send errors, none on a revert), stuck-transaction handling and alerts belong to M3-F15 and are not built here. A fresh deploy is an operator runbook outside the application (Scope §6.5). [Amended: product owner, spec-m2-f14]
**UI/UX expectations.** Progress via SSE with polling fallback; display names per D-033.
**API / backend.** `contract` module (api) queues; `chain` module (worker) signs, sends and indexes; Amoy chain id 80002 is cited in the older 05_AC pack for context only. Performance target "deployment confirmed within 2 minutes" (D-021) is a target measured on the QA environment and is not asserted as pass or fail. Wrong-network deployment is blocked. [Amended: product owner, spec-m2-f14]
**Data.** Deployment record: suite addresses, deployment ID, tx hash, timestamp, supply cap.
**Security & permissions.** Only the worker signs; Owner KMS key configures the suite; deploy a separate manually approved pipeline job for contract artifacts (Scope §6.3).
**Acceptance criteria.**
- M2-F14-AC01 (src T8, D-08; derived): Given the gate is open, When the user deploys, Then the ERC-3643 suite is deployed to Polygon Amoy via orchestrator and chain adapter, and suite addresses, deployment ID, tx hash and timestamp are captured against the deal.
- M2-F14-AC02 (src S-02; derived): Given a configuration naming a mainnet chain id without the controlled flag, When the chain adapter is invoked, Then it refuses the request (unit test plus deployment check on chain id).
- M2-F14-AC03 (src FR-13, T10 precondition; derived): Given a Final Issuance Amount, When the suite is deployed, Then the supply cap is frozen at the Final Issuance Amount multiplied by 10^18 wei (18 decimals) and cannot be changed afterwards. Wrong-network deployment is blocked; the 2-minute target (D-021) is measured on the QA environment and recorded, not a pass condition. [Amended: product owner, spec-m2-f14]

**Definition of Done.** Global DoD (PRD §5.0) plus: Hardhat tests on contract changes (Slither is not run; the M3 manual audit is the evidence); T8 passes in dev; redeploy runbook (operator runbook outside the application) available before M2. [Amended: product owner, spec-m2-f14]

#### M2-F15 — Allocated-investor on-chain registration

| Attribute | Value |
|---|---|
| Module | M2-MOD-06 Contract configuration & deployment |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | Scope Report › D-12, T6; Architecture doc › FR-08, Sequence B; WBS Sprint 5 |
| Depends on | M2-F10, M2-F14, M3-F15 |
| Status | Derived – non-workbook sources |

**Business objective.** Register each allocated investor wallet, and the B&D wallet, on chain so that only eligible investors can hold the token. [Amended: product owner, spec-m2-f15]
**Description & scope.** In scope: after deployment, for each allocated wallet and for the B&D wallet an identity, an eligibility claim signed by the claim-issuer KMS key and an Identity Registry entry, with tx hashes recorded; registration starts automatically after the M2-F14 deployment is confirmed and each wallet has a status of pending, registered or failed; a re-upload reconciles the registry with the new list until the deal is signed off. Out of scope: EURD test token funding and gas top-up (M3-F08), KYC/AML, investor UI. Timing: WBS v3 places registration in M2 (D-001). Wording: the user-facing term is "Whitelist" / "eligibility registry" (D-018); the implementation is the ERC-3643 Identity Registry plus ONCHAINID. A re-upload replaces all existing investors (D-027). The allocation is final when the deal is signed off (M3); no confirm-final action is built here (D-007). [Amended: product owner, spec-m2-f15] [Amended: product owner, cross-cutting]
**Sub-features.**
- M2-F15-SF01 Identity creation per wallet
- M2-F15-SF02 Eligibility claim signed by the claim-issuer key
- M2-F15-SF03 Identity Registry entry and tx hash recording
- M2-F15-SF04 Re-upload replacement until final

**User stories.**
- M2-F15-US01: As a Deal User, I want allocated wallets registered on chain after deployment, so that only eligible investors can hold the bond.

**Functional requirements.**
- FR-316 (SF01): After token deployment, the worker creates an identity (ONCHAINID) for each allocated wallet and for the B&D wallet. [Amended: product owner, spec-m2-f15]
- FR-317 (SF02): Each identity receives an "eligible investor" claim signed by the SCO claim-issuer KMS key and no other key.
- FR-318 (SF03): Each wallet (allocated wallets and the B&D wallet) is registered in the token's Identity Registry; only the token agent may write to it; a wallet that is already registered is never registered again, because registering it again reverts and a revert is never retried. [Amended: product owner, spec-m2-f15]
- FR-319 (SF03): Tx hashes for identity, claim and registry actions are recorded and audited.
- FR-320 (SF04): A re-upload before the deal is signed off reconciles the registry with the new list: new wallets are registered, wallets no longer in the list are removed from the Identity Registry, unchanged wallets are left alone, and every action is audited with its tx hash. [Amended: product owner, spec-m2-f15]

**Business rules.**
- BR-137: Investor registration occurs after token deployment; allocation file checks remain off-chain (Architecture Sequence B).
- BR-138: One wallet per investor (Scope §8.1).
- BR-139: Registration of allocated wallets is performed through ChainInstructions under the signing policy (M3-F15).

**Inputs / outputs.** In: reconciled allocation rows, deployed suite addresses. Out: identity, claim and registry tx hashes per wallet.
**Validations.** Wallet rule of M2-F04 (0x plus 40 hexadecimal characters, not the zero address); no EIP-55 case is enforced and the address is converted to its checksum form when sent to the chain (Scope S-08, D-11; D-025). [Amended: product owner, spec-m2-f15]
**Error handling & edge cases.** Revert → the wallet fails with no retry; infrastructure failure → retry at most 3 times by M3-F15; an already-registered wallet is never registered again. [Amended: product owner, spec-m2-f15]
**API / backend.** `allocation` module raises registration requests; `chain` module executes (worker). No API contract defined.
**Data.** Investor registration request per wallet with identity address, claim and tx hashes.
**Security & permissions.** Claim-issuer KMS key signs claims only; Identity Registry accepts writes only from the token agent.
**Acceptance criteria.**
- M2-F15-AC01 (src D-12, FR-08; derived): Given a deployed suite and an allocation file, When investors are registered, Then each allocated wallet and the B&D wallet has an identity, an eligibility claim signed with the claim-issuer key and an Identity Registry entry, tx hashes are recorded, and a wallet already registered is not registered again. [Amended: product owner, spec-m2-f15]
- M2-F15-AC02 (src T6; derived): Given a registered list, When a revised file is re-uploaded before the deal is signed off, Then the registry is reconciled with the new list (new wallets registered, wallets no longer in the list removed, unchanged wallets left alone) and all actions are audited with tx hashes. Replace-all behaviour per D-027; wording per D-018; placed in M2 per D-001. [Amended: product owner, spec-m2-f15]

**Definition of Done.** Global DoD (PRD §5.0) plus: T6 evidence (registry tx hashes) captured; Hardhat tests for registry access control.

#### M2-F17 — InfoSec review evidence pack

| Attribute | Value |
|---|---|
| Module | M2-MOD-07 Security gate |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | Scope Report › §4.1 S-01..S-14, S-16, §4.2; WBS Sprint 4–5; Environment Readiness §5 (InfoSec evidence pack); Success Factors §4.3 |
| Depends on | M1-F14, M2-F14, M3-F15 |
| Status | Derived – non-workbook sources |

**Business objective.** Hold a complete, verifiable internal evidence pack, with one consolidated internal security report, at the M2 gate. There is no external InfoSec team. [Amended: product owner, spec-m2-f16]
**Description & scope.** In scope: assembling evidence for controls S-01..S-14 and S-16, meeting the M2 gate entry condition. There is no external InfoSec team: a consolidated internal report replaces the client review report. Out of scope: third-party audit and penetration testing, M4 mint review (S-04, S-15) and M5/M4 re-check. From M2 onwards a security report pack is produced at each milestone (M2, M3, M4); the consolidated internal report is generated from CodeQL, Dependabot, Wiz and Checkmarx output when a pull request is created against the main branch (D-035). Slither and the S-14 evidence are not in the M2 pack and are taken in M3 (manual audit, not CI). Controls S-08 and S-11 (owner "By M3") are included in the M2 evidence list as stated in the sources. [Amended: product owner, spec-m2-f16]
**Sub-features.**
- M2-F17-SF01 Control evidence matrix – S-01..S-14, S-16 with verification method
- M2-F17-SF02 Consolidated internal scan report – CodeQL, Dependabot, Wiz, Checkmarx [Amended: product owner, spec-m2-f16]
- M2-F17-SF03 Architecture and data-flow description and IAM/KMS key matrix
- M2-F17-SF04 Finding log [Amended: product owner, spec-m2-f16]

**User stories.**
- M2-F17-US01: As a delivery team member, I want one evidence pack per control and one consolidated internal security report, so that I can show the M2 gate is met. [Amended: product owner, spec-m2-f16]

**Functional requirements.**
- FR-330 (SF01): For each of S-01..S-14 and S-16 the pack records the control, its verification method, the evidence reference and a status; a control whose evidence belongs to a later milestone shows 'taken in M3' with its reason, and S-14 is shown that way. [Amended: product owner, spec-m2-f16]
- FR-331 (SF02): For each pull request created against the main branch, one internal consolidated security report lists the CodeQL, Dependabot, Wiz and Checkmarx results, each with its tool, commit, date, count by severity and a link to the full report (D-035); there is no Slither report; the contract evidence is the M3 manual audit. [Amended: product owner, spec-m2-f16]
- FR-332 (SF03): The pack includes the architecture specification, a data-flow description, an architecture and network diagram, an IAM/KMS key matrix, a secrets and encryption inventory with data posture statement, and CI/CD controls and logging evidence.
- FR-333 (SF04): Every finding in the consolidated internal report is logged with its id, description, owner and status for closure at the re-check; there is no client review report. [Amended: product owner, spec-m2-f16]

**Business rules.**
- BR-143: The M2 gate entry condition is S-01..S-14 and S-16 passing and the deploy flow working.
- BR-144: Synthetic or masked data only; no personal or production data (S-01).
- BR-145: Zero open high findings from CodeQL at M2 (Success Factors; target confirmed, D-021); Slither is not run; the M3 manual audit is the evidence. [Amended: product owner, spec-m2-f16]

**Inputs / outputs.** In: CI reports, test results, architecture documents. Out: evidence pack, consolidated internal security report. [Amended: product owner, spec-m2-f16]
**Validations.** Gate checklist completeness.
**Error handling & edge cases.** A control row passes only with evidence or an agreed deferral; there is no external review window. [Amended: product owner, spec-m2-f16]
**Security & permissions.** Evidence contains no secrets, tokens or key material (S-12).
**Acceptance criteria.**
- M2-F17-AC01 (src S-01..S-14, S-16; derived): Given the M2 gate, When the evidence pack is compiled, Then S-01 to S-14 and S-16 each have passing evidence or an agreed deferral ('taken in M3', as for S-14), the deploy flow works and CodeQL has zero open high findings; And the S-06 row points to the Okta configuration and the client's attestation. [Amended: product owner, spec-m2-f16]
- M2-F17-AC02 (src §4.2, WBS Sprint 5; derived): Given a pull request is created against the main branch, When the pack is compiled, Then the consolidated internal report with the CodeQL, Dependabot, Wiz and Checkmarx results, the architecture and data-flow description and the finding log are present; a pack is also produced at M3 and M4 (D-035). [Amended: product owner, spec-m2-f16]

**Definition of Done.** Global DoD (PRD §5.0) plus: evidence pack and consolidated internal report complete and findings logged. [Amended: product owner, spec-m2-f16]

---

### M3 — Review, Obligations, Sign-off, Mint & Atomic Settlement

M3 (WBS v3: Sprint 6–7, milestone 01-Jan-2027, reviewed with S&P 04-Jan-2027) completes the issuance journey after Allocation: review, obligation resolution with overrides, sign-off and terms lock, contract code preview, mint, EURD cash funding, atomic delivery-versus-payment (DvP) settlement, failure handling, reconciliation and traceability. No finalized M3 workbook exists; M3 requirements are **derived** from the Scope Report v1.0 (D-09..D-20, S-*, T1..T14), the SCO Architecture Document (SCO-FR-*, sequences A–F), the WBS v3 (Sprint 6–7) and the older QA pack 05_Acceptance-Criteria (scenario IDs RV/OB/SO/CG/MI/SE, used as supporting evidence only – D-024/D-025). Step numbering follows the UI deck of 18-Nov (D-004), except that Obligations precedes Review (product owner answer): Phase 2 Review and Authorization = Step 6 Obligations, Step 7 Review, Step 8 Smart Contract Code Preview, Step 9 Sign-off; Phase 3 Execution and Settlement = Step 10 Code Deployment, Step 11 Mint Preparation & Execution, Step 12 B&D Approval, Step 13 Initiate DVD Transaction, plus the Investor Portal page (reference mock only, D-020). The investor-eligibility mechanism is called "Whitelist / eligibility registry" (D-018); approvals are given by the single POV user (D-003); the queue is SNS + SQS (D-015) and the POV uses one KMS key (D-016). A security report pack (Wiz, Checkmarx, Dependabot, CodeQL) is submitted at M3 (D-035). Where sources conflict the latest agreed source is used and the decision is recorded in the Decision log (PRD §10). [Amended: product owner, spec-m3-f01 step order] [Amended: product owner, spec-m3-f07]

#### Modules
- M3-MOD-01 Review & Obligations
- M3-MOD-02 Sign-off
- M3-MOD-03 Contract Code
- M3-MOD-04 Mint
- M3-MOD-05 Settlement (DvP)
- M3-MOD-06 Audit, Reconciliation & Traceability
- M3-MOD-07 Chain instruction processing

#### M3-F01 — Review step
| Attribute | Value |
|---|---|
| Module | M3-MOD-01 Review & Obligations |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | WBS v3 › Sprint 6; Scope Report › D-13; 05_AC › RV-01..03; UI deck 18-Nov › Step 7 Review [Amended: product owner, spec-m3-f01] |
| Depends on | M2-F11, M1-F12 |
| Status | Derived – non-workbook sources; Confirmed (D-004, D-013) |

**Business objective.** Let the user verify every captured input in one place (Step 7) after obligations are resolved (Step 6) and before the deal is signed (Step 9). [Amended: product owner, spec-m3-f01]
**Description & scope.** Read-only consolidated view of Termsheet, Jurisdictional Profile, Stakeholders (incl. wallets) and DLT details, with five summary tiles (Obligations open, Stakeholders complete, DLT mode, Wallets captured, Overrides logged), the Override Commentary Register and section 'Edit' navigation. Review is Step 7 of 13, after Obligations (Step 6); Back returns to Obligations and Continue goes to the Smart Contract Code Preview and marks the step 'Complete'. Out of scope: editing data in place, a Transfer Controls section, an Allocation section, and the Smart Contract Address, Smart contract Public key and DTI fields (covered after code deployment). [Amended: product owner, spec-m3-f01]
**Sub-features.** M3-F01-SF01 Consolidated read-only summary – M3-F01-SF02 Section 'Edit' navigation – M3-F01-SF03 Summary tiles. [Amended: product owner, spec-m3-f01]
**User stories.** M3-F01-US01: As a Deal User, I want to see all captured inputs together, so that I can catch errors before sign-off.
**Functional requirements.**
- FR-400 The Review step shall display, read-only, the values captured in Termsheet ('Final Review of Terms'), Stakeholders with Stakeholder Name, Stakeholder LEI and Wallet Address ('Review of Stakeholders') and the DLT fields ('DLT / Wallet Review'), matching the stored inputs, with no Transfer Controls section, no Allocation section and no contract address, public key or DTI field (05_AC RV-01). [Amended: product owner, spec-m3-f01]
- FR-401 Withdrawn (product owner): the Review step has no Transfer Controls section (the display of transfer note, compliance controls and Lock-up Days on Review, src AC-TRC-07, is overridden). [Amended: product owner, spec-m3-f01]
- FR-402 The Review step shall show the Override Commentary Register listing each override recorded for the deal with the obligation, the commentary and who overrode it and when, with an empty state when there are none (WBS Sprint 6). [Amended: product owner, spec-m3-f01]
- FR-403 Each section shall offer an 'Edit' link (the only link label) that opens the originating step with data intact (05_AC RV-03). [Amended: product owner, spec-m3-f01]
- FR-404 The Review step shall show five summary tiles that equal the stored deal state: 'Obligations open' (obligations neither resolved nor overridden), 'Stakeholders complete' (Yes when all seven cards are complete, otherwise No), 'DLT mode' (from the Termsheet DLT section), 'Wallets captured' (n / 7) and 'Overrides logged' (count of overrides); they replace the Blocking checks, Warnings and Allocation Blocking Issue cards (CR-R1 adopted). [Amended: product owner, spec-m3-f01]
**Business rules.** BR-200 Review never mutates data; changes are made only in the originating step.
**Inputs / outputs.** In: stored deal data. Out: read-only summary; navigation events.
**Validations.** None entered on this step.
**Error handling & edge cases.** If upstream data changes after Review, the summary reflects current stored values; if the deal is signed off, Edit links are disabled (see M3-F04). [Amended: product owner, spec-m3-f01]
**Change request adopted.** CR-R1 (Discussions V3, 30-Nov-2026): removal of the Blocking checks, Warnings and Allocation Blocking Issue cards (replaced by the five summary tiles) and of the Smart Contract Address, Smart contract Public key and DTI fields from Review (covered after code deployment), and Obligations before Review, is adopted by the product owner over D-004 and D-013; Obligations is Step 6 and Review is Step 7. [Amended: product owner, spec-m3-f01]
**Security & permissions.** Authenticated user only; deny-by-default (SCO-FR-19).
**Acceptance criteria.**
- M3-F01-AC01 (src 05_AC RV-01; P1): Given a deal with completed steps 1–5, When the user opens Review, Then every displayed value equals the stored input for each section (Final Review of Terms, Review of Stakeholders, DLT / Wallet Review), with no contract address, public key or DTI field. [Amended: product owner, spec-m3-f01]
- M3-F01-AC02 (src AC-TRC-07, overridden by the product owner; P1): Given saved Transfer Controls and Allocation, When Review is opened, Then no Transfer Controls section and no Allocation section is shown. [Amended: product owner, spec-m3-f01]
- M3-F01-AC03 (src 05_AC RV-03; P3): Given the Review step, When the user selects Edit on a section, Then the originating step opens with its data intact; and When the deal is signed off, Then the Edit links are disabled. [Amended: product owner, spec-m3-f01]
- M3-F01-AC04 (src 05_AC RV-02; P2; D-013): Given obligations, stakeholders, wallets and overrides are recorded, When Review is opened, Then the five summary tiles (Obligations open, Stakeholders complete, DLT mode, Wallets captured, Overrides logged) equal the stored deal state. [Amended: product owner, spec-m3-f01]
**Definition of Done.** Global DoD (PRD §5.0) plus: Review matches inputs for the synthetic reference deal.

#### M3-F02 — Obligations resolution & overrides
| Attribute | Value |
|---|---|
| Module | M3-MOD-01 Review & Obligations |
| Type | Enhancement of M1-F13 (obligation evaluation becomes resolvable) |
| Priority (MoSCoW) | Must |
| Source | Scope Report › D-10, T3, T4, FR-03; WBS v3 › Sprint 6; Arch doc › SCO-FR-02/03/05; 05_AC › OB-01..06; UI deck 18-Nov › Step 6 Obligations [Amended: product owner, spec-m3-f02] |
| Depends on | M1-F13, M1-F10, M2-F12 |
| Status | Derived – non-workbook sources; Confirmed (D-012, D-023) |

**Business objective.** Make every jurisdiction-driven obligation explicit, resolvable or consciously overridden with evidence, so deployment and sign-off are explainable and auditable.
**Description & scope.** Step 6, before Review (Step 7). Jurisdiction-driven obligations list with status (open/met/overridden), resolve action (the user marks an obligation complete, which counts as met, only while the step that satisfies it is Complete), override of any obligation with mandatory commentary and an evidence file of at most 2 MB (all obligations can be overridden, D-023; an accepted override is final), the Override Commentary Register with the 'Overrides logged' count, and audit of every attempt. Only the Issuer (the single POV user) can write overrides. Out of scope: authoring new rules (see M3-F03). [Amended: product owner, spec-m3-f02]
**Sub-features.** M3-F02-SF01 Obligation list & status – M3-F02-SF02 Resolve obligation – M3-F02-SF03 Override with commentary and evidence – M3-F02-SF04 Refusal of incomplete override (missing commentary/evidence) – M3-F02-SF05 Override commentary register.
**User stories.** M3-F02-US01: As a Deal User, I want to see why each obligation exists, so that I can explain it. M3-F02-US02: As a Deal User, I want to override an obligation with commentary and evidence, so that exceptions are justified and auditable.
**Functional requirements.**
- FR-405 The step shall list the obligations derived under German law for the deal's jurisdiction profile, each with its mandatory/overridable status and a reason (Scope D-05, SCO-FR-02).
- FR-406 An obligation shall be marked complete by the user only while the step that satisfies it is Complete (Stakeholders for the Register Type obligation, Transfer Controls for the Whitelist Only obligation); otherwise the action is refused. A met obligation no longer blocks the deploy gate of M2-F13 (05_AC OB-06). [Amended: product owner, spec-m3-f02]
- FR-407 An override of any obligation shall be refused unless commentary and an evidence file (at most 2 MB) are supplied (Scope D-10, SCO-FR-03; T3; D-023). [Amended: product owner, spec-m3-f02]
- FR-408 Withdrawn (D-023): all obligations can be overridden, so no obligation is refused as non-overridable (Scope T4 is superseded); every override attempt, accepted or refused, is audited and only the Issuer can perform it.
- FR-409 Accepted overrides shall record commentary, evidence file reference, acting user and timestamp, store the evidence in S3 Object Lock and appear in an Override Commentary Register with an "Overrides logged" count on this step, which Review reads (05_AC OB-04); an accepted override is final and cannot be edited or withdrawn. [Amended: product owner, spec-m3-f02]
- FR-410 Override evidence files shall be limited to 2 MB and to PDF, PNG or JPEG (limits held as configuration) and parsed safely (S-08). [Amended: product owner, spec-m3-f02]
- FR-411 Each obligation shall display its source rule together with its explanation and mandatory/overridable status (D-012); the pending V3 requests to remove the rule source and to remap headings (CR-O1) are not adopted.
**Business rules.** BR-201 Every obligation may be overridden with mandatory commentary and evidence; the mandatory/overridable status is still displayed (D-023). Only the Issuer can write overrides and obligation content. BR-202 A mandatory obligation that is neither resolved nor overridden blocks deployment (see M2-F13) and sign-off. BR-203 Every obligation attempt (accepted or refused) is audited with the acting user. BR-204 Commentary is required and no minimum length is enforced (05_AC OB-02 not adopted). [Amended: product owner, spec-m3-f02]
**Inputs / outputs.** In: commentary text, evidence file. Out: override record, register entry, audit entries, updated obligation status/counters.
**Validations.** Commentary required; evidence file required; evidence file at most 2 MB and of an allowed type. [Amended: product owner, spec-m3-f02]
**Error handling & edge cases.** Missing commentary or evidence → refused with a specific reason; no whitelist-override warning is shown (05_AC OB-05 not included); if the satisfying step stops being Complete, a met obligation returns to open. [Amended: product owner, spec-m3-f02]
**UI/UX expectations.** Obligation cards with status, reason, resolve/override actions, override commentary register; Step 6, before Review (Step 7) and Smart Contract Code Preview (Step 8) (product owner answer, superseding the UI deck order of D-004). [Amended: product owner, spec-m3-f02]
**API / backend.** Long-running actions not required; evidence upload to S3 Object Lock; each change in one commit with pending audit row.
**Data.** Obligation, override (commentary, evidence reference, user, timestamp), register entry.
**Security & permissions.** POV single user (the Issuer) writes overrides; no roles or Viewer/Signer distinction (D-003, D-023).
**Change request not adopted.** CR-O1 (V3): removing the rule source and remapping headings is not adopted (D-012); the success factor "100% of obligations carry an explanation and a source rule" stands.
**Acceptance criteria.**
- M3-F02-AC01 (src Scope T3; P1): Given an obligation, When the user overrides without commentary, Then the override is refused; and When commentary and an evidence file are supplied, Then it is accepted and commentary, evidence, user and timestamp are recorded.
- M3-F02-AC02 (src Scope T4, as amended by D-023; P1): Given an obligation marked mandatory, When the user overrides it with commentary and evidence, Then the override is accepted, audited and the obligation no longer blocks; and When commentary or evidence is missing, Then it is refused with the reason shown and the attempt is audited.
- M3-F02-AC03 (src 05_AC OB-04; P2): Given an accepted override, When the register is opened, Then it shows the override and "Overrides logged = 1".
- M3-F02-AC04 (src Scope §5.3 / SC; P1; D-012): Given any obligation, When displayed, Then it carries an explanation (reason), its source rule and its mandatory/overridable status.
- M3-F02-AC05 (src 05_AC OB-06; P2): Given an obligation whose satisfying step is not Complete, When the user marks it complete, Then it is refused; and When the satisfying step is Complete, Then it is marked complete (met) and no longer blocks the deploy gate. [Amended: product owner, spec-m3-f02]
**Definition of Done.** Global DoD plus: negative tests for T3 (missing commentary/evidence) pass; evidence stored in Object Lock; audit rows linked to SCO-FR-03.

#### M3-F03 — Rule-pack list, versions & configuration view (Withdrawn)
| Attribute | Value |
|---|---|
| Module | M3-MOD-01 Review & Obligations |
| Type | Enhancement of M1-F13 |
| Priority (MoSCoW) | Won't (this release) |
| Source | Scope Report › D-20, D-06; WBS v3 › Gantt workstream D |
| Depends on | M1-F13 |
| Status | Withdrawn (D-038) |

**Description & scope.** Withdrawn: there is no rule engine and no rule packs, only German law (D-038), so there is nothing to list, version or configure. The ID is kept for traceability.
**Functional requirements.**
- FR-412 Withdrawn (D-038).
- FR-413 Withdrawn (D-038).
- FR-414 Withdrawn (D-038).
**Business rules.** BR-205 Withdrawn (D-038).
**Acceptance criteria.**
- M3-F03-AC01 Withdrawn (D-038).
- M3-F03-AC02 Withdrawn (D-038).
**Definition of Done.** Not applicable.

#### M3-F04 — Issuance sign-off & terms lock
| Attribute | Value |
|---|---|
| Module | M3-MOD-02 Sign-off |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | Scope Report › D-13; WBS v3 › Sprint 6; 05_AC › SO-01..08; AC-TRC-07; Discussions › V3 (Sign off Page); UI deck 18-Nov › Step 9 Sign-off |
| Depends on | M3-F01, M3-F02 |
| Status | Derived – non-workbook sources; Confirmed (D-003, D-024) |

**Business objective.** Freeze the agreed terms with a verifiable hash so the contract is generated from exactly what was approved.
**Description & scope.** Step 9, after the Smart Contract Code Preview (Step 8). Governance checklist acknowledgement, signer capture (the single POV user), timestamp, SHA-256 terms hash over the stored values of the five deal-setup steps (labelled 'Termsheet SHA'), deal lock. A signed deal is final: no reopen, no re-sign and no new hash; there are no sign-off states (blocked, ready, completed) in the UI. Out of scope: multi-party signature collection and role-based signers (D-003). [Amended: product owner, spec-m3-f03]
**Sub-features.** M3-F04-SF01 Governance checklist & acknowledgement – M3-F04-SF02 Sign and lock – M3-F04-SF03 Terms hash.
**User stories.** M3-F04-US01: As a Deal User, I want to sign off the deal and lock its terms, so that the contract reflects approved terms only.
**Functional requirements.**
- FR-415 "Sign and Lock" shall be enabled only after the governance acknowledgement is checked (05_AC SO-01).
- FR-416 Signer name shall come from the logged-in user and not be editable (SO-02).
- FR-417 Sign-off shall record signer, timestamp (UTC) and the terms SHA-256 hash (over the stored values of the five deal-setup steps: Termsheet, Jurisdictional Profile, Stakeholders, Transfer Controls and Allocation, in a fixed order) and lock the deal (WBS Sprint 6; SO-06). [Amended: product owner, spec-m3-f03]
- FR-418 After sign-off every upstream step shall be read-only with the message "This step is locked after the deal is signed off." (src AC-TRC-07); a signed deal is final: it cannot be reopened or signed again and no new hash is created. [Amended: product owner, spec-m3-f03]
- FR-419 Open mandatory obligations shall block sign-off (BR-202).
- FR-420 The Sign-off page shall label the hash as "Termsheet SHA" (Discussions V3, CR-S1 adopted by the product owner). [Amended: product owner, spec-m3-f03]
- FR-421 Withdrawn (D-024): the price-required-before-sign-off rule (05_AC SO-08/Q12) is not required beyond the M1/M2 workbooks.
**Business rules.** BR-206 Terms hash is SHA-256 over the stored values of the five deal-setup steps in a fixed order, recomputable from the stored terms to the same value and shown as 64 hexadecimal characters; the hash shown in the UI equals the hash embedded in generated code (05_AC SO-05). BR-207 Controls are included in the terms hash (05_AC TC-17; reused here from the 05_AC pack, D-025). [Amended: product owner, spec-m3-f03]
**Error handling & edge cases.** No role model in the POV, so no non-signer denial (SO-03 not applicable, D-003); the Smart Contract Code Preview (Step 8) comes before Sign-off and is available before signing (SO-07 not adopted; see M3-F05). [Amended: product owner, spec-m3-f03]
**Security & permissions.** Acting user recorded; deny-by-default.
**Acceptance criteria.**
- M3-F04-AC01 (src 05_AC SO-01; P1): Given the checkbox is unchecked, When the user views Sign and Lock, Then it is disabled; and When checked, Then enabled.
- M3-F04-AC02 (src 05_AC SO-02; P2): Given a logged-in user, When signing, Then signer name equals that user and is not editable.
- M3-F04-AC03 (src 05_AC SO-04 / AC-TRC-07; P1): Given a signed deal, When any upstream step is opened, Then fields are read-only and the lock message is shown.
- M3-F04-AC04 (src 05_AC SO-05; P1): Given sign-off, When the hash is displayed, Then it is the SHA-256 of the stored values of the five deal-setup steps and equals TERMS_HASH_SHA256 in generated code (see M3-F05). [Amended: product owner, spec-m3-f03]
- M3-F04-AC05 (src 05_AC SO-07, overridden by the product owner; P1): Given an unsigned deal, When the user views Step 8 "Smart Contract Code Preview", Then the preview is available with the terms hash and signer shown as not yet set (see M3-F05). [Amended: product owner, spec-m3-f03]
**Definition of Done.** Global DoD plus: terms hash reproducible from stored terms.

#### M3-F05 — Smart Contract Code Preview & export
| Attribute | Value |
|---|---|
| Module | M3-MOD-03 Contract Code |
| Type | Enhancement of M2-F12/M2-F14 (exposes back-end generation in the UI) |
| Priority (MoSCoW) | Must |
| Source | WBS v3 › Sprint 5 note, Sprint 7; 05_AC › CG-01..08; Scope Report › D-07/D-08; UI deck 18-Nov › Steps 8 and 10 |
| Depends on | M3-F04, M2-F12, M2-F14 |
| Status | Derived – non-workbook sources; Confirmed (D-019, D-028) |

**Business objective.** Show the user exactly the contract code and deployment record that follows from the signed terms.
**Description & scope.** Step 8 Smart Contract Code Preview, before Sign-off (versioned preview of the contract code: before sign-off built from the current stored terms with the terms hash and signer not yet set, after sign-off a new version embedding the signer and the terms hash; copy/download .sol, download one ZIP of the smart contract and the deployment configuration, export JSON after deployment) and Step 10 Code Deployment (deploy from the screen by sending the M2-F14 deployment request, display deployed address/explorer link). Contract generation uses pre-reviewed, obligation-selected modules; no free-form Solidity. Deployment is server-side through the M2-F14 request and the worker (no browser wallet flow) and wrong-network deployment is blocked by the M2-F14 chain-id guard (D-019). [Amended: product owner, spec-m3-f04]
**Sub-features.** M3-F05-SF01 Code preview – M3-F05-SF02 Copy/download .sol and ZIP – M3-F05-SF03 Export JSON – M3-F05-SF04 Deploy and deployment record. [Amended: product owner, spec-m3-f04]
**User stories.** M3-F05-US01: As a Deal User, I want to preview and export the contract generated from signed terms, so that I can verify it before relying on the deployed token.
**Functional requirements.**
- FR-422 The preview (Step 8) shall come before Sign-off and be versioned: before sign-off it shows code built from the current stored terms with the terms hash and signer not yet set; signing creates a new version that embeds the terms hash and signer; the latest version is shown (WBS Sprint 7). [Amended: product owner, spec-m3-f04]
- FR-423 Generated constants (ISIN, issuer LEI, currency, tranche issuance amount, terms hash) shall equal the stored terms, and the signed terms after sign-off (05_AC CG-01). [Amended: product owner, spec-m3-f04]
- FR-424 Transfer Controls shall be reflected in the generated code (whitelist check, lock-up until settlement + N days, freeze/forced transfer registrar-only where selected) (05_AC CG-03) – freeze, forced transfer and lock-up are stored as configuration only; on-chain enforcement is out of scope (D-026, D-028).
- FR-425 The user shall be able to copy code, download .sol, download one ZIP file holding the smart contract and the deployment configuration, and export JSON after deployment (address, chainId, tx hash, terms hash, dealId, trancheId, correlationId) (WBS Sprint 7; 05_AC CG-07/08). [Amended: product owner, spec-m3-f04]
- FR-426 Deployment from the screen shall send the M2-F14 deployment request and show its progress (the server signs through the worker; no browser wallet flow is built), shall be blocked on a network other than Polygon Amoy (chain id 80002) by the M2-F14 chain-id guard, and shall show network "Polygon", explorer "PolygonScan" and "Amoy Testnet" and the deployed address with its explorer link (Discussions V3; D-019); the chain adapter still isolates network and chain id. [Amended: product owner, spec-m3-f04]
- FR-427 Injected special characters in text fields shall be escaped so generated code compiles (05_AC TX-15/26; S-08).
**Business rules.** BR-208 Network is Polygon Amoy only; mainnet requires explicit controlled flag (S-02). BR-209 Mock/testnet labelling visible (S-19).
**Acceptance criteria.**
- M3-F05-AC01 (src 05_AC CG-01; P1): Given a deal before sign-off, When the preview is opened, Then constants equal the current stored terms and the terms hash and signer show as not yet set; and Given a signed deal, Then a new version embeds the signer and TERMS_HASH_SHA256 equal to the 'Termsheet SHA'. [Amended: product owner, spec-m3-f04]
- M3-F05-AC02 (src 05_AC CG-02; P1): Given generated code, When compiled, Then compilation succeeds.
- M3-F05-AC03 (src 05_AC CG-07; P2): Given a deployed contract, When Export JSON is selected, Then the file contains address, chainId 80002, tx hash, terms hash, dealId, trancheId and correlationId; and When the ZIP download is selected, Then one file holds the smart contract and the deployment configuration. [Amended: product owner, spec-m3-f04]
- M3-F05-AC04 (src Discussions V3; P2): Given the deployment screen, When displayed, Then network is labelled "Polygon", explorer link "PolygonScan" and testnet "Amoy Testnet".
- M3-F05-AC05 (src 05_AC CG-04; P2; D-019): Given a deployment request for a network other than Polygon Amoy (chain id 80002), When deploy is attempted, Then it is blocked by the M2-F14 chain-id guard. [Amended: product owner, spec-m3-f04]
**Definition of Done.** Global DoD plus: manual audit of the contract code with no high vulnerability (Slither is not run in CI; the audit record is the S-14 evidence); M3 security report pack (Wiz, Checkmarx, Dependabot, CodeQL) submitted (D-035). [Amended: product owner, spec-m3-f04]

#### M3-F06 — Mint preparation & readiness
| Attribute | Value |
|---|---|
| Module | M3-MOD-04 Mint |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | Scope Report › D-14, T9, T10; WBS v3 › Sprint 7; 05_AC › MI-01, MI-07, MI-08; UI deck 18-Nov › Step 11 Mint Preparation & Execution |
| Depends on | M3-F05, M2-F14, M2-F15 |
| Status | Derived – non-workbook sources; Confirmed (D-005) |

**Business objective.** Ensure minting happens only when the deal is signed, deployed and registered, for exactly the allocated supply.
**Description & scope.** Step 11 (preparation part). Readiness checks, mint instruction snapshot, supply = Final Issuance Amount × 10^18 wei (18 decimals), equal to the supply cap frozen at deployment. Out of scope: minting itself (M3-F07). [Amended: product owner, spec-m3-f05]
**Sub-features.** M3-F06-SF01 Readiness checks – M3-F06-SF02 Mint instruction snapshot – M3-F06-SF03 Supply reconciliation.
**User stories.** M3-F06-US01: As a Deal User, I want a readiness check and snapshot before mint, so that I mint the correct supply once.
**Functional requirements.**
- FR-428 Mint readiness shall require a signed deal, deployed suite, completed investor registration and reconciled allocation (05_AC MI-01). Readiness is these four conditions only (the seven UI-deck checks are test data fields and are not used); each shows met or not met, the state is READY only when all four are met, and the Mint action stays disabled until then. The page also shows token supply, issuance amount, executed-at time and transaction hash after execution (M3-F07). [Amended: product owner, spec-m3-f05]
- FR-429 A Mint Instruction Snapshot shall be shown only when READY, with the Deal ID, Tranche ID and Correlation ID, the deployed token address, the B&D wallet that receives the tokens, the supply in wei, the issuance amount and the 'Termsheet SHA' (MI-07). [Amended: product owner, spec-m3-f05]
- FR-430 The supply to mint shall be the Final Issuance Amount from the Allocation screen in wei (multiplied by 10^18) and shall equal the supply cap frozen at deployment; a supply that differs from the cap is not ready (SCO-FR-13; T10). [Amended: product owner, spec-m3-f05]
- FR-431 The mint API shall reject requests for an unsigned deal or a deal whose four readiness conditions are not all met, name the failed conditions and audit the refusal under the acting user (MI-08). [Amended: product owner, spec-m3-f05]
**Business rules.** BR-210 Supply is fixed at deployment as the Final Issuance Amount × 10^18 wei; mint above cap is impossible. [Amended: product owner, spec-m3-f05]
**Acceptance criteria.**
- M3-F06-AC01 (src T10; P1): Given a deployed suite, When supply is compared, Then supply equals the Final Issuance Amount × 10^18 wei and the supply cap frozen at deployment. [Amended: product owner, spec-m3-f05]
- M3-F06-AC02 (src 05_AC MI-01; P1): Given readiness checks not all met, When the user opens Mint, Then mint is not enabled.
- M3-F06-AC03 (src 05_AC MI-08; P1): Given an unsigned deal, When the mint API is called, Then it is rejected.
- M3-F06-AC04 (src 05_AC MI-07; P3): Given status READY, When opened, Then the Mint Instruction Snapshot is visible.
**Definition of Done.** Global DoD.

#### M3-F07 — Mint execution under B&D approval
| Attribute | Value |
|---|---|
| Module | M3-MOD-04 Mint |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | Scope Report › D-14, T9, S-04, S-15; Arch doc › SCO-FR-09, Sequence C; WBS v3 › Sprint 5–7; 05_AC › MI-02..06; UI deck 18-Nov › Step 11 |
| Depends on | M3-F06, M3-F15 |
| Status | Derived – non-workbook sources; Confirmed (D-016, D-017) |

**Business objective.** Mint the full supply once, to the B&D wallet only, after approval, with the mint indexed and auditable.
**Description & scope.** Step 11 (execution part). Explicit, final off-chain B&D approval in the workflow module followed by the Mint action (two clicks; D-017; no multi-signature in the POV), mint through the token-agent role of the single POV signing key (D-016), TokensMinted event indexing. [Amended: product owner, spec-m3-f06]
**Sub-features.** M3-F07-SF01 B&D approval – M3-F07-SF02 Mint transaction – M3-F07-SF03 Mint event indexing.
**User stories.** M3-F07-US01: As a Deal User, I want the full supply minted to the B&D wallet only after approval, so that no unapproved tokens exist.
**Functional requirements.**
- FR-432 Mint shall be refused without B&D approval (T9; SCO-FR-09); the approval is a separate explicit approve action available once the deal is READY, records the approver, UTC timestamp and snapshot values, is final (it cannot be withdrawn and a second approval request is refused), and enables the Mint action. [Amended: product owner, spec-m3-f06]
- FR-433 After approval the full supply shall be minted to the B&D wallet only (SCO-FR-09).
- FR-434 Mint shall be a long-running action returning 202 with an operation id; progress via SSE with polling fallback (Scope §3.3).
- FR-435 A double submission shall result in a single mint (05_AC MI-02) via a per-deal idempotency key, and a further mint request after a confirmed mint is refused; a reverted mint shows failed with no automatic retry, a send error is retried at most 3 times (M3-F15), and a manual retry button on a failed mint starts a new audited attempt under the same approval and is never available once a mint is confirmed. [Amended: product owner, spec-m3-f06]
- FR-436 Mint by a non-owner/non-token-agent shall revert; mint above cap shall revert (MI-05/06; S-15).
- FR-437 The TokensMinted event and tx hash shall be indexed (finalized blocks only) and recorded (WBS Sprint 7).
**Business rules.** BR-211 Only the token-agent role mints, using the single POV KMS key and only via signing policy (S-04; D-016). BR-212 Supply is minted once.
**Security & permissions.** Mint review gate: S-04 and S-15 passing for the mint path; approval is by the single POV user (D-003, D-017).
**Acceptance criteria.**
- M3-F07-AC01 (src T9; P1): Given no B&D approval, When mint is attempted, Then it is refused; and When the user approves and then mints, Then the full supply is minted to the B&D wallet and the mint event is indexed. [Amended: product owner, spec-m3-f06]
- M3-F07-AC02 (src 05_AC MI-02; P1): Given a double click on mint, When processed, Then one mint occurs; and Given a failed mint, When the user uses the manual retry button, Then a new audited attempt starts under the same approval. [Amended: product owner, spec-m3-f06]
- M3-F07-AC03 (src 05_AC MI-05/MI-06; P1): Given a non-owner caller or an amount above cap, When mint is attempted, Then the transaction reverts.
- M3-F07-AC04 (src 05_AC MI-03/MI-04; P1): Given a confirmed mint, When checked, Then totalSupply equals the supply in wei (Final Issuance Amount × 10^18) and all tokens are held by the B&D wallet. [Amended: product owner, spec-m3-f06]
**Definition of Done.** Global DoD plus: Hardhat invariant tests (S-15) and one QA check on Amoy; mint tx hash and approval record in evidence pack. [Amended: product owner, spec-m3-f06]

#### M3-F08 — Mock cash funding & gas top-up
| Attribute | Value |
|---|---|
| Module | M3-MOD-05 Settlement (DvP) |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | Scope Report › D-15; Arch doc › SCO-FR-10; WBS v3 › Sprint 4 (mock cash token + test wallets) |
| Depends on | M2-F15, M3-F15 |
| Status | Derived – non-workbook sources; Confirmed (D-015) |

**Business objective.** Provide settlement liquidity (EURD test cash token) and gas to registered investor wallets on testnet. [Amended: product owner, spec-m3-f07]
**Description & scope.** EURD replaces the mock cash token: one ERC-20 test token deployed once on Amoy, referenced by its configured address and mintable only by the platform minter; no separate mock cash contract is built. When the mint is confirmed, funding starts automatically and mints EURD to each registered investor wallet in an amount equal to its Allocation Amount in EURD's smallest unit (decimals read from the token); each registered investor wallet is topped up to 0.2 POL of testnet gas (the B&D wallet is not topped up). EURD is labelled as a testnet token, not real cash, in name or metadata. A wallet is funded once. There is no funding screen and no user retry button. [Amended: product owner, spec-m3-f07]
**Sub-features.** M3-F08-SF01 EURD funding – M3-F08-SF02 Gas top-up. [Amended: product owner, spec-m3-f07]
**User stories.** M3-F08-US01: As a Deal User, I want registered investor wallets funded with EURD and gas, so that trades can settle. [Amended: product owner, spec-m3-f07]
**Functional requirements.**
- FR-438 EURD shall be minted to each registered investor wallet automatically when the mint is confirmed, before settlement, in an amount equal to its Allocation Amount in EURD's smallest unit (decimals read from the token contract); a wallet already funded is not funded again (SCO-FR-10). [Amended: product owner, spec-m3-f07]
- FR-439 Testnet POL shall be topped up to 0.2 POL on each registered investor wallet when funding cash; a wallet already holding at least 0.2 POL is not topped up again and the B&D wallet is not topped up (Arch §4.3). [Amended: product owner, spec-m3-f07]
- FR-440 EURD shall be labelled as a testnet token, not real cash, in UI and contract name or metadata and never described as real cash (S-19). [Amended: product owner, spec-m3-f07]
- FR-440a Chain instructions (funding, mint, settlement) shall be signalled from the api to the worker through an SNS + SQS queue (D-015; Kafka/MSK dropped); the database row remains the source of truth and the queue only signals. The database-row hand-off model and the queue are both delivered in M3.
**Business rules.** BR-213 Only registered wallets are funded. BR-214 Funding runs as a ChainInstruction under signing policy; each wallet keeps a funding status (pending, funded or failed), a send error is retried at most 3 times, and a failed wallet stays failed until an operator acts. [Amended: product owner, spec-m3-f07]
**Acceptance criteria.**
- M3-F08-AC01 (src SCO-FR-10; P1): Given registered wallets, When funding is run, Then each registered investor wallet holds EURD equal to its Allocation Amount and at least 0.2 POL, the B&D wallet is not topped up and no wallet is funded twice. [Amended: product owner, spec-m3-f07]
- M3-F08-AC02 (src S-19; P2): Given the UI and token metadata, When viewed, Then EURD is labelled as a testnet token, not real cash. [Amended: product owner, spec-m3-f07]
**Definition of Done.** Global DoD.

#### M3-F09 — Settlement approval & trade grid
| Attribute | Value |
|---|---|
| Module | M3-MOD-05 Settlement (DvP) |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | WBS v3 › Sprint 7; Arch doc › SCO-FR-14, SCO-FR-18, Sequence D; Scope Report › D-16; 05_AC › SE-01, SE-02, SE-07, SE-10, SE-11; UI deck 18-Nov (Step 12 B&D Approval, Step 13 Initiate DVD Transaction, page 15 Investor Portal – reference only) |
| Depends on | M3-F07, M3-F08 |
| Status | Derived – non-workbook sources; Confirmed (D-018, D-020) |

**Business objective.** Present one trade per allocation and capture the approvals that precede atomic settlement.
**Description & scope.** Investor eligibility view (whitelist / eligibility registry), trade grid (one trade per allocation), B&D initiation, investor acceptance from the investor's own wallet, Awaiting acceptance state. Step 12 B&D Approval shows per investor the allocation, token quantity, LEI, investor-approved time, "Bonds to deliver" quantity, an Approve action and the status AWAITING B&D APPROVAL / B&D APPROVED; Step 13 Initiate DVD Transaction shows Total Supply, Total Trades, Settled and Pending counters, a trade grid (READY / SETTLED), Initiate Settlement (the deck's Open investor portal and Save Deal are not built; auto-save replaces Save Deal). There is no investor UI in the POV (D-020): investor acceptance is an on-chain action from the investor's own wallet (scripted EOA), not through the orchestrator; the deck's Investor Portal page (Connect Wallet; NOT INITIATED / SETTLED; "Settlement complete") is a reference mock only, and Connect Wallet is not built. The screen shows per trade the instructions for a scripted investor wallet, and the platform detects the investor's cash approval and acceptance from finalized chain events. The trade token quantity is its Allocation Amount in wei and the quantities sum to the minted supply; cash due is the Allocation Amount at par, 1:1 with the bond tokens, in EURD's smallest unit; an initiated trade not accepted within 3 days times out. [Amended: product owner, spec-m3-f08]
**Sub-features.** M3-F09-SF01 Trade grid – M3-F09-SF02 Pre-trade funds check – M3-F09-SF03 B&D initiation – M3-F09-SF04 Investor acceptance state – M3-F09-SF05 Allocation-change approval reset (not built). [Amended: product owner, spec-m3-f08]
**User stories.** M3-F09-US01: As a Deal User acting for B&D, I want to initiate a trade per allocation, so that settlement starts only when funds and approvals exist.
**Functional requirements.**
- FR-441 One trade shall exist per allocation, created when Step 12 opens after the mint is confirmed and funding is complete; its token quantity is its Allocation Amount in wei and the trade quantities sum to the minted supply (SCO-FR-14, Sequence D). [Amended: product owner, spec-m3-f08]
- FR-442 Before initiation a funds check shall verify that the investor's EURD balance and approval to the DVD Transfer Manager are each at least the cash due, which equals the Allocation Amount (par, 1:1 with the bond tokens) in EURD's smallest unit; a short trade or a missing approval shall be refused (SCO-FR-14; T13). [Amended: product owner, spec-m3-f08]
- FR-443 B&D initiation shall be signed with the B&D key via the worker; the trade shall then wait in "Awaiting acceptance" until investor acceptance appears on chain, detected from finalized chain events (no investor UI, no Connect Wallet) (SCO-FR-18). [Amended: product owner, spec-m3-f08]
- FR-444 Initiate Settlement shall be disabled until required approvals exist; investor approval alone is insufficient without B&D approval (05_AC SE-01/02).
- FR-445 A trade without investor acceptance shall remain in Awaiting acceptance and shall not block other trades (Scope risks); an initiated trade not accepted within 3 days (72 hours) of the confirmed initiation times out and is marked expired, without affecting other trades. [Amended: product owner, spec-m3-f08]
- FR-446 Withdrawn (product owner): not built, because the allocation is locked from sign-off and cannot change once an approval exists (05_AC SE-11). [Amended: product owner, spec-m3-f08]
- FR-447 A pending-trades counter shall be shown (SE-07).
**Business rules.** BR-215 The orchestrator never settles on behalf of the investor. BR-216 Eligible set = wallets on the whitelist / eligibility registry, i.e. registered wallets (SE-10; D-018).
**Acceptance criteria.**
- M3-F09-AC01 (src T13; P1): Given short cash or missing allowance, When a trade is initiated, Then it is refused by the pre-trade check.
- M3-F09-AC02 (src T13; P1): Given no investor acceptance, When time passes, Then the trade stays in Awaiting acceptance until the 3-day timeout, after which it expires without blocking other trades. [Amended: product owner, spec-m3-f08]
- M3-F09-AC03 (src 05_AC SE-01; P1): Given missing approvals, When the user views Initiate Settlement, Then it is disabled.
- M3-F09-AC04 (src 05_AC SE-11 replaced by the product owner; P1): Given the created trades, When the trade grid is shown, Then there is one trade per allocation row and the trade quantities sum to the minted supply (trade-to-allocation reconciliation). [Amended: product owner, spec-m3-f08]
**Definition of Done.** Global DoD.

#### M3-F10 — Atomic DvP execution
| Attribute | Value |
|---|---|
| Module | M3-MOD-05 Settlement (DvP) |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | Scope Report › D-16, T11, T12; Arch doc › SCO-FR-11, Sequence D; 05_AC › SE-03..06, SE-08 |
| Depends on | M3-F09 |
| Status | Derived – non-workbook sources; Confirmed (D-021) |

**Business objective.** Prove bond and cash move together or not at all, and only to eligible wallets.
**Description & scope.** DVD Transfer Manager swap in one transaction after investor acceptance and the Deal User's Settle click (no automatic swap; the cash leg is EURD at par, 1:1 with the bond tokens); ERC-3643 eligibility (whitelist / eligibility registry, D-018) enforced by the token against the Identity Registry and compliance; trade marked Settled. [Amended: product owner, spec-m3-f09]
**Sub-features.** M3-F10-SF01 Swap execution – M3-F10-SF02 Eligibility enforcement – M3-F10-SF03 Settled status.
**User stories.** M3-F10-US01: As a Deal User, I want each trade to settle atomically, so that no half-settled trades exist.
**Functional requirements.**
- FR-448 Each trade shall settle in one DVD Transfer Manager transaction, run when the Deal User clicks Settle on the trade after the investor's acceptance; any failed check reverts both legs (SCO-FR-11; T11). [Amended: product owner, spec-m3-f09]
- FR-449 A transfer to a wallet not in the Identity Registry shall revert on-chain (T12; S-15).
- FR-450 A trade shall be marked Settled once the swap is confirmed on finalized blocks (T11).
- FR-451 A second settlement of the same trade shall be rejected, the trade stays Settled and the repeat is counted as a failed attempt with the reason 'already settled' (05_AC SE-03). [Amended: product owner, spec-m3-f09]
- FR-452 Free transfer by an outsider wallet shall revert (05_AC SE-08).
- FR-453 The time from the investor's acceptance being finalized to the Settled status being shown is measured on Amoy and recorded against the target of under 60 s (confirmed, D-021); it is a target to record, not a pass condition. [Amended: product owner, spec-m3-f09]
**Business rules.** BR-217 Both tokens must be on the same chain (known limitation). BR-218 No custom DvP contract is written.
**Acceptance criteria.**
- M3-F10-AC01 (src T11; P1): Given funded cash, an investor cash approval, B&D initiation, investor acceptance and the Deal User's Settle click, When executed, Then bond and cash move in one transaction and the trade is Settled. [Amended: product owner, spec-m3-f09]
- M3-F10-AC02 (src T12; P1): Given a wallet not in the Identity Registry, When a trade is attempted, Then both legs revert.
- M3-F10-AC03 (src 05_AC SE-04; P1): Given a cash-leg failure, When settlement runs, Then no bonds move.
- M3-F10-AC04 (src 05_AC SE-03; P1): Given a settled trade, When settlement is re-triggered, Then it is rejected, the trade stays Settled and the repeat is counted as a failed attempt. [Amended: product owner, spec-m3-f09]
**Definition of Done.** Global DoD plus: Hardhat invariants "no partial DvP" and "unregistered transfer reverts" (S-15), with results in the InfoSec evidence pack. [Amended: product owner, spec-m3-f09]

#### M3-F11 — Settlement failure handling & retry
| Attribute | Value |
|---|---|
| Module | M3-MOD-05 Settlement (DvP) |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | Scope Report › D-17, §3.4, §5.4; Arch doc › SCO-FR-15, Sequence F; Success Factors › §3, §4.3 |
| Depends on | M3-F10, M3-F15 |
| Status | Derived – non-workbook sources |

**Business objective.** Make every failed trade explainable and recoverable without creating duplicates or partial settlement.
**Description & scope.** Reason codes, operator display, investor notification when funds are short, bounded automatic retry for infrastructure failures, operator re-trigger for business failures. The investor notification is an email-like message recorded in a log; the operator alert is a visible failure banner, a log entry and an email to the Deal User, with no external pager; an investor who does not accept within 3 days gives a failed trade ('not accepted in time') with no re-initiate path. [Amended: product owner, spec-m3-f10]
**Sub-features.** M3-F11-SF01 Reason codes – M3-F11-SF02 Operator notification – M3-F11-SF03 Infrastructure retry – M3-F11-SF04 Operator re-trigger.
**User stories.** M3-F11-US01: As a B&D operator, I want failed trades to show a reason code and a retry path, so that I can resolve and re-trigger them.
**Functional requirements.**
- FR-454 A failed trade shall be assigned a reason code (not eligible, missing cash approval, insufficient cash, insufficient inventory, already settled, not accepted in time, or infrastructure) and shown to the operator on Step 12 and Step 13 (SCO-FR-15). [Amended: product owner, spec-m3-f10]
- FR-455 Infrastructure failures (KMS/RPC) shall retry automatically up to 3 times; reverted transactions shall never auto-retry (Scope D-17, §3.4).
- FR-456 Business failures (cash, eligibility) shall be fixed by the operator, who re-triggers the same trade ID with a per-trade Retry button on Step 13; an expired trade ('not accepted in time') and a Settled trade have no Retry and there is no re-initiate path (Sequence F). [Amended: product owner, spec-m3-f10]
- FR-457 Withdrawn (product owner): the same-nonce re-send of a stuck or dropped transaction is not built; such a transaction shows as failed (Scope §3.4). [Amended: product owner, spec-m3-f10]
- FR-458 The investor shall be notified when funds are short by an email-like message recorded in a notification log the tester can inspect, and the trade shows 'notified' (Sequence F). [Amended: product owner, spec-m3-f10]
- FR-459 The seven failure scenarios (unregistered wallet, missing cash approval, insufficient cash, investor never accepts, RPC outage mid-settlement, duplicate retry, dropped tx shown as failed) shall each end with both legs reverted or nothing sent, and a path forward where one exists (Scope §5.4). [Amended: product owner, spec-m3-f10]
**Business rules.** BR-219 A retry never creates a second transaction (idempotency key). BR-220 Reverts raise a visible failure banner, a log entry and an email to the Deal User; there is no external pager. [Amended: product owner, spec-m3-f10]
**Acceptance criteria.**
- M3-F11-AC01 (src T12; P1): Given an ineligible trade, When it reverts, Then a reason code is shown and a retry path exists after correction.
- M3-F11-AC02 (src Scope §3.4; P1): Given an RPC failure, When sending, Then it retries up to 3 times and then surfaces failure.
- M3-F11-AC03 (src Scope §5.4; P1): Given each of the seven failure scenarios, When executed, Then both legs revert or nothing is sent and a path forward exists where one does. [Amended: product owner, spec-m3-f10]
**Definition of Done.** Global DoD.

#### M3-F12 — Hash-chained audit trail
| Attribute | Value |
|---|---|
| Module | M3-MOD-06 Audit, Reconciliation & Traceability |
| Type | Enhancement of M1-F11 (session/deal audit becomes tamper-evident) |
| Priority (MoSCoW) | Must |
| Source | Scope Report › D-19, S-11; Arch doc › SCO-FR-12, §8.1; Success Factors › §4.1 |
| Depends on | M3-F15 |
| Status | Derived – non-workbook sources; Confirmed (D-021, D-036) |

**Business objective.** Provide an append-only, tamper-evident record of every material event.
**Description & scope.** Pending audit rows written by the api in the same commit; worker appends hash-chained entries (previous SHA-256), anchors the latest hash to S3 Object Lock (governance mode), verify job on demand (no front end). The chain starts from a genesis entry (earlier M1 rows are left as they are). There is no audit screen or verify button; one export API takes a start date and an end date. [Amended: product owner, spec-m3-f11]
**Sub-features.** M3-F12-SF01 Pending audit rows – M3-F12-SF02 Hash-chained append – M3-F12-SF03 Anchoring – M3-F12-SF04 Verify job.
**User stories.** M3-F12-US01: As a reviewer, I want to verify the audit chain (through the verify job and the export API, with no screen), so that I can trust the record. [Amended: product owner, spec-m3-f11]
**Functional requirements.**
- FR-460 Every state change shall write a pending audit row in the same database transaction (Scope §3.3).
- FR-461 Only the worker shall append; each entry shall include the previous entry's SHA-256, FR link and tx hash where relevant, starting from a genesis entry (SCO-FR-12). [Amended: product owner, spec-m3-f11]
- FR-462 The application DB user shall have UPDATE and DELETE revoked on audit rows (S-11).
- FR-463 The latest hash shall be anchored to S3 Object Lock (governance mode) at the completion of each step (1 to 13), recording the step and the hash; retention is 90 days (confirmed, D-021). [Amended: product owner, spec-m3-f11]
- FR-464 An on-demand verify job (run through an API or command, with no front end) shall fail when any row is altered, deleted or re-ordered, name the first bad row, and compare the latest hash with the anchored copy (S-11 tamper test); one API shall export audit rows for a start date and an end date. [Amended: product owner, spec-m3-f11]
**Acceptance criteria.**
- M3-F12-AC01 (src S-11; P1): Given an audit row altered directly in the database by a privileged user, or rows deleted or re-ordered, When the verify job runs, Then it fails and names the first bad row. [Amended: product owner, spec-m3-f11]
- M3-F12-AC02 (src SCO-FR-12; P1): Given any state change, When committed, Then a pending audit row exists in the same commit and later a chained entry.
**Definition of Done.** Global DoD plus: tamper test evidence.

#### M3-F13 — Chain ↔ orchestrator reconciliation
| Attribute | Value |
|---|---|
| Module | M3-MOD-06 Audit, Reconciliation & Traceability |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | Scope Report › D-19, S-17; Arch doc › §8.2, Sequence E; WBS v3 › Sprint 7 |
| Depends on | M3-F15, M3-F12 |
| Status | Derived – non-workbook sources |

**Business objective.** Guarantee every issued instruction matches exactly one confirmed chain event.
**Description & scope.** Finalized-block indexer with PostgreSQL cursor; de-duplication by tx hash and log index; validation of receipts/logs against expected contract and event signature; reconciliation of deployment, registry, mint and settlement events.
**Sub-features.** M3-F13-SF01 Indexer – M3-F13-SF02 Matching – M3-F13-SF03 Mismatch alerts.
**User stories.** M3-F13-US01: As a reviewer, I want instructions matched to events, so that no on-chain action is unexplained.
**Functional requirements.**
- FR-465 The indexer shall read finalized blocks only and persist a cursor (§8.2).
- FR-466 The indexer shall treat the RPC provider as untrusted: verify contract and event signature, de-duplicate by tx hash and log index (S-17).
- FR-467 Every ChainInstruction shall match one event; missing or unexpected events on the deal's own contracts (including a successful outsider transfer) shall alert as a log entry and an email to the Deal User, with no external pager (§8.2). [Amended: product owner, spec-m3-f12]
- FR-468 Reconciliation shall cover deployment, registry, mint and settlement events (WBS Sprint 7); target 100% (Success Factors §4.3); it runs on demand per deal (API or command, no screen) and automatically when the last settlement is Settled, and each run writes its matched, missing and unexpected counts to the audit chain (M3-F12). [Amended: product owner, spec-m3-f12]
**Acceptance criteria.**
- M3-F13-AC01 (src S-17; P1): Given forged logs, When indexed, Then they are rejected.
- M3-F13-AC02 (src Success Factors §4.3; P1): Given a completed deal, When reconciled, Then 100% of instructions match an event.
**Definition of Done.** Global DoD.

#### M3-F14 — Traceability view
| Attribute | Value |
|---|---|
| Module | M3-MOD-06 Audit, Reconciliation & Traceability |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | Scope Report › T14, D-19; WBS v3 › Sprint 7 |
| Depends on | M3-F12, M3-F13, M3-F02 |
| Status | Derived – non-workbook sources |

**Business objective.** Let a reviewer trace one obligation from rule to capability to contract function to transaction hash.
**Description & scope.** API-only trace (no screen, panel, new step or Verify now action) of rule, capability, contract function and tx hash for a selected obligation. Obligations are off-chain, so the contract function and tx hash are stated as 'none (off-chain)'. [Amended: product owner, spec-m3-f13]
**Sub-features.** M3-F14-SF01 Obligation trace.
**User stories.** M3-F14-US01: As a reviewer, I want to trace an obligation end to end, so that I can prove explainability.
**Functional requirements.**
- FR-469 The system shall return, in order, for a selected obligation its rule, its capability where one exists, and its contract function and tx hash, which are stated as 'none (off-chain)' because obligations are off-chain and have no contract function or transaction; an overridden obligation returns its rule and override status only (T14). [Amended: product owner, spec-m3-f13]
- FR-470 The audit verify job shall pass for the traced deal, and the API response carries its verify result (T14). [Amended: product owner, spec-m3-f13]
**Acceptance criteria.**
- M3-F14-AC01 (src T14; P1): Given one off-chain obligation, When traced through the API, Then the rule and capability links are returned, the contract function and tx hash are 'none (off-chain)' and the verify job passes. [Amended: product owner, spec-m3-f13]
**Definition of Done.** Global DoD.

#### M3-F15 — Worker signing policy & ChainInstruction processing

| Attribute | Value |
|---|---|
| Module | M3-MOD-07 Chain instruction processing |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | Scope Report › D-18, S-03, S-04, S-16, §2.2, §3.3, §3.4; Architecture doc › FR-17, SCO-FR-17 |
| Depends on | M1-F14 |
| Moved | From M2 to M3 on 2026-12-09 (D-015); ids FR-321..FR-329, BR-140..BR-142 unchanged |
| Status | Derived – non-workbook sources |

**Business objective.** Make the worker the only component that signs and sends transactions, only under a strict policy, with safe and idempotent processing.
**Description & scope.** In scope: signing policy matching every request to a Queued ChainInstruction and limiting each request to the contracts and functions allowed for its role (a configured table of role against allowed contract and function, the role set by the instruction type), ChainInstruction lifecycle, idempotency key, one-commit rule, retry behaviour (the operator same-nonce re-send is not built), single sender per key. Out of scope: mint approval governance (M3), settlement instructions. Queue technology is SNS + SQS (D-015); the queue transport is introduced in M3, so in M2 the database row is the source of truth and the worker picks up Queued rows (the queue only signals the worker). One KMS key is used in the POV (D-016); the signing policy, not separate keys, limits each request to its allowed contracts and functions. [Amended: product owner, spec-m3-f14]
**Sub-features.**
- M3-F15-SF01 Signing policy – request-to-instruction match, role-to-contract/function policy table [Amended: product owner, spec-m3-f14]
- M3-F15-SF02 ChainInstruction lifecycle and retries
- M3-F15-SF03 Idempotency and single-commit rule
- M3-F15-SF04 Transaction safety – single sender, nonce management, finalized blocks

**User stories.**
- M3-F15-US01: As a security reviewer, I want the worker to sign only what policy allows, so that off-policy signatures are impossible.
- M3-F15-US02: As an operator, I want retries to never create duplicate transactions, so that deployment is safe.

**Functional requirements.**
- FR-321 (SF01): Every signing request must match a Queued ChainInstruction; anything else is refused and alerted (SCO-FR-17).
- FR-322 (SF01): Each request may call only the contracts and functions allowed for its role, from a configured table of role against allowed contract and function with the role set by the instruction type (one KMS key; for example the B&D role only the DVD Transfer Manager); an off-policy request is refused and alerted as a log entry and an email to the Deal User, with no external pager. [Amended: product owner, spec-m3-f14]
- FR-323 (SF01): No platform private key leaves KMS; only the worker IAM role has kms:Sign (S-03).
- FR-324 (SF02): A ChainInstruction progresses Queued (idempotency key saved) → Signed (nonce set, KMS signature) → Broadcast (hash saved, then sent) → Pending (waiting for receipt) → Confirmed (finalized, event indexed).
- FR-325 (SF02): A send error (KMS or RPC call failed) returns the instruction to Queued for retry, maximum 3.
- FR-326 (SF02): The operator re-send of a stuck or dropped transaction (timeout) with the same nonce and more gas is not built, and such a transaction shows as failed; a reverted transaction (status 0) is not retried and raises an alert and log. [Amended: product owner, spec-m3-f14]
- FR-327 (SF03): Every ChainInstruction carries an idempotency key saved at Queued; a retry never creates a second transaction (a replacement would reuse the same nonce, which applies only if a replacement is added; none is built). [Amended: product owner, spec-m3-f14]
- FR-328 (SF03): The api writes the business change, any Queued ChainInstruction and the pending audit row in the same database transaction; an instruction or audit entry exists if and only if the business change committed.
- FR-329 (SF04): A single sender per key is enforced (the worker holds a PostgreSQL advisory lock) and an instruction is marked Confirmed only after finalized blocks.

**Business rules.**
- BR-140: Only the worker signs, sends and appends to the audit log; the api records intent and never touches KMS or the chain.
- BR-141: Long-running actions return 202 with an operation id (Scope §3.3).
- BR-142: Retries are bounded at 3; reverts are never auto-retried; business failures are fixed by the operator.

**Inputs / outputs.** In: Queued ChainInstructions. Out: tx hashes, status transitions, alerts.
**Validations.** Policy check on every signing request.
**Error handling & edge cases.** Hand-off: the database-row hand-off and SNS + SQS signalling are both delivered in M3 (D-015); this feature (moved from M2, D-015) delivers the ChainInstruction lifecycle, signing policy, database-row hand-off and queue. One KMS key in the POV (D-016).
**API / backend.** `chain` module (api: intake; worker: sign, send, index). No API contract defined in sources.
**Data.** ChainInstruction (status, idempotency key, nonce, tx hash).
**Security & permissions.** Negative tests: off-policy request refused and alerted (S-04); integration tests against a local Hardhat node (S-16); no key material in logs (S-12).
**Acceptance criteria.**
- M3-F15-AC01 (src D-18, S-04; derived): Given a signing request that does not match a Queued ChainInstruction or targets a contract or function not allowed for its role, When the worker evaluates it, Then it is refused and an alert is raised. [Amended: product owner, spec-m3-f14]
- M3-F15-AC02 (src S-16, §3.4; derived): Given a Queued ChainInstruction, When it is processed and retried after a send error, Then it follows Queued → Signed → Broadcast → Pending → Confirmed, retries at most 3 times, never creates a second transaction and marks Confirmed only after finalized blocks. Queue is SNS + SQS from M3 (D-015); one KMS key (D-016).

**Definition of Done.** Global DoD (PRD §5.0) plus: negative signing-policy tests and local Hardhat integration tests green; restart and stuck-transaction runbooks available before M3 exit.

---

### M4 — Hardening, UAT & PoV Acceptance

M4 (WBS v3: Sprint 8–10, milestone 22-Jan-2027) proves the complete journey with S&P users, closes security findings and hands over. M4 introduces **no new end-user functionality**; it validates M1–M3 and delivers acceptance evidence. Requirements are **derived** from the WBS v3, Scope Report §5/§7, Success Factors (doc 03) and Environment Readiness (doc 04). UAT scripts are the acceptance-criteria scripts (05_AC pack and the M1/M2 workbooks), which are the only reference for UAT; T1–T14 scheduling follows WBS v3 (D-030). Dates follow WBS v3 (22-Jan-2027; D-029).

#### Modules
- M4-MOD-01 UAT & Acceptance
- M4-MOD-02 Security & Licence Closure

#### Out of scope (D-028)
Stretch items (on-chain freeze/pause/forced transfer, on-chain lock-up, post-mint inventory migration, second jurisdiction, OpenZeppelin Defender or review) are not applicable and are out of scope; no stretch table is maintained.

#### M4-F01 — UAT environment readiness & build freeze
| Attribute | Value |
|---|---|
| Module | M4-MOD-01 UAT & Acceptance |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | WBS v3 › Sprint 8; Environment Readiness › §1, §4, §7; Scope Report › §6.1, §7.2 |
| Depends on | M1-F14, M3-F14 |
| Status | Derived – non-workbook sources |

**Business objective.** Give S&P users a stable, seeded UAT environment frozen for sign-off.
**Description & scope.** UAT build frozen and deployed after code freeze (from 04-Jan-2027), smoke tested, with synthetic test data, a funded deployer wallet, B&D wallet and EURD holder, and Okta users; promotion dev → QA → UAT via CI/CD only; change freeze during sign-off; seed/reset script. Hosting and tooling per D-031: ECS, Java 21, IHS Markit Artifactory (registry), Checkmarx, IaC Terraform, internal ALB. [Amended: product owner, spec-m4-f01]
**Sub-features.** M4-F01-SF01 UAT deployment & smoke test – M4-F01-SF02 Test data, wallets & Okta users – M4-F01-SF03 Reset and freeze procedure.
**User stories.** M4-F01-US01: As an S&P UAT tester, I want a stable seeded environment, so that I can execute T1–T14 unaided.
**Functional requirements.**
- FR-600 The UAT build shall be promoted unchanged from the image built once per commit (Scope §6.2) and pass a smoke test before UAT starts.
- FR-601 UAT shall contain synthetic data only (S-01). Investor wallets are generated per run and funded by the M3-F08 flow; UAT setup funds only the deployer wallet, the B&D wallet and the EURD holder with POL (Scope §5.4). [Amended: product owner, spec-m4-f01]
- FR-602 A UAT reset-to-seeded-state procedure shall exist (runbook, Scope §6.5): it restores the database to the clean seeded state, leaves the on-chain contracts alone and generates new test wallets. [Amended: product owner, spec-m4-f01]
- FR-603 A change freeze shall apply during sign-off (doc 04 §1): the CI/CD pipeline blocks promotion to UAT unless a named approver lifts the freeze, and every lift is recorded. [Amended: product owner, spec-m4-f01]
**Business rules.** BR-300 No new scope is introduced during UAT (WBS planning assumptions); changes follow change-request governance.
**Acceptance criteria.**
- M4-F01-AC01 (src WBS Sprint 8; P1): Given the frozen build, When deployed to UAT, Then the smoke test passes.
- M4-F01-AC02 (src Scope §6.5; P2): Given a used UAT environment, When the reset runbook is executed, Then the environment returns to the clean seeded state.
**Definition of Done.** Global DoD plus: runbooks documented.

#### M4-F02 — UAT Wave 1: deal setup through mint (T1–T10)
| Attribute | Value |
|---|---|
| Module | M4-MOD-01 UAT & Acceptance |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | WBS v3 › Sprint 9; Scope Report › §5.2 (T1–T10); Success Factors › §3, §6.1 |
| Depends on | M4-F01 |
| Status | Derived – non-workbook sources |

**Business objective.** Demonstrate that an S&P business user can complete the flow from deal creation to mint unaided.
**Description & scope.** S&P users execute T1–T10 (deal creation, jurisdiction profile, override, non-overridable rule, allocation validation, investor registration, deployment validation, deployment, mint governance, quantity) against agreed scripts, with daily triage and RC2.
**Sub-features.** M4-F02-SF01 Scripted execution – M4-F02-SF02 Daily triage & defect fixing.
**User stories.** M4-F02-US01: As an S&P UAT tester, I want to run T1–T10 myself, so that I can confirm the product meets the agreed criteria.
**Functional requirements.**
- FR-604 T1–T10 shall be executed by S&P users from a clean deploy (Scope §5.5; Success Factors §3).
- FR-605 Test-to-milestone mapping follows WBS v3 (Wave 1 = T1–T10); the acceptance-criteria scripts are the only reference for UAT scripts, and the Scope Report mapping is superseded (D-030); UAT scripts are the acceptance-criteria scripts only.
- FR-606 Defects shall be triaged daily by the S&P tester lead and the delivery team; no critical/high defect shall remain open at exit and each medium defect shall have a fix date agreed in triage (Scope §5.5). Severities: critical blocks a test with no workaround; high is a wrong result or data loss with a workaround; medium is cosmetic or minor wrong behaviour; low is anything else. Wave 1 exit is a recorded review with S&P listing each result of T1–T10 and the open defects. [Amended: product owner, spec-m4-f02]
**Acceptance criteria.**
- M4-F02-AC01 (src Scope §5.2; P1): Given the scripts T1–T10, When executed by S&P users in UAT, Then each passes with evidence (screenshots, tx hashes).
- M4-F02-AC02 (src Scope §5.5; P1): Given the Wave 1 exit, When reviewed, Then no critical or high defect is open and medium defects have a named fix date.
**Definition of Done.** Global DoD plus: evidence attached per test.

#### M4-F03 — UAT Wave 2: atomic settlement (T11–T14)
| Attribute | Value |
|---|---|
| Module | M4-MOD-01 UAT & Acceptance |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | WBS v3 › Sprint 10; Scope Report › §5.2 (T11–T14), §5.4; Success Factors › §3, §4 |
| Depends on | M4-F02, M3-F11, M3-F14 |
| Status | Derived – non-workbook sources |

**Business objective.** Demonstrate atomic DvP, eligibility enforcement, failure reversion/retry and end-to-end traceability to S&P.
**Description & scope.** T11 atomic DvP of eligible trades, T12 non-eligible trade reverted/notified/retried, T13 approval/funds failure, T14 traceability; reconciliation validated; seven failure scenarios (the investor-never-accepts scenario uses the simulated clock of the M3 tests, switched on only for that scenario); at least 5 trades settled, 5–10 investors (Success Factors §3). [Amended: product owner, spec-m4-f03]
**Sub-features.** M4-F03-SF01 DvP and failure scenarios – M4-F03-SF02 Traceability and reconciliation validation.
**User stories.** M4-F03-US01: As an S&P UAT tester, I want to see settlement succeed and fail safely, so that I can trust atomicity.
**Functional requirements.**
- FR-607 T11–T14 shall be executed by S&P users with settlement and reversion tx hashes, the retry record, the trace API response and the reconciliation response as evidence (WBS Sprint 10). The investor's approval and acceptance use the provided scripted investor wallet script, run once per investor wallet. The T14 trace evidence is the API response for one off-chain obligation ('none (off-chain)' for the function and transaction, with a passing verify result), not a transaction hash link. [Amended: product owner, spec-m4-f03]
- FR-608 Volume targets shall be met: ≥1 deal end to end, German law only (no rule engine), 5–10 investors registered, ≥5 trades settled, 7/7 failure scenarios, 14/14 tests (Success Factors §3).
- FR-609 Safety metrics shall show zero partial settlements, zero ineligible transfers, zero mints above cap, zero unapproved mints, zero off-policy signatures, zero duplicates (Success Factors §4.2), each shown from the audit export, the failure records and the verify result of the deal. [Amended: product owner, spec-m4-f03]
**Acceptance criteria.**
- M4-F03-AC01 (src Scope T11–T14; P1): Given the scripts T11–T14, When executed in UAT, Then each passes with evidence.
- M4-F03-AC02 (src Success Factors §4.2; P1): Given all failure scenarios, When executed, Then zero partial settlements occur.
- M4-F03-AC03 (src Success Factors §4.3; P1): Given the completed deal, When reconciliation runs, Then 100% of ChainInstructions reconcile to an event.
**Definition of Done.** Global DoD plus: UAT exit sign-off.

#### M4-F04 — End-to-end hardening & regression
| Attribute | Value |
|---|---|
| Module | M4-MOD-01 UAT & Acceptance |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | WBS v3 › Sprint 8, Sprint 10; Scope Report › §5.1, §5.5; Success Factors › §4.3 |
| Depends on | M3-F14 |
| Status | Derived – non-workbook sources |

**Business objective.** Ensure the whole Deal Calendar + issuance journey (including settlement failure/reversion/retry) is stable before and during UAT.
**Description & scope.** End-to-end hardening across Deal Calendar and all steps; regression against acceptance scripts T1–T14; final regression and release freeze. Remediation of security findings and the InfoSec re-check are in M4-F05. [Amended: product owner, spec-m4-f04]
**Sub-features.** M4-F04-SF01 Regression suite – M4-F04-SF02 Nightly Playwright stability – M4-F04-SF03 Release freeze.
**User stories.** M4-F04-US01: As a QA lead, I want automated regression of the full flow, so that releases do not regress behaviour.
**Functional requirements.**
- FR-610 Regression shall run T1–T14 (Playwright Java with BDD) against the target environment from a clean deploy (WBS Sprint 8): nightly on QA and once on UAT after the freeze, driving investor actions through the scripted wallet and the 3-day timeout through the simulated clock. [Amended: product owner, spec-m4-f04]
- FR-611 The nightly Playwright run shall exceed 90% stability in the final two sprints (Success Factors §4.3); a night is stable if the whole suite passes on its first attempt, and stability is stable nights divided by nights run, with no re-run counted as a pass. [Amended: product owner, spec-m4-f04]
- FR-612 A demonstration run of 15 minutes shall complete cleanly (Scope §7.2): a timed run of the seeded synthetic demo deal, from deal creation through settlement, on the release candidate, with scripted investor actions and the timeout scenario excluded. [Amended: product owner, spec-m4-f04]
**Acceptance criteria.**
- M4-F04-AC01 (src Success Factors §4.3; P2): Given the final two sprints, When nightly runs are summarised, Then stability is above 90%.
- M4-F04-AC02 (src Scope §7.2; P1): Given the release candidate, When the 15-minute demo is run, Then it completes without failure.
**Definition of Done.** Global DoD.

#### M4-F05 — InfoSec re-check & findings closure
| Attribute | Value |
|---|---|
| Module | M4-MOD-02 Security & Licence Closure |
| Type | Enhancement of M2-F17 |
| Priority (MoSCoW) | Must |
| Source | Scope Report › §4.2, S-15; WBS v3 › Sprint 7, 9, 10; Success Factors › §4.3 |
| Depends on | M2-F17, M3-F07 |
| Status | Derived – non-workbook sources |

**Business objective.** Close all security findings raised at the M2 review and confirm all controls pass.
**Description & scope.** Re-check pack, closure log for every M2 finding, remediation of security findings (moved from M4-F04), and contract security evidence for the mint and DvP paths (the Hardhat tests of M3-F10 and M3-F15 with results in the pack, plus the manual audit record of the contract code showing no high vulnerability). A finding is closed when it is fixed and the tool re-scan no longer shows it, or accepted with a reason by the product owner. A security report pack is submitted at each milestone from M2 onwards (M2, M3, M4), generated via Wiz, Checkmarx, Dependabot and CodeQL (D-035); the M4 re-check pack and closure log cover all prior findings. [Amended: product owner, spec-m4-f05]
**Sub-features.** M4-F05-SF01 Re-check evidence – M4-F05-SF02 Closure log.
**User stories.** M4-F05-US01: As S&P InfoSec, I want evidence that findings are closed, so that I can approve the PoV.
**Functional requirements.**
- FR-613 All controls S-01..S-19 shall pass at the re-check; all M2 findings shall be closed with a closure log (Scope §4.2) prepared by the delivery team's security owner and signed by the product owner. [Amended: product owner, spec-m4-f05]
- FR-614 Zero open high findings from CodeQL shall exist at the re-check (Success Factors §4.3); the milestone security report is generated via CodeQL, Wiz, Checkmarx and Dependabot only (D-035), plus the manual audit of the contract code showing no high vulnerability; Slither is not run in CI. [Amended: product owner, spec-m4-f05]
**Acceptance criteria.**
- M4-F05-AC01 (src Scope §4.2; P1): Given the re-check pack, When reviewed by S&P InfoSec, Then every M2 finding has a closure entry and no high finding is open.
**Definition of Done.** Global DoD plus: updated reports attached.

#### M4-F06 — PoV sign-off, evidence pack & handover
| Attribute | Value |
|---|---|
| Module | M4-MOD-01 UAT & Acceptance |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | WBS v3 › Sprint 10; Scope Report › §5.5, §7.3; Success Factors › §6 |
| Depends on | M4-F03, M4-F05, M4-F07 |
| Status | Derived – non-workbook sources |

**Business objective.** Formally close the PoV with an auditable evidence pack and a clean handover.
**Description & scope.** UAT exit, PoV sign-off, evidence pack (recorded demonstration, tx hashes, test results, audit anchor), runbooks, handover documents (as-built architecture, deployment and operations guide, security pack reference, known limitations, and the list of decisions that differ from the original requirements), closing demo; external wording approved by the client and matching what was built. [Amended: product owner, spec-m4-f06]
**Sub-features.** M4-F06-SF01 Evidence pack – M4-F06-SF02 Handover documents and runbooks – M4-F06-SF03 Closing demo and sign-off.
**User stories.** M4-F06-US01: As an S&P sponsor, I want a complete evidence pack, so that I can approve the PoV.
**Functional requirements.**
- FR-615 The evidence pack shall contain the recorded demonstration (a screen recording of the closing demonstration on UAT), tx hashes, test results and audit anchor evidence (the S3 anchor hashes per step, the passing verify result and the audit export of the demo deal) (Scope §5.5), and includes the SBOM and licence scan results of M4-F07 by reference. [Amended: product owner, spec-m4-f06]
- FR-616 Runbooks (reset environment; redeploy suite; recover stuck transaction; rotate secret/KMS key; restart worker; re-drive instructions; switch chain adapter) shall be delivered (Scope §6.5). 'Recover stuck transaction' describes the failed-and-retry behaviour as built, with no same-nonce re-send; 'switch chain adapter' covers pointing the platform at a different RPC provider or chain configuration, with no new adapter. [Amended: product owner, spec-m4-f06]
- FR-617 External wording shall be approved by S&P before release (Scope §7.3).
- FR-618 Withdrawn (D-034): ROI is out of scope.
**Acceptance criteria.**
- M4-F06-AC01 (src Success Factors §6.2; P1): Given UAT exit, When reviewed, Then T1–T14 pass with no critical/high defects, InfoSec re-check is closed and the evidence pack, runbooks and handover documents are delivered.
**Definition of Done.** Global DoD plus: sign-off block executed by both parties (the S&P sponsor and the NTT DATA delivery lead, as a signed document kept in the evidence pack). [Amended: product owner, spec-m4-f06]

#### M4-F07 — Open-source licence compliance gate
| Attribute | Value |
|---|---|
| Module | M4-MOD-02 Security & Licence Closure |
| Type | New |
| Priority (MoSCoW) | Must |
| Source | ERC3643 Architecture and Legal Disposition (GPL-3.0 T-REX); Scope Report › §8.2 |
| Depends on | M2-F14 |
| Status | Derived – non-workbook sources |

**Business objective.** Keep POV use of T-REX within the GPL-3.0 branch, exclude NonCommercial-licensed modules and enable S&P's production-implementation decision.
**Description & scope.** SPDX licence scan and release gate in the pipeline; SBOM for the smart-contract layer in the evidence pack; NTT DATA-authored compliance modules replace the eleven shipped NonCommercial T-REX modules; off-platform processes remain separate works (no GPL Solidity compiled or linked into them). The production-implementation gate decision (OpenZeppelin MIT preferred, Tokeny commercial, CMTAT fallback) is owned by S&P (confirmed, D-022).
**Sub-features.** M4-F07-SF01 SPDX scan and release gate – M4-F07-SF02 SBOM – M4-F07-SF03 Production-implementation gate evidence.
**User stories.** M4-F07-US01: As S&P Legal, I want licence compliance enforced by the build, so that no NonCommercial code is shipped.
**Functional requirements.**
- FR-619 The build shall fail when any NonCommercial-licensed file is present (SPDX scan and release gate). The scan covers all Solidity sources and the vendored contract dependencies in the repository and fails when any file carries an SPDX identifier containing NonCommercial or a similar non-open term, or no SPDX identifier; a failing scan blocks promotion in every environment with no override. [Amended: product owner, spec-m4-f07]
- FR-620 An SBOM for the smart-contract layer shall be produced in the evidence pack: a CycloneDX SBOM listing each contract dependency, its version and its licence, regenerated on each release candidate and added to the SBOM that M1-F14 already generates. [Amended: product owner, spec-m4-f07]
- FR-621 NTT DATA shall present evidence, per-route cost and a recommendation at the production-implementation gate; S&P decides.
**Business rules.** BR-301 T-REX under GPL-3.0 is used for the testnet POV only. BR-302 Legal interpretation rests with S&P Legal.
**Acceptance criteria.**
- M4-F07-AC01 (src Legal Disposition › Controls; P1): Given a build containing a NonCommercial-licensed file, When the SPDX scan runs, Then the release gate fails.
- M4-F07-AC02 (src Legal Disposition › Controls; P2): Given the evidence pack, When reviewed, Then an SBOM for the contract layer is included.
**Definition of Done.** Global DoD.


---

## 6. Non-Functional Requirements
The full register (status, source, verification, milestone) is maintained in `/docs/06-quality/NFR.md`. Status legend: **Confirmed** (stated as a requirement/control), **Confirmed (D-021)** (targets formerly "to confirm with S&P", now accepted), **Recommendation**, **TBD**.
| Category | NFR IDs | Headline | Status |
|---|---|---|---|
| Performance | NFR-001..003 | <30 min termsheet→deployed suite (user time); <2 min deployment confirmation; <60 s settlement confirmation | Confirmed (D-021) |
| Explainability | NFR-004 | 100% of obligations carry an explanation (source rule and explanation shown, D-012) | Confirmed (D-021) |
| Scalability | NFR-005 | api scales out; one worker bounded by RPC rate limits | Confirmed (SCO NFR-05) |
| Security | NFR-006..021 | KMS-only keys, worker-only signing under policy, TLS/private subnets, deny-by-default, validated inputs, secrets management, testnet-only guard, hardened browser, safe logging, supply-chain scanning, transaction safety, untrusted RPC, rate limiting, testnet/mock labelling | Confirmed (Scope §4 S-01..S-19) |
| Authentication & authorization | NFR-008, NFR-009 | Okta OIDC with short-lived tokens; deny-by-default; acting user on every write | Confirmed |
| Data privacy | NFR-012 | Synthetic/masked data only; no PII | Confirmed |
| Availability & reliability | NFR-022, NFR-018 | Single region; single worker with advisory lock; restart/replay runbooks; no availability SLA stated | Confirmed (mechanisms) / TBD – deferred by owner (SLA, D-037) |
| Audit logging | NFR-023 | Append-only, hash-chained, anchored to S3 Object Lock; verify job | Confirmed |
| Monitoring | NFR-024 | Alarms for failed/stuck tx, reconciliation mismatch, failed audit verify, off-policy signing, consumer/indexer lag, API error rate | Confirmed (Scope §6.4) |
| Maintainability | NFR-025, NFR-030 | Modulith boundaries enforced in build; contract-first API; Flyway; licence gate | Confirmed |
| Accessibility | NFR-026 | No source requirement | TBD – deferred by owner (D-037) |
| Backup & recovery | NFR-027 | Daily RDS snapshot (+PITR in doc 04); demo state reproducible from seed script; Multi-AZ for UAT subject to cost | Confirmed (D-021) |
| Quality | NFR-028, NFR-029 | 100% reconciliation, zero partial settlements, >90% nightly E2E stability | Confirmed (D-021) |

---

## 7. Data & Integration Requirements

### 7.1 Core business entities
Entities and attributes below are those evidenced in the sources; no schema is invented. Modules refer to each other's records by ID only.
| Entity (owner module) | Evidenced attributes / notes | Lifecycle |
|---|---|---|
| Deal (deal) | Deal ID, Correlation ID, Issuer, Governing Law ("German Law", fixed), Stage (TERMS, OBLIGATIONS, SETTLEMENT per AC-CAL-01), Status (DRAFT, SIGNED), Updated | Draft → Signed (terms locked) |
| Tranche / Termsheet (deal) | Tranche ID, ISIN, Issuer Name, Issuer LEI, Bill & Deliver Agent LEI (optional), Expected Tranche Issuance Amount (whole digits), Minimum and Multiple (thousands), Reoffer Price (% of par), Fixed Coupon Rate (decimal), Trade/Settlement Date (auto), Maturity Date, Offering Type (Domestic, Regulation S), Governing Law (German law), Product Type (Corporate Bonds, Structured Notes, Syndicated Loan), Use of Proceeds (nine ICMA categories), DLT block (Blockchain/Platform EVM, Network TestNet (Amoy), platform operator, Smart Contract Type ERC-3643, Token Type Security), Derived instrument name | Created with deal; locked at sign-off |
| Jurisdiction profile (rules) | Tokenized/DLT Bond (Yes required), Token Representation Model, Register Type, Transferability Model; obligations total/blocking | Persisted per deal; evaluated by the German-law obligations logic |
| German-law obligation set | eWpG/BaFin obligations (source rule, status, reason) | Static extract loaded by seed script |
| Obligation / Override (rules) | Mandatory/overridable status, reason, commentary, evidence file, user, timestamp | Open → met / overridden |
| Stakeholder (deal/workflow) | Seven role cards: Stakeholder Name, LEI, Wallet Address (EVM); role names per D-032 | Per deal |
| Transfer controls (workflow) | Eligibility Policy (Professional Only), Lock-up Days (0), Transfer Notes (≤128), Wallet Registration Required, Freeze Wallet Capability, Forced Transfer Capability | Per deal; read-only after sign-off |
| Allocation (allocation) | Allocation ID, Version, Source (IssueBook), Date&Time, Pricing/Trade/Settlement Date, Final Issuance Amount, rows (Investor ID, Investor Name, Allocation Amount, Investor Wallet Address, Investor LEI optional), reconciliation MATCH/MISMATCH | Draft until final |
| Capability manifest / contract package (contract) | Five capabilities; ABI; deploy script | Assembled once mandatory obligations resolved |
| Deployment record (contract/chain) | Suite addresses, deployment ID, tx hash, timestamp | Per deal |
| Investor registration (allocation/chain) | Identity, eligibility claim, Identity Registry entry, tx hashes | Per wallet |
| Mint request, Trade (workflow/settlement) | Approval, mint tx, TokensMinted event; trade states Awaiting acceptance, Settled, failed with reason code | Per allocation |
| ChainInstruction (chain) | Idempotency key, nonce, status Queued → Signed → Broadcast → Pending → Confirmed | Retry max 3; revert no retry |
| Audit entry (audit) | Previous SHA-256, FR link, tx hash, acting user | Append-only |
| Indexer cursor (chain) | Finalized block cursor; de-dup by tx hash and log index | — |
Data ownership: each module owns its schema; the worker alone writes the audit log and chain-derived state. Retention: audit anchor retention 90 days (Confirmed, D-021); other retention TBD – deferred by owner (D-037).

### 7.2 Data validation
Field-level validation is specified per feature (Section 5) and is authoritative on the server. Notable shared rules: ISIN (12 chars, modulus-10 check digit); LEI (20 chars = 18 alphanumeric + 2 digits, not an ISO 17442 checksum – D-024); EVM wallet (0x + 40 hex; zero address rejected; EIP-55 checksum not specified in M2 – D-025); amounts in whole digits; Minimum/Multiple in whole thousands; allocation total must reconcile to Final Issuance Amount (supply = Final Issuance Amount × 10^18 wei, 18 decimals – M2-F14, M3-F06). [Amended: product owner, cross-cutting]

### 7.3 External integrations
| Integration | Purpose | Milestone | Notes |
|---|---|---|---|
| Okta (OIDC) | Authentication | M2 (demo credentials in M1) | M2 workbook is authoritative (D-014); tenant/clientID/redirect set at build |
| Polygon Amoy via RPC provider | Chain access | M2→ | Provider and funding route open; treated as untrusted (S-17) |
| AWS KMS | Signing keys (secp256k1, multi-region) | M2→ | One key in the POV (D-016); role separation by signing policy |
| AWS Secrets Manager, S3 Object Lock, RDS, ECS/ECR, CloudFront/WAF/Route 53/ALB | Platform | M1→ | ECS, Java 21, IHS Markit Artifactory (registry), internal ALB, Terraform IaC (D-031); Checkmarx scanning |
| Queue (SNS + SQS) | api→worker signal | M3 | SNS+SQS adopted, Kafka/MSK dropped (D-015); queue and DB-row hand-off both in M3 |
| CloudWatch, CloudTrail, Splunk (OTel) | Logs, metrics, alarms | M1→ | Splunk endpoints from S&P |
| Security scanners (Wiz, Checkmarx, Dependabot, CodeQL) | Security report pack at M2, M3 and M4 | M2→ | Reports submitted at each milestone (D-035) |
| GitHub Actions | CI/CD | M1 | Completed (pipeline in place, D-041) |
| T-REX factory, DVD Transfer Manager, SCO claim issuer, EURD test token | Contracts | M2/M3 | GPL-3.0 for POV (D-022) [Amended: product owner, cross-cutting] |
| Investor EOA wallet (e.g. MetaMask) | Investor acceptance | M3 | No investor UI in POV; scripted EOA (D-020) |

### 7.4 API requirements
Contract-first OpenAPI (one file organised by module; Angular client generated; build fails on drift). Long-running actions return 202 + operation id; SSE progress with polling fallback. Idempotent writes. Correlation id from browser through api into each ChainInstruction. Rate limiting and request size limits (S-18). No endpoint contracts are defined in the sources and none are invented here.

### 7.5 Integration workflows and failure handling
ChainInstruction lifecycle and failure rules (Scope §3.4): send error (KMS/RPC) → back to Queued, retry max 3; stuck/dropped → operator re-sends with same nonce and more gas; reverted (status 0) → no retry, alert and log; business failures (cash, eligibility) fixed by the operator who re-triggers the trade. Indexer: finalized blocks only; missing/unexpected events alert. Queue loss: worker rebuilds from the database table (Scope §8.3 #1 default).

---

## 8. Milestone Overview
| Milestone | Name | Date (WBS v3) | Scope summary | Features |
|---|---|---|---|---|
| M0 | Documentation & architecture baseline | 30-Oct-2026 (signed off 18-Nov-2026, D-042) | Architecture, scope, success metrics, NFR draft, UX baseline, acceptance baseline, readiness plan | none (documents only) |
| M1 | Deal Setup & Jurisdiction Profile | 27-Nov-2026 (QA sign-off done 5-Dec-2026, D-042) | Sign-in (demo credentials), Deal Calendar, Termsheet, Jurisdictional Profile, German-law obligations, environment | M1-F01..F14 |
| M2 | Identity, Stakeholders, Transfer Controls, Allocation & Deployment | 11-Dec-2026 | Okta, Stakeholders, Transfer Controls, Allocation, contract configuration, deployment to Amoy, investor registration, InfoSec review | M2-F01..F15, M2-F17 (M2-F16 moved to M3-F15) |
| M3 | Review, Obligations, Sign-off, Mint & Atomic Settlement | 01-Jan-2027 (review 04-Jan) | Review, Obligations/overrides, Sign-off, Code Preview, Mint, EURD funding, DvP, failure/retry, audit, reconciliation, traceability, worker signing policy and ChainInstruction processing (moved from M2), SNS+SQS queue | M3-F01..F15 [Amended: product owner, cross-cutting] |
| M4 | Hardening, UAT & PoV Acceptance | 22-Jan-2027 | UAT waves, regression, InfoSec closure, evidence pack, licence gate | M4-F01..F07 |
Detail, entry/exit criteria and expected outcomes: `/docs/03-milestones/`.
**Scope Report v1.0 vs WBS v3.** The Scope Report (28-Oct-2026) used M1–M5 ending 25-Dec-2026 with different groupings (e.g. Okta and Rules in M1–M2; stakeholders/overrides/allocation/investor registration in M3; mint in M4; DvP in M5). The WBS v3 rebaseline, the finalized M1/M2 workbooks and the rebaselined WBS dates align on M0–M4; this PRD adopts WBS v3 (D-001). Scope Report test mapping (T1 in M1 … T14 in M5) is superseded by WBS v3 (T1–T10 UAT Wave 1; T11–T14 Wave 2); the acceptance-criteria scripts are the only UAT reference (D-030).

---

## 9. Cross-Milestone Dependencies, Reuse and Reconciliation

### 9.1 Dependencies and reuse
The feature-level dependency graph is in `/docs/05-traceability/Feature_Dependency_Matrix.md`. Key chains: Termsheet (M1-F03..F08) → Jurisdictional Profile (M1-F09/F10) → Stakeholders/Transfer Controls/Allocation (M2) → Contract configuration and deployment (M2-F12..F14) → investor registration (M2-F15) → Review/Obligations/Sign-off (M3) → Mint (M3-F06/F07) → Settlement (M3-F08..F11) → Audit/Reconciliation/Traceability (M3-F12..F14) → UAT (M4).
Shared reusable capabilities: German-law obligation model (M1-F13 reused by M2-F12, M3-F02); workflow navigation and draft persistence (M1-F12 reused by every step); acting-user audit (M1-F11 extended by M2-F01/F02 and M3-F12); worker signing policy and ChainInstruction processing (M3-F15 reused by deploy, registration, mint, funding, settlement).
Enhancements to existing functionality (vs. new): M2-F01/F02 enhance M1-F11; M3-F02/F03 enhance M1-F13; M3-F05 exposes M2-F12/F14; M3-F12 enhances M1-F11; M4-F05 enhances M2-F17.

### 9.2 Material conflicts reconciled (confirmed decisions; see the decision log in §10.2)
| Topic | Conflict | Resolution (confirmed) |
|---|---|---|
| Milestones | Scope Report M1–M5 vs WBS v3 M0–M4 | WBS v3 adopted; engagement ends 22-Jan-2027 (D-001, D-029) |
| Termsheet rules | 05_AC (denomination, shorthand, SSA/ABS) vs finalized M1 | M1/M2 workbooks prevail (A-05; D-006, D-007, D-024, D-025) |
| Okta | In POV (Scope, Arch, WBS v3) vs "not part of POV" (doc 04 §5.1) | In scope, M2; M2 workbook authoritative (D-014) |
| Investor eligibility | Whitelist (WBS, 05_AC) vs Identity Registry/ONCHAINID (Arch) | "Whitelist (eligibility registry)" wording; Identity Registry/ONCHAINID behind it (D-018) |
| Mint approval | Single B&D approval vs multi-signature | Off-chain B&D approval; no multi-signature (D-017) |
| Deployment mechanism | Wallet/Remix (05_AC CG) vs orchestrator/chain adapter (WBS/Scope) | Wallet-based deployment with wrong-network blocking; chain adapter isolates network/chain id (D-019) |
| Queue / keys / hosting | Kafka vs SQS; 1 vs 4 keys; EC2 vs ECS | SNS+SQS in M3; one KMS key; ECS, Java 21, Artifactory, Terraform, internal ALB (D-015, D-016, D-031) |
| Obligation "rule source" | Scope/Success Factors require it; discussions V3 (pending) remove it | Rule source + explanation kept; CR-14/CR-15 not adopted (D-012) |
| Obligation overrides | Only overridable obligations vs all | All obligations can be overridden; only the Issuer writes (D-023) |
| Investor UI | UI deck shows Investor Portal vs "no investor UI" | No investor UI in POV; deck page 15 reference only (D-020) |
| Step order | Review/Obligations order differs across sources | UI deck 13-step order (D-004) |
| Worker signing policy timing | Scope/WBS place it in M2 (deployment and registration need ChainInstructions) vs owner decision | Moved to M3 as M3-F15 with the queue (D-015). M2-F13, M2-F15 and M2-F17 list M3-F15 as a prerequisite: this is a backward cross-milestone dependency; M2 acceptance of deployment-gate, registration and InfoSec evidence behaviour that relies on ChainInstruction processing depends on M3. Wallet-based deployment (D-019) means M2-F14 itself does not need the worker. |


---

## 10. Traceability and Decisions

### 10.1 Traceability pointers
- Requirement → source → milestone → module → feature → user story → acceptance criteria: `/docs/05-traceability/Requirements_Traceability_Matrix.md`.
- Feature dependency matrix: `/docs/05-traceability/Feature_Dependency_Matrix.md`.
- Requirement inventory (FR, BR, NFR registers): `/docs/01-discovery/Requirement_Inventory.md`.
- Source inventory: `/docs/01-discovery/Source_Inventory.md`.
- Testing strategy: `/docs/06-quality/Testing_Strategy.md`.

### 10.2 Decision log (product owner answers, 2026-12-09)
Decisions D-001..D-042 resolve the former open questions OQ-001..OQ-037 (D-001..D-037 keep the same number; D-038..D-042 are new; "formerly OQ-0nn"). Where a decision is in force, the feature text above follows it.

| ID | Topic | Decision | Effect on PRD |
|---|---|---|---|
| D-001 (formerly OQ-001) | Milestones | WBS v3 rebaseline confirmed: M0–M4, engagement ends 22-Jan-2027. Scope Report M1–M5/25-Dec-2026 superseded. | All milestone docs |
| D-002 (formerly OQ-002) | M1 sign-in | M1 sign-in = demo credentials with session audit (derived ACs in M1-F11 confirmed; the final M1 workbook has no login scenarios). Credential values/error texts not specified in source: set during build. | M1-F11 |
| D-003 (formerly OQ-003) | Roles / RBAC | POV = single user (issuer), no roles, no RBAC, no role matrix. "Viewer/Signer" role statements (05_AC DC-04, OB-03, SO-03, TC-18) are not applicable. Blueprint roles may be mentioned only as out of POV. | §4; M1-F11, M2-F01, M3-F02/F04 |
| D-004 (formerly OQ-004) | Step order | UI deck (18-Nov) step order is confirmed: 13 steps in 3 phases. Phase 1 Deal Setup (5): 1 Taxonomy Standardization/Termsheet, 2 Jurisdictional Profile, 3 Stakeholders, 4 Transfer Controls, 5 Allocation. Phase 2 Review and Authorization (4): 6 Obligations, 7 Review, 8 Smart Contract Code Preview, 9 Sign-off. Phase 3 Execution and Settlement (4): 10 Code Deployment, 11 Mint Preparation & Execution, 12 B&D Approval, 13 Initiate DVD Transaction; plus a separate "Investor Portal: Settlement Approval & Execution" page (deck page 15). The V3 request "Obligations before Review" is adopted by the product owner (M3-F01 CR-R1): Obligations is Step 6 and Review is Step 7; the earlier M1 workbook note "Step 7" for Obligations is superseded. Step numbers 1–13 are used from now on in addition to feature ids. Obligations preview in the Jurisdictional page shows "Total obligations" and "Blocking obligations". | M1-F12, M3-F01/F02/F04/F05 [Amended: product owner, cross-cutting] |
| D-005 (formerly OQ-005) | UI deck re-read | The UI PDF (15 pages) was re-read on 2026-12-09 using a PDF renderer. Observations: it is an earlier mock-up (still shows Euroclear + Clearstream and Common Safekeeper cards, Target Market, Electronic Security wording, 8/8 wallets); where it differs from the final M1/M2 workbooks, the workbooks win. It confirms step names/order (D-004), Mint Preparation readiness checks (Sign-off completed, Smart contract deployed, Final issuance amount captured, Allocation rows present, Allocation validation clear, Bill and Deliver actor assigned, Bill and Deliver wallet assigned; token supply, issuance amount, executed-at, transaction hash), B&D Approval (per-investor card: allocation, token qty, LEI, investor-approved time, "Bonds to deliver (SCO51X)", Approve, statuses AWAITING B&D APPROVAL / B&D APPROVED), Initiate DVD (Total Supply, Total Trades, Settled, Pending; trade grid READY/SETTLED; Initiate Settlement; Open investor portal; Save Deal), Investor Portal (Connect Wallet; status NOT INITIATED/SETTLED; "Settlement complete"). Page 15 is reference only (see D-020). | UI features; Source_Inventory |
| D-006 (formerly OQ-006) | M1 workbook final | "M1 Test Scenarios and Acceptance Criteria" workbook is FINAL. Garbled/truncated ACs are baselined exactly as written in the workbook; no TBD/clarification flag is needed any more (just keep the verbatim text). | M1-F01/F03/F05/F06/F07 |
| D-007 (formerly OQ-007) | M1/M2 authority | For M1 and M2 the two workbooks "M1/M2 Test Scenarios and Acceptance Criteria" are the sole authority. Inconsistencies inside them are recorded as written (no clarification needed). | M1, M2 features |
| D-008 (formerly OQ-008) | Currency | Currency: EUR and USD only (V2). Currency mandatory / remove default EUR (CR-01, CR-02) is NOT adopted; baseline unchanged. | M1-F05, CR table |
| D-009 (formerly OQ-009) | Listing Venue / Governing Law | Listing Venue: all venues are referenced/offered (no Germany-only restriction; CR-03/CR-04 not adopted). Governing Law position CR-05: not adopted (workbook baseline). | M1-F06, CR table |
| D-010 (formerly OQ-010) | Central Registrar | M1/M2 workbooks final -> Central Registrar stays as in the workbooks (CR-06 not adopted). | M1-F09, M2-F03, CR table |
| D-011 (formerly OQ-011) | B&D Agent / Correlation Id | Workbook final -> B&D Agent name stays as in workbook (LEI optional; CR-08 not adopted); Correlation Id as in workbook (CR-09 not adopted). | M1-F03/F04, CR table |
| D-012 (formerly OQ-012) | Obligation rule source | Workbook final -> obligation "rule source" handling follows the workbooks/Scope: obligations carry source rule + explanation + mandatory/overridable status (CR-14/CR-15/CR-O1 are not adopted). | M1-F13, M3-F02, CR table |
| D-013 (formerly OQ-013) | Review page | Workbooks final -> Review page change requests (CR-13/CR-16/CR-R1: step reorder, removing counters/cards, removing contract address/public key/DTI fields) are not adopted; Review keeps its counters. | M3-F01, CR table |
| D-014 (formerly OQ-014) | Okta | Okta: in scope in M2; M2 workbook is final; texts/thresholds not given in it are "not specified in the workbook". No separate clarification. | M2-F01/F02 |
| D-015 (formerly OQ-015) | Queue and M2-F16 | Queue = SNS + SQS (Kafka/MSK dropped). The queue and the database-row hand-off model are both part of M3, and the former M2-F16 (worker signing policy and ChainInstruction processing) moves to M3 as M3-F15, starting and completing in M3 (confirmed 2026-12-09). The database row remains the source of truth; the queue only signals. | M3-F15, M3-F08, M2-F13, M2-F15, M2-F17 |
| D-016 (formerly OQ-016) | KMS keys | KMS: ONE key in the POV (not four). Role separation is by signing policy (allowed contracts/functions per request), not by separate keys. | M3-F15, M3-F07, NFR |
| D-017 (formerly OQ-017) | Mint approval | Mint approval = off-chain B&D approval (Scope default). No multi-signature in POV. | M3-F07 |
| D-018 (formerly OQ-018) | Eligibility wording | Wording "Whitelist" / "eligibility registry" is used for investor eligibility (user-facing and PRD wording). Implementation remains ERC-3643 Identity Registry/ONCHAINID behind it; the overall implementation is unchanged (confirmed 2026-12-09). | M2-F15, M3-F09 |
| D-019 (formerly OQ-019) | Deployment mechanism | Code Deployment is wallet-based (05_AC CG assumption: e.g. Remix/issuer wallet, wrong-network deployment blocked). Chain adapter still isolates network and chain id. Deployment is initiated from the wallet and a wrong network is blocked (reflected in M2-F14 and M3-F05). Assumption confirmed by the product owner (2026-12-09). | M2-F14, M3-F05 |
| D-020 (formerly OQ-020) | Investor UI | Investor UI: assumption confirmed: no investor UI in POV; investor accepts from own EOA via script; deck page 15 is a reference mock only. | M3-F09 |
| D-021 (formerly OQ-021) | NFR targets / retention | NFR targets and 90-day audit anchor retention confirmed (status Proposed -> Confirmed). | NFR-001..003, M3-F12 |
| D-022 (formerly OQ-022) | T-REX licensing | T-REX licensing per Legal Disposition (GPL-3.0 for POV; NonCommercial modules excluded; production implementation decided at gate). Confirmed. | M4-F07 |
| D-023 (formerly OQ-023) | Obligation overrides | ALL obligations can be overridden (with mandatory commentary/evidence); only the Issuer can write obligation content/overrides. BR-201 "only overridable obligations" is replaced accordingly; the mandatory/overridable status is still shown but overriding is permitted for every obligation. A mandatory obligation that is neither resolved nor overridden blocks deployment/sign-off. | M3-F02/F03, M2-F13, M1-F13 |
| D-024 (formerly OQ-024) | 05_AC Q9–Q19 | 05_AC open questions Q9–Q15,Q17,Q19: treatment confirmed (finalized M1 supersedes; Q9 LEI checksum and Q12 price range not required beyond the workbooks). | M1-F04/F05, M3-F04 |
| D-025 (formerly OQ-025) | 05_AC rules not in M2 | 05_AC rules not in finalized M2 are NOT baselined in M2 (candidate enhancements; reused in M3 where tied to Sign-off/Settlement). Confirmed. | M2-F08..F10, M3 |
| D-026 (formerly OQ-026) | On-chain enforcement | On-chain enforcement of freeze/forced transfer/lock-up/wallet flags = configuration only. Confirmed. | M2-F07, M3-F05 |
| D-027 (formerly OQ-027) | Allocation upload | Allocation upload: REPLACES all existing investors (only import mode; 'Replace existing rows'). No append mode. | M2-F08..F10 |
| D-028 (formerly OQ-028) | Stretch scope | Stretch scope: not applicable. The stretch table and the "gated stretch" wording are removed; those items are out of scope. | §2, M4 |
| D-029 (formerly OQ-029) | Dates | Dates: WBS 22-Jan-2027 governs; other dates as stated in sources (V4-DemoCall date, SE-09 etc. kept as is). | M3-F09, §8 |
| D-030 (formerly OQ-030) | UAT scripts | UAT: the acceptance-criteria scripts (05_AC and workbooks) are the only reference for UAT scripts; T-mapping per WBS v3 is retained as the schedule. | M4-F02/F03 |
| D-031 (formerly OQ-031) | Hosting & tooling | Hosting/tooling: ECS, Java 21, IHS Markit Artifactory (registry), Checkmarx, IaC = Terraform, ALB internal. | M1-F14, M4-F01 |
| D-032 (formerly OQ-032) | Stakeholder role names | Stakeholder role names: assumption confirmed: role names as shown in the UI deck / 05_AC (Issuer; Lead Manager / Joint Bookrunner; Bill & Deliver Agent; Listing Agent; Common Safekeeper (NGN only); Tokenisation Registrar; Platform Operator); the workbook's six fixed + one derived registrar card (seven) stands; V2 removal of Euroclear/common-safekeeper sections is as reflected in the workbook. | M2-F03 |
| D-033 (formerly OQ-033) | V2/V3 pending items | V2/V3 pending items are treated as reflected where the workbook shows them. | M1/M2 CR table |
| D-034 (formerly OQ-034) | ROI | ROI: out of scope. The ROI KPI and FR-618 are withdrawn. | M4-F06 |
| D-035 (formerly OQ-035) | Security reports | Security: from M2 onwards, a security report pack is submitted at EACH milestone (M2, M3, M4), generated via Wiz, Checkmarx, Dependabot and CodeQL. | M2-F17, M4-F05 |
| D-036 (formerly OQ-036) | Architecture doc gaps | Architecture doc WIP sections treated as done; SCO-FR-16 gap ignored; Sequence G ignored. | M3-F15, M3 |
| D-037 (formerly OQ-037) | NFR gaps | NFR gaps (availability SLA, accessibility standard, supported browsers, retention beyond audit anchor, formal problem statement): deferred by the owner; to be discussed after M2 completion; stay TBD – deferred by owner. | NFR-022, NFR-026 |
| D-038 | German law only, no rule engine | No rule engine, no rule packs, no generic default or second jurisdiction; obligations come from a fixed German-law (eWpG/BaFin) set loaded by seed script. M1-F13 rewritten, M3-F03 and FR-412..414, BR-041, BR-205, M1-F13-AC01 withdrawn. | M1-F13, M3-F03 |
| D-039 | Discussion participants | Names of discussion-log participants are not mentioned in the PRD. | Whole PRD |
| D-040 | Journey 2 scope | UJ-2 (M2) ends at Allocation (Step 5); Review (Step 7) is delivered in M3. | §3.4 [Amended: product owner, cross-cutting] |
| D-041 | CI/CD status | GitHub Actions is completed (in place). | §7.3, M1-F14 |
| D-042 | Sign-offs | M0 signed off on 18-Nov-2026; M1 QA sign-off done on 5-Dec-2026. | §8 |

### 10.3 Remaining open items
- D-037 (deferred by owner; to be discussed after M2 completion): availability SLA, accessibility standard, supported browsers, data-retention periods beyond the audit anchor, formal problem statement. Marked **TBD – deferred by owner**; this PRD is updated in place when provided (NFR-022, NFR-026).
- Inconsistencies and truncated texts inside the final M1/M2 workbooks are baselined as written (D-006, D-007); they are not open items.

## Appendix A — Glossary
BDT: bond data taxonomy (Termsheet validation/normalization panel). B&D: Bill & Deliver (Bank / agent), holder of inventory wallet. DvP/DVD: delivery-versus-payment / delivery-versus-delivery (T-REX DVD Transfer Manager). EOA: externally owned account (wallet). ERC-3643 / T-REX: permissioned token standard and its reference implementation. Five capabilities: Whitelist transfer, Registrar approval, Mint authority, Transfer lock, Freeze wallet. Identity Registry / ONCHAINID: on-chain identity and eligibility claim registry for ERC-3643. KMS: AWS Key Management Service. POV: proof of value. SCO: Smart Contract Orchestrator. SSE: server-sent events. Whitelist (eligibility registry): user-facing term for the investor eligibility set, implemented by the ERC-3643 Identity Registry/ONCHAINID (D-018). Decision log: PRD §10.2, the confirmed decisions D-001..D-042 (formerly open questions OQ-001..OQ-037). SNS/SQS: AWS Simple Notification Service / Simple Queue Service, the api→worker signalling queue (D-015).
