---
type: Feature
title: "Uniqueness, wallet counter & step progression"
slug: m2-f05-uniqueness-wallet-counter-step-progression
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M2-F05
release: M2
origin: snapct-intake
owner: needs-confirmation
---

# Uniqueness, wallet counter & step progression

## 1. Purpose and scope

The Stakeholders step holds seven roles. This feature makes the seven parties distinct, with distinct wallets. The step completes only when the whole set is valid. It serves the Deal User. Depends on M2-F03 (role cards, derived registrar) and M2-F04 (field format rules).

**In scope**
- Name, LEI and Wallet uniqueness across the seven roles (M2-F05-SF01).
- The wallets-captured counter (M2-F05-SF02).
- Continue gating with a blocking reason (M2-F05-SF03).
- Step completion, hand-off to Transfer Controls and value retention on return (M2-F05-SF04).

**Out of scope**
- Field format rules (M2-F04).
- Copy from previous draft: no workbook acceptance criterion, not baselined in M2 (D-025).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Enters and corrects Name, LEI and Wallet for the seven roles. Sees the counter and the blocking reason. Continues to Transfer Controls when the set is valid. |

The POV has one authenticated user and no roles (BR-150).

## 3. Feature journeys

#### UJ-17: Complete the Stakeholders step
scope: feature
feature: m2-f05-uniqueness-wallet-counter-step-progression

**Actor:** Deal User · **Goal:** Enter seven distinct stakeholders and continue to Transfer Controls.

1. The Deal User enters Name, LEI and Wallet on each of the seven role cards.
2. The system shows "Wallets captured: n / 7" and flags no uniqueness error.
3. With all seven complete, valid and unique, Continue is enabled.
4. The Deal User selects Continue.
5. The system advances to Transfer Controls and marks the Stakeholders step "Complete".

**Alternate paths**
- At step 5: the registrar type differs → the same result for either registrar type.
- At step 5: the Deal User reselects Stakeholders in the workflow rail → every captured value is shown again, including the derived registrar card.

**Error paths**
- At step 3: any role is missing a value, breaks a format rule or duplicates another role → Continue stays disabled and the blocking reason is shown.

```mermaid
flowchart LR
  A[Enter 7 triples] --> B{All complete, valid, unique?}
  B -- yes --> C[Continue enabled] --> D[Transfer Controls, step Complete]
  B -- no --> E[Continue disabled + blocking reason]
```

#### UJ-18: Fix a duplicate value
scope: feature
feature: m2-f05-uniqueness-wallet-counter-step-progression

**Actor:** Deal User · **Goal:** Resolve a duplicate Name, LEI or Wallet.

1. The Deal User types a Name, LEI or Wallet that another role already holds.
2. The system marks the edited card invalid with the uniqueness message. The original card stays untouched and error-free.
3. The Deal User changes the value.
4. The system clears the error and keeps the new value.

**Alternate paths**
- At step 3: the value is a wallet → the counter increments once the wallet is unique and format-valid.

**Error paths**
- At step 1: the wallet is malformed → the EVM format error shows, not the uniqueness error.
- At step 2: a save reaches the server with a duplicate → the server rejects it with the same message and stores nothing.

```mermaid
flowchart LR
  A[Duplicate typed] --> B[Edited card invalid] --> C[Value changed] --> D[Error cleared]
```

## 4. Functional requirements

#### FR-493: Name uniqueness across seven roles
The Deal User can enter a Stakeholder Name only if no other role holds it, ignoring case and surrounding whitespace. Realizes UJ-18. Covers M2-F05-SF01, planner FR-251, M2-F05-AC01.

**Consequences (testable):**
- A duplicate Name marks the edited card invalid with "Stakeholder name must be unique across all stakeholders."
- The original card stays untouched and error-free.
- Continue is disabled.
- Names that differ only by inner spaces are different names.
- Correcting the Name clears the error and keeps the value.
- Distinct names on all seven roles are accepted.

Rules: BR-204, VAL-16, BR-209

