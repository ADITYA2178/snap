---
type: Feature
title: "Jurisdictional profile questionnaire & DLT gating"
slug: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M1-F09
release: M1
origin: snapct-intake
owner: needs-confirmation
---

# Jurisdictional profile questionnaire & DLT gating

## 1. Purpose and scope

Step 2 of the deal flow. The Deal User answers the jurisdiction questions that drive the obligations of the deal. The feature blocks any deal that declines DLT tokenization. Depends on M1-F03 (termsheet values) and M1-F13 (obligations logic). Planner module: M1-MOD-03. Priority: Must.

**In scope**
- Read-only Governing law, Issuer and Update, carried from the termsheet.
- Radio "Tokenized / DLT Bond" (Yes/No) and the DLT popup.
- Dropdowns Token Representation Model, Register Type and Transferability Model.
- Continue, advance to Stakeholders, and Back to Terms.
- Obligations preview (Total obligations, Blocking obligations) shown on this step.
- Deal Calendar listing of the saved profile.

**Out of scope**
- Electronic Security and Investor Market options (removed, V2 Implemented).
- The Stakeholders step (M2).
- The transferability rule and the obligations preview logic (M1-F10, M1-F13).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Answer the radio and the three dropdowns, continue to Stakeholders, go back to Terms, view the saved record on the Deal Calendar. |
| German-law obligations logic (M1-F13, system) | Evaluates the profile answers and returns the preview counts. |

## 3. Feature journeys

#### UJ-89: Complete the jurisdictional profile
scope: feature
feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating

**Actor:** Deal User - **Goal:** Save a valid four-answer profile and move to Stakeholders.

1. The Deal User opens Step 2. The step shows the read-only values, the radio and three empty, disabled dropdowns.
2. The Deal User answers Yes on the radio. The three dropdowns become enabled.
3. The Deal User selects one option in each dropdown. Each selection closes its list and shows in the closed dropdown.
4. Continue becomes enabled. The Deal User selects Continue.
5. The system marks Jurisdictional Profile "Complete" and opens the Stakeholders step.

**Alternate paths**
- At step 5: the Deal User selects the step in the rail again -> every selection is shown and the preview still shows 2.
- At step 1: the Deal User selects Back to Terms -> Termsheet opens with the entered terms present.

**Error paths**
- At step 3: one dropdown stays unanswered -> Continue stays disabled and Stakeholders is unreachable.

```mermaid
flowchart LR
  A[Open Step 2] --> B[Answer Yes] --> C[Answer 3 dropdowns] --> D[Continue] --> E[Stakeholders]
  C -- one unanswered --> F[Continue disabled]
  A -- Back to Terms --> G[Termsheet]
```

#### UJ-90: Decline DLT tokenization
scope: feature
feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating

**Actor:** Deal User - **Goal:** Not applicable: the deal cannot continue as non-tokenized.

1. The Deal User answers No on the radio.
2. The system shows the DLT popup and disables the three dropdowns and Continue.
3. The Deal User acknowledges the popup with OK.
4. The system clears the popup, sets the radio to Yes and enables the three dropdowns.

**Alternate paths**
- At step 1: a completed profile is switched back to No -> the popup appears again and all controls are disabled again.

**Error paths**
- At step 2: the Deal User tries to open a disabled dropdown -> it does not open. Stakeholders stays unreachable.

```mermaid
flowchart LR
  A[Select No] --> B[Popup shown] --> C[OK] --> D[Radio Yes, dropdowns enabled]
  B -- no OK --> E[Controls and Continue disabled]
```

## 4. Functional requirements

#### FR-747: Initial state of the profile step
The Deal User sees Governing law, Issuer and Update read-only with values carried from the termsheet, the Tokenized / DLT Bond radio (Yes/No), exactly three dropdowns with no selection, the Obligations preview (Total obligations, Blocking obligations) and the note "This profile drives the obligations reviewed in Step 6." when the step loads. Realizes UJ-89. Source: FR-043 (M1-F09-SF01, M1-F09-AC01).

**Consequences (testable):**
- Governing law, Issuer and Update are read-only and show the termsheet values.
- The radio offers Yes and No.
- Exactly three dropdowns are shown and none has a value.
- All three dropdowns and Continue are disabled.
- The preview shows Total obligations and Blocking obligations.
- The note "This profile drives the obligations reviewed in Step 6." is shown.

