---
type: Feature
title: "Smart Contract Code Preview & export"
slug: m3-f05-smart-contract-code-preview-export
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M3-F05
release: M3
origin: snapct-intake
owner: needs-confirmation
---

# Smart Contract Code Preview & export

## 1. Purpose and scope

The feature shows the Deal User the exact contract code and deployment record that follow from the signed terms. It exposes the M2-F12/M2-F14 back-end generation in the UI. The Deal User can verify the code before relying on the deployed token.

**In scope**
- Step 8 Smart Contract Code Preview, before Sign-off, as a versioned preview.
- Copy code, download .sol, download one ZIP with the smart contract and the deployment configuration.
- Export JSON after deployment.
- Step 10 Code Deployment: deploy from the screen, show the deployed address and explorer link.

**Out of scope**
- Free-form Solidity. Generation uses pre-reviewed, obligation-selected modules.
- A browser wallet flow.
- On-chain enforcement of freeze, forced transfer and lock-up (D-026, D-028).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Preview, copy and download the code, export JSON, start deployment. |
| The system (api role, worker role) | The api role records the deployment request. The worker signs and sends it. |

## 3. Feature journeys

#### UJ-77: Preview and export the contract code
scope: feature
feature: m3-f05-smart-contract-code-preview-export

**Actor:** Deal User · **Goal:** Check the generated contract code and take a copy of it.

1. The Deal User opens Step 8 before Sign-off.
2. The system shows the latest version of the generated code, built from the current stored terms. The terms hash and signer show as not yet set.
3. The Deal User signs the deal (M3-F04). The system creates a new version that embeds the signer and the terms hash.
4. The Deal User copies the code, downloads the .sol file or downloads the ZIP.
5. After deployment, the Deal User exports the JSON.

**Alternate paths**
- At step 2: the stored terms change before sign-off → the preview shows code built from the current stored terms.

**Error paths**
- At step 2: a text field holds special characters → the system escapes them so the generated code compiles.

```mermaid
flowchart LR
  A[Open Step 8] --> B[Preview: hash and signer not set] --> C[Sign-off] --> D[New version with hash and signer] --> E[Copy / .sol / ZIP] --> F[Export JSON after deploy]
```

#### UJ-78: Deploy and view the deployment record
scope: feature
feature: m3-f05-smart-contract-code-preview-export

**Actor:** Deal User · **Goal:** Deploy the contract and see where it is deployed.

1. The Deal User opens Step 10 Code Deployment and selects deploy.
2. The system sends the M2-F14 deployment request. The worker signs it.
3. The system shows progress.
4. The system shows the deployed address and its explorer link. The labels read "Polygon", "PolygonScan" and "Amoy Testnet".

**Alternate paths**
- None recorded.

**Error paths**
- At step 2: the network is not Polygon Amoy (chain id 80002) → the M2-F14 chain-id guard blocks the deployment.

```mermaid
flowchart LR
  A[Open Step 10] --> B[Deploy] --> C[M2-F14 request, worker signs] --> D[Progress] --> E[Address and explorer link]
  B -. chain id not 80002 .-> X[Blocked by guard]
```

## 4. Functional requirements

#### FR-703: Versioned code preview before Sign-off
The Deal User can open the Step 8 preview before Sign-off and see the latest version of the generated code (planner FR-422). Realizes UJ-77.

**Consequences (testable):**
- Before sign-off the preview shows code built from the current stored terms, with the terms hash and signer not yet set.
- Signing creates a new version that embeds the signer and the terms hash.
- The latest version is the one shown.

Rules: BR-371, BR-372

#### FR-704: Generated constants equal the terms
The generated code carries the ISIN, issuer LEI, currency, tranche issuance amount and terms hash as constants (planner FR-423). Realizes UJ-77.

**Consequences (testable):**
- Before sign-off the constants equal the current stored terms.
- After sign-off the constants equal the signed terms.
- After sign-off `TERMS_HASH_SHA256` equals the Termsheet SHA (M3-F05-AC01).

Rules: VAL-116, BR-372

#### FR-705: Transfer Controls reflected in the code
The generated code reflects the selected Transfer Controls: whitelist check, lock-up until settlement + N days, and registrar-only freeze and forced transfer where selected (planner FR-424). Realizes UJ-77.

**Consequences (testable):**
- A selected control appears in the generated code.
- Freeze, forced transfer and lock-up are stored as configuration only. They have no on-chain enforcement.

Rules: BR-371, BR-165

**Out of Scope:** On-chain enforcement of freeze, forced transfer and lock-up (D-026, D-028).

#### FR-706: Generated code compiles
Text from the deal fields is escaped in the generated code so that it compiles (planner FR-427). Realizes UJ-77.

**Consequences (testable):**
- Generated code compiles (M3-F05-AC02).
- A text field with special characters produces code that still compiles.

Rules: VAL-117

#### FR-707: Copy and download the code
The Deal User can copy the code, download the .sol file and download one ZIP file that holds the smart contract and the deployment configuration (planner FR-425). Realizes UJ-77.

**Consequences (testable):**
- The copy action places the code on the clipboard.
- The .sol download returns the contract source.
- The ZIP download returns one file with the smart contract and the deployment configuration.

Rules: VAL-120

#### FR-708: Export deployment JSON
The Deal User can export a JSON file after deployment (planner FR-425). Realizes UJ-77.

**Consequences (testable):**
- For a deployed contract, Export JSON returns a file with address, chainId 80002, tx hash, terms hash, dealId, trancheId and correlationId (M3-F05-AC03).

