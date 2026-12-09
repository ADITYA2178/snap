---
type: Feature
title: "German-law obligations derivation (no rule engine)"
slug: m1-f13-german-law-obligations-derivation-no-rule-engine
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M1-F13
release: M1
origin: snapct-intake
owner: needs-confirmation
---

# German-law obligations derivation (no rule engine)

## 1. Purpose and scope

The feature derives the obligations of a deal from its Jurisdictional Profile under German law (eWpG, BaFin). It returns Total and Blocking counts and stores them with the deal. The obligations preview and later review steps use them. German law is the only jurisdiction (D-038).

**In scope**
- A fixed German-law obligation set, loaded from a static extract by the seed script (M1-F13-SF01).
- Evaluation of profile answers against that set (M1-F13-SF02).
- Persistence of Total and Blocking counts with the deal (M1-F13-SF03).
- Source rule, status and reason on each obligation.

**Out of scope**
- Rule engine, rule-pack authoring or configuration.
- Other jurisdictions and a generic default.
- Overrides of obligations (M3).
- Validation of profile answers (M1-F09).
- UI beyond counts: M1 shows counts only.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User (the single Issuer user, D-003) | Changes profile answers and sees Total and Blocking counts. Reopens a deal and sees the stored counts. Is the only user who can write obligation content (BR-148). |
| Seed script (system) | Loads the German-law obligation set from the static extract. |

## 3. Feature journeys

#### UJ-67: See obligations for a deal profile
scope: feature
feature: m1-f13-german-law-obligations-derivation-no-rule-engine

**Actor:** Deal User · **Goal:** Know how many obligations apply to the deal, and how many are blocking.

1. The Deal User answers the jurisdiction profile questions (M1-F09).
2. The system evaluates the answers against the German-law obligation set.
3. The system returns Total and Blocking obligations and stores them with the deal.
4. The Deal User sees the counts in the obligations preview.
5. The Deal User changes a profile answer. The system evaluates again and replaces the stored counts.
6. The Deal User reopens the deal and sees the stored counts, which match the preview.

**Alternate paths**
- At step 3: the profile is Whitelist Only → the counts are 2 Total and 2 Blocking.

**Error paths**
- At step 2: the obligation extract is missing or invalid → the extract is rejected at load with a specific reason, so no evaluation runs on it.

```mermaid
flowchart LR
  A[Answer profile] --> B[Evaluate against German-law set] --> C[Persist Total/Blocking] --> D[Preview shows counts]
  D --> E[Answer changes] --> B
```

## 4. Functional requirements

#### FR-664: German-law obligation set from a static extract
The system holds the obligations as a fixed set derived from German law (eWpG, BaFin), loaded from a static extract by the seed script. Realizes UJ-67. Planner ref: FR-062 (M1-F13-SF01).

**Consequences (testable):**
- After the seed script runs, the obligation set is available to evaluation.
- No rule engine, rule pack or generic default exists in the system.
- A change to obligation content is made by a seed-script load only.

Rules: BR-147, BR-148, BR-346, VAL-91

**Out of Scope:** Rule-pack authoring, rule configuration, other jurisdictions.

#### FR-665: Evaluate profile answers
The system evaluates the jurisdiction profile answers (M1-F09) against the German-law obligation set and returns Total and Blocking obligations. Realizes UJ-67. Planner ref: FR-063 (M1-F13-SF02).

**Consequences (testable):**
- A complete profile returns a Total count and a Blocking count.
- A Whitelist Only profile returns 2 Total and 2 Blocking.
- The counts follow the contribution values in BR-218 (owned by M1-F10).

Rules: BR-147, BR-344, BR-218

#### FR-666: Persist and recompute counts
The system persists Total and Blocking with the deal. It computes them again each time a profile answer changes, so the preview is live. Realizes UJ-67. Planner ref: FR-064 (M1-F13-SF03).

**Consequences (testable):**
- After an evaluation, the stored counts equal the returned counts.
- After a profile answer changes, the stored counts equal the new evaluation.
- A reopened deal shows the stored counts, and they match the preview.

Rules: BR-344, BR-218

#### FR-667: Obligation carries source rule, status and reason
Each obligation carries its source rule (the German-law provision), a status taken from the static extract and a reason. Realizes UJ-67. Planner ref: FR-065 (M1-F13-SF02).

**Consequences (testable):**
- An obligation returned by evaluation has a source rule, a status and a reason.
- The status value equals the value in the extract.
- The M1 UI shows counts only. The source rule is shown with the explanation (D-012).
- The request to remove the rule source (V3) is not adopted.

Rules: BR-149, BR-148, BR-345

## 5. Business rules this feature owns

