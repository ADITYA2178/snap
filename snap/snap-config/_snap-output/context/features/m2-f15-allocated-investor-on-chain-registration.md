---
type: Feature
title: "Allocated-investor on-chain registration"
slug: m2-f15-allocated-investor-on-chain-registration
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M2-F15
release: M2
origin: snapct-intake
owner: needs-confirmation
---

# Allocated-investor on-chain registration

## 1. Purpose and scope

After the token suite is deployed, the worker registers each allocated investor wallet and the B&D wallet on chain. Only registered (eligible) wallets can then hold the token. The user-facing term is "Whitelist (eligibility registry)" (D-018, BR-164). The implementation is the ERC-3643 Identity Registry plus ONCHAINID. It serves the Deal User, who sees the result.

**In scope**
- For each allocated wallet and the B&D wallet: an identity, an eligibility claim signed by the claim-issuer KMS key, and an Identity Registry entry. Tx hashes are recorded.
- Automatic start after the M2-F14 deployment is confirmed. Each wallet has a status of pending, registered or failed.
- Reconciliation of the registry after a re-upload, until the deal is signed off.

**Out of scope**
- EURD test token funding and gas top-up (M3-F08).
- KYC/AML.
- Investor UI.
- A confirm-final action for the allocation (D-007). The allocation is final at deal sign-off (M3).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Uploads and re-uploads the allocation (M2-F10) and sees the registration status of each wallet. Does not sign or send transactions. |
| worker role | Creates identities, adds claims, writes Identity Registry entries and records tx hashes, through ChainInstructions. |
| claim-issuer role | The SCO claim-issuer KMS key signs the eligibility claims and nothing else. |
| token agent role | The only party that can write to the token's Identity Registry. |

## 3. Feature journeys

#### UJ-49: Register allocated investors after deployment
scope: feature
feature: m2-f15-allocated-investor-on-chain-registration

**Actor:** Deal User · **Goal:** Allocated wallets and the B&D wallet are registered on chain so that only eligible investors can hold the bond.

1. The Deal User has uploaded an allocation file (M2-F10) and the suite deployment is confirmed (M2-F14).
2. The system starts registration automatically. Each wallet shows status pending.
3. The worker creates an identity, adds a signed eligibility claim and writes the Identity Registry entry for each wallet.
4. The system records the tx hashes and shows each wallet as registered.

**Alternate paths**
- At step 1: the Deal User re-uploads a revised file before sign-off → the registry is reconciled with the new list (SC-185).
- At step 3: a wallet is already registered → it is not registered again (SC-184).

**Error paths**
- At step 3: a transaction reverts → that wallet shows failed and is not retried (SC-186).
- At step 3: an infrastructure error (KMS or RPC) occurs → the instruction is retried at most 3 times (SC-187).

```mermaid
flowchart LR
  A[Deployment confirmed] --> B[Wallets pending] --> C[Identity + claim + registry entry] --> D[Tx hashes recorded, registered]
  C --> E[Revert: failed]
```

## 4. Functional requirements

#### FR-612: Identity creation per wallet
After token deployment, the worker creates an identity (ONCHAINID) for each allocated wallet and for the B&D wallet. Realizes UJ-49. Planner ref: FR-316, M2-F15-SF01.

**Consequences (testable):**
- After a confirmed deployment, every allocated wallet and the B&D wallet has an identity address recorded.
- Registration starts without a user action and each wallet has status pending until it finishes.
- Each wallet is processed as a ChainInstruction under the signing policy.

Rules: BR-289, BR-290, BR-291, VAL-69

#### FR-613: Eligibility claim signed by the claim-issuer key
The worker gives each identity an "eligible investor" claim signed by the SCO claim-issuer KMS key and no other key. Realizes UJ-49. Planner ref: FR-317, M2-F15-SF02.

**Consequences (testable):**
- Each identity has an eligibility claim whose signer is the claim-issuer key.
- No claim is signed by any other key, including the signing key used for deployment.
- The claim tx hash is recorded.

Rules: BR-292, BR-291

#### FR-614: Identity Registry entry
The worker registers each wallet (allocated wallets and the B&D wallet) in the token's Identity Registry. Realizes UJ-49. Planner ref: FR-318, M2-F15-SF03.

**Consequences (testable):**
- Each wallet has an Identity Registry entry after registration, and the wallet status is registered.
- A write to the registry from an account that is not the token agent is refused.
- A wallet that is already registered is not registered again.
- A reverted registration leaves the wallet failed and is not retried.

Rules: BR-293, BR-294, BR-291, BR-167

#### FR-615: Tx hash recording and audit
The system records and audits the tx hashes of the identity, claim and registry actions. Realizes UJ-49. Planner ref: FR-319, M2-F15-SF03.

