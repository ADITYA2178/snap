# M2-F15 Allocated-investor on-chain registration — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M2-F15 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99208](https://teamipreo.atlassian.net/jira/browse/FIBB-99208)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature has no screen in M2. Every scenario is checked at the API and chain level.

## Cross-cutting rules

- **CC-1** Registration occurs after the M2-F14 deployment is confirmed, and the allocation file checks stay off-chain. One wallet per investor. Registration is performed through ChainInstructions under the signing policy of M3-F15. (SPEC constraint; PRD BR-137, BR-138, BR-139.)
- **CC-2** The wallets registered are the allocated investor wallets and the B&D wallet, which is the Wallet Address on the Bill & Deliver Agent card of M2-F03. (SPEC CAP-1; user answers.)
- **CC-3** The wallet rule is that of M2-F04: 0x plus 40 hexadecimal characters and not the zero address, with no EIP-55 case enforced. The address is converted to its checksum form when sent to the chain. (SPEC constraint; PRD D-025.)
- **CC-4** The claim-issuer KMS key signs claims only, and the Identity Registry accepts writes only from the token agent. (SPEC constraint; PRD Security & permissions.)
- **CC-5** A wallet that is already registered is never registered again, because registering it again reverts, and a revert is never retried. An infrastructure failure is retried at most 3 times by M3-F15. (SPEC constraint; user answers.)
- **CC-6** The allocation is final when the deal is signed off (M3). This feature builds no confirm-final action, and after sign-off the Allocation step is locked by M2-F08 and M2-F10, so re-upload after sign-off is not a scenario here. (SPEC constraint; user answers.)
- **CC-7** Every endpoint is deny-by-default and the acting user is recorded. There is one Deal User and no roles. Scenarios run on the QA environment against Amoy, and the registry access control is also checked by Hardhat contract tests. Test data is synthetic only. (SPEC constraint; PRD BR-100, D-003, S-01; user answers.)

## Story 1: Registration starts after deployment and creates an identity per wallet

**User Story**

As a Deal User, I want my allocated wallets and the B&D wallet registered after deployment without acting, so that only eligible holders can take the token.

**Context**

When the M2-F14 deployment is confirmed, registration starts automatically. The worker creates an identity (ONCHAINID) for each allocated wallet and for the B&D wallet, and each wallet has a status.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a confirmed deployment and an allocation with investor wallets
**WHEN** registration starts
**THEN** it starts automatically with no user action
**AND** an identity is created for each allocated wallet and for the B&D wallet

_Scenario 2_
**GIVEN** registration is under way
**WHEN** the wallet statuses are read
**THEN** each wallet shows pending, registered or failed

_Scenario 3_
**GIVEN** the deployment is not confirmed
**WHEN** registration is requested
**THEN** it does not start

_Scenario 4_
**GIVEN** a wallet is not well-formed or is the zero address
**WHEN** registration is requested
**THEN** it is not registered

**Validations**

