---
type: Feature
title: "Obligations resolution & overrides"
slug: m3-f02-obligations-resolution-overrides
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M3-F02
release: M3
origin: snapct-intake
owner: needs-confirmation
---

# Obligations resolution & overrides

## 1. Purpose and scope

Step 6 (before Review, Step 7) makes every jurisdiction-driven obligation explicit. The Deal User resolves it, or overrides it with commentary and evidence. Deployment and sign-off then stay explainable and auditable. It enhances M1-F13 (obligation evaluation becomes resolvable).

**In scope**
- Obligation list with status (open, met, overridden), reason, source rule and mandatory/overridable status.
- Resolve action, allowed only while the satisfying step is Complete.
- Override of any obligation with commentary and an evidence file (at most 2 MB).
- Override Commentary Register with the "Overrides logged" count.
- Audit of every override and resolve attempt, accepted or refused.

**Out of scope**
- Authoring new rules (see M3-F03).
- Removing the rule source or remapping headings (CR-O1, not adopted).
- A whitelist-override warning (05_AC OB-05 not included).
- A minimum commentary length (05_AC OB-02 not adopted).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User (the Issuer, the single POV user) | View obligations, resolve them, override them with commentary and evidence, open the register. Only this user writes overrides and obligation content. |

## 3. Feature journeys

#### UJ-74: Resolve an obligation
scope: feature
feature: m3-f02-obligations-resolution-overrides

**Actor:** Deal User · **Goal:** Mark an obligation met because its satisfying step is Complete.

1. The user opens Step 6 and reads the obligation cards with status, reason and source rule.
2. The user chooses Resolve on an open obligation.
3. The system marks the obligation met and writes an audit entry.

**Alternate paths**
- At step 2: the obligation is already overridden → no resolve action applies.

**Error paths**
- At step 2: the satisfying step is not Complete → the action is refused and audited.

```mermaid
flowchart LR
  A[Open Step 6] --> B[Resolve] --> C{Step Complete?}
  C -- yes --> D[Obligation met]
  C -- no --> E[Refused, audited]
```

#### UJ-75: Override an obligation
scope: feature
feature: m3-f02-obligations-resolution-overrides

**Actor:** Deal User · **Goal:** Record a justified exception to an obligation.

1. The user chooses Override on an obligation.
2. The user enters commentary and attaches an evidence file.
3. The system accepts the override, stores the evidence, records commentary, evidence reference, user and timestamp, and writes an audit entry.
4. The obligation no longer blocks deployment or sign-off.

**Alternate paths**
- At step 1: the obligation is mandatory → the same override rules apply (D-023).

**Error paths**
- At step 3: commentary or evidence is missing → refused with a specific reason and audited.
- At step 3: the file is over 2 MB or not PDF, PNG or JPEG → refused and audited.

```mermaid
flowchart LR
  A[Override] --> B[Commentary + evidence] --> C{Valid?}
  C -- yes --> D[Accepted, final]
  C -- no --> E[Refused, audited]
```

#### UJ-76: Review the override register
scope: feature
feature: m3-f02-obligations-resolution-overrides

**Actor:** Deal User · **Goal:** See every accepted override and the "Overrides logged" count.

1. The user opens the Override Commentary Register on Step 6.
2. The system lists each accepted override with commentary, evidence reference, user and timestamp.
3. The system shows "Overrides logged" with the number of entries.

**Alternate paths**
- At step 2: no override exists → the register shows no entries and a count of 0 [assumed from the count rule].

**Error paths**
- None recorded.

```mermaid
flowchart LR
  A[Open register] --> B[List entries] --> C[Overrides logged = N]
```

## 4. Functional requirements

#### FR-696: Obligation list with reason and source
The Deal User can see the obligations derived under German law for the deal's jurisdiction profile. Each shows its mandatory/overridable status, reason (explanation), source rule and status (open, met, overridden). Realizes UJ-74. Planned as M3-F02-SF01 (FR-405, FR-411).

