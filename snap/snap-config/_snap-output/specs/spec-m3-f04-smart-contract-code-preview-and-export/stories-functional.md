# M3-F05 Smart Contract Code Preview and export, with the Code Deployment screen — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M3-F05 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99230](https://teamipreo.atlassian.net/jira/browse/FIBB-99230)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** The user is authenticated, every endpoint behind these steps is deny-by-default, and the acting user is recorded. An unauthorized call returns nothing and changes nothing. (SPEC constraint; PRD BR-100, D-003.)
- **CC-2** The generated code uses only pre-reviewed obligation-selected modules and no free-form Solidity, and reflects only the five capabilities of the M2-F12 manifest. Freeze, forced transfer and lock-up stay configuration only. (SPEC constraint; PRD D-007, D-008, D-026, D-028.)
- **CC-3** The preview comes before Sign-off (Step 8) and is versioned; the Code Deployment screen is Step 10, after Sign-off. Before sign-off the terms hash and signer are not yet set; after sign-off a new version embeds them and the latest version is shown. (SPEC CAP-1; user answers.)
- **CC-4** The network is Polygon Amoy only, and mainnet needs the explicit controlled flag. The mock and testnet labelling is visible. 'Polygon', 'PolygonScan' and 'Amoy Testnet' are asserted verbatim. The file names inside the ZIP, the explorer URL pattern and labels not named in the PRD are not asserted. (SPEC constraint; PRD BR-208, BR-209, D-019, D-033.)
- **CC-5** The deploy action sends the M2-F14 deploy request and shows its progress. No browser wallet signing flow is built. The wrong-network block is the M2-F14 chain-id guard, and retry after a failure is provided by M3-F15. (SPEC CAP-4; user answers.)
- **CC-6** Slither is not run in CI. The contract code is audited manually with no high vulnerability; this is a constraint and is not tested by a story. (SPEC constraint; user answers.)
- **CC-7** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: the preview before sign-off with versions, the ZIP download, and the server-side deployment. Test data is synthetic only. (SPEC constraint; PRD S-01.)

## Story 1: The Code Preview shows the generated code before sign-off

**User Story**

As a Deal User, I want to see the contract code that follows from my deal before I sign, so that I can check it.

**Context**

The Code Preview (Step 8) shows the generated contract code from pre-reviewed modules. It is versioned. Before sign-off the constants equal the current stored terms and the terms hash and signer are shown as not yet set.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal that is not signed and whose earlier steps are Complete
**WHEN** the Code Preview is opened
**THEN** the generated code is shown
**AND** the constants equal the current stored terms

_Scenario 2_
**GIVEN** the preview is shown before sign-off
**WHEN** the terms hash and signer are looked for
**THEN** they are shown as not yet set

_Scenario 3_
**GIVEN** the stored terms are changed and the preview is opened again
**WHEN** the code is viewed
**THEN** the constants equal the new stored terms
**AND** it is a new version

_Scenario 4_
**GIVEN** the preview is shown
**WHEN** the code is checked
**THEN** it contains only pre-reviewed modules
**AND** it reflects only the capabilities of the M2-F12 manifest

**Validations**