- Wallets follow the M2-F04 rule (CC-3).
- The B&D wallet is included (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The B&D wallet is also an investor wallet | One identity exists for it. |

**Out of Scope**

The claim (story 2) and the registry entry (story 3).

**Assumptions**

- The statuses are stored with the deal.

**References & Dependencies**

CC-1 to CC-3, CC-7. PRD M2-F15 SF01, FR-316, BR-137, BR-138, AC01. Depends on M2-F10, M2-F14.

**Traceability:** SF M2-F15-SF01; FR FR-316; AC M2-F15-AC01; BR BR-137, BR-138; Lake rules BR-289, BR-290, VAL-69.

## Story 2: Each identity receives an eligible-investor claim signed by the claim-issuer key

**User Story**

As a reviewer, I want every identity vouched for by the platform's claim issuer only, so that eligibility cannot be claimed by anyone else.

**Context**

Each identity receives an 'eligible investor' claim signed by the SCO claim-issuer KMS key.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an identity created for a wallet
**WHEN** its claim is read
**THEN** it carries an 'eligible investor' claim
**AND** the claim is signed by the claim-issuer KMS key

_Scenario 2_
**GIVEN** a claim signed by any other key is presented
**WHEN** it is checked
**THEN** it is not accepted

_Scenario 3_
**GIVEN** the claim is added
**WHEN** the audit is read
**THEN** the claim action is recorded with its tx hash

**Validations**

- Only the claim-issuer key signs claims (CC-4).
- The claim-issuer key signs nothing else.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The claim-issuer key is unavailable | The wallet stays pending until the instruction succeeds; no other key is used. |

**Out of Scope**

Registering in the registry (story 3).

**Assumptions**

- The claim-issuer key is held in the key vault.

**References & Dependencies**

CC-1, CC-4, CC-7. PRD M2-F15 SF02, FR-317, AC01. Depends on story 1.

**Traceability:** SF M2-F15-SF02; FR FR-317; AC M2-F15-AC01; Lake rules BR-292.

## Story 3: Each wallet is registered in the Identity Registry with recorded tx hashes

**User Story**

As a reviewer, I want each wallet registered in the registry by the token agent only, with its transactions recorded, so that registration is traceable.

**Context**

Each wallet is registered in the token's Identity Registry. The tx hashes of the identity, claim and registry actions are recorded and audited.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a wallet with an identity and a claim
**WHEN** it is registered
**THEN** it is in the token's Identity Registry
**AND** its status is registered

_Scenario 2_
**GIVEN** a write is attempted by an account other than the token agent
**WHEN** it is attempted
**THEN** the Identity Registry refuses it

_Scenario 3_
**GIVEN** a wallet is registered
**WHEN** the deal and the audit are read
**THEN** the identity, claim and registry tx hashes are recorded
**AND** each action is audited under the acting user

**Validations**

- Only the token agent writes to the registry (CC-4).
- The three tx hashes are kept per wallet.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The B&D wallet is registered | It has the same three hashes as an investor wallet. |

**Out of Scope**

The retry rules (story 4); the progress screen (M3).

**Assumptions**

- The user-facing term is Whitelist or eligibility registry (D-018).

**References & Dependencies**

CC-1, CC-4, CC-7. PRD M2-F15 SF03, FR-318, FR-319, AC01. Depends on stories 1 and 2.

**Traceability:** SF M2-F15-SF03; FR FR-318, FR-319; AC M2-F15-AC01; Lake rules BR-293, ST-17.

## Story 4: A revert fails the wallet with no retry and a registered wallet is never registered again

**User Story**

As a Deal User, I want a failed registration to fail clearly and a registered wallet to be left alone, so that duplicate registrations never repeat.

**Context**

Registering an already-registered wallet reverts, so a revert is never retried. An infrastructure failure is retried at most 3 times by M3-F15.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a registration reverts
**WHEN** the wallet is read
**THEN** its status is failed
**AND** no retry is started

_Scenario 2_
**GIVEN** a wallet is already registered
**WHEN** registration is requested again
**THEN** it is not registered again
**AND** its status stays registered

_Scenario 3_
**GIVEN** an infrastructure failure occurs
**WHEN** the instruction is processed
**THEN** it is retried at most 3 times by M3-F15

**Validations**

- A revert is never retried (CC-5).
- An unchanged wallet is skipped before sending.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A failed wallet is registered again after a re-upload | It is treated as new and registered once. |

**Out of Scope**

The retry mechanism itself (M3-F15) and alerts.

**Assumptions**

- Registered state is known from the registry or the recorded statuses.

**References & Dependencies**

CC-1, CC-5, CC-7. PRD M2-F15 FR-318, BR-139, AC01. Depends on story 3.

**Traceability:** FR FR-318; AC M2-F15-AC01; BR BR-139; Lake rules BR-291, BR-294, ST-18.

## Story 5: A re-upload reconciles the registry with the new list

**User Story**

As a Deal User, I want a re-uploaded allocation to update the registry, so that the registered list matches my allocation until it is final.

**Context**

Until the deal is signed off, a re-upload replaces the list. The registry is reconciled with the new list.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a registered list and a re-uploaded file with new wallets
**WHEN** the re-upload is processed
**THEN** the new wallets are registered
**AND** every action is audited with its tx hash

_Scenario 2_
**GIVEN** a wallet is no longer in the new list
**WHEN** the re-upload is processed
**THEN** it is removed from the Identity Registry
**AND** the removal is audited with its tx hash

_Scenario 3_
**GIVEN** a wallet is unchanged
**WHEN** the re-upload is processed
**THEN** it is left alone and not registered again

_Scenario 4_
**GIVEN** the B&D wallet is on the Bill & Deliver Agent card
**WHEN** the re-upload is processed
**THEN** it stays registered

**Validations**

- Replace-all behaviour per M2-F10 (D-027).
- Only the allocated wallets change; the B&D wallet follows the stakeholder card (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The new list is identical to the old one | Nothing is sent to the chain. |

**Out of Scope**

The sign-off that makes the allocation final (M3); a re-upload after sign-off (CC-6).

**Assumptions**

- The re-upload is the M2-F10 upload.

**References & Dependencies**

CC-1 to CC-3, CC-5 to CC-7. PRD M2-F15 SF04, FR-320, AC02. Depends on M2-F10, story 3.

**Traceability:** SF M2-F15-SF04; FR FR-320; AC M2-F15-AC02; Lake rules BR-294, BR-295, BR-296.
