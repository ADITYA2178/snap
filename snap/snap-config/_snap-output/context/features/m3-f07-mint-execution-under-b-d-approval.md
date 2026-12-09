---
type: Feature
title: "Mint execution under B&D approval"
slug: m3-f07-mint-execution-under-b-d-approval
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M3-F07
release: M3
origin: snapct-intake
owner: needs-confirmation
---

# Mint execution under B&D approval

## 1. Purpose and scope

Mint the full supply once, to the B&D wallet only, after an explicit off-chain B&D approval. The mint is indexed and auditable. This is the execution part of Step 11. It depends on M3-F06 (mint preparation and readiness) and M3-F15 (worker signing policy and ChainInstruction processing).

**In scope**
- B&D approval in the workflow module, then the Mint action (two clicks).
- Mint transaction through the token-agent role of the single POV signing key.
- Indexing of the TokensMinted event and tx hash.

**Out of scope**
- Multi-signature approval (not in the POV).
- Mint preparation and readiness checks (M3-F06).
- Signing policy and ChainInstruction lifecycle (M3-F15).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Approves the mint as the B&D approver, then starts the Mint action. The POV has one authenticated user and no roles. |
| [Worker role](../prd/personas/worker-role.md) | System actor. Signs and sends the mint, indexes the TokensMinted event. |
| [Token agent role](../prd/personas/token-agent-role.md) | On-chain role that is allowed to mint. |

## 3. Feature journeys

#### UJ-93: Approve and mint
scope: feature
feature: m3-f07-mint-execution-under-b-d-approval

**Actor:** Deal User · **Goal:** Mint the full supply to the B&D wallet after approval.

1. The deal is READY. The Deal User opens the Mint step.
2. The Deal User chooses Approve. The system records the approval and enables the Mint action.
3. The Deal User chooses Mint. The system returns 202 with an operation id.
4. Progress shows over SSE, with polling fallback.
5. The mint confirms. The system indexes TokensMinted and records the tx hash.

**Alternate paths**
- At step 3: the Deal User double-clicks Mint → one mint occurs.

**Error paths**
- At step 3: no approval exists → the mint is refused.
- At step 2: an approval already exists → the second approval request is refused.

```mermaid
flowchart LR
  A[Deal READY] --> B[Approve] --> C[Mint 202] --> D[Confirmed and indexed]
  C --> E[Refused without approval]
```

#### UJ-94: Retry a failed mint
scope: feature
feature: m3-f07-mint-execution-under-b-d-approval

**Actor:** Deal User · **Goal:** Start a new mint attempt after a failed mint, under the same approval.

1. A mint attempt shows failed.
2. The Deal User chooses the manual retry button.
3. The system starts a new audited attempt under the same approval.

**Alternate paths**
- At step 2: the mint is confirmed → the retry button is not available.

**Error paths**
- At step 1: the failure was a send error → the system has already retried at most 3 times before the mint shows failed (BR-167).

```mermaid
flowchart LR
  A[Failed] --> B[Manual retry] --> C[New audited attempt]
```

## 4. Functional requirements

#### FR-763: Approve the mint
The Deal User can approve the mint once the deal is READY. Realizes UJ-93. Covers M3-F07-SF01, FSD FR-432, M3-F07-AC01.

**Consequences (testable):**
- The approve action is available only when the deal is READY.
- The approval records the approver, a UTC timestamp and the snapshot values.
- A second approval request is refused.
- An approval cannot be withdrawn.
- An approval enables the Mint action.

Rules: BR-422, BR-425, BR-426, VAL-147

#### FR-764: Refuse mint without approval
The system refuses a mint request when no B&D approval exists. Realizes UJ-93. Covers M3-F07-SF01, FSD FR-432, M3-F07-AC01.

**Consequences (testable):**
- A mint attempt with no approval is refused.
- After approval, the same mint attempt is accepted.

Rules: BR-153, BR-422

#### FR-765: Mint the full supply to the B&D wallet
After approval, the Deal User can start a mint of the full supply to the B&D wallet only. Realizes UJ-93. Covers M3-F07-SF02, FSD FR-433, M3-F07-AC01, M3-F07-AC04.

**Consequences (testable):**
- The full supply is minted to the B&D wallet and to no other address.
- After a confirmed mint, totalSupply equals Final Issuance Amount × 10^18 (wei).
- After a confirmed mint, all tokens are held by the B&D wallet.
- The mint is signed through the token-agent role with the single POV KMS key, under signing policy.

Rules: BR-422, BR-423, BR-424, VAL-148

#### FR-766: Mint as a long-running action
The Deal User receives 202 and an operation id when a mint starts, and can follow progress. Realizes UJ-93. Covers M3-F07-SF02, FSD FR-434.

**Consequences (testable):**
- The mint request returns 202 with an operation id.
- Progress is sent over SSE.
- Polling works as a fallback when SSE is not available.

Rules: BR-158

#### FR-767: Single mint on double submission
A double submission of the mint results in one mint. Realizes UJ-93. Covers M3-F07-SF02, FSD FR-435, M3-F07-AC02.

**Consequences (testable):**
- Two mint submissions for one deal produce one mint transaction.
- A per-deal idempotency key enforces this.
- A mint request after a confirmed mint is refused.

Rules: BR-156, BR-424, BR-427

