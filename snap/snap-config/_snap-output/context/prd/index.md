---
type: PRD Index
title: "Smart Contract Orchestrator (SCO) — PRD"
description: "Product requirements for Smart Contract Orchestrator (SCO), derived from the Master PRD and supporting planning documents"
resource: "plan:02-master-prd/Master_PRD.md"
tags: [prd]
timestamp: "2026-12-09"
snapct:
  status: proposed
  reviewed_by: "pending review"
  source_commit: "planned by snapct-intake"
  parent: ../index.md
---

# PRD: Smart Contract Orchestrator (SCO)

Built by intake from planning documents. Every line is **planned**, not built. Master document: `02-master-prd/Master_PRD.md`. It wins any conflict.

### Confidence markers used throughout this PRD's files

| Marker | Meaning |
|--------|---------|
| `[NEEDS CONFIRMATION]` | The documents say it, but two sources disagree or intent is unclear. |
| `[NEEDS HUMAN INPUT]` | The documents do not answer it. A person must. |

## 1. Executive summary

Written at intake-4, after every page exists.

## 2. Product scope

Written at intake-4.

## 3. Personas

| Persona | Summary | Detail |
|---|---|---|
| Admin (blueprint) | Post-POV only, not a POV requirement. Manages German-law obligation content, views all... | [persona](./personas/admin-blueprint.md) |
| api role | System actor. Records intent (Queued ChainInstruction and pending audit row). Cannot sign. | [persona](./personas/api-role.md) |
| B&D Bank operator | Starts and re-triggers trades. Receives minted supply in the B&D wallet. Blueprint... | [persona](./personas/b-d-bank-operator.md) |
| B&D operator (blueprint) | Post-POV only. Starts or re-triggers trades on assigned deals; approves mints if... | [persona](./personas/b-d-operator-blueprint.md) |
| Bill & Deliver Agent | Stakeholder role card (fixed role, BR-106, D-032). | [persona](./personas/bill-deliver-agent.md) |
| Claim issuer role | On-chain role. Signs eligibility claims. | [persona](./personas/claim-issuer-role.md) |
| Common Safekeeper | Stakeholder role card (fixed role, BR-106). D-032 labels it NGN only, but BR-106 says... | [persona](./personas/common-safekeeper.md) |
| Deal User | POV single authenticated user. Issuer-side or syndicate user who creates and... | [persona](./personas/deal-user.md) |
| Investor (blueprint) | Post-POV only. Sees own allocation, wallet and trades; accepts trades. Cannot see... | [persona](./personas/investor-blueprint.md) |
| Investor | Holds a wallet (EOA) and accepts trades from it. No investor UI in the POV; the UI... | [persona](./personas/investor.md) |
| Issuer | Only user who can write obligation content and overrides (D-023). Stakeholder card 1,... | [persona](./personas/issuer.md) |
| Lead Manager / Joint Bookrunner | Stakeholder role card (fixed role, BR-106, D-032). Needs name, LEI, EVM wallet. | [persona](./personas/lead-manager-joint-bookrunner.md) |
| Listing Agent | Stakeholder role card (fixed role, BR-106, D-032). | [persona](./personas/listing-agent.md) |
| Owner role | On-chain role. Configures the token suite. | [persona](./personas/owner-role.md) |
| Platform Operator | Stakeholder role card (fixed role, BR-106, D-032). | [persona](./personas/platform-operator.md) |
| Reviewer (traces obligation to tx hash) | Protagonist of UJ-4 (M3/M4, T14). Journeys are written against the Deal User persona;... | [persona](./personas/reviewer-traces-obligation-to-tx-hash.md) |
| Syndicate (blueprint) | Post-POV only. Creates deals, answers questionnaire, overrides, uploads allocations,... | [persona](./personas/syndicate-blueprint.md) |
| Token agent role | On-chain role. Registers identities and mints. Freeze and force-transfer are... | [persona](./personas/token-agent-role.md) |
| Tokenisation Registrar | Derived registrar card. Follows Register Type: Central Registrar or Crypto Securities... | [persona](./personas/tokenisation-registrar.md) |
| Viewer / Signer (older QA-pack roles) | Cited in 05_Acceptance-Criteria. Not applicable to the POV (D-003). | [persona](./personas/viewer-signer-older-qa-pack-roles.md) |
| worker role | System actor. Only signer, sender, indexer and audit appender. Exactly one task. | [persona](./personas/worker-role.md) |

