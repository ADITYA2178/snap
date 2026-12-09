---
type: Feature
title: "Review step"
slug: m3-f01-review-step
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M3-F01
release: M3
origin: snapct-intake
owner: needs-confirmation
---

# Review step

## 1. Purpose and scope

The Review step lets the Deal User check every captured input in one place. It is Step 7 of 13. It comes after Obligations (Step 6) and before the deal is signed (Step 9). Source: plan:02-master-prd/Master_PRD.md#M3-F01.

**In scope**
- A read-only consolidated view of Termsheet ('Final Review of Terms'), Stakeholders with wallets ('Review of Stakeholders') and DLT fields ('DLT / Wallet Review').
- Five summary tiles.
- The Override Commentary Register.
- An 'Edit' link on each section.
- Back to Obligations and Continue to the Smart Contract Code Preview.

**Out of scope**
- Editing data in place.
- A Transfer Controls section and an Allocation section.
- The Smart Contract Address, Smart contract Public key and DTI fields (covered after code deployment).
- The Blocking checks, Warnings and Allocation Blocking Issue cards (replaced by the tiles, CR-R1).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Reads all captured inputs, reads the tiles and the register, opens a section's originating step with Edit, goes Back or Continues. |

## 3. Feature journeys

#### UJ-58: Review inputs and continue
scope: feature
feature: m3-f01-review-step

**Actor:** Deal User · **Goal:** Verify every captured input and move to the Smart Contract Code Preview.

1. The Deal User opens Review (Step 7) after Obligations.
2. The system shows the summary sections, the five tiles and the Override Commentary Register, all read-only.
3. The Deal User checks the values.
4. The Deal User selects Continue.
5. The system marks the Review step 'Complete' and opens the Smart Contract Code Preview.

**Alternate paths**
- At step 3: the Deal User selects Back → the system opens Obligations (Step 6).
- At step 2: the deal has no overrides → the register shows an empty state.

**Error paths**
- At step 1: the user is not authenticated → the system refuses access (deny-by-default).

```mermaid
flowchart LR
  A[Open Review] --> B[Check values] --> C{Choice}
  C -->|Continue| D[Step Complete, Code Preview]
  C -->|Back| E[Obligations]
  C -->|Edit| F[Originating step]
```

#### UJ-59: Correct an input found on Review
scope: feature
feature: m3-f01-review-step

**Actor:** Deal User · **Goal:** Change a wrong value in the step that owns it.

1. The Deal User sees a wrong value in a section.
2. The Deal User selects that section's 'Edit' link.
3. The system opens the originating step with its data intact.
4. The Deal User changes the value there and returns to Review.
5. The system shows the current stored values.

**Alternate paths**
- At step 5: tiles and sections show the new stored state, not a cached copy.

**Error paths**
- At step 2: the deal is signed off → the Edit links are disabled.

## 4. Functional requirements

#### FR-638: Consolidated read-only summary
The Deal User can see the stored Termsheet, Stakeholders (name, LEI, wallet address) and DLT values together, read-only. Realizes UJ-58. Planner refs: M3-F01-SF01, FR-400, FR-401 (withdrawn), M3-F01-AC01, M3-F01-AC02.

**Consequences (testable):**
- For a deal with steps 1 to 5 complete, every displayed value equals the stored input.
- The page has sections named 'Final Review of Terms', 'Review of Stakeholders' and 'DLT / Wallet Review'.
- No Transfer Controls section, no Allocation section, and no contract address, public key or DTI field is shown.
- No field on the page accepts input.

Rules: BR-310, BR-311, BR-312, BR-151, BR-152

**Out of Scope:** Editing in place.

#### FR-639: Override Commentary Register
The Deal User can see the Override Commentary Register. It lists each override recorded for the deal with the obligation, the commentary, who overrode it and when. Realizes UJ-58. Planner refs: M3-F01-SF01, FR-402.

**Consequences (testable):**
- Each recorded override appears once, with obligation, commentary, user and time.
- A deal with no overrides shows an empty state.

Rules: BR-310

#### FR-640: Section Edit navigation
The Deal User can select 'Edit' on a section to open the step that owns its data. Realizes UJ-59. Planner refs: M3-F01-SF02, FR-403, M3-F01-AC03.

**Consequences (testable):**
- Every section has one link, labelled 'Edit'. No other link label is used.
- The link opens the originating step with its stored data intact.
- After sign-off the Edit links are disabled.

Rules: BR-310, BR-313, BR-153

