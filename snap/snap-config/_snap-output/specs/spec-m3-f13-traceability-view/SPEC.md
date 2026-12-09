---
id: SPEC-m3-f13-traceability-view
companions:
  - ../../context/features/m3-f14-traceability-view.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m3-f14-traceability-view
refs: [M3-F14-SF01]
covers: [FR-469, FR-470]
acceptance: [M3-F14-AC01]
planner_rules: []
epic: FIBB-99255
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99255
order: 43
depends_on_specs:
  - spec-m3-f12-chain-orchestrator-reconciliation
  - spec-m3-f11-hash-chained-audit-trail
  - spec-m3-f02-obligations-resolution-and-overrides
rules_touched: [BR-144, BR-149, BR-150, BR-185, BR-186, BR-187, VAL-5]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M3-F14 Traceability view

## Why

Let a reviewer trace one obligation from its rule to what the deal does about it, so the deal is explainable end to end. In the proof of value the obligations only mimic German law and have no on-chain smart contract interaction, so the trace ends at the rule and capability and states plainly that there is no contract function or transaction. There is no screen: the trace is served by an API. M3 is derived from non-workbook sources (T14, D-019), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** A reviewer can trace one obligation to everything that backs it.
  - **success:** For a selected obligation the API returns, in order, its rule, its capability where one exists, and the contract function and transaction hash, which for an off-chain obligation are stated as 'none (off-chain)' (FR-469, AC01).

- **CAP-2**
  - **intent:** The trace uses the deal's own records.
  - **success:** The rule and capability links come from the obligations of M3-F02 and the mapping of M2-F12. An overridden obligation returns its rule and its override status only, with no evidence file, function or hash.

- **CAP-3**
  - **intent:** The trace is only as good as the audit record behind it.
  - **success:** The response carries the audit verify result of M3-F12 for the traced deal, and for the demonstrated trace the verify job passes (FR-470, AC01).

## Constraints

- Read only: nothing is changed through the trace. There is no screen, panel, new step or Verify now action. The API is authenticated and deny-by-default under the one-Deal-User rule (D-003).
- Obligations have no contract function and no transaction, because they only mimic German law. PRD FR-469 and AC01, which expect a function and tx hash per obligation, are overridden accordingly.
- The test demonstrates the trace on an off-chain obligation; the override case returns the rule and the override status only.

## Non-goals

- A traceability screen, editing obligations (M3-F02), the audit export and verify job (M3-F12), reconciliation of chain events (M3-F13), multi-deal search.
- Linking obligations to chain transactions, and showing override evidence in the trace.

## Success signal

- AC01 passes on dev: a tester calls the API for an off-chain obligation and sees the rule, the capability where one exists, 'none (off-chain)' for the function and the transaction, and a passing verify result; calls it for an overridden obligation and sees the rule and the override status only; and sees an unauthenticated call refused. No baseline or target measure is stated.

## Assumptions

- The request and response format of the API is set in the build.
- An obligation with no capability link returns that link as none.

## Open Questions

- Business impact and success measure for traceability: TBD, deferred by the owner (D-037).