## 4. Feature map

| Feature | Ref | Slug | Release | FSD | Sub-features | Detail |
|---|---|---|---|---|---|---|
| Deal Calendar browse | M1-F01 | m1-f01-deal-calendar-browse | M1 | has-fsd | 9 | [page](../features/m1-f01-deal-calendar-browse.md) |
| Open existing deal & create new deal | M1-F02 | m1-f02-open-existing-deal-create-new-deal | M1 | has-fsd | 3 | [page](../features/m1-f02-open-existing-deal-create-new-deal.md) |
| Termsheet workspace, auto-generated values & step gating | M1-F03 | m1-f03-termsheet-workspace-auto-generated-values-step | M1 | has-fsd | 6 | [page](../features/m1-f03-termsheet-workspace-auto-generated-values-step.md) |
| Identifier, ISIN & LEI validation | M1-F04 | m1-f04-identifier-isin-lei-validation | M1 | has-fsd | 4 | [page](../features/m1-f04-identifier-isin-lei-validation.md) |
| Economic terms validation | M1-F05 | m1-f05-economic-terms-validation | M1 | has-fsd | 4 | [page](../features/m1-f05-economic-terms-validation.md) |
| Maturity, classification & enumerated fields | M1-F06 | m1-f06-maturity-classification-enumerated-fields | M1 | has-fsd | 5 | [page](../features/m1-f06-maturity-classification-enumerated-fields.md) |
| DLT / tokenised-issuance section | M1-F07 | m1-f07-dlt-tokenised-issuance-section | M1 | has-fsd | 4 | [page](../features/m1-f07-dlt-tokenised-issuance-section.md) |
| BDT validation & normalization panel | M1-F08 | m1-f08-bdt-validation-normalization-panel | M1 | has-fsd | 3 | [page](../features/m1-f08-bdt-validation-normalization-panel.md) |
| Jurisdictional profile questionnaire & DLT gating | M1-F09 | m1-f09-jurisdictional-profile-questionnaire-dlt-gating | M1 | has-fsd | 6 | [page](../features/m1-f09-jurisdictional-profile-questionnaire-dlt-gating.md) |
| Transferability rule & obligations preview | M1-F10 | m1-f10-transferability-rule-obligations-preview | M1 | has-fsd | 3 | [page](../features/m1-f10-transferability-rule-obligations-preview.md) |
| Sign-in with demo credentials & session audit | M1-F11 | m1-f11-sign-in-with-demo-credentials-session-audit | M1 | has-fsd | 3 | [page](../features/m1-f11-sign-in-with-demo-credentials-session-audit.md) |
| Workflow navigation, deal header & draft save/resume | M1-F12 | m1-f12-workflow-navigation-deal-header-draft-save-resume | M1 | has-fsd | 6 | [page](../features/m1-f12-workflow-navigation-deal-header-draft-save-resume.md) |
| German-law obligations derivation (no rule engine) | M1-F13 | m1-f13-german-law-obligations-derivation-no-rule-engine | M1 | has-fsd | 3 | [page](../features/m1-f13-german-law-obligations-derivation-no-rule-engine.md) |
| Environments, CI/CD & key vault baseline | M1-F14 | m1-f14-environments-ci-cd-key-vault-baseline | M1 | has-fsd | 5 | [page](../features/m1-f14-environments-ci-cd-key-vault-baseline.md) |
| Okta sign-in redirect & SSO session establishment | M2-F01 | m2-f01-okta-sign-in-redirect-sso-session-establishment | M2 | has-fsd | 5 | [page](../features/m2-f01-okta-sign-in-redirect-sso-session-establishment.md) |
| Okta password & Okta Verify MFA authentication | M2-F02 | m2-f02-okta-password-okta-verify-mfa-authentication | M2 | has-fsd | 5 | [page](../features/m2-f02-okta-password-okta-verify-mfa-authentication.md) |
| Stakeholder role cards & derived registrar | M2-F03 | m2-f03-stakeholder-role-cards-derived-registrar | M2 | has-fsd | 3 | [page](../features/m2-f03-stakeholder-role-cards-derived-registrar.md) |
| Stakeholder field validation | M2-F04 | m2-f04-stakeholder-field-validation | M2 | has-fsd | 3 | [page](../features/m2-f04-stakeholder-field-validation.md) |
| Uniqueness, wallet counter & step progression | M2-F05 | m2-f05-uniqueness-wallet-counter-step-progression | M2 | has-fsd | 4 | [page](../features/m2-f05-uniqueness-wallet-counter-step-progression.md) |
| Eligibility policy & lock-up controls | M2-F06 | m2-f06-eligibility-policy-lock-up-controls | M2 | has-fsd | 3 | [page](../features/m2-f06-eligibility-policy-lock-up-controls.md) |
| Transfer notes, compliance controls & step completion | M2-F07 | m2-f07-transfer-notes-compliance-controls-step-completion | M2 | has-fsd | 3 | [page](../features/m2-f07-transfer-notes-compliance-controls-step-completion.md) |
| Allocation record & system-generated fields | M2-F08 | m2-f08-allocation-record-system-generated-fields | M2 | has-fsd | 4 | [page](../features/m2-f08-allocation-record-system-generated-fields.md) |
| Allocation rows, validation & reconciliation | M2-F09 | m2-f09-allocation-rows-validation-reconciliation | M2 | has-fsd | 4 | [page](../features/m2-f09-allocation-rows-validation-reconciliation.md) |
| Allocation file upload & draft persistence | M2-F10 | m2-f10-allocation-file-upload-draft-persistence | M2 | has-fsd | 2 | [page](../features/m2-f10-allocation-file-upload-draft-persistence.md) |
| Cross-step journey integrity Deal Calendar→Allocation→Review | M2-F11 | m2-f11-cross-step-journey-integrity-deal-calendar | M2 | has-fsd | 3 | [page](../features/m2-f11-cross-step-journey-integrity-deal-calendar.md) |
| Rule-to-capability mapping & token configuration assembly | M2-F12 | m2-f12-rule-to-capability-mapping-token-configuration | M2 | has-fsd | 3 | [page](../features/m2-f12-rule-to-capability-mapping-token-configuration.md) |
| Pre-deployment validation (deploy gate) | M2-F13 | m2-f13-pre-deployment-validation-deploy-gate | M2 | has-fsd | 3 | [page](../features/m2-f13-pre-deployment-validation-deploy-gate.md) |
| ERC-3643 suite deployment to Polygon Amoy via orchestrator & chain adapter | M2-F14 | m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via | M2 | has-fsd | 5 | [page](../features/m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via.md) |
| Allocated-investor on-chain registration | M2-F15 | m2-f15-allocated-investor-on-chain-registration | M2 | has-fsd | 4 | [page](../features/m2-f15-allocated-investor-on-chain-registration.md) |
| InfoSec review evidence pack | M2-F17 | m2-f17-infosec-review-evidence-pack | M2 | has-fsd | 4 | [page](../features/m2-f17-infosec-review-evidence-pack.md) |
| Review step | M3-F01 | m3-f01-review-step | M3 | has-fsd | 3 | [page](../features/m3-f01-review-step.md) |
| Obligations resolution & overrides | M3-F02 | m3-f02-obligations-resolution-overrides | M3 | has-fsd | 5 | [page](../features/m3-f02-obligations-resolution-overrides.md) |
| Rule-pack list, versions & configuration view (Withdrawn) | M3-F03 | m3-f03-rule-pack-list-versions-configuration-view | M3 | no-fsd (withdrawn, D-038) | 0 | none |
| Issuance sign-off & terms lock | M3-F04 | m3-f04-issuance-sign-off-terms-lock | M3 | has-fsd | 3 | [page](../features/m3-f04-issuance-sign-off-terms-lock.md) |
| Smart Contract Code Preview & export | M3-F05 | m3-f05-smart-contract-code-preview-export | M3 | has-fsd | 4 | [page](../features/m3-f05-smart-contract-code-preview-export.md) |
| Mint preparation & readiness | M3-F06 | m3-f06-mint-preparation-readiness | M3 | has-fsd | 3 | [page](../features/m3-f06-mint-preparation-readiness.md) |
| Mint execution under B&D approval | M3-F07 | m3-f07-mint-execution-under-b-d-approval | M3 | has-fsd | 3 | [page](../features/m3-f07-mint-execution-under-b-d-approval.md) |
| Mock cash funding & gas top-up | M3-F08 | m3-f08-mock-cash-funding-gas-top-up | M3 | has-fsd | 2 | [page](../features/m3-f08-mock-cash-funding-gas-top-up.md) |
| Settlement approval & trade grid | M3-F09 | m3-f09-settlement-approval-trade-grid | M3 | has-fsd | 5 | [page](../features/m3-f09-settlement-approval-trade-grid.md) |
| Atomic DvP execution | M3-F10 | m3-f10-atomic-dvp-execution | M3 | has-fsd | 3 | [page](../features/m3-f10-atomic-dvp-execution.md) |
| Settlement failure handling & retry | M3-F11 | m3-f11-settlement-failure-handling-retry | M3 | has-fsd | 4 | [page](../features/m3-f11-settlement-failure-handling-retry.md) |
| Hash-chained audit trail | M3-F12 | m3-f12-hash-chained-audit-trail | M3 | has-fsd | 4 | [page](../features/m3-f12-hash-chained-audit-trail.md) |
| Chain ↔ orchestrator reconciliation | M3-F13 | m3-f13-chain-orchestrator-reconciliation | M3 | has-fsd | 3 | [page](../features/m3-f13-chain-orchestrator-reconciliation.md) |
| Traceability view | M3-F14 | m3-f14-traceability-view | M3 | has-fsd | 1 | [page](../features/m3-f14-traceability-view.md) |
| Worker signing policy & ChainInstruction processing | M3-F15 | m3-f15-worker-signing-policy-chaininstruction-processing | M3 | has-fsd | 4 | [page](../features/m3-f15-worker-signing-policy-chaininstruction-processing.md) |
| UAT environment readiness & build freeze | M4-F01 | m4-f01-uat-environment-readiness-build-freeze | M4 | has-fsd | 3 | [page](../features/m4-f01-uat-environment-readiness-build-freeze.md) |
| UAT Wave 1: deal setup through mint (T1–T10) | M4-F02 | m4-f02-uat-wave-1-deal-setup-through-mint-t1-t10 | M4 | has-fsd | 2 | [page](../features/m4-f02-uat-wave-1-deal-setup-through-mint-t1-t10.md) |
| UAT Wave 2: atomic settlement (T11–T14) | M4-F03 | m4-f03-uat-wave-2-atomic-settlement-t11-t14 | M4 | has-fsd | 2 | [page](../features/m4-f03-uat-wave-2-atomic-settlement-t11-t14.md) |
| End-to-end hardening & regression | M4-F04 | m4-f04-end-to-end-hardening-regression | M4 | has-fsd | 3 | [page](../features/m4-f04-end-to-end-hardening-regression.md) |
| InfoSec re-check & findings closure | M4-F05 | m4-f05-infosec-re-check-findings-closure | M4 | has-fsd | 2 | [page](../features/m4-f05-infosec-re-check-findings-closure.md) |
| PoV sign-off, evidence pack & handover | M4-F06 | m4-f06-pov-sign-off-evidence-pack-handover | M4 | has-fsd | 3 | [page](../features/m4-f06-pov-sign-off-evidence-pack-handover.md) |
| Open-source licence compliance gate | M4-F07 | m4-f07-open-source-licence-compliance-gate | M4 | has-fsd | 3 | [page](../features/m4-f07-open-source-licence-compliance-gate.md) |