- BR-344 Total and Blocking counts follow BR-218, which M1-F10 owns (planner BR-033).
  feature: m1-f13-german-law-obligations-derivation-no-rule-engine
  source: plan:02-master-prd/Master_PRD.md#M1-F13-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- BR-345 In M1 each obligation only carries its status from the static extract. All obligations can be overridden, but the override action is delivered in M3.
  feature: m1-f13-german-law-obligations-derivation-no-rule-engine
  source: plan:02-master-prd/Master_PRD.md#M1-F13-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- BR-346 Obligation content changes only by a seed-script load of the static extract. Access is by the single Issuer user only.
  feature: m1-f13-german-law-obligations-derivation-no-rule-engine
  source: plan:02-master-prd/Master_PRD.md#M1-F13-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-91 A missing or invalid obligation extract is rejected at load, with a specific reason.
  feature: m1-f13-german-law-obligations-derivation-no-rule-engine
  source: plan:02-master-prd/Master_PRD.md#M1-F13-error-handling-edge-cases
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-260 When a complete profile is evaluated → Total and Blocking obligations are returned and persisted with the deal.
  feature: m1-f13-german-law-obligations-derivation-no-rule-engine
  source: plan:02-master-prd/Master_PRD.md#M1-F13-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-261 When a profile answer changes → the counts are computed again and the stored counts are replaced, so they match the preview.
  feature: m1-f13-german-law-obligations-derivation-no-rule-engine
  source: plan:02-master-prd/Master_PRD.md#M1-F13-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-262 When a deal is reopened → the stored counts are shown and they match the preview.
  feature: m1-f13-german-law-obligations-derivation-no-rule-engine
  source: plan:02-master-prd/Master_PRD.md#M1-F13-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-263 When the profile is Whitelist Only → the result is 2 Total and 2 Blocking.
  feature: m1-f13-german-law-obligations-derivation-no-rule-engine
  source: plan:02-master-prd/Master_PRD.md#M1-F13-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-264 When an obligation is returned → it carries a source rule, a status from the extract and a reason.
  feature: m1-f13-german-law-obligations-derivation-no-rule-engine
  source: plan:02-master-prd/Master_PRD.md#M1-F13-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

None recorded.

## 9. Exceptions and error handling

- SC-265 When the obligation extract is missing or invalid at load → the load is rejected with a specific reason.
  feature: m1-f13-german-law-obligations-derivation-no-rule-engine
  source: plan:02-master-prd/Master_PRD.md#M1-F13-error-handling-edge-cases
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F14 (environments, CI/CD and key vault baseline).
- Input comes from M1-F09. M1-F09 validates profile answers; this feature does not.
- The obligations module runs in the api role. The API contract is not specified.
- M1-F10 owns BR-033 and shows the obligations preview. M3-F02 adds resolution and overrides.
- BR-041 (rule content changes without a code release) is withdrawn (D-038). M1-F13-AC01 is withdrawn for the same reason.
- Definition of Done adds unit tests on the obligations logic and validators, and the extract loaded by the seed script.

**Open questions**
- Related open question: Q-11 (defined in prd/assumptions-log.md).
- Q-122 [NEEDS HUMAN INPUT] What is the wording of the rejection reason for a missing or invalid obligation extract? The PRD says the wording is set during build.
  feature: m1-f13-german-law-obligations-derivation-no-rule-engine
  source: plan:02-master-prd/Master_PRD.md#M1-F13-error-handling-edge-cases
- Q-123 [NEEDS HUMAN INPUT] What is the API contract of the obligations module? The PRD says the contract is not specified.
  feature: m1-f13-german-law-obligations-derivation-no-rule-engine
  source: plan:02-master-prd/Master_PRD.md#M1-F13-api-backend
- Q-124 [NEEDS HUMAN INPUT] Which obligations does the static extract hold, and in what format? The PRD gives only the example 2 Total / 2 Blocking for Whitelist Only and says details are set during build.
  feature: m1-f13-german-law-obligations-derivation-no-rule-engine
  source: plan:02-master-prd/Master_PRD.md#M1-F13-SF01

**Decisions**
- D-44 German law is the only jurisdiction. There is no rule engine, no rule pack and no generic default (D-038).
  feature: m1-f13-german-law-obligations-derivation-no-rule-engine
- D-45 The V3 request to remove the rule source is not adopted. The source rule stays with the explanation (D-012).
  feature: m1-f13-german-law-obligations-derivation-no-rule-engine
- Resolved Q-125: Each obligation carries a status taken from the static extract, the totals are persisted and recomputed on each profile answer change, and the override action is M3 (product owner, via spec-m1-f13-german-law-obligations-derivation).
  feature: m1-f13-german-law-obligations-derivation-no-rule-engine

## Retired

None.