Rules: VAL-119

#### FR-709: Deploy from the screen
The Deal User can deploy from Step 10. The screen sends the M2-F14 deployment request and shows its progress (planner FR-426). Realizes UJ-78.

**Consequences (testable):**
- Selecting deploy sends the M2-F14 deployment request.
- The screen shows the progress of the request.
- No browser wallet flow exists.
- A deployment request for a network other than Polygon Amoy (chain id 80002) is blocked by the M2-F14 chain-id guard (M3-F05-AC05).

Rules: BR-373, BR-375, VAL-118

#### FR-710: Deployment record and labels
The deployment screen shows the deployed address with its explorer link, and the network labels (planner FR-426). Realizes UJ-78.

**Consequences (testable):**
- The screen shows network "Polygon", explorer "PolygonScan" and "Amoy Testnet" (M3-F05-AC04).
- The deployed address and its explorer link are shown.
- The chain adapter still isolates network and chain id.

Rules: BR-374

## 5. Business rules this feature owns

- BR-371 Contract generation uses pre-reviewed, obligation-selected modules. There is no free-form Solidity.
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#M3-F05-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-372 The preview is versioned. Before sign-off it is built from the current stored terms with the terms hash and signer not set. Signing creates a new version that embeds both. The latest version is shown.
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#FR-422
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-373 The network is Polygon Amoy only. Mainnet requires an explicit controlled flag (planner BR-208, S-02).
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#BR-208
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-374 Mock and testnet labelling is visible (planner BR-209, S-19).
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#BR-209
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-116 Generated constants (ISIN, issuer LEI, currency, tranche issuance amount, terms hash) equal the stored terms, and the signed terms after sign-off (05_AC CG-01).
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#FR-423
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-117 Special characters injected in text fields are escaped so the generated code compiles (05_AC TX-15/26, S-08).
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#FR-427
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-118 A deployment request for a network other than Polygon Amoy (chain id 80002) is blocked by the M2-F14 chain-id guard (D-019, 05_AC CG-04).
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#M3-F05-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-119 The exported JSON holds address, chainId 80002, tx hash, terms hash, dealId, trancheId and correlationId.
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#M3-F05-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-120 The ZIP download is one file that holds the smart contract and the deployment configuration.
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#M3-F05-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-314 When a deal is not signed and the preview is opened → constants equal the current stored terms, and the terms hash and signer show as not yet set.
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#M3-F05-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-315 When a deal is signed → a new version embeds the signer and `TERMS_HASH_SHA256` equal to the Termsheet SHA.
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#M3-F05-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-316 When the generated code is compiled → compilation succeeds.
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#M3-F05-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-317 When Export JSON is selected for a deployed contract → the file holds address, chainId 80002, tx hash, terms hash, dealId, trancheId and correlationId.
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#M3-F05-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-318 When the ZIP download is selected for a deployed contract → one file holds the smart contract and the deployment configuration.
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#M3-F05-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-319 When the deployment screen is displayed → network is labelled "Polygon", explorer link "PolygonScan" and testnet "Amoy Testnet".
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#M3-F05-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-320 When a text field holds injected special characters → they are escaped and the generated code compiles.
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#FR-427
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-321 When Transfer Controls are selected → the generated code reflects them (whitelist check, lock-up until settlement + N days, registrar-only freeze and forced transfer).
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#FR-424
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-322 When the Deal User uses copy or download → the code is copied, or the .sol file is downloaded.
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#FR-425
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-324 When deploy is selected → the M2-F14 deployment request is sent and its progress is shown.
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#FR-426
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-325 When deployment completes → the deployed address and its explorer link are shown.
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#FR-426
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-46 Contract preview: version without terms hash and signer → version with signer and terms hash when the deal is signed
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#FR-422
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> PreSignOffVersion
  PreSignOffVersion --> SignedVersion: deal signed
```

## 9. Exceptions and error handling

- SC-323 When a deployment request targets a network other than Polygon Amoy (chain id 80002) → the M2-F14 chain-id guard blocks it.
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#M3-F05-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

- BR-375 Deployment is server-side through the M2-F14 request and the worker. There is no browser wallet flow.
  feature: m3-f05-smart-contract-code-preview-export
  source: plan:02-master-prd/Master_PRD.md#FR-426
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M3-F04 (sign-off and terms hash), M2-F12 (token configuration assembly) and M2-F14 (deployment request, chain-id guard).
- Module: M3-MOD-03 Contract Code. Priority: Must.
- Definition of Done adds a manual audit of the contract code with no high vulnerability (Slither is not run in CI; the audit record is the S-14 evidence), and the M3 security report pack (D-035, BR-169).

**Open questions**
- None.

**Decisions**
- Resolved Q-141: The preview is available before Sign-off and is versioned; signing creates a new version with the terms hash and signer, and the latest version is shown (product owner, via spec-m3-f04-smart-contract-code-preview-and-export).
  feature: m3-f05-smart-contract-code-preview-export
- Resolved Q-142: The server signs the deployment through the worker and no browser wallet flow is built (product owner, via spec-m3-f04-smart-contract-code-preview-and-export).
  feature: m3-f05-smart-contract-code-preview-export
- Resolved Q-143: The ZIP download of the smart contract and the deployment configuration is in scope (product owner, via spec-m3-f04-smart-contract-code-preview-and-export).
  feature: m3-f05-smart-contract-code-preview-export