Feature map confirmed on 2026-12-09.

### Feature dependencies

| Feature | Ref | Release | FSD | Depends on | Used by |
|---|---|---|---|---|---|
| Deal Calendar browse | M1-F01 | M1 | has-fsd | — | M1-F02, M2-F11 |
| Open existing deal & create new deal | M1-F02 | M1 | has-fsd | M1-F01 | M1-F03, M1-F12 |
| Termsheet workspace, auto-generated values & step gating | M1-F03 | M1 | has-fsd | M1-F02 | M1-F04, M1-F05, M1-F06, M1-F07, M1-F08, M1-F09, M1-F12, M2-F03, M2-F08 |
| Identifier, ISIN & LEI validation | M1-F04 | M1 | has-fsd | M1-F03 | M1-F08 |
| Economic terms validation | M1-F05 | M1 | has-fsd | M1-F03 | M1-F08 |
| Maturity, classification & enumerated fields | M1-F06 | M1 | has-fsd | M1-F03 | — |
| DLT / tokenised-issuance section | M1-F07 | M1 | has-fsd | M1-F03 | M2-F14 |
| BDT validation & normalization panel | M1-F08 | M1 | has-fsd | M1-F03, M1-F04, M1-F05 | — |
| Jurisdictional profile questionnaire & DLT gating | M1-F09 | M1 | has-fsd | M1-F03, M1-F13 | M1-F10, M2-F03 |
| Transferability rule & obligations preview | M1-F10 | M1 | has-fsd | M1-F09, M1-F13 | M2-F11, M3-F02 |
| Sign-in with demo credentials & session audit | M1-F11 | M1 | has-fsd | M1-F14 | M2-F01 |
| Workflow navigation, deal header & draft save/resume | M1-F12 | M1 | has-fsd | M1-F02, M1-F03 | M3-F01 |
| German-law obligations derivation (no rule engine) | M1-F13 | M1 | has-fsd | M1-F14 | M1-F09, M1-F10, M2-F12, M2-F13, M3-F02, M3-F03 |
| Environments, CI/CD & key vault baseline | M1-F14 | M1 | has-fsd | — | M1-F11, M1-F13, M2-F14, M2-F17, M3-F15, M4-F01 |
| Okta sign-in redirect & SSO session establishment | M2-F01 | M2 | has-fsd | M1-F11 | M2-F02, M2-F03 |
| Okta password & Okta Verify MFA authentication | M2-F02 | M2 | has-fsd | M2-F01 | — |
| Stakeholder role cards & derived registrar | M2-F03 | M2 | has-fsd | M1-F09, M1-F03, M2-F01 | M2-F04, M2-F05 |
| Stakeholder field validation | M2-F04 | M2 | has-fsd | M2-F03 | M2-F05 |
| Uniqueness, wallet counter & step progression | M2-F05 | M2 | has-fsd | M2-F03, M2-F04 | M2-F06, M2-F11 |
| Eligibility policy & lock-up controls | M2-F06 | M2 | has-fsd | M2-F05 | M2-F07 |
| Transfer notes, compliance controls & step completion | M2-F07 | M2 | has-fsd | M2-F06 | M2-F08, M2-F11, M2-F12 |
| Allocation record & system-generated fields | M2-F08 | M2 | has-fsd | M1-F03, M2-F07 | M2-F09, M2-F10 |
| Allocation rows, validation & reconciliation | M2-F09 | M2 | has-fsd | M2-F08 | M2-F10, M2-F11, M2-F13 |
| Allocation file upload & draft persistence | M2-F10 | M2 | has-fsd | M2-F08, M2-F09 | M2-F15 |
| Cross-step journey integrity Deal Calendar→Allocation→Review | M2-F11 | M2 | has-fsd | M1-F10, M1-F01, M2-F05, M2-F07, M2-F09 | M3-F01 |
| Rule-to-capability mapping & token configuration assembly | M2-F12 | M2 | has-fsd | M1-F13, M2-F07 | M2-F13, M3-F02, M3-F05 |
| Pre-deployment validation (deploy gate) | M2-F13 | M2 | has-fsd | M1-F13, M2-F09, M2-F12 | M2-F14 |
| ERC-3643 suite deployment to Polygon Amoy via orchestrator & chain adapter | M2-F14 | M2 | has-fsd | M1-F14, M1-F07, M2-F13, M3-F15 | M2-F15, M2-F17, M3-F05, M3-F06, M4-F07 |
| Allocated-investor on-chain registration | M2-F15 | M2 | has-fsd | M2-F10, M2-F14, M3-F15 | M3-F06, M3-F08 |
| InfoSec review evidence pack | M2-F17 | M2 | has-fsd | M1-F14, M2-F14, M3-F15 | M4-F05 |
| Review step | M3-F01 | M3 | has-fsd | M2-F11, M1-F12 | M3-F04 |
| Obligations resolution & overrides | M3-F02 | M3 | has-fsd | M1-F13, M1-F10, M2-F12 | M3-F04, M3-F14 |
| Rule-pack list, versions & configuration view (Withdrawn) | M3-F03 | M3 | no-fsd | M1-F13 | — |
| Issuance sign-off & terms lock | M3-F04 | M3 | has-fsd | M3-F01, M3-F02 | M3-F05 |
| Smart Contract Code Preview & export | M3-F05 | M3 | has-fsd | M3-F04, M2-F12, M2-F14 | M3-F06 |
| Mint preparation & readiness | M3-F06 | M3 | has-fsd | M3-F05, M2-F14, M2-F15 | M3-F07 |
| Mint execution under B&D approval | M3-F07 | M3 | has-fsd | M3-F06, M3-F15 | M3-F09, M4-F05 |
| Mock cash funding & gas top-up | M3-F08 | M3 | has-fsd | M2-F15, M3-F15 | M3-F09 |
| Settlement approval & trade grid | M3-F09 | M3 | has-fsd | M3-F07, M3-F08 | M3-F10 |
| Atomic DvP execution | M3-F10 | M3 | has-fsd | M3-F09 | M3-F11 |
| Settlement failure handling & retry | M3-F11 | M3 | has-fsd | M3-F10, M3-F15 | M4-F03 |
| Hash-chained audit trail | M3-F12 | M3 | has-fsd | M3-F15 | M3-F13, M3-F14 |
| Chain ↔ orchestrator reconciliation | M3-F13 | M3 | has-fsd | M3-F15, M3-F12 | M3-F14 |
| Traceability view | M3-F14 | M3 | has-fsd | M3-F12, M3-F13, M3-F02 | M4-F01, M4-F03, M4-F04 |
| Worker signing policy & ChainInstruction processing | M3-F15 | M3 | has-fsd | M1-F14 | M2-F14, M2-F15, M2-F17, M3-F07, M3-F08, M3-F11, M3-F12, M3-F13 |
| UAT environment readiness & build freeze | M4-F01 | M4 | has-fsd | M1-F14, M3-F14 | M4-F02 |
| UAT Wave 1: deal setup through mint (T1–T10) | M4-F02 | M4 | has-fsd | M4-F01 | M4-F03 |
| UAT Wave 2: atomic settlement (T11–T14) | M4-F03 | M4 | has-fsd | M4-F02, M3-F11, M3-F14 | M4-F06 |
| End-to-end hardening & regression | M4-F04 | M4 | has-fsd | M3-F14 | — |
| InfoSec re-check & findings closure | M4-F05 | M4 | has-fsd | M2-F17, M3-F07 | M4-F06 |
| PoV sign-off, evidence pack & handover | M4-F06 | M4 | has-fsd | M4-F03, M4-F05, M4-F07 | — |
| Open-source licence compliance gate | M4-F07 | M4 | has-fsd | M2-F14 | M4-F06 |

