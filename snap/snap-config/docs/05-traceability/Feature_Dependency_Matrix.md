# Feature Dependency Matrix

Generated from the `Depends on` attribute of every feature in `/docs/02-master-prd/Master_PRD.md`. A dependency means the dependant cannot be accepted (or meaningfully tested) until the prerequisite is delivered. Cross-milestone dependencies are flagged.

## 1. Dependency list

| Feature | Name | Depends on | Required by | Cross-milestone |
|---|---|---|---|---|
| M1-F01 | Deal Calendar browse | — | M1-F02, M2-F11 | — |
| M1-F02 | Open existing deal & create new deal | M1-F01 | M1-F03, M1-F12 | — |
| M1-F03 | Termsheet workspace, auto-generated values & step gating | M1-F02 | M1-F04, M1-F05, M1-F06, M1-F07, M1-F08, M1-F09, M1-F12, M2-F03, M2-F08 | — |
| M1-F04 | Identifier, ISIN & LEI validation | M1-F03 | M1-F08 | — |
| M1-F05 | Economic terms validation | M1-F03 | M1-F08 | — |
| M1-F06 | Maturity, classification & enumerated fields | M1-F03 | — | — |
| M1-F07 | DLT / tokenised-issuance section | M1-F03 | M2-F14 | — |
| M1-F08 | BDT validation & normalization panel | M1-F03, M1-F04, M1-F05 | — | — |
| M1-F09 | Jurisdictional profile questionnaire & DLT gating | M1-F03, M1-F13 | M1-F10, M2-F03 | — |
| M1-F10 | Transferability rule & obligations preview | M1-F09, M1-F13 | M2-F11, M3-F02 | — |
| M1-F11 | Sign-in with demo credentials & session audit | M1-F14 | M2-F01 | — |
| M1-F12 | Workflow navigation, deal header & draft save/resume | M1-F02, M1-F03 | M3-F01 | — |
| M1-F13 | German-law obligations derivation (no rule engine) | M1-F14 | M1-F09, M1-F10, M2-F12, M2-F13, M3-F02, M3-F03 | — |
| M1-F14 | Environments, CI/CD & key vault baseline | — | M1-F11, M1-F13, M2-F14, M2-F17, M3-F15, M4-F01 | — |
| M2-F01 | Okta sign-in redirect & SSO session establishment | M1-F11 | M2-F02, M2-F03 | M1-F11 |
| M2-F02 | Okta password & Okta Verify MFA authentication | M2-F01 | — | — |
| M2-F03 | Stakeholder role cards & derived registrar | M1-F09, M1-F03, M2-F01 | M2-F04, M2-F05 | M1-F09, M1-F03 |
| M2-F04 | Stakeholder field validation | M2-F03 | M2-F05 | — |
| M2-F05 | Uniqueness, wallet counter & step progression | M2-F03, M2-F04 | M2-F06, M2-F11 | — |
| M2-F06 | Eligibility policy & lock-up controls | M2-F05 | M2-F07 | — |
| M2-F07 | Transfer notes, compliance controls & step completion | M2-F06 | M2-F08, M2-F11, M2-F12 | — |
| M2-F08 | Allocation record & system-generated fields | M1-F03, M2-F07 | M2-F09, M2-F10 | M1-F03 |
| M2-F09 | Allocation rows, validation & reconciliation | M2-F08 | M2-F10, M2-F11, M2-F13 | — |
| M2-F10 | Allocation file upload & draft persistence | M2-F08, M2-F09 | M2-F15 | — |
| M2-F11 | Cross-step journey integrity Deal Calendar→Allocation→Review | M1-F10, M1-F01, M2-F05, M2-F07, M2-F09 | M3-F01 | M1-F10, M1-F01 |
| M2-F12 | Rule-to-capability mapping & token configuration assembly | M1-F13, M2-F07 | M2-F13, M3-F02, M3-F05 | M1-F13 |
| M2-F13 | Pre-deployment validation (deploy gate) | M1-F13, M2-F09, M2-F12 | M2-F14 | M1-F13 |
| M2-F14 | ERC-3643 suite deployment to Polygon Amoy via orchestrator & chain adapter | M1-F14, M1-F07, M2-F13, M3-F15 | M2-F15, M2-F17, M3-F05, M3-F06, M4-F07 | M1-F14, M1-F07, M3-F15 |
| M2-F15 | Allocated-investor on-chain registration | M2-F10, M2-F14, M3-F15 | M3-F06, M3-F08 | M3-F15 |
| M2-F17 | InfoSec review evidence pack | M1-F14, M2-F14, M3-F15 | M4-F05 | M1-F14, M3-F15 |
| M3-F01 | Review step | M2-F11, M1-F12 | M3-F04 | M2-F11, M1-F12 |
| M3-F02 | Obligations resolution & overrides | M1-F13, M1-F10, M2-F12 | M3-F04, M3-F14 | M1-F13, M1-F10, M2-F12 |
| M3-F03 | Rule-pack list, versions & configuration view (Withdrawn) | M1-F13 | — | M1-F13 |
| M3-F04 | Issuance sign-off & terms lock | M3-F01, M3-F02 | M3-F05 | — |
| M3-F05 | Smart Contract Code Preview & export | M3-F04, M2-F12, M2-F14 | M3-F06 | M2-F12, M2-F14 |
| M3-F06 | Mint preparation & readiness | M3-F05, M2-F14, M2-F15 | M3-F07 | M2-F14, M2-F15 |
| M3-F07 | Mint execution under B&D approval | M3-F06, M3-F15 | M3-F09, M4-F05 | — |
| M3-F08 | Mock cash funding & gas top-up | M2-F15, M3-F15 | M3-F09 | M2-F15 |
| M3-F09 | Settlement approval & trade grid | M3-F07, M3-F08 | M3-F10 | — |
| M3-F10 | Atomic DvP execution | M3-F09 | M3-F11 | — |
| M3-F11 | Settlement failure handling & retry | M3-F10, M3-F15 | M4-F03 | — |
| M3-F12 | Hash-chained audit trail | M3-F15 | M3-F13, M3-F14 | — |
| M3-F13 | Chain ↔ orchestrator reconciliation | M3-F15, M3-F12 | M3-F14 | — |
| M3-F14 | Traceability view | M3-F12, M3-F13, M3-F02 | M4-F01, M4-F03, M4-F04 | — |
| M3-F15 | Worker signing policy & ChainInstruction processing | M1-F14 | M2-F14, M2-F15, M2-F17, M3-F07, M3-F08, M3-F11, M3-F12, M3-F13 | M1-F14 |
| M4-F01 | UAT environment readiness & build freeze | M1-F14, M3-F14 | M4-F02 | M1-F14, M3-F14 |
| M4-F02 | UAT Wave 1: deal setup through mint (T1–T10) | M4-F01 | M4-F03 | — |
| M4-F03 | UAT Wave 2: atomic settlement (T11–T14) | M4-F02, M3-F11, M3-F14 | M4-F06 | M3-F11, M3-F14 |
| M4-F04 | End-to-end hardening & regression | M3-F14 | — | M3-F14 |
| M4-F05 | InfoSec re-check & findings closure | M2-F17, M3-F07 | M4-F06 | M2-F17, M3-F07 |
| M4-F06 | PoV sign-off, evidence pack & handover | M4-F03, M4-F05, M4-F07 | — | — |
| M4-F07 | Open-source licence compliance gate | M2-F14 | M4-F06 | M2-F14 |

