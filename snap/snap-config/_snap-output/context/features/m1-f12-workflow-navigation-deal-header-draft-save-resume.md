---
type: Feature
title: "Workflow navigation, deal header and draft save/resume"
slug: m1-f12-workflow-navigation-deal-header-draft-save-resume
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M1-F12
release: M1
origin: snapct-intake
owner: needs-confirmation
---

# Workflow navigation, deal header and draft save/resume

## 1. Purpose and scope

The Deal User moves through the workflow steps, sees the deal context in a header, and leaves and resumes a draft deal. Every deal event of create and step completion is audited. The feature belongs to module M1-MOD-04 Platform Foundation. It depends on M1-F02 and M1-F03.

**In scope**
- Workflow rail with 13 steps in 3 phases and step status (M1-F12-SF01).
- Back and Continue navigation that keeps entered data (M1-F12-SF02).
- Deal header on every step of an opened deal (M1-F12-SF03).
- Automatic draft save and resume from the Deal Calendar (M1-F12-SF04).
- Contract address and DTI shown read-only in the DLT section of the Termsheet (M1-F12-SF05).
- Audit of deal create and step completion (M1-F12-SF06).

**Out of scope**
- Steps beyond the Jurisdictional Profile (M2 and M3). They are shown in the rail and are not reachable.
- A screen to view audit records. There is none in M1.
- A Save Draft action on the Termsheet.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Use the rail and Back/Continue, read the deal header, resume a draft from the Deal Calendar. The POV has one authenticated user and no roles (BR-150). |
| The system | Saves drafts automatically, persists step status, writes audit records under the acting user. |

## 3. Feature journeys

#### UJ-44: Move between workflow steps
scope: feature
feature: m1-f12-workflow-navigation-deal-header-draft-save-resume

**Actor:** Deal User · **Goal:** See progress and return to an earlier step to correct entries.

1. The Deal User opens a deal. The workflow rail shows 13 steps in 3 phases with step status, and the deal header shows the deal context.
2. The Deal User selects a completed step in the rail, or uses Back.
3. The system opens that step with the entered data retained.
4. The Deal User uses Continue to move forward when the step allows it.

**Alternate paths**
- At step 2: the Deal User uses Back from the Jurisdictional Profile to return to Terms. The system keeps the entered data.

**Error paths**
- At step 2: the Deal User selects a step beyond the Jurisdictional Profile, or a gated or unfinished step. The rail does not open it.
- At step 4: Continue gating of M1-F03 or M1-F09 is not met. The step does not advance.

```mermaid
flowchart LR
  A[Open deal] --> B[Rail and header shown] --> C[Select step or Back] --> D[Step opens with data kept]
  C --> E[Gated step not reachable]
```

#### UJ-45: Leave and resume a draft deal
scope: feature
feature: m1-f12-workflow-navigation-deal-header-draft-save-resume

**Actor:** Deal User · **Goal:** Resume a draft without re-entering terms.

1. The Deal User enters values and moves between fields and steps. The system saves the draft automatically.
2. The Deal User leaves the deal.
3. The Deal User opens the draft from the Deal Calendar.
4. The system opens the deal at the last step reached with every entered value present.

**Alternate paths**
- At step 1: the Deal User completes a step. The system also writes an audit record for the step completion.

**Error paths**
- At step 1: an auto-save fails. The user stays on the current step and a toaster shows the error message of the response.

```mermaid
flowchart LR
  A[Enter values] --> B[Auto-save draft] --> C[Leave] --> D[Open from Deal Calendar] --> E[Last step reached, values present]
  B --> F[Save fails: toaster, stay on step]
```

## 4. Functional requirements

#### FR-593: Workflow rail and step status
The Deal User can see all 13 steps in 3 phases (Deal Setup 1 to 5, Review and Authorization 6 to 9, Execution and Settlement 10 to 13) with step status such as Complete, and can return to a completed step (FR-056, M1-F12-SF01). Realizes UJ-44.

**Consequences (testable):**
- The rail lists 13 steps grouped in 3 phases.
- A completed step shows status Complete.
- Selecting a completed step opens it.
- Steps beyond the Jurisdictional Profile are shown and cannot be reached.
- A gated or unfinished step cannot be reached through the rail.

Rules: BR-275, BR-276, BR-277, VAL-63

#### FR-594: Back and Continue navigation
The Deal User can use Back and Continue to move between steps, and entered data is retained (FR-057, M1-F12-SF02). Realizes UJ-44.

**Consequences (testable):**
- Back opens the previous step with its entered data present.
- Continue opens the next step when the step allows it.
- Continue gating follows M1-F03 and M1-F09.

Rules: VAL-62

#### FR-595: Deal header
The Deal User can read a deal header with Issuer, Governing Law, Update, Deal ID, Tranche ID and deal Status on every step of an opened deal. All six values are read-only (FR-058, M1-F12-SF03). Realizes UJ-44.

**Consequences (testable):**
- Each step of an opened deal shows the six header values.
- The Deal User cannot edit any header value.

Rules: None

#### FR-596: Draft save and resume
The system saves a draft deal automatically as the Deal User moves between fields and steps. The server persists the draft. The Deal User can resume it from the Deal Calendar (FR-059, M1-F12-SF04). Realizes UJ-45.

