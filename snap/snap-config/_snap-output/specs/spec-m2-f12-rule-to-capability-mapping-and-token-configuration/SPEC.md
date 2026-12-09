---
id: SPEC-m2-f12-rule-to-capability-mapping-and-token-configuration
companions:
  - ../../context/features/m2-f12-rule-to-capability-mapping-token-configuration.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m2-f12-rule-to-capability-mapping-token-configuration
refs: [M2-F12-SF01, M2-F12-SF02, M2-F12-SF03]
covers: [FR-299, FR-300, FR-301, FR-302, FR-303, FR-304]
acceptance: [M2-F12-AC01, M2-F12-AC02]
planner_rules: [BR-129, BR-130, BR-131]
epic: FIBB-99202
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99202
order: 26
depends_on_specs:
  - spec-m1-f13-german-law-obligations-derivation
  - spec-m2-f07-transfer-notes-compliance-controls-and-step-completion
rules_touched: [BR-173, BR-174, BR-175, BR-176, VAL-1]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M2-F12 Rule-to-capability mapping and token configuration assembly

## Why

A mandate to meet. The token must behave exactly as the jurisdiction's obligations and the Transfer Controls require, and nothing more. The platform therefore turns them into a configuration drawn only from a closed set of five capabilities, so that no free-form contract setting and no unreviewed code can reach a deployed token. This feature has no screen. It builds the mapping, the per-deal configuration and the contract package that the deploy gate (M2-F13) and the deployment (M2-F14) use. M2 is derived from non-workbook sources (D-006, D-007), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The five capabilities are the only things a token can be configured with.
  - **success:** Obligations and Transfer Controls values map by one fixed mapping to the five capabilities: Whitelist transfer, Registrar approval, Mint authority, Transfer lock and Freeze wallet. The Whitelist Only obligation maps to Whitelist transfer, the Register Type obligation to Registrar approval, Mint authority is always included, and Freeze wallet is included only when the Freeze Wallet Capability switch is On. Transfer lock is not included because Lock-up Days is fixed at 0. Wallet Registration Required and Forced Transfer Capability stay configuration only, outside the five. A value outside the five is rejected, and an obligation with no mapping adds nothing and is listed as unmapped (AC01).

- **CAP-2**
  - **intent:** Each deal has one token configuration the later steps can rely on.
  - **success:** The server assembles one capability manifest per deal from the mapped capabilities and the saved Transfer Controls, once the Transfer Controls step is Complete and mandatory obligations are resolved. It replaces the manifest when an input changes and keeps one current manifest per deal with a timestamp. No user action triggers it and the user sees nothing. Freeze, forced transfer, lock-up and wallet registration are kept as configuration only, with no on-chain enforcement (AC01).

- **CAP-3**
  - **intent:** The contract package contains only reviewed code and nothing is deployed.
  - **success:** The contract package is the capability manifest, the ABI and the deploy script, generated at the back end only from pre-reviewed obligation-selected modules. No Solidity beyond those modules is generated and nothing is deployed at this point. Users meet the package only through the M3 Code Preview (AC02).

## Constraints

- The capability set is closed at five and extending it needs a change request (BR-129). There is no free-form contract setting and no generated Solidity beyond pre-reviewed modules (BR-130, Scope D-07). Freeze, forced transfer and lock-up are stored as configuration only (BR-131, D-026, D-028).
- Back-end only, in the contract module of the api role. Every endpoint is deny-by-default, the acting user is recorded, and there is one Deal User (D-003). The message for a value outside the five capabilities is not asserted. Obligation content changes only through the seed-script load (D-023).
- Slither and other static analysis of the contract package are not part of M2-F12 and are taken in M3 (product owner answer, moving the static analysis in PRD FR-303 and AC02 and the S-14 evidence out of this feature).
- Product owner answers that settle the PRD: the mapping above is fixed here instead of built from a rule pack, because M1-F13 has a static extract and no rule pack; an unmapped obligation stays open until resolved by override in M3; the mock cash token and test wallets are covered by the settlement specs.

## Non-goals

- The Code Preview screen (M3), the deploy gate (M2-F13), the deployment and the supply cap (M2-F14).
- Override capture (M3) and obligation-content authoring.
- The mock cash token and test wallets (settlement specs).
- Any free-form contract setting, and static analysis (Slither), which is taken in M3.

## Success signal

- For a deal with Whitelist Only and a saved Transfer Controls, a tester sees one manifest holding exactly the mapped capabilities from the five, a package of manifest, ABI and deploy script, no deployment, and a changed input replacing the manifest. No baseline or target measure is stated.

## Assumptions

- Mandatory obligations are resolved by their own resolution action until the M3 override exists.
- The pre-reviewed modules are supplied outside this feature, and this feature selects among them.

## Open Questions

- Business impact and success measure for the mapping and assembly: TBD, deferred by the owner (D-037).