Rules: BR-415

#### FR-748: Block a No answer to DLT tokenization
The Deal User who answers No on Tokenized / DLT Bond gets a popup and cannot continue. Realizes UJ-90. Source: FR-044 (M1-F09-SF02, M1-F09-AC02).

**Consequences (testable):**
- The popup text is the one in VAL-137.
- The three dropdowns and Continue are disabled.
- A disabled dropdown does not open.
- The Stakeholders step is unreachable.
- The popup blocks further interaction until OK.

Rules: BR-411, VAL-137, VAL-139

#### FR-749: Acknowledge the DLT popup and enable the dropdowns
The Deal User can acknowledge the popup with OK and continue answering. Realizes UJ-89 and UJ-90. Source: FR-045 (M1-F09-SF02, M1-F09-AC02).

**Consequences (testable):**
- After OK the popup is cleared and the radio is Yes.
- After OK the three dropdowns are enabled and each opens on click.
- Continue stays disabled until every jurisdiction control is answered.
- Switching a completed profile back to No raises the popup again and disables all controls again.

Rules: BR-411, BR-413, VAL-139

#### FR-750: Offer the retained dropdown options with descriptions
The Deal User can choose from the retained options of each dropdown. Realizes UJ-89. Source: FR-046 (M1-F09-SF03, M1-F09-AC03).

**Consequences (testable):**
- Token Representation Model offers exactly two options, Register Type exactly two, Transferability Model exactly two, as in VAL-138.
- No withdrawn option is offered. Register Type "Others" is not offered.
- Each option shows its description, is selectable, is shown in the closed dropdown once chosen and closes the list on selection.
- Central Registrar is offered as in the final workbook.

Rules: BR-412, BR-414, VAL-138

#### FR-751: Continue, advance and go back to Terms
The Deal User with a valid four-answer profile can continue to Stakeholders, and can always go back to Terms. Realizes UJ-89. Source: FR-047 (M1-F09-SF04, M1-F09-AC04).

**Consequences (testable):**
- Yes with Legally authoritative security, Crypto Securities Registrar and Whitelist Only enables Continue.
- Continue opens the Stakeholders step and marks Jurisdictional Profile "Complete".
- Selecting the step in the rail again shows every selection and the preview still shows 2.
- Back to Terms opens Termsheet with the previously entered terms present.

Rules: BR-413, BR-415

#### FR-752: Handle an unanswered dropdown
The Deal User with any one of the three dropdowns unanswered cannot continue. Realizes UJ-89. Source: FR-048 (M1-F09-SF05, M1-F09-AC05).

**Consequences (testable):**
- The preview stays unresolved for both metrics.
- Continue is disabled.
- Stakeholders is unreachable.

Rules: BR-413, BR-415

#### FR-753: Show the saved profile on the Deal Calendar
The issuer can see the saved profile record on the Deal Calendar listing. Realizes UJ-89. Source: FR-049 (M1-F09-SF06, M1-F09-AC06).

**Consequences (testable):**
- After the user creates a deal, completes the termsheet and saves the profile, the record is listed on the Deal Calendar for the issuer.
- The listing shows stage "Jurisdictional" and status "Draft", as written in the final workbook (D-007).

Rules: none

## 5. Business rules this feature owns

- BR-411 Tokenized / DLT Bond must be Yes. A No answer is blocked by the popup. (BR-029)
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-412 The options of each control are exactly the ones in VAL-138. Withdrawn options are not offered: Register Type "Others" was removed (V2 Implemented). (BR-030)
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-413 Continue is enabled only when Tokenized / DLT Bond is Yes, all three dropdowns are answered and the transferability answer is permitted (M1-F10 owns what is permitted). (BR-031)
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-414 Central Registrar stays as in the final workbook. CR-06 is not adopted (D-010). (BR-032)
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-137 The DLT popup text is exactly: "Bonds for this transaction will be minted on the blockchain. Therefore, DLT Tokenization is mandatory and cannot be set to No. Please select Yes to continue."
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-138 Each dropdown offers exactly the options and descriptions in the table under FR-750 below, with the descriptions asserted verbatim.
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-139 A disabled dropdown cannot be opened.
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

