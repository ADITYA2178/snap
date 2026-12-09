---
id: SPEC-m3-f06-mint-execution-under-b-and-d-approval
companions:
  - ../../context/features/m3-f07-mint-execution-under-b-d-approval.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m3-f07-mint-execution-under-b-d-approval
refs: [M3-F07-SF01, M3-F07-SF02, M3-F07-SF03]
covers: [FR-432, FR-433, FR-434, FR-435, FR-436, FR-437]
acceptance: [M3-F07-AC01, M3-F07-AC02, M3-F07-AC03, M3-F07-AC04]
planner_rules: [BR-211, BR-212]
epic: FIBB-99238
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99238
order: 36
depends_on_specs:
  - spec-m3-f05-mint-preparation-and-readiness
rules_touched: [BR-422, BR-423, BR-424, BR-425, BR-426, BR-427, BR-428, VAL-147, VAL-148, VAL-149, VAL-150, ST-70, ST-71, ST-72, ST-73]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M3-F07 Mint execution under B&D approval

## Why

A mandate to meet. Minting creates the tokens that investors will hold, and it must happen once, for the full supply, to the B&D wallet only, and only after someone has deliberately approved it. This feature is the execution half of Step 11. It records the approval, runs the mint through the worker, protects the supply on chain, and shows the result. M3 is derived from non-workbook sources (D-014, D-016, D-017), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** Nothing is minted without a deliberate approval.
  - **success:** The Step 11 execution part has an explicit approve action, available once the deal is READY. It records the approver, the UTC timestamp and the snapshot values. The Mint action is enabled only after the approval, and the server refuses a mint without it. An approval cannot be withdrawn, and a second approval request is refused (AC01).

- **CAP-2**
  - **intent:** The full supply reaches the B&D wallet and the user can follow it.
  - **success:** After approval the full supply from the snapshot is minted to the B&D wallet only. The action is long-running and returns 202 with an operation id. Progress, with the statuses queued, sending, confirmed and failed and a percentage, arrives over SSE with polling as fallback (AC01).

- **CAP-3**
  - **intent:** The supply is minted once, and a failure can be tried again by the user.
  - **success:** A double submission gives one mint through the per-deal idempotency key, and a further mint request after a confirmed mint is refused. A reverted mint shows failed with no automatic retry, and a send error is retried at most 3 times by M3-F15. A manual retry button on a failed mint starts a new audited attempt under the same approval, and is never available once a mint is confirmed (AC02).

- **CAP-4**
  - **intent:** The chain itself prevents a wrong mint.
  - **success:** A caller that is not the token agent, or an amount above the cap, reverts. After a confirmed mint `totalSupply` equals the supply in wei and all tokens are held by the B&D wallet (AC03, AC04).

- **CAP-5**
  - **intent:** The mint is on record and visible.
  - **success:** The `TokensMinted` event and the tx hash are indexed on finalized blocks only and recorded. On confirmation the screen shows the token supply, the issuance amount, the executed-at time and the tx hash (AC01).

## Constraints

- Only the token-agent role mints, using the single POV KMS key and only through the signing policy of M3-F15 (BR-211, S-04, D-016). The mint is approved off-chain by the single Deal User, with no multi-signature (D-003, D-017). The supply is minted once (BR-212). The mint review gate needs S-04 and S-15 passing for the mint path.
- The api records the business change, the Queued instruction and the pending audit row in one database transaction (M3-F15). The statuses and progress follow M2-F14. The time format, any explorer link and the refusal wording are not asserted. The user is authenticated, every endpoint is deny-by-default and the acting user is recorded.
- Product owner answers that settle the PRD: approve then mint as two clicks; the approval is final; a manual retry button on a failed mint; the supply and holder rules are checked by contract tests and one QA check on Amoy.

## Non-goals

- The readiness checks and snapshot (M3-F06), and the signing policy, instruction lifecycle, retry mechanics and alerts (M3-F15).
- The per-trade B&D approval of settlement (M3-F09), multi-signature approval, a withdrawable approval, and mock cash funding.

## Success signal

- AC01 to AC04 pass on the dev environment: a tester sees the mint refused without approval, approves and mints, sees 202 with progress and the supply in the B&D wallet only, sees a double click give one mint, a failed mint offer the manual retry, a non-token-agent or above-cap mint revert, and the result shown with the indexed event. No baseline or target measure is stated.

## Assumptions

- The signing worker, policy and instruction lifecycle of M3-F15 exist, and this spec states only what the mint needs from them.
- A manual retry on a failed mint is unlimited in number, and each use needs a user click and is audited.

## Open Questions

- Business impact and success measure for mint execution: TBD, deferred by the owner (D-037).