#### FR-494: LEI uniqueness across seven roles
The Deal User can enter a Stakeholder LEI only if no other role holds it, including the derived registrar card, ignoring case. Realizes UJ-18. Covers M2-F05-SF01, planner FR-252, M2-F05-AC02.

**Consequences (testable):**
- A duplicate LEI shows "Stakeholder LEI must be unique across all stakeholders."
- The original card stays untouched.
- Continue is disabled.
- Correcting the LEI clears the error.
- Distinct format-valid LEIs are accepted.

Rules: BR-205, VAL-17, BR-209

#### FR-495: Wallet uniqueness across seven roles
The Deal User can enter a Wallet Address only if no other role holds it, ignoring case after whitespace is stripped. Realizes UJ-18. Covers M2-F05-SF01, planner FR-253, M2-F05-AC03.

**Consequences (testable):**
- A duplicate wallet shows "Wallet address must be unique across all stakeholders."
- The counter does not increment.
- Continue is disabled.

Rules: BR-206, VAL-18, BR-209

#### FR-496: Format error before uniqueness error
The system shows the EVM format error, not the uniqueness error, for a malformed wallet. It clears a duplicate's error when the value is corrected. Realizes UJ-18. Covers M2-F05-SF01, planner FR-254, M2-F05-AC03.

**Consequences (testable):**
- A malformed wallet shows the EVM format error only.
- Correcting a duplicate clears its error and keeps the value.
- Correcting a duplicate wallet increments the counter.
- A distinct valid address on every role reads "Wallets captured: 7 / 7".

Rules: BR-206, VAL-21

#### FR-497: Wallets-captured counter
The system counts only unique, format-valid wallets out of seven. Realizes UJ-17. Covers M2-F05-SF02, planner FR-255, M2-F05-AC04.

**Consequences (testable):**
- A malformed address is not counted and raises its own error.
- An already-used address is not counted and raises its own error.

Rules: BR-208, VAL-21

#### FR-498: Counter changes on correction and clearing
The system increments the counter when a malformed wallet is corrected. It decrements the counter when a captured address is cleared. Realizes UJ-18. Covers M2-F05-SF02, planner FR-256, M2-F05-AC04.

**Consequences (testable):**
- Correcting a malformed wallet increments the counter.
- Clearing a captured address decrements the counter.
- Clearing a captured address shows "Wallet address is required for DLT issuances."
- Seven distinct valid addresses read "Wallets captured: 7 / 7".

Rules: BR-208, VAL-19, VAL-21

#### FR-499: Continue gating and blocking reason
The system keeps Continue disabled and shows the blocking reason while any role is missing, malformed or duplicated. Realizes UJ-17. Covers M2-F05-SF03, planner FR-257, M2-F05-AC05.

**Consequences (testable):**
- Continue is disabled when any role lacks Name, LEI or Wallet.
- Continue is disabled when any LEI or wallet breaks its format rule.
- Continue is disabled when any role duplicates another role's name, LEI or wallet.
- The step is not marked Complete.
- "Complete name, valid LEI and valid wallet for all 7 stakeholder roles" is displayed beside Continue.

Rules: BR-207, VAL-20

#### FR-500: Step completion and hand-off
The Deal User can continue when the set of seven is complete, valid and unique. Realizes UJ-17. Covers M2-F05-SF04, planner FR-258, M2-F05-AC06.

**Consequences (testable):**
- Continue is enabled.
- The app advances to Transfer Controls.
- The Stakeholders step shows "Complete".
- The result is the same for either registrar type.

Rules: BR-207

#### FR-501: Value retention and re-validation on return
The system redisplays captured values when the Deal User reselects Stakeholders. It re-validates when a Complete step is edited. Realizes UJ-17. Covers M2-F05-SF04, planner FR-259, M2-F05-AC06.

**Consequences (testable):**
- Reselecting Stakeholders in the workflow rail shows every captured value, including the derived registrar card.
- The counter reads "Wallets captured: 7 / 7".
- No uniqueness error shows and Continue is enabled.
- Editing a Complete step into an invalid or duplicate value takes it back to incomplete with Continue disabled.

Rules: BR-207, VAL-21

## 5. Business rules this feature owns

