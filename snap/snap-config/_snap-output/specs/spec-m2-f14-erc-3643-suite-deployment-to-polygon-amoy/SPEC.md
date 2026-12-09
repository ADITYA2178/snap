---
id: SPEC-m2-f14-erc-3643-suite-deployment-to-polygon-amoy
companions:
  - ../../context/features/m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m2-f14-erc-3643-suite-deployment-to-polygon-amoy-via
refs: [M2-F14-SF01, M2-F14-SF02, M2-F14-SF03, M2-F14-SF04, M2-F14-SF05]
covers: [FR-309, FR-310, FR-311, FR-312, FR-313, FR-314, FR-315]
acceptance: [M2-F14-AC01, M2-F14-AC02, M2-F14-AC03]
planner_rules: [BR-134, BR-135, BR-136]
epic: FIBB-99215
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99215
order: 28
depends_on_specs:
  - spec-m1-f07-dlt-tokenised-issuance-section
  - spec-m1-f14-environments-cicd-and-key-vault-baseline
  - spec-m2-f12-rule-to-capability-mapping-and-token-configuration
  - spec-m2-f13-pre-deployment-validation-deploy-gate
rules_touched: [BR-385, BR-386, BR-387, BR-388, BR-389, BR-390, BR-391, VAL-125, VAL-126, VAL-127]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M2-F14 ERC-3643 suite deployment to Polygon Amoy via orchestrator and chain adapter

## Why

A mandate to meet. Once a deal is ready, the platform must put its token on the pilot testnet and keep the proof, so that investors can be registered and the deployment can be traced afterwards. A deployed suite cannot be undone and carries a fixed supply, so the deployment must run only behind the gate, only on the intended network, and must record exactly what was deployed. This feature builds the deployment behind the gate. Signing and sending are M3-F15 and the screen is M3. M2 is derived from non-workbook sources (D-006, D-007), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** A ready deal can be deployed once, and the user can follow it.
  - **success:** A deploy request is accepted only when the M2-F13 gate is open and the deal has no deployed suite. It returns 202 with an operation id, and the business change, the queued instruction and the pending audit row are written in one database transaction. Progress, a status and a percentage, arrives over SSE with polling as fallback. A second request for a deployed deal is refused (AC01).

- **CAP-2**
  - **intent:** The deployed token is the one the deal configured.
  - **success:** The worker deploys one ERC-3643 suite per deal, made of the token, the Identity Registry, the claim registries and the compliance modules, through the T-REX factory. It is configured from the capability manifest and package of M2-F12 (AC01).

- **CAP-3**
  - **intent:** A deployment can only go to the intended test network.
  - **success:** The chain adapter holds network, RPC endpoint, chain id and contract addresses as configuration, and no module holds a network constant. It refuses a mainnet chain id, or any chain id other than the configured Amoy one, unless the controlled flag is set. A refused request writes nothing and is audited (AC02).

- **CAP-4**
  - **intent:** The deployment leaves a trace on the deal.
  - **success:** On confirmation the suite addresses, deployment ID, tx hash and timestamp are written back to the deal (AC01).

- **CAP-5**
  - **intent:** The supply of the token matches the allocation and cannot change.
  - **success:** The supply cap is frozen at the allocation total divided by the Multiple denomination in whole units, and cannot be changed afterwards. When the result is not a whole number the request is refused before anything is sent (AC03).

## Constraints

- Testnet only, and pilot tokens are labelled testnet (BR-134, S-02, S-19). One suite per deal, with the supply fixed at deployment (BR-135). No deployment while the M2-F13 gate is closed (BR-136).
- Only the worker signs, and the Owner KMS key configures the suite. Contract artifacts go through a separate manually approved pipeline job (Scope 6.3).
- Signing, sending, retry (at most 3 on send errors, none on a revert), stuck-transaction handling and alerts belong to M3-F15 and are not built here. This spec defines the request, the operation statuses (queued, sending, confirmed, failed) and the write-back.
- Display names 'Polygon', 'PolygonScan' and 'Amoy Testnet' follow D-033. 'Confirmed within 2 minutes' (D-021) is a target measured on the QA environment and is not asserted as pass or fail. A fresh deploy is an operator runbook outside the application.
- Product owner answers that settle the PRD: the supply cap uses the Multiple denomination; a refused request writes nothing and is audited; progress is a status plus a percentage.

## Non-goals

- Mint (M3), shared contracts beyond referencing them, production deployment.
- The signing worker and ChainInstruction processing (M3-F15), the Code Deployment screen (M3), investor registration (M2-F15).
- Static analysis (taken in M3) and the redeploy action in the application.

## Success signal

- For a ready deal on the QA environment, a tester sees a deploy request return 202 with an operation id, progress reach confirmed, and the suite addresses, deployment ID, tx hash, timestamp and supply cap on the deal; sees a second request, a not-ready deal, a non-whole supply cap and a wrong or mainnet chain id each refused with nothing sent. Time to confirmation is measured against the 2-minute target and not asserted.

## Assumptions

- The Amoy chain id is environment configuration (80002 is cited in the PRD for context only).
- The Multiple denomination and the Final Issuance Amount are those stored by M1-F05 and M2-F09.

## Open Questions

- Business impact and success measure for the deployment: TBD, deferred by the owner (D-037).
