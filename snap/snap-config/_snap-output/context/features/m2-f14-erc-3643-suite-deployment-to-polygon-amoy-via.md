---
type: Feature
title: "ERC-3643 suite deployment to Polygon Amoy via orchestrator & chain adapter"
slug: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M2-F14
release: M2
origin: snapct-intake
owner: needs-confirmation
---

# ERC-3643 suite deployment to Polygon Amoy via orchestrator & chain adapter

## 1. Purpose and scope

The feature deploys one ERC-3643 (T-REX) token suite per deal to Polygon Amoy. It runs through the orchestrator and the chain adapter. It captures the deployment evidence against the deal. The Deal User requests the deployment. The worker signs and sends it.

**In scope**
- Deployment request that returns 202 with an operation id, with progress over SSE and a polling fallback.
- Deployment through the T-REX factory: token, Identity Registry, claim registries, compliance modules.
- Chain adapter isolation of network, RPC and chain id, and the chain-id guard.
- Write-back of suite addresses, deployment ID, tx hash and timestamp to the deal.
- Supply cap frozen at the Final Issuance Amount multiplied by 10^18 wei (18 decimals).

**Out of scope**
- Mint (M3).
- Shared contracts beyond referencing them.
- Production deployment.
- Signing, sending, retry, stuck-transaction handling and alerts. These belong to M3-F15.
- A fresh deploy. It is an operator runbook outside the application (Scope §6.5).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Requests the deployment of the token suite for the deal. Follows progress. Sees the recorded evidence. |
| Worker (system actor, worker role) | Signs and sends the deployment, indexes the result and records it (BR-154). |
| Chain adapter (system actor) | Isolates network, RPC and chain id. Refuses a wrong chain id. |

## 3. Feature journeys

#### UJ-81: Deploy the token suite
scope: feature
feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via

**Actor:** Deal User · **Goal:** Deploy the ERC-3643 suite for the deal so that investor registration can follow.

1. The Deal User requests deployment with the M2-F13 gate open.
2. The system accepts the request and returns 202 with an operation id.
3. The system shows progress as a status and a percentage over SSE.
4. The worker deploys the suite through the T-REX factory on Polygon Amoy.
5. The operation reaches confirmed. The system writes the evidence to the deal.

**Alternate paths**
- At step 3: SSE is not available → progress is read by polling.

**Error paths**
- At step 1: the gate is closed, or the deal already has a deployed suite → the request is refused.
- At step 4: the configured chain id is a mainnet id without the controlled flag → the chain adapter refuses, nothing is written, and the refusal is audited.
- At step 4: the operation status becomes failed → the Deal User sees failed. Retry rules belong to M3-F15.

```mermaid
flowchart LR
  A[Request deploy] --> B{Gate open, no suite?}
  B -- no --> X[Refused]
  B -- yes --> C[202 + operation id]
  C --> D[Worker deploys via T-REX factory]
  D --> E[Confirmed + evidence on deal]
```

#### UJ-82: Check deployment evidence
scope: feature
feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via

**Actor:** Deal User (the user story M2-F14-US02 names a reviewer) · **Goal:** See that addresses, deployment ID, tx hash and timestamp are recorded, so that deployment is traceable.

1. The Deal User opens the deployed deal.
2. The system shows suite addresses, deployment ID, tx hash, timestamp and supply cap.

**Alternate paths**
- At step 1: the deal has no deployed suite → no evidence is shown.

**Error paths**
- At step 2: the deployment failed → no evidence is written (see SC-343 and ST-49).

```mermaid
flowchart LR
  A[Open deal] --> B[Read deployment record]
```

## 4. Functional requirements

#### FR-716: Deployment request returns an operation id
A Deal User can request a deployment and receive 202 with an operation id. Progress is a status and a percentage, delivered over SSE with polling as fallback. Operation statuses are queued, sending, confirmed and failed (M2-F14-SF01, FR-309). Realizes UJ-81.

**Consequences (testable):**
- The response status is 202 and carries an operation id.
- Progress shows a status and a percentage.
- Progress arrives over SSE. When SSE is not available, polling returns the same progress.

