---
type: Feature
title: "UAT environment readiness & build freeze"
slug: m4-f01-uat-environment-readiness-build-freeze
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M4-F01
release: M4
origin: snapct-intake
owner: needs-confirmation
---

# UAT environment readiness & build freeze

## 1. Purpose and scope

Gives S&P users a stable, seeded UAT environment, frozen for sign-off. The build is frozen and deployed after code freeze (from 04-Jan-2027) and smoke tested. M4 adds no new end-user functionality.

**In scope**
- UAT deployment of the frozen build and a smoke test (M4-F01-SF01).
- Synthetic test data, funded deployer, B&D and EURD holder wallets, and Okta users (M4-F01-SF02).
- Seed/reset script, reset runbook and change freeze during sign-off (M4-F01-SF03).
- Promotion dev → QA → UAT through CI/CD only.

**Out of scope**
- New scope during UAT. Changes follow change-request governance.
- Running UAT waves T1–T14 (other M4 features).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Acts as S&P UAT tester. Uses the seeded UAT environment to run T1–T14 unaided (M4-F01-US01). |
| CI/CD pipeline | Promotes the build to UAT and blocks promotion during the change freeze. |
| Named approver | Lifts the change freeze. The role is not defined (see Q-79). |

## 3. Feature journeys

#### UJ-38: Prepare UAT for sign-off
scope: feature
feature: m4-f01-uat-environment-readiness-build-freeze

**Actor:** Deal User (S&P UAT tester) · **Goal:** Start UAT on a smoke-tested, seeded environment.

1. The frozen build image, built once per commit, is promoted through CI/CD to UAT.
2. The smoke test runs on UAT.
3. The seeded synthetic data, funded wallets and Okta users are in place.
4. The tester starts UAT.

**Alternate paths**
- At step 3: UAT was used before → the reset runbook runs first (UJ-39).

**Error paths**
- At step 2: the smoke test fails → UAT does not start.

```mermaid
flowchart LR
  A[Frozen build] --> B[Deploy to UAT] --> C[Smoke test] --> D[Seeded UAT ready]
  C -- fails --> E[UAT does not start]
```

#### UJ-39: Reset UAT and control change during sign-off
scope: feature
feature: m4-f01-uat-environment-readiness-build-freeze

**Actor:** Deal User (S&P UAT tester) · **Goal:** Return UAT to the clean seeded state while the change freeze holds.

1. The reset runbook is executed on a used UAT environment.
2. The database returns to the clean seeded state.
3. New test wallets are generated. The on-chain contracts are left alone.

**Alternate paths**
- At any step: a named approver lifts the change freeze → promotion to UAT is allowed and the lift is recorded.

**Error paths**
- At any step: a promotion to UAT is attempted while the freeze is active and not lifted → the pipeline blocks it.

```mermaid
flowchart LR
  A[Used UAT] --> B[Run reset runbook] --> C[Clean seeded state + new wallets]
```

## 4. Functional requirements

#### FR-575: Promote the frozen build to UAT and smoke test it
The CI/CD pipeline promotes the UAT build unchanged from the image built once per commit, and the build passes a smoke test before UAT starts. Realizes UJ-38. Planner ref: FR-600 (M4-F01-SF01).

**Consequences (testable):**
- The image deployed to UAT is the image built once for the commit and promoted from QA.
- Promotion dev → QA → UAT happens through CI/CD only.
- Given the frozen build, when it is deployed to UAT, the smoke test passes (M4-F01-AC01).
- UAT does not start until the smoke test passes.

Rules: BR-262, VAL-53

#### FR-576: Seed UAT with synthetic data and funded wallets
UAT contains synthetic data only. Investor wallets are generated per run and funded by the M3-F08 flow. UAT setup funds only the deployer wallet, the B&D wallet and the EURD holder with POL. Realizes UJ-38. Planner ref: FR-601 (M4-F01-SF02).

**Consequences (testable):**
- UAT holds no real data.
- After setup the deployer wallet, B&D wallet and EURD holder hold POL.
- UAT setup does not fund investor wallets.

Rules: BR-263

#### FR-577: Provide Okta users for UAT [MISSING FR — needs human review]
S&P UAT testers sign in to UAT with Okta users. Realizes UJ-38. The scope text names Okta users in M4-F01-SF02. The S&P Okta administrator creates the tester accounts and an entry check confirms each listed tester can sign in (Q-78 resolved).

**Consequences (testable):**
- None stated.

Rules: none

#### FR-578: Reset UAT to the seeded state
A UAT reset-to-seeded-state procedure exists as a runbook. It restores the database to the clean seeded state, leaves the on-chain contracts alone and generates new test wallets. Realizes UJ-39. Planner ref: FR-602 (M4-F01-SF03).

**Consequences (testable):**
- Given a used UAT environment, when the reset runbook is executed, the environment returns to the clean seeded state (M4-F01-AC02).
- Deployed contracts are unchanged after a reset.
- A reset produces new test wallets.
- The runbook is documented (Definition of Done).

Rules: BR-264

#### FR-579: Hold a change freeze during sign-off
During sign-off the CI/CD pipeline blocks promotion to UAT unless a named approver lifts the freeze. Every lift is recorded. Realizes UJ-39. Planner ref: FR-603 (M4-F01-SF03).