## 5. Product journeys

Planner journeys UJ-1 to UJ-4 (Master PRD §3.4) map to UJ-95 to UJ-98. UJ-99 and UJ-100 follow status lifecycles that two or more personas advance. Every step belongs to a feature with an FSD, so no journey waits.

| ID | Journey | Entity | Personas | Features | Release | Detail |
|---|---|---|---|---|---|---|
| UJ-95 | Deal setup to obligations preview (planner UJ-1) | Deal | Deal User | M1-F11, M1-F01, M1-F02, M1-F03, M1-F09, M1-F10 | M1 | [journey](./product-journeys/deal-setup-to-obligations-preview.md) |
| UJ-96 | Stakeholders to allocation, ready for Review (planner UJ-2) | Deal | Deal User | M2-F01, M2-F03, M2-F05, M2-F06, M2-F07, M2-F08, M2-F09, M2-F11 | M2 | [journey](./product-journeys/stakeholders-to-allocation-ready-for-review.md) |
| UJ-97 | Obligations resolved to trades settled (planner UJ-3) | Deal | Deal User, api role, Claim issuer role, Investor | M3-F02, M3-F01, M3-F05, M3-F04, M2-F14, M2-F15, M3-F06, M3-F07, M3-F08, M3-F09, M3-F10, M3-F11 | M3 | [journey](./product-journeys/obligations-to-settlement.md) |
| UJ-98 | Obligation traced to its transaction hash (planner UJ-4) | Obligation | Deal User, api role, worker role, Reviewer (traces obligation to tx hash) | M1-F13, M3-F02, M3-F12, M3-F14, M3-F13, M4-F03 | M3, M4 | [journey](./product-journeys/obligation-to-transaction-hash.md) |
| UJ-99 | Trade from B&D approval to settled or failed | Trade | Deal User, worker role, Investor | M3-F09, M3-F10 | M3 | [journey](./product-journeys/trade-approval-to-settlement.md) |
| UJ-100 | ChainInstruction from intent to confirmed event | ChainInstruction | Deal User, api role, worker role, Token agent role | M2-F14, M3-F15, M2-F15, M3-F13, M3-F07 | M2, M3 | [journey](./product-journeys/chain-instruction-lifecycle-across-deploy-mint-settle.md) |