## 2. Matrix (row depends on column)

| Feature \ Prereq | 1-F01 | 1-F02 | 1-F03 | 1-F04 | 1-F05 | 1-F06 | 1-F07 | 1-F08 | 1-F09 | 1-F10 | 1-F11 | 1-F12 | 1-F13 | 1-F14 | 2-F01 | 2-F02 | 2-F03 | 2-F04 | 2-F05 | 2-F06 | 2-F07 | 2-F08 | 2-F09 | 2-F10 | 2-F11 | 2-F12 | 2-F13 | 2-F14 | 2-F15 | 2-F17 | 3-F01 | 3-F02 | 3-F03 | 3-F04 | 3-F05 | 3-F06 | 3-F07 | 3-F08 | 3-F09 | 3-F10 | 3-F11 | 3-F12 | 3-F13 | 3-F14 | 3-F15 | 4-F01 | 4-F02 | 4-F03 | 4-F04 | 4-F05 | 4-F06 | 4-F07 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M1-F01 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M1-F02 | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M1-F03 |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M1-F04 |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M1-F05 |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M1-F06 |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M1-F07 |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M1-F08 |  |  | ● | ● | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M1-F09 |  |  | ● |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M1-F10 |  |  |  |  |  |  |  |  | ● |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M1-F11 |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M1-F12 |  | ● | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M1-F13 |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M1-F14 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M2-F01 |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M2-F02 |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M2-F03 |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M2-F04 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M2-F05 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M2-F06 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M2-F07 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M2-F08 |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M2-F09 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M2-F10 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M2-F11 | ● |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  | ● |  | ● |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M2-F12 |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M2-F13 |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  | ● |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M2-F14 |  |  |  |  |  |  | ● |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| M2-F15 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| M2-F17 |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| M3-F01 |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M3-F02 |  |  |  |  |  |  |  |  |  | ● |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M3-F03 |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M3-F04 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M3-F05 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M3-F06 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M3-F07 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| M3-F08 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| M3-F09 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M3-F10 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M3-F11 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  | ● |  |  |  |  |  |  |  |
| M3-F12 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| M3-F13 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  | ● |  |  |  |  |  |  |  |
| M3-F14 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  |  |  |  |  |  |
| M3-F15 |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M4-F01 |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |
| M4-F02 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |
| M4-F03 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  | ● |  |  | ● |  |  |  |  |  |
| M4-F04 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |
| M4-F05 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| M4-F06 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  | ● |  | ● |
| M4-F07 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