- The preview is available before sign-off (CC-3).
- No free-form Solidity (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A previous version exists | The latest version is shown and earlier versions are kept. |

**Out of Scope**

The signed version (story 2); the downloads (story 3).

**Assumptions**

- The preview reads the package of M2-F12.

**References & Dependencies**

CC-1 to CC-3, CC-7. PRD M3-F05 SF01, FR-423, AC01. Depends on M2-F12, M3-F04.

**Traceability:** SF M3-F05-SF01; FR FR-422, FR-423; AC M3-F05-AC01; Lake rules BR-371, BR-372, VAL-116, ST-46.

## Story 2: After sign-off a new version embeds the signer and the Termsheet SHA

**User Story**

As a Deal User, I want the signed contract to carry the signer and the terms hash, so that the code is bound to what I approved.

**Context**

Signing creates a new version of the package that embeds the signer and `TERMS_HASH_SHA256`. The preview then shows the latest version.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal that has just been signed
**WHEN** the Code Preview is opened
**THEN** the latest version is shown
**AND** it embeds the signer
**AND** it embeds `TERMS_HASH_SHA256`

_Scenario 2_
**GIVEN** the signed version is shown
**WHEN** `TERMS_HASH_SHA256` is compared with the 'Termsheet SHA'
**THEN** they are equal

_Scenario 3_
**GIVEN** the signed version is shown
**WHEN** its constants are compared with the signed terms
**THEN** ISIN, issuer LEI, currency, tranche issuance amount and terms hash equal the signed terms

_Scenario 4_
**GIVEN** the deal is signed
**WHEN** the earlier version is looked for
**THEN** it is kept and is not the one shown

**Validations**

- The hash equals the recorded 'Termsheet SHA' (M3-F04).
- The latest version is the one shown (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The preview is opened before the version is built | The earlier version is shown until the new one exists. |

**Out of Scope**

The signing itself (M3-F04).

**Assumptions**

- The new version is created when the deal is signed.

**References & Dependencies**

CC-1 to CC-3, CC-7. PRD M3-F05 SF01, FR-422 as amended, FR-423, AC01. Depends on M3-F04.

**Traceability:** SF M3-F05-SF01; FR FR-422, FR-423; AC M3-F05-AC01; Lake rules BR-372, VAL-116, ST-46.

## Story 3: Copy, download the .sol file, or download one ZIP

**User Story**

As a Deal User, I want to take the contract and its deployment configuration away, so that I can keep or inspect them.

**Context**

The preview offers Copy, a download of the `.sol` file and a download of one ZIP file that holds the smart contract and the deployment configuration.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the preview is shown
**WHEN** Copy is used
**THEN** the code is copied

_Scenario 2_
**GIVEN** the preview is shown
**WHEN** the `.sol` download is used
**THEN** a `.sol` file with the shown code is downloaded

_Scenario 3_
**GIVEN** the preview is shown
**WHEN** the ZIP download is used
**THEN** one ZIP file is downloaded
**AND** it holds the smart contract and the deployment configuration

_Scenario 4_
**GIVEN** the ZIP is opened
**WHEN** its contents are checked
**THEN** it holds the generated Solidity source
**AND** it holds the capability manifest, the ABI and the deploy script

**Validations**

- The ZIP is a single file (CC-4).
- The file names are not asserted (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The download is used before sign-off | The ZIP holds the version shown at that time. |

**Out of Scope**

The JSON export after deployment (story 6).

**Assumptions**

- The ZIP holds the M2-F12 package files.

**References & Dependencies**

CC-1, CC-3, CC-4, CC-7. PRD M3-F05 SF02, FR-425, AC03. Depends on story 1.

**Traceability:** SF M3-F05-SF02; FR FR-425; AC M3-F05-AC03; Lake rules VAL-120.

## Story 4: The generated code reflects the manifest, compiles and escapes special characters

**User Story**

As a reviewer, I want the generated code to be built only from approved parts and to always compile, so that no broken or unreviewed code is offered.

**Context**

For each generated package the code reflects only the capabilities in the manifest and compiles. Text values with special characters are escaped.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a manifest with a set of capabilities
**WHEN** the code is generated
**THEN** it reflects exactly those capabilities
**AND** it adds no other setting

_Scenario 2_
**GIVEN** any generated package
**WHEN** it is compiled
**THEN** compilation succeeds

_Scenario 3_
**GIVEN** a text value contains quotes, backslashes or line breaks
**WHEN** the code is generated and compiled
**THEN** the characters are escaped
**AND** compilation succeeds

_Scenario 4_
**GIVEN** a package includes the terms hash and signer
**WHEN** it is compiled
**THEN** compilation succeeds

**Validations**

- Compilation must succeed for every package (CC-2).
- The manual audit is a constraint and is not tested here (CC-6).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A text value is empty | The code compiles. |

**Out of Scope**

Static analysis in CI (not run); the audit itself.

**Assumptions**

- The compiler version is part of the environment.

**References & Dependencies**

CC-2, CC-6, CC-7. PRD M3-F05 FR-424 as amended, FR-427, AC02. Depends on M2-F12.

**Traceability:** SF M3-F05-SF01; FR FR-424, FR-427; AC M3-F05-AC02; Lake rules BR-165, BR-371, VAL-117.

## Story 5: The Code Deployment screen deploys through the M2-F14 request and shows progress

**User Story**

As a Deal User, I want to deploy my signed deal from a screen and see how it is going, so that I know when it is done.

**Context**

The Code Deployment screen (Step 10) sends the M2-F14 deploy request and shows its progress. It shows 'Polygon', 'PolygonScan' and 'Amoy Testnet'.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a signed deal whose M2-F13 gate is open
**WHEN** the Code Deployment screen is opened
**THEN** it shows the network as 'Polygon'
**AND** it shows the explorer as 'PolygonScan'
**AND** it shows the testnet as 'Amoy Testnet'

_Scenario 2_
**GIVEN** the screen is shown
**WHEN** the deploy action is used
**THEN** the M2-F14 deploy request is sent
**AND** the progress status and percentage are shown

_Scenario 3_
**GIVEN** the deployment fails
**WHEN** the screen is viewed
**THEN** a failed status is shown
**AND** retry is provided by M3-F15

_Scenario 4_
**GIVEN** the configured chain id is not Amoy
**WHEN** the deploy action is used
**THEN** it is blocked by the M2-F14 chain-id guard

_Scenario 5_
**GIVEN** the deal is not signed or the gate is closed
**WHEN** the deploy action is requested
**THEN** it is refused

**Validations**

- No browser wallet flow is built (CC-5).
- The three labels are asserted verbatim (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The deploy action is used twice | The second request is refused as in M2-F14. |

**Out of Scope**

The deployment itself (M2-F14) and retry (M3-F15).

**Assumptions**

- The deploy action is available only for a signed deal.

**References & Dependencies**

CC-1, CC-4, CC-5, CC-7. PRD M3-F05 SF04, FR-426 as amended, BR-208, BR-209, AC04, AC05. Depends on M2-F14, M3-F04.

**Traceability:** SF M3-F05-SF04; FR FR-426; AC M3-F05-AC04, M3-F05-AC05; BR BR-208, BR-209; Lake rules BR-373, BR-374, BR-375, VAL-118.

## Story 6: After deployment the address, explorer link and JSON export are available

**User Story**

As a Deal User, I want to see where my token was deployed and export the record, so that I can verify and share it.

**Context**

When the deployment is confirmed the screen shows the deployed address with its explorer link, and Export JSON becomes available.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a confirmed deployment
**WHEN** the Code Deployment screen is viewed
**THEN** the deployed address is shown
**AND** an explorer link for it is shown

_Scenario 2_
**GIVEN** before the deployment is confirmed
**WHEN** Export JSON is looked for
**THEN** it is not available

_Scenario 3_
**GIVEN** a confirmed deployment
**WHEN** Export JSON is used
**THEN** a JSON file is downloaded
**AND** it holds the address, chainId 80002, tx hash, terms hash, dealId, trancheId and correlationId

_Scenario 4_
**GIVEN** the JSON is read
**WHEN** its values are compared with the deal
**THEN** each equals the stored value
**AND** the terms hash equals the 'Termsheet SHA'

**Validations**

- Export JSON needs the address and tx hash, so it follows deployment (CC-3).
- The explorer URL pattern is not asserted (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The deployment is confirmed after the screen was opened | The address and the export appear without leaving the step. |

**Out of Scope**

The evidence write-back (M2-F14).

**Assumptions**

- The deployed values are those written back by M2-F14.

**References & Dependencies**

CC-1, CC-3, CC-4, CC-7. PRD M3-F05 SF03, SF04, FR-425, FR-426, AC03. Depends on M2-F14.

**Traceability:** SF M3-F05-SF03, M3-F05-SF04; FR FR-425, FR-426; AC M3-F05-AC03; BR BR-209; Lake rules BR-374, VAL-119.