## 6. Product rules
See [product-rules.md](./product-rules.md).

## 7. System constraints
See [constraints.md](./constraints.md).

## 8. Non-functional requirements
See [nfr.md](./nfr.md).

## 9. Glossary
See [glossary.md](./glossary.md).

## 10. Integration points
See [integrations.md](./integrations.md).

## 11. Assumptions log
See [assumptions-log.md](./assumptions-log.md).

## Gap analysis

| Checklist | What it covers | Result |
|---|---|---|
| A | 187 sub-features | 187 covered. Each sub-feature has an FR on its feature page. |
| B | Actor-permission rows | None to cover. The PRD has one POV user (Deal User, D-003) and no roles. |
| C | 4 PRD journeys (UJ-1 to UJ-4) | 4 covered, as product journeys UJ-95 to UJ-98. Two more, UJ-99 and UJ-100, come from status lifecycles. |
| D | 182 acceptance criteria | 180 covered. M3-F03-AC01 and AC02 belong to the withdrawn feature M3-F03 (D-038) and have no page. |

Gaps recorded as stubs tagged `[MISSING FR — needs human review]`:

- M4-F01, FR-577: the UAT Okta users are named in the sub-feature text; the spec now lists them.
- M4-F04, FR-509: the release-freeze sub-feature has no FR text (the M4-F04 spec now defines the freeze).