- BR-204 Name uniqueness ignores case and surrounding whitespace only, across all seven roles. Spaces inside a name make names different (planner BR-111).
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-205 LEI uniqueness is case-insensitive across all seven roles, including the derived registrar (planner BR-112).
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-206 Wallet uniqueness is case-insensitive after whitespace stripping. A duplicate error applies only to a format-valid wallet (planner BR-113).
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-207 The Stakeholders step is Complete only when all seven roles are complete, valid and unique (planner BR-114).
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-208 The wallets-captured counter counts only unique, format-valid wallets, out of seven.
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-209 Uniqueness is enforced on the server across all seven roles. A save with a duplicate is rejected with the same message and nothing is stored. The acting user is recorded on write.
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05 (Security & permissions)
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-16 A duplicate Name shows 'Stakeholder name must be unique across all stakeholders.'
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-17 A duplicate LEI shows 'Stakeholder LEI must be unique across all stakeholders.'
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-18 A duplicate Wallet shows 'Wallet address must be unique across all stakeholders.'
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-19 A cleared captured wallet shows 'Wallet address is required for DLT issuances.'
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-20 The blocking reason is 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles'.
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-21 The counter text is 'Wallets captured: n / 7', where n is the number of unique, format-valid wallets.
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-46 When a Name duplicates another role's Name (ignoring case and surrounding whitespace) → the edited card is marked invalid, the original card is untouched and error-free, and Continue is disabled.
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-47 When a duplicate Name is corrected → the error clears and the value is retained. Distinct names on all seven roles are accepted.
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-48 When an LEI duplicates another role's LEI, including the derived registrar card (case-insensitive) → the uniqueness message shows, the original is untouched and Continue is disabled.
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-49 When a duplicate LEI is corrected → the error clears. Distinct format-valid LEIs are accepted.
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-50 When a wallet duplicates another role's wallet (case-insensitive, after whitespace is stripped) → the uniqueness message shows, the counter does not increment and Continue is disabled.
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-51 When a wallet is malformed → the EVM format error shows, not the uniqueness error, and the wallet is not counted.
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-52 When a duplicate or malformed wallet is corrected → the error clears and the counter increments. Distinct valid addresses on all seven roles read 'Wallets captured: 7 / 7'.
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-53 When a captured wallet is cleared → the counter decrements and 'Wallet address is required for DLT issuances.' shows.
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-54 When any role is missing Name, LEI or Wallet, breaks the LEI or EVM format rule, or duplicates another role → Continue stays disabled, the step is not Complete and the blocking reason shows.
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-4 Stakeholders step: Incomplete → Complete when all seven roles are complete, valid and unique and the user continues to Transfer Controls.
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-AC06
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-5 Stakeholders step: Complete → Incomplete when a value is edited into an invalid or duplicate value; Continue is disabled.
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05-AC06
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> Incomplete
  Incomplete --> Complete: seven valid unique roles, Continue
  Complete --> Incomplete: edit to invalid or duplicate value
```

## 9. Exceptions and error handling

- SC-55 When a save contains a duplicate Name, LEI or Wallet → the server rejects it with the same uniqueness message and stores nothing.
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05 (Security & permissions)
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-56 When a save fails for any other reason → the response's error message shows in a toaster.
  feature: m2-f05-uniqueness-wallet-counter-step-progression
  source: plan:02-master-prd/Master_PRD.md#M2-F05 (Security & permissions)
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M2-F03 (role cards, derived registrar) and M2-F04 (field format rules). M2-F06 and M2-F11 depend on this feature.
- Rules shared with all features: BR-151 (acting user recorded), BR-160 (validation on the server), BR-166 (LEI and wallet formats).
- Source: Master PRD section M2-F05; workbook ACs STK-07..STK-12 (TS-054..TS-070).

**Open questions**
- None.

**Decisions**
- Resolved Q-62: Name uniqueness ignores case and surrounding whitespace only, and spaces inside a name make names different (product owner, via spec-m2-f05-uniqueness-wallet-counter-and-step-progression).
  feature: m2-f05-uniqueness-wallet-counter-step-progression

## Retired

None.