**Options and descriptions (reference for FR-750, VAL-138)**

| Dropdown | Option | Description |
|---|---|---|
| Token Representation Model | Legally authoritative security | Native bond token security |
| Token Representation Model | Digital representation | Representation token as a TradFI security |
| Register Type | Central Registrar | The security is recorded in a conventional central securities register model (non-crypto register path) |
| Register Type | Crypto Securities Registrar | The security is recorded in a crypto securities register model |
| Transferability Model | Unrestricted | No restrictions on transactions |
| Transferability Model | Whitelist Only | Only whitelist restriction based on pre-defined list |

## 7. Critical scenarios

- SC-372 When the step loads -> Governing law, Issuer and Update are read-only with carried values, three dropdowns have no value, and the dropdowns and Continue are disabled.
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-373 When the Deal User acknowledges the popup with OK -> the radio is Yes, the dropdowns are enabled and open on click, and Continue stays disabled until all controls are answered.
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-374 When the profile is Yes, Legally authoritative security, Crypto Securities Registrar and Whitelist Only -> Continue is enabled and advances to Stakeholders, and Jurisdictional Profile is marked "Complete".
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-375 When the Deal User selects the step in the rail again after completion -> every selection is shown and the preview still shows 2.
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-376 When the Deal User selects Back to Terms -> Termsheet opens with the previously entered terms present.
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-377 When the user creates a deal, completes the termsheet and saves the profile -> the issuer sees the record on the Deal Calendar listing with stage "Jurisdictional" and status "Draft".
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09-AC06
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-60 Tokenized / DLT Bond radio: No -> Yes when the Deal User acknowledges the popup with OK.
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-61 Jurisdictional Profile step: not complete -> Complete when a valid four-answer profile is continued.
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-62 Deal record on the Deal Calendar: termsheet stage -> stage "Jurisdictional", status "Draft" when the profile is saved.
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09-AC06
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> RadioUnanswered
  RadioUnanswered --> PopupShown: select No
  PopupShown --> RadioYes: OK
  RadioYes --> PopupShown: switch to No
  RadioYes --> StepComplete: valid four answers, Continue
```

## 9. Exceptions and error handling

- SC-378 When the Deal User answers No -> the DLT popup appears, the three dropdowns and Continue are disabled, disabled dropdowns do not open, the popup blocks further interaction and Stakeholders is unreachable.
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-379 When a completed profile is switched back to No -> the popup is raised again and every control is disabled again.
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-380 When any one of the three dropdowns is unanswered -> both preview metrics stay unresolved, Continue is disabled and Stakeholders is unreachable.
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

- BR-415 The profile is evaluated by the German-law obligations logic (M1-F13), which returns the Total obligations and Blocking obligations shown in the preview. The contract is not specified.
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded - not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F03 for the termsheet values and the step order, and on M1-F13 for the obligations evaluation.
- M1-F10 owns which transferability answers are permitted (BR-413).
- Single POV user, no roles (D-003).
- Acceptance AC-JUR-06 test TS-129 is linked to a different acceptance criterion than its test case. Recorded as written (D-007).
- "Step 6" in the note is Obligations in the 13-step order.
- Every AC (M1-F09-AC01 to AC06) is covered by a consequence in FR-747 to FR-753.

**Open questions**
- Q-158 [NEEDS HUMAN INPUT] The API and backend contract for evaluating and saving the profile is not specified. What is it?
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09
- Q-159 [NEEDS CONFIRMATION] BR-001 gives Stage values TERMS, OBLIGATIONS and SETTLEMENT and Status values DRAFT and SIGNED. FR-049 and M1-F09-AC06 expect stage "Jurisdictional" and status "Draft". Both are in the Master PRD. The page uses FR-049 (baselined as written, D-007). Confirm.
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09-AC06
- Q-160 [NEEDS HUMAN INPUT] The initial value of the Tokenized / DLT Bond radio is not stated. Is it unselected, or Yes, or No, when the step first loads?
  feature: m1-f09-jurisdictional-profile-questionnaire-dlt-gating
  source: plan:02-master-prd/Master_PRD.md#M1-F09-SF01

**Decisions**

None recorded.

## Retired

None.