(Column headers abbreviate the feature ID without the leading 'M', e.g. `1-F01` = M1-F01.)

## 3. Cross-milestone dependency summary

| From milestone (prerequisite) | To milestone (dependant) | Dependency links |
|---|---|---|
| M1 | M2 | 11 |
| M1 | M3 | 5 |
| M1 | M4 | 1 |
| M2 | M3 | 7 |
| M2 | M4 | 2 |
| M3 | M2 | 3 |
| M3 | M4 | 5 |

## 4. Shared and reusable capabilities

| Capability | Provider | Reused by |
|---|---|---|
| Sign-in with demo credentials & session audit | M1-F11 | M2-F01 |
| Workflow navigation, deal header & draft save/resume | M1-F12 | M3-F01 |
| German-law obligations derivation (no rule engine) | M1-F13 | M1-F09, M1-F10, M2-F12, M2-F13, M3-F02, M3-F03 |
| Environments, CI/CD & key vault baseline | M1-F14 | M1-F11, M1-F13, M2-F14, M2-F17, M3-F15, M4-F01 |
| Worker signing policy & ChainInstruction processing | M3-F15 | M2-F14, M2-F15, M2-F17, M3-F07, M3-F08, M3-F11, M3-F12, M3-F13 |
| Hash-chained audit trail | M3-F12 | M3-F13, M3-F14 |

## 5. Enhancements of earlier-milestone features

| Feature | Type |
|---|---|
| M2-F01 Okta sign-in redirect & SSO session establishment | Enhancement of M1-F11 |
| M2-F02 Okta password & Okta Verify MFA authentication | Enhancement of M1-F11 |
| M3-F02 Obligations resolution & overrides | Enhancement of M1-F13 (obligation evaluation becomes resolvable) |
| M3-F03 Rule-pack list, versions & configuration view (Withdrawn) | Enhancement of M1-F13 |
| M3-F05 Smart Contract Code Preview & export | Enhancement of M2-F12/M2-F14 (exposes back-end generation in the UI) |
| M3-F12 Hash-chained audit trail | Enhancement of M1-F11 (session/deal audit becomes tamper-evident) |
| M4-F05 InfoSec re-check & findings closure | Enhancement of M2-F17 |

## 6. External / non-feature dependencies
See Master PRD §10.2 (decision log) and PRD §2.5 (S&P tenant access, Okta tenant, RPC provider, rule content, InfoSec window, UAT testers, Legal decisions).

