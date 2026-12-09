---
id: SPEC-m2-f15-allocated-investor-on-chain-registration
companions:
  - ../../context/features/m2-f15-allocated-investor-on-chain-registration.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m2-f15-allocated-investor-on-chain-registration
refs: [M2-F15-SF01, M2-F15-SF02, M2-F15-SF03, M2-F15-SF04]
covers: [FR-316, FR-317, FR-318, FR-319, FR-320]
acceptance: [M2-F15-AC01, M2-F15-AC02]
planner_rules: [BR-137, BR-138, BR-139]
epic: FIBB-99208
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99208
order: 29
depends_on_specs:
  - spec-m2-f10-allocation-file-upload-and-draft-persistence
  - spec-m2-f14-erc-3643-suite-deployment-to-polygon-amoy
rules_touched: [BR-289, BR-290, BR-291, BR-292, BR-293, BR-294, BR-295, BR-296, VAL-69, ST-17, ST-18]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M2-F15 Allocated-investor on-chain registration

## Why

A mandate to meet. Only eligible investors may hold the token, and the chain must be able to tell who they are. After the suite is deployed, the platform therefore registers each allocated investor wallet, and the B&D wallet that holds the inventory, in the token's eligibility registry, with a signed claim and a recorded transaction for each. The allocation can still change until the deal is signed off, so the registry must follow the list. This feature has no screen in M2. Signing and retry are M3-F15 and the sign-off is M3. M2 is derived from non-workbook sources (D-006, D-007), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** Every wallet that must hold the token gets an identity after deployment, without the user acting.
  - **success:** After the M2-F14 deployment is confirmed, registration starts automatically. The worker creates an identity (ONCHAINID) for each allocated wallet and for the B&D wallet. Each wallet has a status of pending, registered or failed (AC01).

- **CAP-2**
  - **intent:** Eligibility is vouched for by the platform's claim issuer only.
  - **success:** Each identity receives an 'eligible investor' claim signed by the SCO claim-issuer KMS key and by no other key (AC01).

- **CAP-3**
  - **intent:** The registry holds the wallet and the trace of how it got there.
  - **success:** Each wallet is registered in the token's Identity Registry, and only the token agent writes to it. The tx hashes of the identity, claim and registry actions are recorded and audited. A revert fails the wallet with no retry. An infrastructure failure is retried at most 3 times by M3-F15 (AC01).

- **CAP-4**
  - **intent:** A changed allocation changes the registry, and a registered wallet is never registered twice.
  - **success:** A re-upload before the deal is signed off reconciles the registry with the new list. New wallets are registered, wallets no longer in the list are removed from the Identity Registry, and unchanged wallets are left alone. Every action is audited with its tx hash (AC02).

## Constraints

- Registration occurs after token deployment, and the allocation file checks stay off-chain (BR-137). One wallet per investor (BR-138). Registration is performed through ChainInstructions under the signing policy of M3-F15 (BR-139). The claim-issuer KMS key signs claims only, and the Identity Registry accepts writes only from the token agent.
- The wallet rule is that of M2-F04: 0x plus 40 hexadecimal characters and not the zero address. No EIP-55 case is enforced, and the address is converted to its checksum form when sent to the chain.
- A wallet that is already registered is never registered again, because registering it again reverts, and a revert is never retried. The user-facing term is 'Whitelist' or eligibility registry (D-018). One Deal User, deny-by-default, acting user recorded (D-003).
- Product owner answers that settle the PRD: the B&D wallet is registered too, in addition to the allocated wallets; wallets removed from the list are removed from the registry; the allocation is final when the deal is signed off, which is part of M3, so this feature builds no confirm-final action.

## Non-goals

- Mock cash funding and gas top-up, KYC and AML, and the investor UI.
- The signing worker and retry (M3-F15), the progress screen (M3), and the sign-off that makes the allocation final (M3).
- The deployment (M2-F14) and static analysis (taken in M3).

## Success signal

- After a confirmed deployment, a tester sees each allocated wallet and the B&D wallet with an identity, a claim signed by the claim-issuer key and a registry entry, each with its tx hashes; sees a re-upload add new wallets, remove dropped ones and leave unchanged ones untouched; and sees a reverted registration fail the wallet without a retry. No baseline or target measure is stated.

## Assumptions

- The B&D wallet is the Wallet Address on the Bill & Deliver Agent card of M2-F03.
- A wallet's registered state is known from the Identity Registry or the deal's recorded statuses, so that unchanged wallets are recognised.

## Open Questions

- Business impact and success measure for the registration: TBD, deferred by the owner (D-037).