**Consequences (testable):**
- Moving between fields or steps triggers a save of the draft by the server.
- Opening a draft from the Deal Calendar opens the last step reached.
- Every entered value is present on reopen.
- The Termsheet has no Save Draft action.
- When an auto-save fails the user stays on the current step and the error message of the response shows in a toaster.

Rules: BR-144, BR-151

#### FR-597: Read-only post-deployment fields
The Deal User can see contract address and DTI in the DLT section of the Termsheet. Both are read-only in M1 and empty until deployment (FR-060, M1-F12-SF05). Realizes UJ-44.

**Consequences (testable):**
- Contract address and DTI show in the DLT section of the Termsheet.
- Both are empty before deployment.
- An edit attempt does not change either field.

Rules: BR-276

#### FR-598: Deal audit
The system writes an audit record under the acting user when a deal is created and when a step is completed (FR-061, M1-F12-SF06). Realizes UJ-45.

**Consequences (testable):**
- Creating a deal commits an audit record under the acting user.
- Completing a step commits an audit record under the acting user.
- No screen shows the audit records in M1.
- The audit row is pending in the same commit as the state change (BR-155).

Rules: BR-144, BR-151, BR-155

## 5. Business rules this feature owns

- BR-275 Step order and numbering follow the 13-step UI deck. Obligations is Step 6 and Review is Step 7, as amended by the product owner (BR-038, D-004, D-040).
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-BR038
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- BR-276 Contract address and DTI are not editable in M1 (BR-039).
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-BR039
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- BR-277 Steps beyond the Jurisdictional Profile are shown in the rail and are not reachable in M1.
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-62 Step Continue gating follows the gating defined in M1-F03 and M1-F09.
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-validations
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- VAL-63 A gated or unfinished step cannot be reached through the rail.
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-158 When a deal is in progress and the user uses the rail or Back/Continue → the step changes, step status is shown and entered data is retained (M1-F12-AC01).
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-159 When any step of an opened deal shows → the deal header displays Issuer, Governing Law, Update, Deal ID, Tranche ID and deal Status, read-only (M1-F12-AC02).
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-160 When the user leaves a draft and reopens it from the Deal Calendar → it opens at the last step reached and the automatically saved data is present (M1-F12-AC03).
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-161 When the user moves between fields or steps of a draft → the server persists the draft without a Save Draft action.
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-162 When the user tries to edit contract address or DTI in the DLT section of the Termsheet, empty until deployment → they cannot be changed (M1-F12-AC04).
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-163 When a deal is created → an audit record exists under the acting user (M1-F12-AC05).
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-164 When a step is completed and the action commits → an audit record exists under the acting user (M1-F12-AC05).
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-11 Step status: not complete → Complete when the user completes the step.
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> NotComplete
  NotComplete --> Complete: step completed
```

## 9. Exceptions and error handling

- SC-165 When an auto-save fails → the user stays on the current step and the error message of the response shows in a toaster.
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

- SC-166 When the user selects a step beyond the Jurisdictional Profile, or a gated or unfinished step, in the rail → the step is not reached.
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded. The auto-save failure toaster is in SC-165.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F02 (open and create deal) and M1-F03 (Termsheet workspace and step gating).
- M3-F01 (Review step) depends on this feature.
- The POV has one authenticated user and no roles (D-003). Every write and audit entry records the acting user (BR-151).
- API and backend contract for deal persistence and audit is not specified in the PRD.
- Related open question: Q-42 (defined in prd/assumptions-log.md).

**Open questions**
- Q-86 [NEEDS HUMAN INPUT] Which values can deal Status take, and what moves it?
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-SF03
- Q-87 [NEEDS HUMAN INPUT] What does the header value 'Update' show?
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-SF03
- Q-88 [NEEDS HUMAN INPUT] Which step status values exist besides 'Complete'?
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-SF01
- Q-89 [NEEDS HUMAN INPUT] Which deal events are audited beyond create and step completion? The final workbook does not list them (D-007).
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-SF06
- Q-90 [NEEDS HUMAN INPUT] When exactly does auto-save fire (per field change, on blur, on a timer, on step change)? The PRD says 'as the user moves between fields and steps'.
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-SF04
- Q-93 [NEEDS HUMAN INPUT] Where do Deal ID and Tranche ID in the header come from, and is the Deal ID visible before the deal is saved? The PRD does not say.
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
  source: plan:02-master-prd/Master_PRD.md#M1-F12-SF03

**Decisions**
- Resolved Q-91: Step order follows the 13-step UI deck: Obligations is Step 6 and Review is Step 7 (PRD amendment by product owner, M3-F01, M3-F02, M3-F05; the M1-F12 spec still states the older order and is listed in PRD-AND-SPEC-UPDATES-NEEDED, Part A) (product owner, via spec-m1-f12-workflow-navigation-header-and-draft-resume).
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
- Resolved Q-92: A draft saves automatically as the user moves between fields and steps and reopens from the Deal Calendar at the last step reached (product owner, via spec-m1-f12-workflow-navigation-header-and-draft-resume).
  feature: m1-f12-workflow-navigation-deal-header-draft-save-resume

## Retired

None.
