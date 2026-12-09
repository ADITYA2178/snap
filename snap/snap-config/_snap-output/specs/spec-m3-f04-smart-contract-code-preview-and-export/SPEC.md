---
id: SPEC-m3-f04-smart-contract-code-preview-and-export
companions:
  - ../../context/features/m3-f05-smart-contract-code-preview-export.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m3-f05-smart-contract-code-preview-export
refs: [M3-F05-SF01, M3-F05-SF02, M3-F05-SF03, M3-F05-SF04]
covers: [FR-422, FR-423, FR-424, FR-425, FR-426, FR-427]
acceptance: [M3-F05-AC01, M3-F05-AC02, M3-F05-AC03, M3-F05-AC04, M3-F05-AC05]
planner_rules: [BR-208, BR-209]
epic: FIBB-99230
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99230
order: 34
depends_on_specs:
  - spec-m3-f03-issuance-sign-off-and-terms-lock
  - spec-m2-f12-rule-to-capability-mapping-and-token-configuration
  - spec-m2-f14-erc-3643-suite-deployment-to-polygon-amoy
rules_touched: [BR-165, BR-371, BR-372, BR-373, BR-374, BR-375, VAL-116, VAL-117, VAL-118, VAL-119, VAL-120, ST-46]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M3-F05 Smart Contract Code Preview and export, with the Code Deployment screen

## Why

A mandate to meet. Before the deal is signed, and before anything is deployed, the Deal User must be able to see exactly what contract code follows from the deal, take a copy of it, and later deploy it from a screen that shows where it went. Until now the contract package has only existed at the back end. This feature exposes it in two steps: the Code Preview (Step 8, before Sign-off) and the Code Deployment screen (Step 10, after it). M3 is derived from non-workbook sources (D-007, D-008, D-019, D-028), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The user sees the contract that follows from the deal, before and after sign-off.
  - **success:** The Code Preview (Step 8) shows the generated contract code from pre-reviewed modules, and it is versioned. Before sign-off the constants equal the current stored terms and the terms hash and signer show as not yet set. After sign-off a new version embeds the signer and `TERMS_HASH_SHA256` equal to the 'Termsheet SHA', and the latest version is shown (AC01).

- **CAP-2**
  - **intent:** The user can take the contract and its configuration away.
  - **success:** The user can copy the code, download the `.sol` file, and download one ZIP file that holds the smart contract and the deployment configuration. After deployment the user can export JSON with the address, chainId 80002, tx hash, terms hash, dealId, trancheId and correlationId (AC03).

- **CAP-3**
  - **intent:** The code is built only from approved parts and always compiles.
  - **success:** The generated code reflects only the capabilities of the M2-F12 manifest. Every generated package compiles, including when a text value contains quotes, backslashes or line breaks, because special characters are escaped (AC02).

- **CAP-4**
  - **intent:** A signed deal can be deployed from a screen that shows what happened.
  - **success:** The Code Deployment screen (Step 10) deploys a signed deal by sending the M2-F14 request and showing its progress. It shows the network as 'Polygon', the explorer as 'PolygonScan' and the testnet as 'Amoy Testnet', and shows the deployed address with its explorer link. A deployment to the wrong network is blocked by the M2-F14 chain-id guard (AC04, AC05).

## Constraints

- The network is Polygon Amoy only, and mainnet needs the explicit controlled flag (BR-208, S-02). The mock and testnet labelling is visible (BR-209, S-19). Generation uses pre-reviewed obligation-selected modules and no free-form Solidity. Freeze, forced transfer and lock-up stay configuration only, so the code reflects only the five capabilities of the M2-F12 manifest (D-026, D-028).
- 'Polygon', 'PolygonScan' and 'Amoy Testnet' are asserted verbatim (D-019, D-033). The file names inside the ZIP, the explorer URL pattern and any label not named in the PRD are not asserted. The user is authenticated, every endpoint is deny-by-default and the acting user is recorded (D-003).
- Slither is not run in CI. The contract code is audited manually and there must be no high vulnerability. This replaces the PRD's "Slither clean on generated modules" Definition of Done. The M3 security report pack from Wiz, Checkmarx, Dependabot and CodeQL is still submitted (D-035).
- Product owner answers that settle the PRD: the preview comes before Sign-off and is versioned, overriding FR-422 and AC05; the ZIP of contract and deployment configuration is added; the deploy action uses the M2-F14 request and no browser wallet flow is built; the two screens stay in one spec.

## Non-goals

- The back-end deployment (M2-F14), the signing worker and retry (M3-F15), and a browser wallet signing flow.
- Free-form Solidity, the investor portal and Connect Wallet, and mint (M3-F06).
- Slither in CI.

## Success signal

- AC01 to AC05 pass on the dev environment: a tester opens the preview before sign-off and sees code built from the current terms with the hash and signer not yet set, signs and sees a new version embedding the signer and the 'Termsheet SHA', downloads the `.sol` and the ZIP, deploys from Step 10 and sees 'Polygon', 'PolygonScan', 'Amoy Testnet', the address with its explorer link, and exports the JSON. No baseline or target measure is stated.

## Assumptions

- The deploy action on Step 10 is available only for a signed deal whose M2-F13 gate is open.
- The ZIP holds the generated Solidity source and the capability manifest, ABI and deploy script of M2-F12.

## Open Questions

- Business impact and success measure for the preview and deployment screens: TBD, deferred by the owner (D-037).