#### FR-641: Summary tiles
The Deal User can see five summary tiles that equal the stored deal state. Realizes UJ-58. Planner refs: M3-F01-SF03, FR-404, M3-F01-AC04.

**Consequences (testable):**
- 'Obligations open' counts obligations that are neither resolved nor overridden.
- 'Stakeholders complete' shows Yes when all seven cards are complete, otherwise No.
- 'DLT mode' shows the value from the Termsheet DLT section.
- 'Wallets captured' shows n / 7.
- 'Overrides logged' shows the count of overrides.
- The Blocking checks, Warnings and Allocation Blocking Issue cards are not shown.

Rules: BR-312, BR-314, BR-315, BR-316

#### FR-642: Step navigation
The Deal User can go Back to Obligations or Continue to the Smart Contract Code Preview. Realizes UJ-58. Planner refs: M3-F01-SF01 (scope text), FR-400.

**Consequences (testable):**
- Back opens Obligations (Step 6).
- Continue opens the Smart Contract Code Preview and sets the Review step to 'Complete'.

Rules: BR-162

## 5. Business rules this feature owns

- BR-310 Review never mutates data. Changes are made only in the originating step.
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#BR-200
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-311 Review shows no Transfer Controls section, no Allocation section, and no Smart Contract Address, Smart contract Public key or DTI field. The Transfer Controls display of AC-TRC-07 is withdrawn.
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#M3-F01-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-312 The summary and the tiles show the current stored values. If upstream data changes after Review, Review reflects the change.
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#m3-f01--review-step
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-313 When the deal is signed off, the Edit links are disabled (see M3-F04).
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#M3-F01-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-314 'Obligations open' is the count of obligations that are neither resolved nor overridden.
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#FR-404
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-315 'Stakeholders complete' is Yes only when all seven stakeholder cards are complete. 'Wallets captured' is shown as n / 7.
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#FR-404
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-316 The tiles are exactly 'Obligations open', 'Stakeholders complete', 'DLT mode', 'Wallets captured' and 'Overrides logged'. They replace the Blocking checks, Warnings and Allocation Blocking Issue cards (CR-R1).
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#FR-404
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

None recorded. The PRD says no validations are entered on this step.

## 7. Critical scenarios

- SC-224 When a deal with steps 1 to 5 complete opens Review → every displayed value equals the stored input for Final Review of Terms, Review of Stakeholders and DLT / Wallet Review.
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#M3-F01-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-225 When a deal has saved Transfer Controls and Allocation and Review opens → no Transfer Controls section and no Allocation section is shown.
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#M3-F01-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-226 When the user selects Edit on a section → the originating step opens with its data intact.
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#M3-F01-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-227 When obligations, stakeholders, wallets and overrides are recorded and Review opens → the five tiles equal the stored deal state.
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#M3-F01-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-228 When the deal has no overrides → the Override Commentary Register shows an empty state.
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#FR-402
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-229 When the user selects Back → Obligations opens. When the user selects Continue → the Smart Contract Code Preview opens and the Review step is marked 'Complete'.
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#m3-f01--review-step
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-27 Review step: not complete → Complete when the user selects Continue
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#m3-f01--review-step
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-28 Edit links: enabled → disabled when the deal is signed off
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#M3-F01-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> NotComplete
  NotComplete --> Complete: Continue
```

## 9. Exceptions and error handling

- SC-230 When upstream data changes after Review was opened → the summary and tiles show the current stored values.
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#m3-f01--review-step
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-231 When the deal is signed off → the Edit links are disabled.
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#M3-F01-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-232 When a request is not from an authenticated user → access is refused (deny-by-default, SCO-FR-19).
  feature: m3-f01-review-step
  source: plan:02-master-prd/Master_PRD.md#m3-f01--review-step
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded. Inputs are stored deal data. Outputs are the read-only summary and navigation events.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M2-F11 (cross-step journey integrity) and M1-F12 (workflow navigation, deal header, draft save/resume).
- M3-F04 (Issuance sign-off and terms lock) provides the sign-off that disables Edit.
- Module: M3-MOD-01 Review & Obligations. Priority Must. Type New.

**Open questions**
- Related open question: Q-42 (defined in prd/assumptions-log.md).

**Decisions**
- Resolved Q-112: The Jurisdictional values are shown inside the Final Review of Terms section with the Termsheet values, not as a separate section (product owner, via spec-m3-f01-review-step).
  feature: m3-f01-review-step
- Resolved Q-113: Obligations is Step 6 and Review is Step 7 of 13 (product owner, via spec-m3-f01-review-step).
  feature: m3-f01-review-step

## Retired

None.
