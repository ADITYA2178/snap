# M2-F14 ERC-3643 suite deployment to Polygon Amoy via orchestrator and chain adapter — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M2-F14 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99215](https://teamipreo.atlassian.net/jira/browse/FIBB-99215)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature has no screen of its own in M2. Every scenario is checked at the API and server level.

## Cross-cutting rules

- **CC-1** Deployment is attempted only when the M2-F13 gate is open, and one ERC-3643 suite is deployed per deal. The supply is fixed at deployment. (SPEC constraint; PRD BR-135, BR-136.)
- **CC-2** Testnet only: pilot tokens are labelled testnet and the network is 'TestNet (Amoy)'. The chain id, RPC endpoint and contract addresses are configuration and never constants. (SPEC constraint; PRD BR-134, FR-311, S-02, D-033.)
- **CC-3** Only the worker signs and the Owner KMS key configures the suite. Signing, sending, retry (at most 3 on send errors, none on a revert), stuck-transaction handling and alerts are provided by M3-F15 and are not built here. (SPEC constraint; PRD Scope 6.3, M3-F15.)
- **CC-4** Every endpoint is deny-by-default and the acting user is recorded. There is one Deal User and no roles. An unauthenticated call returns nothing and changes nothing. (SPEC constraint; PRD BR-100, D-003.)
- **CC-5** The scenarios run on the QA environment against Amoy; the chain-id guard also has a unit check in CI. The 'confirmed within 2 minutes' target (D-021) is reported and not asserted. (SPEC constraint; user answers.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: the supply cap uses the Multiple denomination, a refused request writes nothing and is audited, and redeploy is an operator runbook outside the application. (SPEC constraint.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: A deploy request behind an open gate is accepted once per deal

**User Story**

As a Deal User, I want to deploy the token suite for my ready deal, so that investor registration can follow.

**Context**

The deploy request is accepted only when the M2-F13 gate is open and the deal has no deployed suite. The business change, the queued instruction and the pending audit row are written in one database transaction.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal whose gate is open and that has no deployed suite
**WHEN** a deploy request is made
**THEN** it returns 202 with an operation id
**AND** the business change, the queued instruction and the pending audit row exist together

_Scenario 2_
**GIVEN** a deal whose gate is closed
**WHEN** a deploy request is made
**THEN** it is refused
**AND** nothing is queued

_Scenario 3_
**GIVEN** a deal that already has a deployed suite
**WHEN** a second deploy request is made
**THEN** it is refused
**AND** no second instruction is queued

_Scenario 4_
**GIVEN** the transaction fails part way
**WHEN** the request is made
**THEN** none of the three records is kept

**Validations**

- The gate is that of M2-F13 (CC-1).
- Redeploy is not available in the application (CC-6).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Two deploy requests arrive at the same time | Only one is accepted. |

**Out of Scope**

The signing and sending (M3-F15); the screen (M3).

**Assumptions**

- The operation id identifies the queued instruction.

**References & Dependencies**

CC-1, CC-3, CC-4, CC-6, CC-7. PRD M2-F14 SF01, FR-309, FR-315, BR-135, BR-136, AC01. Depends on M2-F13.

**Traceability:** SF M2-F14-SF01; FR FR-309, FR-315; AC M2-F14-AC01; BR BR-135, BR-136; Lake rules BR-386, BR-387, VAL-126.

## Story 2: Deployment progress is delivered as a status and percentage

**User Story**

As a Deal User, I want to follow the deployment, so that I know where it is.

**Context**

Progress is a status and a percentage delivered over SSE, with polling as fallback. The statuses are queued, sending, confirmed and failed.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an accepted deploy request
**WHEN** the client listens for progress over SSE
**THEN** it receives the status and percentage as they change

_Scenario 2_
**GIVEN** SSE is not available
**WHEN** the client polls the operation
**THEN** it receives the same status and percentage

_Scenario 3_
**GIVEN** the deployment is confirmed
**WHEN** progress is read
**THEN** the status is confirmed at 100 percent

_Scenario 4_
**GIVEN** the deployment fails
**WHEN** progress is read
**THEN** the status is failed
**AND** no retry is started by this feature

**Validations**

- Only the four statuses are reported.
- The cause of a failure and the retry come from M3-F15 (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The client reconnects mid-way | It resumes from the current status. |

**Out of Scope**

The progress screen (M3) and retry (M3-F15).

**Assumptions**

- The confirmation time is measured against 2 minutes and not asserted (CC-5).

**References & Dependencies**

CC-3 to CC-5, CC-7. PRD M2-F14 SF01, FR-309, AC01, D-021. Depends on story 1.

**Traceability:** SF M2-F14-SF01; FR FR-309; AC M2-F14-AC01.

## Story 3: One ERC-3643 suite is deployed per deal from the manifest

**User Story**

As a Deal User, I want the token suite deployed as my deal configured it, so that it behaves as the rules require.

**Context**

The worker deploys the token, the Identity Registry, the claim registries and the compliance modules through the T-REX factory, configured from the M2-F12 capability manifest and package.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an accepted deploy request and a manifest for the deal
**WHEN** the worker runs
**THEN** one suite is deployed to Amoy through the T-REX factory
**AND** it contains the token, the Identity Registry, the claim registries and the compliance modules

_Scenario 2_
**GIVEN** the suite is deployed
**WHEN** its configuration is read back
**THEN** it matches the capabilities in the manifest

_Scenario 3_
**GIVEN** the deal already has a suite
**WHEN** the worker is asked again
**THEN** no second suite is deployed

**Validations**

- Configuration comes only from the manifest (M2-F12).
- One suite per deal (CC-1).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The manifest changed after the request was accepted | The configuration used is the manifest current at deployment and the change is audited. |

**Out of Scope**

Mint, shared contracts and registration of investors (M3, M2-F15).

**Assumptions**

- The pre-reviewed modules are those of M2-F12.

**References & Dependencies**

CC-1 to CC-3, CC-5, CC-7. PRD M2-F14 SF02, FR-310, BR-134, BR-135, AC01. Depends on M2-F12.

**Traceability:** SF M2-F14-SF02; FR FR-310; AC M2-F14-AC01; BR BR-134, BR-135; Lake rules BR-385, BR-386, BR-390.

## Story 4: The chain adapter isolates the network and refuses a wrong or mainnet chain id

**User Story**

As a reviewer, I want deployments to go only to the intended test network, so that nothing reaches mainnet.

**Context**

The chain adapter holds the network, RPC endpoint, chain id and contract addresses as configuration and refuses any chain id other than the configured Amoy one unless the controlled mainnet flag is set. A refused request writes nothing and is audited.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the configuration names the Amoy chain id
**WHEN** the adapter is invoked
**THEN** the request proceeds

_Scenario 2_
**GIVEN** the configuration names a mainnet chain id and the controlled flag is not set
**WHEN** the adapter is invoked
**THEN** the request is refused
**AND** nothing is sent or written to the deal
**AND** the refusal is audited under the acting user

_Scenario 3_
**GIVEN** the chain id is any other than the configured one
**WHEN** the adapter is invoked
**THEN** the request is refused and audited

_Scenario 4_
**GIVEN** the source code is checked
**WHEN** modules are inspected
**THEN** no module holds a network constant

**Validations**

- The guard is tested by a unit check in CI and a deployment check on chain id (CC-5).
- The controlled flag is explicit configuration.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The flag is set without a mainnet chain id | Nothing changes for the Amoy chain id. |

**Out of Scope**

Production deployment.

**Assumptions**

- The configured chain id is environment configuration (80002 is for context only).

**References & Dependencies**

CC-2, CC-4, CC-5, CC-7. PRD M2-F14 SF03, FR-311, FR-312, BR-134, AC02. Depends on M1-F14, M1-F07.

**Traceability:** SF M2-F14-SF03; FR FR-311, FR-312; AC M2-F14-AC02; BR BR-134; Lake rules BR-385, BR-388, VAL-125.

## Story 5: Deployment evidence is written back to the deal

**User Story**

As a reviewer, I want addresses, deployment ID, tx hash and timestamp recorded, so that deployment is traceable.

**Context**

When the deployment is confirmed the worker records the evidence against the deal.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a confirmed deployment
**WHEN** the deal is read
**THEN** it shows the suite addresses
**AND** it shows the deployment ID, the tx hash and the timestamp

_Scenario 2_
**GIVEN** a deployment that fails
**WHEN** the deal is read
**THEN** no suite addresses are recorded

_Scenario 3_
**GIVEN** the evidence is recorded
**WHEN** the audit is read
**THEN** the write-back is on the audit record under the acting user

**Validations**

- The evidence is written once, on confirmation.
- Display names follow D-033.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The write-back is repeated | The recorded values are unchanged. |

**Out of Scope**

The display of the evidence in the Code Deployment screen (M3).

**Assumptions**

- The deployment ID is created by the platform.

**References & Dependencies**

CC-2 to CC-5, CC-7. PRD M2-F14 SF04, FR-313, AC01. Depends on story 3.

**Traceability:** SF M2-F14-SF04; FR FR-313; AC M2-F14-AC01; Lake rules BR-389.

## Story 6: The supply cap is frozen at the allocation total divided by the Multiple denomination

**User Story**

As a Deal User, I want the supply fixed to my allocation, so that no more tokens can exist than I allocated.

**Context**

The supply cap equals the allocation total divided by the Multiple denomination in whole units. It is frozen at deployment and cannot be changed afterwards.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an allocation total that divides by the Multiple denomination into a whole number
**WHEN** the suite is deployed
**THEN** the supply cap is frozen at that number

_Scenario 2_
**GIVEN** an allocation total that does not divide into a whole number
**WHEN** a deploy request is made
**THEN** it is refused before anything is sent
**AND** nothing is queued

_Scenario 3_
**GIVEN** the supply cap is frozen
**WHEN** a change of the cap is requested
**THEN** it is refused and the cap is unchanged

**Validations**

- The cap is computed on the server from the saved allocation.
- The Multiple denomination is that of M1-F05.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The allocation changes after the cap is frozen | The deployed cap is unchanged. |

**Out of Scope**

Mint (M3).

**Assumptions**

- The Final Issuance Amount equals the allocation total when the gate is open.

**References & Dependencies**

CC-1, CC-3 to CC-7. PRD M2-F14 SF05, FR-314, BR-135, AC03. Depends on M2-F09, M2-F13.

**Traceability:** SF M2-F14-SF05; FR FR-314; AC M2-F14-AC03; BR BR-135; Lake rules BR-386, VAL-127.
