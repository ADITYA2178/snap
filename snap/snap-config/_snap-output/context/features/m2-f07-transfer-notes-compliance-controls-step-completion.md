---
type: Feature
title: "Transfer notes, compliance controls and step completion"
slug: m2-f07-transfer-notes-compliance-controls-step-completion
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M2-F07
release: M2
origin: snapct-intake
owner: needs-confirmation
---

# Transfer notes, compliance controls and step completion

## 1. Purpose and scope

The Deal User records an optional transfer note and sets three compliance enforcement switches as configuration, then completes the Transfer Controls step (M2-MOD-03). The step depends on M2-F06.

**In scope**
- Transfer Notes, maximum 128 characters (M2-F07-SF01).
- Three independent compliance controls, each Off by default (M2-F07-SF02).
- Step completion, persistence and read-only state after sign-off (M2-F07-SF03).

**Out of scope**
- On-chain enforcement of freeze, forced transfer and lock-up. They are stored as configuration only (D-026, D-028).
- KYC and AML controls (D-026).
- The sign-off transition itself, which belongs to a later step.
- Review step content.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Enters the note, sets the three controls, completes the step. Sees the step read-only after sign-off. |

## 3. Feature journeys

#### UJ-48: Complete the Transfer Controls step
scope: feature
feature: m2-f07-transfer-notes-compliance-controls-step-completion

**Actor:** Deal User · **Goal:** Record the transfer note and controls and complete the step.

1. The Deal User opens the Transfer Controls step. Lock-up Days shows 0 and is disabled.
2. The Deal User types an optional note. The counter shows the length as "n / 128".
3. The Deal User switches Wallet Registration Required, Freeze Wallet Capability and Forced Transfer Capability On or Off. Each starts Off.
4. The Deal User continues. The step is marked "Complete" and the workflow rail moves to the next step.

**Alternate paths**
- At step 2: the Deal User leaves the note empty → the step completes with no error.
- At step 4: the Deal User navigates away and returns or reloads → the note, the switch states and Lock-up Days 0 (disabled) are restored.

**Error paths**
- At step 2: the Deal User types or pastes past 128 characters → the text is capped at 128, the counter reads "128 / 128" and "Transfer notes cannot exceed 128 characters." is shown.
- At step 1: the deal is signed off → every field and control is read-only with "This step is locked after the deal is signed off."

```mermaid
flowchart LR
  A[Open step] --> B[Note and switches] --> C[Continue] --> D[Step Complete, next step]
  A -->|Deal signed off| E[Read-only with lock message]
```

## 4. Functional requirements

#### FR-605: Optional transfer note up to 128 characters
Deal User can leave Transfer Notes empty or enter 1, 127 or 128 characters. Realizes UJ-48. (FR-265, M2-F07-SF01, M2-F07-AC01)

**Consequences (testable):**
- 0, 1, 127 and 128 characters are accepted.
- The counter shows the length out of 128.
- No error is raised.

Rules: BR-286, VAL-68

#### FR-606: Cap note at 128 characters
Deal User cannot exceed 128 characters in Transfer Notes, typed or pasted. Realizes UJ-48. (FR-266, M2-F07-SF01, M2-F07-AC01)

**Consequences (testable):**
- A typed 129th character is not accepted.
- A pasted 500-character note is capped at 128.
- The counter shows "128 / 128".
- The message "Transfer notes cannot exceed 128 characters." is shown.

Rules: BR-286, BR-430, VAL-68

#### FR-607: Saved note redisplayed as plain text
Deal User sees a saved note redisplayed exactly as typed, as plain text. Realizes UJ-48. (FR-267, M2-F07-SF01, M2-F07-AC01)

**Consequences (testable):**
- After reload the note equals the saved text.
- Script-like text runs no script and shows no popup.

Rules: BR-286

#### FR-608: Three independent compliance controls
Deal User can switch Wallet Registration Required, Freeze Wallet Capability and Forced Transfer Capability On or Off. Realizes UJ-48. (FR-268, M2-F07-SF02, M2-F07-AC02)

**Consequences (testable):**
- Each control starts Off.
- Each control switches On and Off independently of the others.
- Each control shows the state selected.
- No validation error is raised.
- The values are stored as configuration only.

Rules: BR-165, BR-287

**Out of Scope:** On-chain enforcement of the controls.

#### FR-609: Complete the Transfer Controls step
Deal User can continue with an optional note, the controls and the locked Lock-up Days 0 to complete the step. Realizes UJ-48. (FR-269, M2-F07-SF03, M2-F07-AC03)

**Consequences (testable):**
- The step moves to the next step in the workflow rail.
- The step is marked "Complete".
- No validation error is raised.
- The step-completion audit record of M1-F12 is written.
- No other audit record is written when the transfer controls are saved.

Rules: BR-144, BR-288

#### FR-610: Captured values persist
Deal User sees captured values survive navigating away, returning and reloading. Realizes UJ-48. (FR-270, M2-F07-SF03, M2-F07-AC03)

**Consequences (testable):**
- The note and the three switch states are restored.
- Lock-up Days is still 0 and disabled.
- The counter is restored.

