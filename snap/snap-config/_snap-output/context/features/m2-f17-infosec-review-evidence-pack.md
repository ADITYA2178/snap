---
type: Feature
title: "InfoSec review evidence pack"
slug: m2-f17-infosec-review-evidence-pack
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M2-F17
release: M2
origin: snapct-intake
owner: needs-confirmation
---

# InfoSec review evidence pack

## 1. Purpose and scope

The feature holds one complete, verifiable internal evidence pack, with one consolidated internal security report, at the M2 gate. There is no external InfoSec team. The pack serves the delivery team. Module: M2-MOD-07 Security gate. Depends on M1-F14, M2-F14 and M3-F15 (see Q-11).

**In scope**
- Evidence for controls S-01..S-14 and S-16, to meet the M2 gate entry condition.
- A consolidated internal report from CodeQL, Dependabot, Wiz and Checkmarx output, replacing the client review report.
- A security report pack at each milestone: M2, M3 and M4 (BR-169).
- Controls S-08 and S-11 (owner "By M3") are in the M2 evidence list, as the sources state.

**Out of scope**
- Third-party audit and penetration testing.
- M4 mint review (S-04, S-15) and M5/M4 re-check.
- Slither report and S-14 evidence: taken in M3 as a manual audit, not CI.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Delivery team member who compiles and shows the evidence pack to prove the M2 gate is met (M2-F17-US01). No roles exist in the POV (BR-150). |
| The system (CI) | Produces the consolidated internal report from CodeQL, Dependabot, Wiz and Checkmarx when a pull request is created against the main branch. |

## 3. Feature journeys

#### UJ-63: Compile the M2 evidence pack
scope: feature
feature: m2-f17-infosec-review-evidence-pack

**Actor:** Deal User · **Goal:** Show that the M2 gate entry condition is met.

1. The user opens the control evidence matrix for S-01..S-14 and S-16.
2. The system shows each control with its verification method, evidence reference and status.
3. The user adds the architecture and data-flow description, the IAM/KMS key matrix, the secrets and encryption inventory and the CI/CD and logging evidence.
4. The user attaches the consolidated internal security report and the finding log.
5. The pack is complete when every control has passing evidence or an agreed deferral, the deploy flow works and CodeQL has zero open high findings.

**Alternate paths**
- At step 2: the evidence for a control belongs to a later milestone (S-14) → the row shows 'taken in M3' with its reason.

**Error paths**
- At step 5: a control has no evidence and no agreed deferral → the control does not pass and the gate is not met.

```mermaid
flowchart LR
  A[Control matrix] --> B[Architecture and key evidence] --> C[Report and finding log] --> D[Gate check]
```

#### UJ-64: Produce the consolidated report for a pull request
scope: feature
feature: m2-f17-infosec-review-evidence-pack

**Actor:** The system (CI) · **Goal:** Give one internal security report per pull request against the main branch.

1. A pull request is created against the main branch.
2. The system collects the CodeQL, Dependabot, Wiz and Checkmarx results.
3. The system writes one consolidated internal report with tool, commit, date, count by severity and a link to the full report for each tool.
4. Each finding is logged with id, description, owner and status.

**Alternate paths**
- At the M3 and M4 milestones: a pack is produced again (D-035).

**Error paths**
- At step 2: the plan does not say what happens when a tool result is missing (decided: the tool is listed as not run with its reason and the gate is not met until it has a result).

```mermaid
flowchart LR
  A[PR to main] --> B[Collect four tool results] --> C[Consolidated report] --> D[Finding log]
```

## 4. Functional requirements

#### FR-653: Control evidence matrix
The Deal User can see, for each of S-01..S-14 and S-16, the control, its verification method, the evidence reference and a status. Realizes UJ-63. Planner ref: FR-330 (M2-F17-SF01).

**Consequences (testable):**
- Every one of the 15 controls has a row with control, verification method, evidence reference and status.
- A control whose evidence belongs to a later milestone shows 'taken in M3' with its reason. S-14 is shown this way.
- Each control has passing evidence or an agreed deferral (M2-F17-AC01).
- The deploy flow works and CodeQL has zero open high findings (M2-F17-AC01).
- The S-06 row points to the Okta configuration and the client's attestation (M2-F17-AC01).

Rules: BR-333, BR-334, BR-335, BR-337, VAL-86

#### FR-654: Consolidated internal scan report
The system produces, for each pull request created against the main branch, one internal consolidated security report. Realizes UJ-64. Planner ref: FR-331 (M2-F17-SF02).

**Consequences (testable):**
- The report lists CodeQL, Dependabot, Wiz and Checkmarx results.
- Each tool entry has tool, commit, date, count by severity and a link to the full report.
- There is no Slither report. The contract evidence is the M3 manual audit.
- The report is present in the pack (M2-F17-AC02).
- A pack is also produced at M3 and M4 (M2-F17-AC02, BR-169).

Rules: BR-336, BR-335, BR-169

#### FR-655: Architecture, data-flow and key evidence
The Deal User can see, in the pack, the architecture and data-flow evidence for the controls. Realizes UJ-63. Planner ref: FR-332 (M2-F17-SF03).