**Consequences (testable):**
- Each wallet has an identity tx hash, a claim tx hash and a registry tx hash after registration.
- Each action has an audit entry that links to its tx hash.

Rules: BR-144, BR-151

#### FR-616: Re-upload replacement until final
A Deal User can re-upload the allocation before the deal is signed off, and the system reconciles the registry with the new list. Realizes UJ-49. Planner ref: FR-320, M2-F15-SF04.

**Consequences (testable):**
- New wallets in the new list are registered.
- Wallets no longer in the list are removed from the Identity Registry.
- Wallets in both lists are left alone and get no new transaction.
- Every action is audited with its tx hash.

Rules: BR-295, BR-296, BR-294

**Out of Scope:** A confirm-final action. The allocation is final at deal sign-off (M3), D-007.

## 5. Business rules this feature owns

- BR-289 Investor registration happens after token deployment is confirmed. Allocation file checks stay off-chain. Planner ref: BR-137, Architecture Sequence B.
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#M2-F15-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-290 One wallet per investor. Planner ref: BR-138.
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#M2-F15-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-291 Registration of allocated wallets runs through ChainInstructions under the signing policy (M3-F15). Planner ref: BR-139.
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#M2-F15-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-292 The claim-issuer KMS key signs eligibility claims only, and only that key signs them.
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#M2-F15-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-293 Only the token agent may write to the token's Identity Registry.
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#M2-F15-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-294 A wallet that is already registered is never registered again, because a second registration reverts and a revert is never retried.
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#M2-F15-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-295 A re-upload replaces all existing investors (D-027) and is allowed until the deal is signed off. No confirm-final action is built (D-007).
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#M2-F15-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-296 On a re-upload, new wallets are registered, wallets no longer in the list are removed from the Identity Registry and unchanged wallets are left alone.
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#M2-F15-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-69 A wallet is 0x plus 40 hexadecimal characters and is not the zero address (rule of M2-F04). No EIP-55 case is enforced. The address is converted to its checksum form when sent to the chain (S-08, D-11, D-025).
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#validations-m2-f15
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-182 When the M2-F14 deployment is confirmed → registration starts automatically and every allocated wallet and the B&D wallet has status pending.
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#M2-F15-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-183 When registration of a wallet succeeds (M2-F15-AC01) → the wallet has an identity, a claim signed with the claim-issuer key and an Identity Registry entry, the tx hashes are recorded and the status is registered.
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#M2-F15-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-184 When a wallet is already registered (M2-F15-AC01) → it is not registered again.
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#M2-F15-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-185 When a revised file is re-uploaded before the deal is signed off (M2-F15-AC02) → the registry is reconciled with the new list and all actions are audited with tx hashes.
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#M2-F15-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-17 Wallet registration: pending → registered when the identity, claim and registry entry are confirmed on chain.
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#M2-F15-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-18 Wallet registration: pending → failed when a transaction reverts.
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#error-handling-m2-f15
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> pending
  pending --> registered
  pending --> failed
```

## 9. Exceptions and error handling

- SC-186 When a registration transaction reverts → the wallet fails and is not retried.
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#error-handling-m2-f15
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-187 When an infrastructure error (KMS or RPC) occurs → the ChainInstruction is retried at most 3 times by M3-F15.
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#error-handling-m2-f15
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M2-F10 (allocation upload), M2-F14 (suite deployment) and M3-F15 (worker signing policy and ChainInstruction processing). Q-11 records the dependency conflict in PRD section 9.2.
- The `allocation` module raises registration requests and the `chain` module executes them in the worker. No API contract is defined.
- Data: one investor registration request per wallet, with identity address, claim and tx hashes.
- Definition of Done adds T6 evidence (registry tx hashes) and Hardhat tests for registry access control.
- Timing: WBS v3 places registration in M2 (D-001).

**Open questions**
- Related open question: Q-11 (defined in prd/assumptions-log.md).
- Q-102 [NEEDS HUMAN INPUT] After the 3 retries of an infrastructure error are used, what status does the wallet show: pending or failed? The PRD defines failed only for a revert.
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#error-handling-m2-f15
- Q-103 [NEEDS HUMAN INPUT] What status does a wallet show after it is removed from the Identity Registry on a re-upload? The PRD lists only pending, registered and failed.
  feature: m2-f15-allocated-investor-on-chain-registration
  source: plan:02-master-prd/Master_PRD.md#M2-F15-SF04

**Decisions**
- Resolved Q-101: The B&D wallet is registered in addition to the allocated wallets, and the allocation is final when the deal is signed off (M3), so re-upload and registry reconciliation are possible until then (product owner, via spec-m2-f15-allocated-investor-on-chain-registration).
  feature: m2-f15-allocated-investor-on-chain-registration

## Retired

None.
