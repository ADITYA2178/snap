# M2 — Identity, Stakeholders, Transfer Controls, Allocation & Deployment

| Item | Value |
|---|---|
| Milestone ID | M2 |
| Target date | 11-Dec-2026 (WBS v3, Sprint 4–5) |
| Master PRD | `/docs/02-master-prd/Master_PRD.md` (feature details, requirements and acceptance criteria are maintained there; this document does not duplicate them) |
| Basis | UI scope baselined from the finalized workbook `M2 Test Scenarios and Acceptance Criteria.xlsx` (Okta Login, Stakeholders, Transfer Controls, Allocation & Issuance Preparation, End-to-End: 48 ACs, 104 scenarios; all not yet executed). Contract configuration, deployment, investor registration, signing policy and InfoSec features (M2-F12..F17) are derived from the Scope Report, SCO Architecture document and WBS v3 Sprint 4–5. |

## 1. Business objective
Authenticate users through Okta, capture stakeholders, transfer controls and allocation for the deal, and deploy a rules-driven ERC-3643 token suite to Polygon Amoy with eligible investors registered on-chain, passing the S&P InfoSec review gate.

## 2. Scope and deliverables
Deliverables: Okta SSO sign-in (password and Okta Verify MFA); Stakeholders (seven role cards with LEI/EVM wallet validation and uniqueness); Transfer Controls (Professional Only policy, lock-up 0, notes ≤128, three compliance controls stored as configuration); Allocation & Issuance Preparation (system-generated record, rows, reconciliation, CSV/XLSX upload, draft persistence); rule-to-capability mapping; pre-deployment validation; deployment via orchestrator and chain adapter with addresses/deployment ID/tx hash written back; investor identity registration; InfoSec evidence pack. (Worker signing policy moved to M3 as M3-F15, D-015.)
Out of scope: on-chain enforcement of freeze/forced transfer/lock-up (configuration only, D-026; stretch items removed, D-028); obligation overrides (M3); mint and settlement (M3).

## 3. Modules and features

| Module | Feature | Type | MoSCoW | Status | Depends on |
|---|---|---|---|---|---|
| M2-MOD-01 Authentication (Okta) | M2-F01 Okta sign-in redirect & SSO session establishment | Enhancement of M1-F11 | Must | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) | M1-F11 |
| M2-MOD-01 Authentication (Okta) | M2-F02 Okta password & Okta Verify MFA authentication | Enhancement of M1-F11 | Must | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) | M2-F01 |
| M2-MOD-02 Stakeholders | M2-F03 Stakeholder role cards & derived registrar | New | Must | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) | M1-F09, M1-F03, M2-F01 |
| M2-MOD-02 Stakeholders | M2-F04 Stakeholder field validation | New | Must | Baselined – finalized workbook | M2-F03 |
| M2-MOD-02 Stakeholders | M2-F05 Uniqueness, wallet counter & step progression | New | Must | Baselined – finalized workbook | M2-F03, M2-F04 |
| M2-MOD-03 Transfer Controls | M2-F06 Eligibility policy & lock-up controls | New | Must | Baselined – finalized workbook | M2-F05 |
| M2-MOD-03 Transfer Controls | M2-F07 Transfer notes, compliance controls & step completion | New | Must | Baselined – finalized workbook | M2-F06 |
| M2-MOD-04 Allocation & Issuance Preparation | M2-F08 Allocation record & system-generated fields | New | Must | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) | M1-F03, M2-F07 |
| M2-MOD-04 Allocation & Issuance Preparation | M2-F09 Allocation rows, validation & reconciliation | New | Must | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) | M2-F08 |
| M2-MOD-04 Allocation & Issuance Preparation | M2-F10 Allocation file upload & draft persistence | New | Should | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) | M2-F08, M2-F09 |
| M2-MOD-05 End-to-end journeys | M2-F11 Cross-step journey integrity Deal Calendar→Allocation→Review | New | Must | Baselined – finalized workbook (decisions D-006, D-007, D-014 applied) | M1-F10, M1-F01, M2-F05, M2-F07, M2-F09 |
| M2-MOD-06 Contract configuration & deployment | M2-F12 Rule-to-capability mapping & token configuration assembly | New | Must | Derived – non-workbook sources | M1-F13, M2-F07 |
| M2-MOD-06 Contract configuration & deployment | M2-F13 Pre-deployment validation (deploy gate) | New | Must | Derived – non-workbook sources | M1-F13, M2-F09, M2-F12 |
| M2-MOD-06 Contract configuration & deployment | M2-F14 ERC-3643 suite deployment to Polygon Amoy via orchestrator & chain adapter | New | Must | Derived – non-workbook sources | M1-F14, M1-F07, M2-F13, M3-F15 |
| M2-MOD-06 Contract configuration & deployment | M2-F15 Allocated-investor on-chain registration | New | Must | Derived – non-workbook sources | M2-F10, M2-F14, M3-F15 |
| M2-MOD-07 Security gate | M2-F17 InfoSec review evidence pack | New | Must | Derived – non-workbook sources | M1-F14, M2-F14, M3-F15 |

Counts: 16 features, 125 functional requirements, 59 acceptance criteria.

## 4. Dependencies
External: Okta tenant, clientID and test accounts; allocation template and wallet model; stakeholder test wallets; legal review of the German-law obligation set; RPC provider and testnet funding; one KMS key (D-016); queue = SNS+SQS (introduced in M3, D-015); security report pack from M2 via Wiz, Checkmarx, Dependabot and CodeQL (D-035). Upstream: M1-F03, M1-F07, M1-F09, M1-F10, M1-F11, M1-F13, M1-F14; backward prerequisite on M3-F15 for M2-F13, M2-F15 and M2-F17 (D-015).

Cross-milestone prerequisites (feature level): M1-F01, M1-F03, M1-F07, M1-F09, M1-F10, M1-F11, M1-F13, M1-F14, M3-F15. Full matrix: `/docs/05-traceability/Feature_Dependency_Matrix.md`.

## 5. Entry criteria
- M1 accepted.
- Okta tenant details and test accounts provided.
- Allocation template, wallet model and stakeholder test wallets agreed.
- German-law obligation content reviewed by Legal.
- Chain access: RPC provider chosen and testnet funds available.

## 6. Exit criteria
- Workbook M2: 48 ACs / 104 scenarios executed and met.
- Allocation validation report and allocation-check tests; registry transaction(s) recorded.
- Contract address, deployment ID and tx hash written back to the deal (Scope T8); deploy gate blocks with specific reason when a mandatory obligation is open (T7).
- S-01..S-14 and S-16 evidenced; InfoSec review report received (Scope §4.2 M2 gate).
- Recorded demo; security report pack (Wiz, Checkmarx, Dependabot, CodeQL) submitted (D-035).

## 7. Expected business outcome
A reconciled, validated deal is deployed as a per-deal ERC-3643 suite on Polygon Amoy with eligible investor identities registered — the first rules-driven tokenised bond contract configured and deployed (wording per Scope §7.3).

## 8. Open items affecting this milestone
Decisions are logged in Master PRD §10.2; remaining deferred items (D-037) in §10.3.
