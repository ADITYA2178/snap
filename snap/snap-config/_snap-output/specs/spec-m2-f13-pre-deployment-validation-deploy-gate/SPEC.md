---
id: SPEC-m2-f13-pre-deployment-validation-deploy-gate
companions:
  - ../../context/features/m2-f13-pre-deployment-validation-deploy-gate.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m2-f13-pre-deployment-validation-deploy-gate
refs: [M2-F13-SF01, M2-F13-SF02, M2-F13-SF03]
covers: [FR-305, FR-306, FR-307, FR-308]
acceptance: [M2-F13-AC01, M2-F13-AC02]
planner_rules: [BR-132, BR-133]
epic: FIBB-99215
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99215
order: 27
depends_on_specs:
  - spec-m1-f13-german-law-obligations-derivation
  - spec-m2-f09-allocation-rows-validation-and-reconciliation
  - spec-m2-f12-rule-to-capability-mapping-and-token-configuration
rules_touched: [BR-258, BR-259, BR-260, BR-261, VAL-51, VAL-52]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M2-F13 Pre-deployment validation (deploy gate)

## Why

A mandate to meet. A token suite must never be deployed while the deal is not ready, because a deployed suite cannot be undone and would carry unmet obligations or the wrong allocation on chain. The platform therefore decides on the server, before any deployment, whether the deal may deploy, and records every refusal. This feature has no screen of its own and builds only the decision and its audit. The deployment is M2-F14, and the reason display and the obligation actions are M3. M2 is derived from non-workbook sources (D-006, D-007), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** A deal with an unmet mandatory obligation cannot deploy.
  - **success:** Deployment is blocked while any mandatory obligation is open. In M2 an obligation is met when the step that satisfies it is Complete: the Register Type obligation when Stakeholders is Complete with its registrar card, and the Whitelist Only obligation when Transfer Controls is Complete. The user marking an obligation complete is the M3 Obligations feature and is not built here (AC01).

- **CAP-2**
  - **intent:** A deal whose allocation does not add up cannot deploy.
  - **success:** Deployment is blocked until the saved allocation reconciles. The server recomputes this from the saved rows: the total of the saved rows equals the saved Final Issuance Amount. A deal with no rows or no target is not reconciled, and the client's MATCH badge is never trusted (AC02).

- **CAP-3**
  - **intent:** The decision is made by the server and every refusal is on record.
  - **success:** The gate is evaluated on the server on every deploy request, and a read-only readiness check runs the same checks. The decision names every failed check, and with two blockers both are named. A blocked attempt is audited under the acting user with the failed checks and a timestamp. An unauthenticated call returns nothing. The reason text and its display are M3 (AC01, AC02).

## Constraints

- The gate opens only when the allocation reconciles and all mandatory obligations are met, and it is evaluated on the server and never on client state alone (BR-132, BR-133). Only those two conditions are checked.
- Deny-by-default, with the acting user recorded. One Deal User, no roles (D-003). Only a blocked attempt is audited here (FR-308), and an allowed attempt is audited by M2-F14.
- The blocking reason text, its display and its ordering are not part of this feature (product owner answer, moving the display part of FR-307 and SF03 to M3). The decision identifies the failed checks so M3 can show them.
- Product owner answers that settle the PRD: an obligation is met by step completion in M2, with the explicit mark-complete action in M3; reconciliation is recomputed on the server from the saved allocation.

## Non-goals

- The override feature and the Obligations screen where the user marks an obligation complete (M3).
- The blocking reason display and wording (M3).
- The deployment (M2-F14) and the Code Deployment screen (M3).
- Static analysis (taken in M3).

## Success signal

- For a deal with an open mandatory obligation, and for a deal whose saved allocation does not reconcile, a tester sees the deploy request refused with the failed check or checks named and an audit record under the acting user; for a ready deal the gate opens; and an unauthenticated call returns nothing. No baseline or target measure is stated.

## Assumptions

- Until M3 adds the mark-complete action, step completion is the only way an obligation becomes met.
- The saved allocation and Final Issuance Amount are those stored by M2-F08 to M2-F10.

## Open Questions

- Business impact and success measure for the deploy gate: TBD, deferred by the owner (D-037).
