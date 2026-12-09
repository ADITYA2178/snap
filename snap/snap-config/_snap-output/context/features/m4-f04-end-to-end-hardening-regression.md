---
type: Feature
title: "End-to-end hardening & regression"
slug: m4-f04-end-to-end-hardening-regression
status: proposed
source_commit: none
timestamp: 2026-12-09
owner: needs-confirmation
ref: M4-F04
release: M4
origin: snapct-intake
---

# End-to-end hardening & regression

## 1. Purpose and scope

Keeps the whole Deal Calendar and issuance journey stable before and during UAT, including settlement failure, reversion and retry. It serves the QA lead (M4-F04-US01) and the Deal User flow under test. Depends on M3-F14.

**In scope**
- Regression of acceptance scripts T1-T14 with Playwright Java and BDD (M4-F04-SF01).
- Nightly run stability above 90% in the final two sprints (M4-F04-SF02).
- Final regression and release freeze (M4-F04-SF03).
- A 15-minute demonstration run on the release candidate.

**Out of scope**
- Remediation of security findings and the InfoSec re-check. They belong to M4-F05.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Is the user whose end-to-end journey the regression suite drives. The PRD has one authenticated user and no roles (BR-150). |
| QA lead | Runs and reads the regression suite and the nightly summary (M4-F04-US01). Not a product persona; no permissions defined. |
| System (scripted investor wallet) | Performs investor approval and acceptance during regression runs. |
| System (simulated clock) | Drives the 3-day timeout scenario during regression runs. |

## 3. Feature journeys

#### UJ-20: Regress the full flow
scope: feature
feature: m4-f04-end-to-end-hardening-regression

**Actor:** QA lead · **Goal:** Confirm that the full flow still behaves as the acceptance scripts T1-T14 expect, before and after the release freeze.

1. The nightly run starts T1-T14 on QA from a clean deploy.
2. The suite drives investor actions through the scripted wallet and the 3-day timeout through the simulated clock.
3. The run records whether the whole suite passed on its first attempt.
4. After the freeze, the suite runs once on UAT from a clean deploy.
5. In the final two sprints, the nightly results are summarised as stable nights divided by nights run.
6. On the release candidate, the 15-minute demonstration run is timed.

**Alternate paths**
- At step 3: a test fails and a re-run passes → the night is not stable (BR-214).

**Error paths**
- At step 6: the demo run does not complete cleanly → M4-F04-AC02 is not met (SC-66).

```mermaid
flowchart LR
  A[Nightly T1-T14 on QA] --> B[Stable night or not]
  B --> C[Stability summary]
  C --> D[Freeze]
  D --> E[T1-T14 once on UAT]
  E --> F[15-minute demo run]
```

## 4. Functional requirements

#### FR-506: Regression suite T1-T14
The QA lead can run the acceptance scripts T1-T14 as a Playwright Java BDD suite against the target environment from a clean deploy. Realizes UJ-20. Planner ref: FR-610, M4-F04-SF01.

**Consequences (testable):**
- The suite runs nightly on QA and once on UAT after the freeze.
- Each run starts from a clean deploy.
- Investor approval and acceptance run through the scripted investor wallet.
- The 3-day timeout runs through the simulated clock.

Rules: BR-216, BR-217

#### FR-507: Nightly run stability
The QA lead can see the stability of the nightly run for the final two sprints. Realizes UJ-20. Planner ref: FR-611, M4-F04-SF02, M4-F04-AC01.

**Consequences (testable):**
- A night is stable only if the whole suite passes on its first attempt.
- Stability equals stable nights divided by nights run.
- A re-run that passes is not counted as a pass.
- Stability over the final two sprints is above 90%.

Rules: BR-214, BR-215, VAL-23

#### FR-508: 15-minute demonstration run
The QA lead can complete a timed demonstration run of the seeded synthetic demo deal on the release candidate. Realizes UJ-20. Planner ref: FR-612, M4-F04-AC02.

**Consequences (testable):**
- The run covers deal creation through settlement.
- Investor actions are scripted.
- The timeout scenario is excluded.
- The run completes in 15 minutes without failure.

Rules: VAL-24

#### FR-509: Final regression and release freeze [MISSING FR — needs human review]
The release candidate is frozen after the final regression. Realizes UJ-20. Planner ref: M4-F04-SF03. The freeze is a release tag plus the M4-F01 pipeline block, with every lift recorded, applied after the final regression passes.

**Consequences (testable):**
- The UAT regression run happens after the freeze (BR-216).

Rules: BR-216

## 5. Business rules this feature owns

- BR-214 A night is stable if the whole suite passes on its first attempt. A re-run is never counted as a pass.
  feature: m4-f04-end-to-end-hardening-regression
  source: plan:02-master-prd/Master_PRD.md#FR-611
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-215 Stability is stable nights divided by nights run.
  feature: m4-f04-end-to-end-hardening-regression
  source: plan:02-master-prd/Master_PRD.md#FR-611
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-216 The T1-T14 regression runs from a clean deploy, nightly on QA and once on UAT after the freeze.
  feature: m4-f04-end-to-end-hardening-regression
  source: plan:02-master-prd/Master_PRD.md#FR-610
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-217 Regression drives investor actions through the scripted wallet and the 3-day timeout through the simulated clock.
  feature: m4-f04-end-to-end-hardening-regression
  source: plan:02-master-prd/Master_PRD.md#FR-610
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-23 Nightly run stability is above 90% in the final two sprints.
  feature: m4-f04-end-to-end-hardening-regression
  source: plan:02-master-prd/Master_PRD.md#M4-F04-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-24 The demonstration run is 15 minutes: the seeded synthetic demo deal from deal creation through settlement, on the release candidate, with scripted investor actions and no timeout scenario, and it completes cleanly.
  feature: m4-f04-end-to-end-hardening-regression
  source: plan:02-master-prd/Master_PRD.md#FR-612
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-62 When the whole suite passes on its first attempt in a night → that night counts as stable.
  feature: m4-f04-end-to-end-hardening-regression
  source: plan:02-master-prd/Master_PRD.md#FR-611
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-63 When a test fails on the first attempt and a re-run passes → that night does not count as stable.
  feature: m4-f04-end-to-end-hardening-regression
  source: plan:02-master-prd/Master_PRD.md#FR-611
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-64 When the nightly runs of the final two sprints are summarised → stability is above 90%.
  feature: m4-f04-end-to-end-hardening-regression
  source: plan:02-master-prd/Master_PRD.md#M4-F04-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-65 When the 15-minute demo is run on the release candidate → it completes without failure.
  feature: m4-f04-end-to-end-hardening-regression
  source: plan:02-master-prd/Master_PRD.md#M4-F04-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 9. Exceptions and error handling

- SC-66 When the 15-minute demo run does not complete without failure → M4-F04-AC02 is not met.
  feature: m4-f04-end-to-end-hardening-regression
  source: plan:02-master-prd/Master_PRD.md#M4-F04-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M3-F14 (Traceability view).
- Remediation of security findings and the InfoSec re-check are in M4-F05.
- Global Definition of Done applies (BR-161).
- Acceptance scripts T1-T14 are those of M4-F03 and earlier milestones; BR-171 applies.

**Open questions**
- None.

**Decisions**
- Resolved Q-63: The release freeze is a release tag plus the M4-F01 pipeline block with every lift recorded, applied after the final regression passes; a failed test blocks the freeze until it is fixed or accepted by a named approver with the reason recorded (product owner, via spec-m4-f04-end-to-end-hardening-and-regression).
  feature: m4-f04-end-to-end-hardening-regression