Withdrawn items are shown as not built: M3-F03, M3-F09 FR-446, M3-F11 FR-457 and M4-F06 FR-618.

## Conflicts report

61 conflicts were found at intake. 36 were later settled by the product owner through the specs and are recorded as decisions on the feature pages; 25 remain open, each kept as a `Q-` line tagged `[NEEDS CONFIRMATION]`.

- **Requirement Inventory against the amended PRD (about 40).** The Inventory lags the product-owner amendments to the PRD. The PRD wins on every one (rank 1 against rank 4). Examples: Slither dropped, step numbers, same-nonce re-send withdrawn. The product owner has confirmed these through the specs; the lake pages carry them as decisions.
- **Inside the PRD itself, with no ranking between the two sides.**
  - M1-F01 Governing Law options (Q-75).
  - Supply-cap basis (Q-145).
- **Product journey order.** M2-F15 lets deployment happen before sign-off. M3-F04, M3-F05 and PRD section 3.3 put deployment after sign-off. UJ-97 follows section 3.3.

Open `Q-` lines in the lake: 102. Of these, 25 are tagged `[NEEDS CONFIRMATION]` (conflicts) and 77 `[NEEDS HUMAN INPUT]` (inline unknowns).

## Appendix: Sources
See [sources.md](./sources.md).
