---
type: Feature
title: "UAT Wave 1: deal setup through mint (T1-T10)"
slug: m4-f02-uat-wave-1-deal-setup-through-mint-t1-t10
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M4-F02
release: M4
origin: snapct-intake
owner: needs-confirmation
---

# UAT Wave 1: deal setup through mint (T1-T10)

## 1. Purpose and scope

S&P business users run scripts T1-T10 themselves in UAT. The aim is to show that an S&P user can go from deal creation to mint unaided. Defects found are triaged daily and the wave closes with a recorded exit review (RC2).

**In scope**
- Execution of T1-T10 by S&P users: deal creation, jurisdiction profile, override, non-overridable rule, allocation validation, investor registration, deployment validation, deployment, mint governance, quantity.
- Daily defect triage and fixing.
- The Wave 1 exit review.

**Out of scope**
- T11-T14 (atomic settlement), covered by M4-F03.
- UAT environment readiness, build freeze and reset, covered by M4-F01.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User (S&P UAT tester) | Runs T1-T10 from a clean deploy and attaches evidence. |
| S&P tester lead | Triages defects daily with the delivery team and takes part in the exit review. |
| Delivery team | Triages and fixes defects. |

## 3. Feature journeys

#### UJ-22: Run Wave 1 and close it
scope: feature
feature: m4-f02-uat-wave-1-deal-setup-through-mint-t1-t10

**Actor:** Deal User (S&P UAT tester) · **Goal:** Complete T1-T10 with evidence and reach an accepted Wave 1 exit.

1. The S&P tester starts from a clean deploy.
2. The tester runs each script T1-T10 and attaches evidence (screenshots, tx hashes).
3. The S&P tester lead and the delivery team triage new defects each day.
4. The delivery team fixes defects. Medium defects get a fix date in triage.
5. S&P and the delivery team hold the exit review. It lists each result of T1-T10 and the open defects.

**Alternate paths**
- At step 4: a defect is medium → it gets an agreed fix date and may stay open at exit.

**Error paths**
- At step 2: a script fails → a defect is raised and triaged by severity.
- At step 5: a critical or high defect is open, or a medium defect has no fix date → the exit is not met.

```mermaid
flowchart LR
  A[Clean deploy] --> B[Run T1-T10 with evidence] --> C[Daily triage and fixes] --> D[Exit review]
```

## 4. Functional requirements

#### FR-517: Run T1-T10 from a clean deploy
Deal User (S&P UAT tester) can execute T1-T10 from a clean deploy and attach evidence per test. Realizes UJ-22. Plan ref: FR-604, M4-F02-SF01, M4-F02-AC01.

**Consequences (testable):**
- S&P users, not the delivery team, execute T1-T10.
- Each execution starts from a clean deploy.
- Each test that passes has evidence attached (screenshots, tx hashes).

Rules: VAL-28, BR-171

#### FR-518: Use the Wave 1 test mapping and acceptance-criteria scripts
The system keeps Wave 1 as T1-T10 per WBS v3, and uses the acceptance-criteria scripts as the only reference for UAT scripts. Realizes UJ-22. Plan ref: FR-605, M4-F02-SF01.

**Consequences (testable):**
- Wave 1 contains T1-T10.
- UAT scripts are the acceptance-criteria scripts only.
- The Scope Report test-to-milestone mapping is not used (D-030).

Rules: BR-171, BR-223

#### FR-519: Triage defects daily and close Wave 1 by exit review
The S&P tester lead and the delivery team can triage defects daily and close Wave 1 through a recorded exit review. Realizes UJ-22. Plan ref: FR-606, M4-F02-SF02, M4-F02-AC02.

**Consequences (testable):**
- Triage happens daily.
- Each defect has a severity: critical, high, medium or low.
- At exit no critical or high defect is open.
- At exit each medium defect has a fix date agreed in triage.
- The exit review is recorded and lists each result of T1-T10 and the open defects.

Rules: BR-224, BR-225, BR-226, VAL-29

## 5. Business rules this feature owns

- BR-223 Wave 1 is T1-T10 per WBS v3. The Scope Report test-to-milestone mapping is superseded (D-030).
  feature: m4-f02-uat-wave-1-deal-setup-through-mint-t1-t10
  source: plan:02-master-prd/Master_PRD.md#FR-605
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-224 Severity: critical blocks a test with no workaround. High is a wrong result or data loss with a workaround. Medium is cosmetic or minor wrong behaviour. Low is anything else.
  feature: m4-f02-uat-wave-1-deal-setup-through-mint-t1-t10
  source: plan:02-master-prd/Master_PRD.md#FR-606
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-225 No critical or high defect may be open at Wave 1 exit. Each medium defect has a fix date agreed in triage.
  feature: m4-f02-uat-wave-1-deal-setup-through-mint-t1-t10
  source: plan:02-master-prd/Master_PRD.md#M4-F02-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-226 The S&P tester lead and the delivery team triage defects daily.
  feature: m4-f02-uat-wave-1-deal-setup-through-mint-t1-t10
  source: plan:02-master-prd/Master_PRD.md#FR-606
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-28 A test counts as passed only with evidence attached (screenshots, tx hashes).
  feature: m4-f02-uat-wave-1-deal-setup-through-mint-t1-t10
  source: plan:02-master-prd/Master_PRD.md#M4-F02-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-29 The Wave 1 exit is a recorded review with S&P that lists each result of T1-T10 and the open defects.
  feature: m4-f02-uat-wave-1-deal-setup-through-mint-t1-t10
  source: plan:02-master-prd/Master_PRD.md#FR-606
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-74 When S&P users execute T1-T10 in UAT and each script passes → each result has evidence (screenshots, tx hashes).
  feature: m4-f02-uat-wave-1-deal-setup-through-mint-t1-t10
  source: plan:02-master-prd/Master_PRD.md#M4-F02-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-75 When the Wave 1 exit is reviewed and a critical or high defect is open → the exit is not met.
  feature: m4-f02-uat-wave-1-deal-setup-through-mint-t1-t10
  source: plan:02-master-prd/Master_PRD.md#M4-F02-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-76 When the Wave 1 exit is reviewed and a medium defect has no named fix date → the exit is not met.
  feature: m4-f02-uat-wave-1-deal-setup-through-mint-t1-t10
  source: plan:02-master-prd/Master_PRD.md#M4-F02-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 9. Exceptions and error handling

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M4-F01 (UAT environment readiness and build freeze).
- The scripts T1-T10 are the acceptance-criteria scripts (D-030, BR-171).
- Definition of Done: Global DoD plus evidence attached per test.

**Open questions**
None recorded.

**Decisions**
None recorded.
