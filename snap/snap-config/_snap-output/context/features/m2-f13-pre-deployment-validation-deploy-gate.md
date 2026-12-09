---
type: Feature
title: "Pre-deployment validation (deploy gate)"
slug: m2-f13-pre-deployment-validation-deploy-gate
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M2-F13
release: M2
origin: snapct-intake
owner: needs-confirmation
---

# Pre-deployment validation (deploy gate)

## 1. Purpose and scope

The deploy gate stops deployment of an ERC-3643 suite while the deal is not ready. It runs on the server. The gate decision names every failed check, so that M3 can tell the user why. It belongs to module M2-MOD-06 (contract configuration and deployment). It depends on M1-F13, M2-F09 and M2-F12.

**In scope**
- A server-side gate that blocks deployment until the allocation reconciles and all mandatory obligations are met.
- A gate decision that names every failed check.
- A read-only readiness check that runs the same checks.
- An audit entry for a blocked attempt.

**Out of scope**
- The override feature with commentary and evidence (M3, D-10).
- The deployment itself (M2-F14).
- The blocking reason text, its display and its ordering (M3).
- The user action that marks an obligation complete (M3 Obligations feature).
- Auditing an allowed attempt (M2-F14).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Attempts deployment and runs the readiness check. A blocked attempt names the failed checks. |
| The system (`contract` module) | Evaluates the gate on the server and writes the audit entry for a blocked attempt. |

## 3. Feature journeys

#### UJ-37: Attempt deployment through the gate
scope: feature
feature: m2-f13-pre-deployment-validation-deploy-gate

**Actor:** Deal User · **Goal:** Deploy the suite, or learn that the deal is not ready.

1. The Deal User attempts deployment.
2. The server evaluates the allocation check and the obligation check from saved data.
3. If both pass, the gate opens and M2-F14 deploys.
4. If any check fails, the attempt is blocked and the decision names every failed check.
5. The server writes an audit entry under the acting user with the failed checks and a timestamp.

**Alternate paths**
- At step 1: the Deal User runs the read-only readiness check instead → the same checks run and no deployment or audit entry results.
- At step 4: several checks fail together → the decision names all of them.

**Error paths**
- At step 1: the caller is not authenticated → the endpoint denies the request.

```mermaid
flowchart LR
  A[Attempt deployment] --> B{Allocation reconciled and mandatory obligations met?}
  B -- yes --> C[Gate opens, M2-F14 deploys]
  B -- no --> D[Blocked, failed checks named]
  D --> E[Audit entry written]
```

## 4. Functional requirements

#### FR-570: Block on open mandatory obligation
The system blocks deployment while any mandatory obligation is open. Realizes UJ-37. Planner ref FR-305 (M2-F13-SF01).

**Consequences (testable):**
- With one mandatory obligation open, a deployment attempt is blocked.
- In M2 an obligation is met when the step that satisfies it is Complete. The mark-complete action is in M3.
- A Register Type obligation is met when Stakeholders is Complete with its registrar card. A Whitelist Only obligation is met when Transfer Controls is Complete.
- Before M3, a mandatory obligation is resolved by its own resolution action.

Rules: BR-258, BR-259, BR-260, BR-148, BR-151

**Out of Scope:** The override capture and the mark-complete action (M3).

#### FR-571: Block until the saved allocation reconciles
The system blocks deployment until the saved allocation reconciles. Realizes UJ-37. Planner ref FR-306 (M2-F13-SF02).

**Consequences (testable):**
- The server recomputes the allocation from the saved rows.
- The allocation reconciles when the total of the saved rows equals the saved Final Issuance Amount.
- A deal with no rows or no target is not reconciled.
- The MATCH badge from the client is never trusted.

Rules: BR-258, BR-259, VAL-51, VAL-52

#### FR-572: Name every failed check in the gate decision
The system identifies every failed check in the gate decision of a blocked attempt. Realizes UJ-37. Planner ref FR-307 (M2-F13-SF03).

**Consequences (testable):**
- With the allocation not reconciled and a mandatory obligation open, the decision lists both checks.
- The decision carries the failed checks. It carries no reason text.

Rules: BR-259

**Out of Scope:** The blocking reason text, its display and its ordering (M3).

#### FR-573: Audit a blocked attempt
The system audits a blocked deployment attempt under the acting user. Realizes UJ-37. Planner ref FR-308 (M2-F13-SF03).

**Consequences (testable):**
- A blocked attempt writes one audit entry with the acting user, the failed checks and a timestamp.
- An allowed attempt writes no audit entry in this feature.

Rules: BR-261, BR-151, BR-144