**Consequences (testable):**
- During the freeze a promotion to UAT is blocked.
- After a named approver lifts the freeze, promotion is allowed.
- Each lift leaves a record.
- No new scope enters UAT. A change goes through change-request governance.

Rules: BR-265, VAL-54, BR-266

## 5. Business rules this feature owns

- BR-262 The UAT build is promoted dev → QA → UAT through CI/CD only, using the image built once per commit and unchanged.
  feature: m4-f01-uat-environment-readiness-build-freeze
  source: plan:02-master-prd/Master_PRD.md#M4-F01 (FR-600)
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-263 UAT holds synthetic data only (S-01). Investor wallets are generated per run and funded by the M3-F08 flow. UAT setup funds only the deployer wallet, the B&D wallet and the EURD holder with POL.
  feature: m4-f01-uat-environment-readiness-build-freeze
  source: plan:02-master-prd/Master_PRD.md#M4-F01 (FR-601)
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-264 A UAT reset restores the database to the clean seeded state, leaves the on-chain contracts alone and generates new test wallets.
  feature: m4-f01-uat-environment-readiness-build-freeze
  source: plan:02-master-prd/Master_PRD.md#M4-F01 (FR-602)
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-265 A change freeze applies during sign-off. The pipeline blocks promotion to UAT while it is active, and every lift of the freeze is recorded.
  feature: m4-f01-uat-environment-readiness-build-freeze
  source: plan:02-master-prd/Master_PRD.md#M4-F01 (FR-603)
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-266 No new scope is introduced during UAT. Changes follow change-request governance (planner BR-300).
  feature: m4-f01-uat-environment-readiness-build-freeze
  source: plan:02-master-prd/Master_PRD.md#M4-F01 (BR-300)
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-53 The smoke test must pass before UAT starts.
  feature: m4-f01-uat-environment-readiness-build-freeze
  source: plan:02-master-prd/Master_PRD.md#M4-F01 (FR-600, M4-F01-AC01)
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-54 Only a named approver can lift the change freeze.
  feature: m4-f01-uat-environment-readiness-build-freeze
  source: plan:02-master-prd/Master_PRD.md#M4-F01 (FR-603)
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-140 When the frozen build is deployed to UAT → the smoke test passes.
  feature: m4-f01-uat-environment-readiness-build-freeze
  source: plan:02-master-prd/Master_PRD.md#M4-F01-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-141 When the reset runbook is executed on a used UAT environment → the environment returns to the clean seeded state.
  feature: m4-f01-uat-environment-readiness-build-freeze
  source: plan:02-master-prd/Master_PRD.md#M4-F01-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-142 When the reset runs → the on-chain contracts are untouched and new test wallets are generated.
  feature: m4-f01-uat-environment-readiness-build-freeze
  source: plan:02-master-prd/Master_PRD.md#M4-F01 (FR-602)
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-143 When promotion to UAT is attempted during the change freeze and no named approver has lifted it → the pipeline blocks it.
  feature: m4-f01-uat-environment-readiness-build-freeze
  source: plan:02-master-prd/Master_PRD.md#M4-F01 (FR-603)
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-9 UAT change freeze: Active → Lifted when a named approver lifts it, and the lift is recorded.
  feature: m4-f01-uat-environment-readiness-build-freeze
  source: plan:02-master-prd/Master_PRD.md#M4-F01 (FR-603)
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> Active
  Active --> Lifted: named approver lifts (recorded)
```

## 9. Exceptions and error handling

- SC-144 When the smoke test fails → UAT does not start.
  feature: m4-f01-uat-environment-readiness-build-freeze
  source: plan:02-master-prd/Master_PRD.md#M4-F01 (FR-600)
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-145 When a change would add new scope during UAT → it is handled through change-request governance, not added to UAT.
  feature: m4-f01-uat-environment-readiness-build-freeze
  source: plan:02-master-prd/Master_PRD.md#M4-F01 (BR-300)
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F14 (environments, CI/CD and key vault baseline) and M3-F14 (traceability view).
- Code freeze starts 04-Jan-2027. The M4 milestone date is 22-Jan-2027 (D-029).
- Hosting and tooling follow D-031: ECS, Java 21, IHS Markit Artifactory (registry), Checkmarx, Terraform IaC, internal ALB.
- UAT scripts are the acceptance-criteria scripts; T1–T14 follows WBS v3 (D-030, BR-171).
- The feature is derived from non-workbook sources: WBS v3, Environment Readiness, Scope Report.

**Open questions**
- Q-79 [NEEDS HUMAN INPUT] Who is the named approver who lifts the change freeze, and where is each lift recorded?
  feature: m4-f01-uat-environment-readiness-build-freeze
  source: plan:02-master-prd/Master_PRD.md#M4-F01 (FR-603)

**Decisions**
- Resolved Q-78: The S&P Okta administrator creates the tester accounts, the list of testers is agreed in the planning of M4-F02, and an entry check confirms each listed tester can sign in (product owner, via spec-m4-f01-uat-environment-readiness-and-build-freeze).
  feature: m4-f01-uat-environment-readiness-build-freeze

## Retired

None.