**Consequences (testable):**
- Every listed obligation shows a reason, a source rule and its mandatory/overridable status (M3-F02-AC04).
- Mandatory/overridable status is still shown although every obligation can be overridden.
- Step 6 appears before Review (Step 7) and Smart Contract Code Preview (Step 8).

Rules: BR-149, BR-147

#### FR-697: Resolve an obligation
The Deal User can mark an obligation complete while the step that satisfies it is Complete. Realizes UJ-74. Planned as M3-F02-SF02 (FR-406).

**Consequences (testable):**
- Resolve is refused while the satisfying step is not Complete (M3-F02-AC05).
- Resolve succeeds while it is Complete; the obligation becomes met (M3-F02-AC05).
- A met obligation no longer blocks the M2-F13 deploy gate.
- The satisfying steps are Stakeholders (Register Type obligation) and Transfer Controls (Whitelist Only obligation).

Rules: BR-367, BR-365, BR-148

#### FR-698: Override with commentary and evidence
The Deal User can override any obligation by supplying commentary and an evidence file. Realizes UJ-75. Planned as M3-F02-SF03 (FR-407, FR-409).

**Consequences (testable):**
- An accepted override records commentary, evidence file reference, acting user and timestamp (M3-F02-AC01).
- A mandatory obligation can be overridden; it is accepted, audited and no longer blocks (M3-F02-AC02).
- No whitelist-override warning is shown.
- An accepted override has no edit or withdraw action.

Rules: BR-148, BR-366, BR-368, VAL-112, VAL-113, BR-155

#### FR-699: Refuse an incomplete override
The system refuses an override that lacks commentary or an evidence file, and shows the specific reason. Realizes UJ-75. Planned as M3-F02-SF04 (FR-407, FR-408).

**Consequences (testable):**
- An override with no commentary is refused (M3-F02-AC01).
- An override with commentary or evidence missing is refused with the reason shown (M3-F02-AC02).
- The refused attempt is audited.
- No obligation is refused as non-overridable (FR-408 withdrawn; Scope T4 superseded).

Rules: VAL-112, VAL-113, BR-365

#### FR-700: Evidence file limits and storage
The system accepts an evidence file only if it is at most 2 MB and PDF, PNG or JPEG, parses it safely, and stores it in S3 Object Lock. Realizes UJ-75. Planned as M3-F02-SF03 (FR-409, FR-410).

**Consequences (testable):**
- A file over 2 MB is refused.
- A file of another type is refused.
- Size and type limits are held as configuration.
- An accepted file is stored in S3 Object Lock.

Rules: VAL-114, VAL-115, BR-369

#### FR-701: Override Commentary Register
The Deal User can open the Override Commentary Register on Step 6. It lists accepted overrides and shows the "Overrides logged" count. Realizes UJ-76. Planned as M3-F02-SF05 (FR-409).

**Consequences (testable):**
- After one accepted override, the register shows it and "Overrides logged = 1" (M3-F02-AC03).
- Review reads the "Overrides logged" count.

Rules: BR-370

#### FR-702: Audit every attempt
The system writes an audit entry for every resolve and override attempt, accepted or refused, with the acting user. Realizes UJ-75. Planned as M3-F02-SF03 and SF04 (FR-408, BR-203).

**Consequences (testable):**
- An accepted override writes an audit entry (M3-F02-AC02).
- A refused override writes an audit entry (M3-F02-AC02).
- The audit row is in the same commit as the change.

Rules: BR-365, BR-155, BR-151

## 5. Business rules this feature owns

Product rule BR-148 covers: every obligation can be overridden with commentary and evidence; only the Issuer writes overrides and obligation content; a mandatory obligation neither resolved nor overridden blocks deployment and sign-off. It is not repeated here (planner BR-201, BR-202).