Rules: BR-158

#### FR-717: Deployment is accepted only at an open gate
The system accepts a deployment request only when the M2-F13 gate is open and the deal has no deployed suite (M2-F14-SF01, BR-136). Realizes UJ-81.

**Consequences (testable):**
- With the gate closed, the request is refused and no deployment is attempted.
- For a deal with a deployed suite, a second request is refused.

Rules: BR-387, BR-386, VAL-126

#### FR-718: One transaction for the request
The business change, the Queued ChainInstruction and the pending audit row are written in one database transaction (M2-F14-SF01, FR-315; see M3-F15). Realizes UJ-81.

**Consequences (testable):**
- After a request, the change, the Queued ChainInstruction and the pending audit row exist together, or none exists.

Rules: BR-155, BR-156

#### FR-719: Suite deployment through the T-REX factory
The worker deploys one ERC-3643 suite per deal through the T-REX factory: token, Identity Registry, claim registries and compliance modules. It is configured from the capability manifest (M2-F12) (M2-F14-SF02, FR-310). Realizes UJ-81.

**Consequences (testable):**
- A deployed deal has one token, one Identity Registry, claim registries and compliance modules, deployed to Polygon Amoy.
- The suite configuration comes from the capability manifest.
- The api role does not sign. Only the worker signs.

Rules: BR-385, BR-386, BR-388, BR-389, BR-390, BR-391, BR-154, BR-170

**Out of Scope:** signing, sending, retry and stuck-transaction handling (M3-F15).

#### FR-720: Chain adapter isolates network
The chain adapter isolates network, RPC and chain id. No module imports a network constant. Chain id, RPC endpoint and contract addresses are configuration, never constants (M2-F14-SF03, FR-311). Realizes UJ-81.

**Consequences (testable):**
- No module contains a network constant.
- Changing chain id, RPC endpoint or contract address needs a configuration change only.

Rules: BR-388

#### FR-721: Chain-id guard
The chain adapter refuses a mainnet chain id, or any chain id other than the configured Amoy one, unless an explicit controlled flag is set. A refused request writes nothing and is audited (M2-F14-SF03, FR-312, M2-F14-AC02). Realizes UJ-81.

**Consequences (testable):**
- A configuration with a mainnet chain id and no controlled flag is refused (unit test plus a deployment check on chain id).
- A chain id other than the configured Amoy one is refused without the flag.
- A refused request leaves no deployment record and writes an audit entry.

Rules: VAL-125, BR-385, BR-388

#### FR-722: Deployment evidence write-back
On confirmation the system writes suite addresses, deployment ID, tx hash and timestamp to the deal (M2-F14-SF04, FR-313, M2-F14-AC01). Realizes UJ-81 and UJ-82.

**Consequences (testable):**
- After confirmation the deal holds the suite addresses, deployment ID, tx hash and timestamp.
- Before confirmation the deal holds no suite addresses.

Rules: BR-144, BR-386

#### FR-723: Supply cap freeze
The supply cap is frozen at the Final Issuance Amount multiplied by 10^18 wei (18 decimals). It equals the supply to mint (M3-F06). It cannot be changed afterwards (M2-F14-SF05, FR-314, M2-F14-AC03). Realizes UJ-81.

**Consequences (testable):**
- After deployment the supply cap equals Final Issuance Amount x 10^18.
- A later change to the supply cap is refused.

Rules: VAL-127, BR-386

## 5. Business rules this feature owns