**Consequences (testable):**
- The pack includes the architecture specification.
- The pack includes a data-flow description and an architecture and network diagram.
- The pack includes an IAM/KMS key matrix.
- The pack includes a secrets and encryption inventory with a data posture statement.
- The pack includes CI/CD controls and logging evidence.
- The architecture and data-flow description is present in the pack (M2-F17-AC02).
- The pack contains no secrets, tokens or key material.

Rules: VAL-87, BR-334

#### FR-656: Finding log
The Deal User can see a log of every finding in the consolidated internal report. Realizes UJ-63. Planner ref: FR-333 (M2-F17-SF04).

**Consequences (testable):**
- Every finding has an id, description, owner and status.
- The status supports closure at the re-check.
- No client review report is attached.
- The finding log is present in the pack (M2-F17-AC02).

Rules: BR-336

## 5. Business rules this feature owns

- BR-333 The M2 gate entry condition is S-01..S-14 and S-16 passing and the deploy flow working (planner BR-143).
  feature: m2-f17-infosec-review-evidence-pack
  source: plan:02-master-prd/Master_PRD.md#m2-f17--infosec-review-evidence-pack
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-334 The pack follows BR-270 (owned by M1-F14): synthetic or masked data only (S-01; planner BR-144).
  feature: m2-f17-infosec-review-evidence-pack
  source: plan:02-master-prd/Master_PRD.md#m2-f17--infosec-review-evidence-pack
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-335 CodeQL shows zero open high findings at M2 (target confirmed, D-021; planner BR-145). Slither is not run. The M3 manual audit is the evidence.
  feature: m2-f17-infosec-review-evidence-pack
  source: plan:02-master-prd/Master_PRD.md#m2-f17--infosec-review-evidence-pack
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-337 Controls S-08 and S-11 (owner 'By M3') are in the M2 evidence list, as the sources state.
  feature: m2-f17-infosec-review-evidence-pack
  source: plan:02-master-prd/Master_PRD.md#m2-f17--infosec-review-evidence-pack
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-86 The gate checklist is complete: every control row has evidence or an agreed deferral.
  feature: m2-f17-infosec-review-evidence-pack
  source: plan:02-master-prd/Master_PRD.md#m2-f17--infosec-review-evidence-pack
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-87 Evidence contains no secrets, tokens or key material (S-12).
  feature: m2-f17-infosec-review-evidence-pack
  source: plan:02-master-prd/Master_PRD.md#m2-f17--infosec-review-evidence-pack
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-248 When a pull request is created against the main branch → one consolidated internal report with CodeQL, Dependabot, Wiz and Checkmarx results is produced (D-035).
  feature: m2-f17-infosec-review-evidence-pack
  source: plan:02-master-prd/Master_PRD.md#M2-F17-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-249 When the M2 gate pack is compiled and S-14 evidence belongs to M3 → the S-14 row shows 'taken in M3' with its reason.
  feature: m2-f17-infosec-review-evidence-pack
  source: plan:02-master-prd/Master_PRD.md#M2-F17-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-250 When CodeQL reports an open high finding at M2 → the M2 acceptance criterion for zero open high findings is not met.
  feature: m2-f17-infosec-review-evidence-pack
  source: plan:02-master-prd/Master_PRD.md#M2-F17-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

None recorded.

## 9. Exceptions and error handling

- SC-251 When a control row has no evidence and no agreed deferral → the control does not pass.
  feature: m2-f17-infosec-review-evidence-pack
  source: plan:02-master-prd/Master_PRD.md#m2-f17--infosec-review-evidence-pack
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-252 When a finding is raised → it is logged with id, description, owner and status for closure at the re-check. There is no external review window.
  feature: m2-f17-infosec-review-evidence-pack
  source: plan:02-master-prd/Master_PRD.md#M2-F17-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

- BR-336 The consolidated internal report is generated from CodeQL, Dependabot, Wiz and Checkmarx output when a pull request is created against the main branch (D-035).
  feature: m2-f17-infosec-review-evidence-pack
  source: plan:02-master-prd/Master_PRD.md#m2-f17--infosec-review-evidence-pack
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F14, M2-F14 and M3-F15.
- Inputs: CI reports, test results, architecture documents. Outputs: evidence pack, consolidated internal security report.
- Global Definition of Done (BR-161) applies, plus: pack and report complete and findings logged.
- Shared rules this feature relies on: BR-169 (report pack at M2, M3, M4), BR-161.

**Open questions**
- Related open question: Q-11 (defined in prd/assumptions-log.md).
- Related open question: Q-33 (defined in prd/assumptions-log.md).
- None.

**Decisions**
- Resolved Q-119: The consolidated internal report has no Slither report and there is no client review report; the zero-open-high rule at M2 applies to CodeQL only and S-14 is taken in M3 (product owner, via spec-m2-f16-infosec-review-evidence-pack).
  feature: m2-f17-infosec-review-evidence-pack
- Resolved Q-120: A tool with no result is listed as not run with its reason, and the pack does not meet the gate until it has one (product owner, via spec-m2-f16-infosec-review-evidence-pack).
  feature: m2-f17-infosec-review-evidence-pack

## Retired

None.