#### FR-574: Run the read-only readiness check
The Deal User can run a read-only readiness check that applies the same checks as the gate. Realizes UJ-37. Source: M2-F13 description and scope.

**Consequences (testable):**
- The check returns the same failed checks the gate would return for the same saved data.
- The check does not deploy and does not change data.

Rules: BR-258, BR-259, VAL-51, VAL-52

## 5. Business rules this feature owns

- BR-258 The deploy gate is evaluated on the server, never on client state alone. Planner ref BR-132.
  feature: m2-f13-pre-deployment-validation-deploy-gate
  source: plan:02-master-prd/Master_PRD.md#BR-132
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-259 The gate opens only when the allocation reconciles and all mandatory obligations are met. Only those two conditions are checked. Planner ref BR-133.
  feature: m2-f13-pre-deployment-validation-deploy-gate
  source: plan:02-master-prd/Master_PRD.md#BR-133
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-260 In M2 a mandatory obligation is met when the step that satisfies it is Complete. Register Type needs Stakeholders Complete with its registrar card. Whitelist Only needs Transfer Controls Complete.
  feature: m2-f13-pre-deployment-validation-deploy-gate
  source: plan:02-master-prd/Master_PRD.md#FR-305
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-261 Only a blocked deployment attempt is audited by this feature. An allowed attempt is audited by M2-F14.
  feature: m2-f13-pre-deployment-validation-deploy-gate
  source: plan:02-master-prd/Master_PRD.md#FR-308
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-51 The allocation reconciles only when the total of the saved rows equals the saved Final Issuance Amount, recomputed on the server.
  feature: m2-f13-pre-deployment-validation-deploy-gate
  source: plan:02-master-prd/Master_PRD.md#FR-306
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-52 A deal with no allocation rows or no Final Issuance Amount is not reconciled.
  feature: m2-f13-pre-deployment-validation-deploy-gate
  source: plan:02-master-prd/Master_PRD.md#FR-306
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-133 When a mandatory obligation is open and deployment is attempted → the attempt is blocked, the decision names the failed check and an audit entry is written under the acting user. Planner ref M2-F13-AC01.
  feature: m2-f13-pre-deployment-validation-deploy-gate
  source: plan:02-master-prd/Master_PRD.md#m2-f13-ac01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-134 When the allocation does not reconcile and deployment is attempted → the attempt is blocked until the saved allocation reconciles. Planner ref M2-F13-AC02.
  feature: m2-f13-pre-deployment-validation-deploy-gate
  source: plan:02-master-prd/Master_PRD.md#m2-f13-ac02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-135 When several checks fail at once → the decision names every failed check. Planner ref M2-F13-AC02.
  feature: m2-f13-pre-deployment-validation-deploy-gate
  source: plan:02-master-prd/Master_PRD.md#m2-f13-ac02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-136 When the allocation reconciles and all mandatory obligations are met → the gate opens and this feature writes no audit entry.
  feature: m2-f13-pre-deployment-validation-deploy-gate
  source: plan:02-master-prd/Master_PRD.md#BR-133
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-137 When a user requests the readiness check → the same checks run and nothing is deployed or changed.
  feature: m2-f13-pre-deployment-validation-deploy-gate
  source: plan:02-master-prd/Master_PRD.md#M2-F13-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 9. Exceptions and error handling

- SC-138 When the client shows MATCH but the saved rows do not reconcile → the gate blocks, because the server recomputes from saved rows.
  feature: m2-f13-pre-deployment-validation-deploy-gate
  source: plan:02-master-prd/Master_PRD.md#m2-f13-sf02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-139 When an unauthenticated caller calls the deploy gate → the endpoint denies the request (deny-by-default, negative test required).
  feature: m2-f13-pre-deployment-validation-deploy-gate
  source: plan:02-master-prd/Master_PRD.md#m2-f13--pre-deployment-validation-deploy-gate
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F13 (obligations derivation), M2-F09 (allocation rows and reconciliation) and M2-F12 (token configuration assembly).
- M2-F14 deploys after the gate opens. Planner ref BR-136.
- Definition of Done: global DoD (PRD section 5.0) plus T7 passes in dev from a clean deploy.
- Related open question: Q-11 (defined in prd/assumptions-log.md).

**Open questions**
- Q-77 [NEEDS HUMAN INPUT] The API contract for the deploy gate and the readiness check is not defined in the sources. What is the endpoint shape?
  feature: m2-f13-pre-deployment-validation-deploy-gate
  source: plan:02-master-prd/Master_PRD.md#m2-f13--pre-deployment-validation-deploy-gate

**Decisions**

None recorded.

## Retired

None.