- BR-385 Deployment is testnet only. Pilot tokens are labelled testnet.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14 (BR-134)
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-386 One ERC-3643 suite exists per deal. Supply is fixed at deployment.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14 (BR-135)
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-387 Deployment is not attempted while the M2-F13 deploy gate is closed.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14 (BR-136)
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-388 Deployment is wallet-based. A wrong-network deployment is blocked. The chain adapter isolates network, RPC and chain id.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#102-decision-log-product-owner-answers-2026-12-09
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-389 The display names 'Polygon', 'PolygonScan' and 'Amoy Testnet' are treated as reflected where the workbook shows them (D-033).
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-390 Only the worker signs a deployment. The Owner KMS key configures the suite.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14 (Security & permissions)
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-391 Contract artifacts are deployed by a separate, manually approved pipeline job (Scope §6.3).
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14 (Security & permissions)
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-125 The chain id must be the configured Amoy chain id. A mainnet chain id is refused unless the explicit controlled flag is set.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-126 A deployment request is valid only when the M2-F13 gate is open and the deal has no deployed suite.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-127 The supply cap equals the Final Issuance Amount multiplied by 10^18 wei (18 decimals).
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14-SF05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-336 When the gate is open and the Deal User deploys → the ERC-3643 suite is deployed to Polygon Amoy via orchestrator and chain adapter, and suite addresses, deployment ID, tx hash and timestamp are captured against the deal.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-337 When SSE progress is not available → the client reads the status and percentage by polling.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-338 When the deployment transaction is confirmed → suite addresses, deployment ID, tx hash and timestamp are written back to the deal.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-339 When a deployment request is accepted → the business change, the Queued ChainInstruction and the pending audit row are committed in one transaction.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#FR-315
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-340 When the suite is deployed with a Final Issuance Amount → the supply cap is frozen at that amount x 10^18 wei (18 decimals).
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-341 When anyone tries to change the supply cap after deployment → the change is refused.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-342 When the deployment runs on the QA environment → the time to confirmation is measured against the 2-minute target (D-021) and recorded. It is not a pass or fail condition.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-47 Deployment operation: queued → sending when the worker picks up the ChainInstruction
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#FR-309
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-48 Deployment operation: sending → confirmed when the deployment transaction is confirmed
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#FR-309
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-49 Deployment operation: sending → failed when the deployment fails
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#FR-309
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> queued
  queued --> sending
  sending --> confirmed
  sending --> failed
```

## 9. Exceptions and error handling

- SC-343 When the configured chain id is a mainnet id and the controlled flag is not set → the chain adapter refuses the request, writes nothing and audits the refusal.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-344 When a deployment is requested while the gate is closed, or for a deal that already has a deployed suite → the request is refused.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-345 When a deployment targets a wrong network → the deployment is blocked.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-346 When signing or sending fails, a send error occurs, or a transaction is stuck → M3-F15 handles it: at most 3 retries on send errors, none on a revert. This feature does not build it.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

Notifications: None recorded.

Integrations: the `contract` module (api) queues the request. The `chain` module (worker) signs, sends and indexes. Both call Polygon Amoy through the chain adapter and deploy through the T-REX factory (BR-154, BR-388).

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F14, M1-F07, M2-F13 and M3-F15.
- The configuration comes from the capability manifest (M2-F12).
- Mint (M3-F06) uses the supply cap frozen here. M2-F15, M2-F17, M3-F05 and M4-F07 depend on this feature.
- Amoy chain id 80002 is cited in the older 05_AC pack for context only. The configured chain id is configuration.

**Open questions**
- Related open question: Q-11 (defined in prd/assumptions-log.md).
- Q-145 [NEEDS CONFIRMATION] Requirement_Inventory.md says FR-312 has no Amoy-only check and FR-314 freezes the cap at the allocation total (notional divided by denomination). The Master PRD says any chain id other than Amoy is refused, and the cap is the Final Issuance Amount x 10^18 wei. The Master PRD value is used.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:01-discovery/Requirement_Inventory.md#fr-312
- Q-146 [NEEDS HUMAN INPUT] The Security text says "deploy a separate manually approved pipeline job for contract artifacts". Who approves the job, and is it the same job that runs the worker deployment?
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14
- Q-147 [NEEDS HUMAN INPUT] The PRD lists the operation statuses queued, sending, confirmed and failed without transitions. Can failed follow queued? What does the explicit controlled flag allow, and who sets it?
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#FR-309
- Q-148 [NEEDS CONFIRMATION] User story M2-F14-US02 names a "reviewer". The POV has one user and no roles. The Deal User is used.
  feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
  source: plan:02-master-prd/Master_PRD.md#M2-F14

**Decisions**
- None recorded.