- BR-365 Every obligation attempt, accepted or refused, is audited with the acting user (planner BR-203).
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#M3-F02-BR-203
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-366 Commentary is required and no minimum length is enforced (planner BR-204; 05_AC OB-02 not adopted).
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#M3-F02-BR-204
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-367 An obligation is marked complete only while its satisfying step is Complete: Stakeholders for Register Type, Transfer Controls for Whitelist Only (FR-406).
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#FR-406
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-368 An accepted override is final and cannot be edited or withdrawn (FR-409).
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#FR-409
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-112 Commentary is required for an override.
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#M3-F02-validations
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-113 An evidence file is required for an override.
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#M3-F02-validations
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-114 The evidence file is at most 2 MB and PDF, PNG or JPEG; the limits are held as configuration.
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#FR-410
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-115 The evidence file is parsed safely (pattern S-08).
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#FR-410
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-304 When the user overrides without commentary → the override is refused and the attempt is audited.
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#M3-F02-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-305 When the user overrides without an evidence file → the override is refused with the reason shown and audited.
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#M3-F02-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-306 When commentary and an evidence file are supplied → the override is accepted and commentary, evidence, user and timestamp are recorded.
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#M3-F02-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-307 When the user overrides a mandatory obligation with commentary and evidence → the override is accepted, audited, and the obligation no longer blocks.
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#M3-F02-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-308 When the user marks an obligation complete while its satisfying step is not Complete → the action is refused.
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#M3-F02-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-309 When the user marks an obligation complete while its satisfying step is Complete → it is marked met and no longer blocks the deploy gate.
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#M3-F02-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-310 When the register is opened after one accepted override → it shows the override and "Overrides logged = 1".
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#M3-F02-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-43 Obligation: open → met when the user marks it complete and its satisfying step is Complete.
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#FR-406
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-44 Obligation: open → overridden when an override with commentary and evidence is accepted.
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#FR-409
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-45 Obligation: met → open when its satisfying step stops being Complete.
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#M3-F02-error-handling
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> open
  open --> met: resolve, step Complete
  met --> open: step not Complete
  open --> overridden: accepted override
```

## 9. Exceptions and error handling

- SC-311 When the evidence file is over 2 MB or not PDF, PNG or JPEG → the override is refused and the attempt is audited.
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#FR-410
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-312 When the satisfying step stops being Complete → a met obligation returns to open.
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#M3-F02-error-handling
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-313 When a user tries to change an accepted override → no edit or withdraw is available; the override stays final.
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#FR-409
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

- BR-369 Override evidence is stored in S3 Object Lock.
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#FR-409
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-370 Review (M3-F01) reads the "Overrides logged" count from this step.
  feature: m3-f02-obligations-resolution-overrides
  source: plan:02-master-prd/Master_PRD.md#FR-409
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F13 (obligation derivation), M1-F10 and M2-F12.
- M2-F13 deploy gate and M3-F04 sign-off read obligation status.
- Long-running actions are not required. Each change is one commit with a pending audit row.
- The POV has one user (the Issuer); there are no roles (D-003, D-023).

**Open questions**
- None.

**Decisions**
- D-46 All obligations can be overridden (D-023); Scope T4 is superseded and FR-408 is withdrawn.
  feature: m3-f02-obligations-resolution-overrides
- D-47 Rule source and heading remap request CR-O1 is not adopted (D-012); every obligation keeps an explanation and source rule.
  feature: m3-f02-obligations-resolution-overrides
- D-48 Step 6 sits before Review (Step 7), by product owner answer, superseding the UI deck order of D-004.
  feature: m3-f02-obligations-resolution-overrides
- Resolved Q-139: An obligation is marked complete only while the step that satisfies it is Complete, as the Master PRD states (product owner, via spec-m3-f02-obligations-resolution-and-overrides).
  feature: m3-f02-obligations-resolution-overrides
- Resolved Q-140: Obligations is Step 6, before Review (Step 7) (product owner, via spec-m3-f02-obligations-resolution-and-overrides).
  feature: m3-f02-obligations-resolution-overrides

## Retired

None.