Rules: BR-286, BR-165

#### FR-611: Read-only after sign-off
Deal User sees the step read-only once the deal is signed off. Realizes UJ-48. (FR-271, M2-F07-SF03, M2-F07-AC03)

**Consequences (testable):**
- Every field and control is read-only.
- The message "This step is locked after the deal is signed off." is shown.

Rules: BR-153

## 5. Business rules this feature owns

- BR-286 Transfer Notes are limited to 128 characters, and are stored and displayed as plain text (BR-430, planner BR-117).
  feature: m2-f07-transfer-notes-compliance-controls-step-completion
  source: plan:02-master-prd/Master_PRD.md#M2-F07-BR117
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-287 The compliance controls are Wallet Registration Required, Freeze Wallet Capability and Forced Transfer Capability only. KYC Required and AML Required are not offered (BR-118).
  feature: m2-f07-transfer-notes-compliance-controls-step-completion
  source: plan:02-master-prd/Master_PRD.md#M2-F07-BR118
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-288 Saving the transfer controls writes no audit record. Completing the step writes the M1-F12 step-completion audit record only.
  feature: m2-f07-transfer-notes-compliance-controls-step-completion
  source: plan:02-master-prd/Master_PRD.md#M2-F07-sf03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-68 The server enforces the 128-character limit on Transfer Notes. The message is "Transfer notes cannot exceed 128 characters."
  feature: m2-f07-transfer-notes-compliance-controls-step-completion
  source: plan:02-master-prd/Master_PRD.md#M2-F07-sf01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-175 When 0, 1, 127 or 128 characters are entered → the counter shows the length out of 128 and no error is raised.
  feature: m2-f07-transfer-notes-compliance-controls-step-completion
  source: plan:02-master-prd/Master_PRD.md#M2-F07-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-176 When a 500-character note is pasted → it is capped at 128, the counter reads '128 / 128' and the 128-character message is shown.
  feature: m2-f07-transfer-notes-compliance-controls-step-completion
  source: plan:02-master-prd/Master_PRD.md#M2-F07-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-177 When script-like text is saved and the page is reloaded → it is redisplayed as plain text with no script run and no popup.
  feature: m2-f07-transfer-notes-compliance-controls-step-completion
  source: plan:02-master-prd/Master_PRD.md#M2-F07-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-178 When the Deal User opens the controls for the first time → all three switches are Off, and each switches On and Off independently.
  feature: m2-f07-transfer-notes-compliance-controls-step-completion
  source: plan:02-master-prd/Master_PRD.md#M2-F07-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-179 When the Deal User continues with an optional note, the controls and Lock-up Days 0 → the step completes, is marked 'Complete' and moves to the next step in the workflow rail.
  feature: m2-f07-transfer-notes-compliance-controls-step-completion
  source: plan:02-master-prd/Master_PRD.md#M2-F07-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-180 When the Deal User navigates away, returns and reloads → the values are restored, Lock-up is still 0 and disabled, and the counter is restored.
  feature: m2-f07-transfer-notes-compliance-controls-step-completion
  source: plan:02-master-prd/Master_PRD.md#M2-F07-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-14 Compliance control: Off → On when the Deal User switches it on (and back to Off when switched off).
  feature: m2-f07-transfer-notes-compliance-controls-step-completion
  source: plan:02-master-prd/Master_PRD.md#M2-F07-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-15 Transfer Controls step: not Complete → Complete when the Deal User continues.
  feature: m2-f07-transfer-notes-compliance-controls-step-completion
  source: plan:02-master-prd/Master_PRD.md#M2-F07-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-16 Transfer Controls step: editable → read-only when the deal is signed off.
  feature: m2-f07-transfer-notes-compliance-controls-step-completion
  source: plan:02-master-prd/Master_PRD.md#M2-F07-BR119
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> Editable
  Editable --> Complete: continue
  Complete --> ReadOnly: deal signed off
  Editable --> ReadOnly: deal signed off
```

## 9. Exceptions and error handling

- SC-181 When a request carries a note over 128 characters → the server enforces the 128-character limit.
  feature: m2-f07-transfer-notes-compliance-controls-step-completion
  source: plan:02-master-prd/Master_PRD.md#M2-F07-security--permissions
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- The step depends on M2-F06 (Transfer Controls header, fixed Lock-up Days 0).
- The step-completion audit record is defined by M1-F12.
- Later features M2-F08, M2-F11 and M2-F12 depend on this one.
- Controls are configuration only (BR-165).

**Open questions**
- Q-100 [NEEDS HUMAN INPUT] What does the server return when a request carries a note over 128 characters? The FSD says only "server-side length enforcement".
  feature: m2-f07-transfer-notes-compliance-controls-step-completion

**Decisions**

- Resolved Q-99: The Review step displays the captured transfer notes and compliance controls; this is verified as a scenario once the later Review and sign-off specs exist (product owner, via spec-m2-f07-transfer-notes-compliance-controls-and-step-completion).
  feature: m2-f07-transfer-notes-compliance-controls-step-completion