#### FR-768: Failed mint and manual retry
The Deal User can retry a failed mint with a manual retry button. Realizes UJ-94. Covers M3-F07-SF02, FSD FR-435, M3-F07-AC02.

**Consequences (testable):**
- A reverted mint shows failed. It is not retried automatically.
- A send error is retried at most 3 times (M3-F15).
- The manual retry starts a new audited attempt under the same approval.
- The manual retry button is never available once a mint is confirmed.

Rules: BR-167, BR-428

#### FR-769: On-chain mint guards
The token contract reverts a mint from a caller that is not the owner or token agent, and a mint above the cap. Realizes UJ-93. Covers M3-F07-SF02, FSD FR-436, M3-F07-AC03.

**Consequences (testable):**
- A mint by a non-owner, non-token-agent caller reverts.
- A mint above the cap reverts.

Rules: BR-423, VAL-149, VAL-150

#### FR-770: Index the mint event
The system indexes the TokensMinted event and tx hash and records them. Realizes UJ-93. Covers M3-F07-SF03, FSD FR-437, M3-F07-AC01.

**Consequences (testable):**
- After a confirmed mint, a TokensMinted record and the tx hash exist.
- The indexer reads finalized blocks only.
- The mint tx hash and the approval record are traceable together.

Rules: BR-168, BR-144

## 5. Business rules this feature owns

- BR-422 Mint approval is an off-chain B&D approval. There is no multi-signature. The mint goes to the B&D wallet only.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#102-decision-log-product-owner-answers-2026-12-09
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-423 Only the token-agent role mints, using the single POV KMS key and only through signing policy (planner BR-211; S-04; D-016).
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#m3-f07-mint-execution-under-b-d-approval
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-424 Supply is minted once (planner BR-212).
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#m3-f07-mint-execution-under-b-d-approval
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-425 A B&D approval is final: it cannot be withdrawn, and a second approval request is refused.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-426 An approval records the approver, a UTC timestamp and the snapshot values.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-427 A per-deal idempotency key makes a double submission of the mint result in one mint.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-428 A manual retry on a failed mint starts a new audited attempt under the same approval. It is never available once a mint is confirmed.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-147 The approve action is available only when the deal is READY.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-148 After a confirmed mint, totalSupply equals the supply in wei (Final Issuance Amount × 10^18) and all tokens are held by the B&D wallet.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-149 The mint reverts when the caller is not the owner or token agent.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-150 The mint reverts when the amount is above the cap.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-399 When mint is attempted with no B&D approval → it is refused.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-400 When the user approves and then mints → the full supply is minted to the B&D wallet and the mint event is indexed.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-401 When the user double-clicks Mint → one mint occurs.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-402 When a mint request arrives after a confirmed mint → it is refused.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-403 When a second approval request arrives for the same mint → it is refused.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-404 When a non-owner caller attempts the mint → the transaction reverts.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-405 When the mint amount is above the cap → the transaction reverts.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-70 Mint approval: not approved → approved when the Deal User approves a READY deal
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-71 Mint: approved → confirmed when the mint transaction is finalized
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-72 Mint: approved → failed when the mint transaction reverts
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-73 Mint: failed → new attempt started when the Deal User uses the manual retry button
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> NotApproved
  NotApproved --> Approved
  Approved --> Confirmed
  Approved --> Failed
  Failed --> NewAttempt: manual retry
```

## 9. Exceptions and error handling

- SC-406 When a mint send fails (KMS or RPC error) → the instruction is retried at most 3 times (M3-F15, BR-167).
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-407 When a mint transaction reverts → the mint shows failed and is not retried automatically.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-408 When the user uses the manual retry button on a failed mint → a new audited attempt starts under the same approval.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-409 When the mint is confirmed → the manual retry button is not available.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

- Progress of the mint is sent over SSE with polling fallback (BR-158).
- The worker role signs with AWS KMS and sends to the chain. It indexes finalized blocks (BR-154, BR-168).
- No other notification is specified.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M3-F06 (the deal is READY) and M3-F15 (signing policy and ChainInstruction processing).
- Evidence pack holds the mint tx hash and the approval record. A QA check runs on Amoy. Hardhat invariant tests cover S-15.
- The Mint review gate needs S-04 and S-15 passing for the mint path.

**Open questions**
- Q-165 [NEEDS HUMAN INPUT] What is the mint cap, and where is it set? FR-436 says a mint above the cap reverts, but the section gives no value.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-AC03
- Q-167 [NEEDS HUMAN INPUT] Does the mint show failed, with a manual retry, after the 3 send retries are used up? The section defines failed only for a reverted mint.
  feature: m3-f07-mint-execution-under-b-d-approval
  source: plan:02-master-prd/Master_PRD.md#M3-F07-SF02

**Decisions**
- D-53 Mint approval is an off-chain B&D approval. No multi-signature in the POV (D-017).
  feature: m3-f07-mint-execution-under-b-d-approval
- D-54 The POV has one KMS key. Role separation is by signing policy (D-016).
  feature: m3-f07-mint-execution-under-b-d-approval
- Resolved Q-166: The amended FR-435 applies: a per-deal idempotency key, refusal of a further mint after a confirmed mint, no automatic retry on a revert, and a manual retry button on a failed mint (product owner, via spec-m3-f06-mint-execution-under-b-and-d-approval).
  feature: m3-f07-mint-execution-under-b-d-approval

## Retired

None.
