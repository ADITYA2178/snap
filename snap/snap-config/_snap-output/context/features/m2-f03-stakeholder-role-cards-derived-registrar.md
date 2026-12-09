---
type: Feature
title: "Stakeholder role cards and derived registrar"
slug: m2-f03-stakeholder-role-cards-derived-registrar
status: proposed
source_commit: none
timestamp: 2026-12-09
owner: needs-confirmation
ref: M2-F03
release: M2
origin: snapct-intake
---

# Stakeholder role cards and derived registrar

## 1. Purpose and scope

The Stakeholders step shows every deal stakeholder role that needs an on-chain wallet. The Issuer is prefilled from the Termsheet. The registrar card follows the Register Type in the Jurisdictional Profile. The Deal User sees the roles and what to capture. Module: M2-MOD-02 Stakeholders. Priority: Must. Planner features: M2-F03 (FR-233 to FR-240, BR-106 to BR-108).

**In scope**
- Deal header and Issuer card auto-fetch (M2-F03-SF01).
- EVM wallet banner, wallet counter and seven role cards with reason text (M2-F03-SF02).
- Derived registrar card, and its replacement when Register Type changes (M2-F03-SF03).

**Out of scope**
- Field validation: M2-F04.
- Uniqueness and step progression: M2-F05.
- The Register Type options: defined in the Jurisdictional Profile (M1).
- Hiding any card by bond type. The Euroclear and Common Safekeeper removal request is treated as reflected in the workbook (D-033). All seven cards always show.
- Removing Central Registrar: the V4 request is not adopted (D-010).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Reads the deal header and role cards, sees the reason each role is required, and sees the wallet counter. Enters stakeholder data in the cards (field rules: M2-F04). |
| The system | Fetches Issuer name, LEI and governing law from the Termsheet. Derives the registrar card from Register Type. Updates the counter and the Continue state. |

The POV has one authenticated user and no roles (BR-150).

## 3. Feature journeys

#### UJ-26: Review the Stakeholders step
scope: feature
feature: m2-f03-stakeholder-role-cards-derived-registrar

**Actor:** Deal User · **Goal:** See the header, the prefilled Issuer and all seven role cards, so the Deal User knows what to capture.

1. The Deal User reaches the Stakeholders step.
2. The deal header shows the issuer, governing law and today's date (YYYY-MM-DD) against Updated.
3. The Issuer card shows Stakeholder Name and LEI from the Termsheet, both disabled.
4. The banner and the counter 'Wallets captured: 0 / 7' are shown.
5. Seven cards are shown. Each has a reason text and a 'Wallet mode: EVM' tag. Name, LEI and Wallet Address carry an asterisk.
6. Continue is disabled.

**Alternate paths**
- At step 1: the deal is reopened from Deal Calendar → the Issuer name and LEI are still present and disabled.

**Error paths**
- At step 6: a registrar card is incomplete → Continue stays disabled and the blocking reason is shown (see UJ-27).

```mermaid
flowchart LR
  A[Open Stakeholders step] --> B[Header and Issuer card from Termsheet] --> C[Banner, counter 0 / 7, seven cards] --> D[Continue disabled]
```

#### UJ-27: Change Register Type and see the registrar card
scope: feature
feature: m2-f03-stakeholder-role-cards-derived-registrar

**Actor:** Deal User · **Goal:** Make the seventh card match the Register Type in the Jurisdictional Profile.

1. The Register Type is set in the Jurisdictional Requirements Profile.
2. The Stakeholders step shows it as the seventh card: Central Registrar or Crypto Securities Registrar, never both.
3. The Deal User changes the Register Type.
4. The card is replaced by the other registrar as an empty card. The count stays seven.
5. While the card is incomplete, the counter reads 'Wallets captured: 6 / 7', Continue is disabled and the blocking reason is shown.

**Alternate paths**
- At step 3: Register Type is not changed → the existing registrar card stays.

**Error paths**
- At step 5: the derived registrar card is incomplete → Continue is disabled and 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed.

```mermaid
flowchart LR
  A[Register Type set] --> B[Seventh card derived] --> C[Register Type changed] --> D[Other registrar card, empty, count 7] --> E[Counter 6 / 7, Continue disabled]
```

## 4. Functional requirements

#### FR-531: Deal header from Termsheet
The Deal User sees the deal header with the issuer, governing law and today's date (YYYY-MM-DD) against Updated, as recorded on the Termsheet, when reaching the Stakeholders step. Realizes UJ-26. Planner: FR-233, M2-F03-SF01, M2-F03-AC01.

**Consequences (testable):**
- The header shows the issuer name recorded on the Termsheet.
- The header shows the governing law recorded on the Termsheet.
- The Updated field shows today's date in YYYY-MM-DD.

Rules: none

#### FR-532: Issuer card auto-fetched and disabled
The Deal User sees an Issuer card whose Stakeholder Name and LEI are fetched from the Termsheet and disabled. Realizes UJ-26. Planner: FR-234, M2-F03-SF01, M2-F03-AC01, M2-F03-US01.

**Consequences (testable):**
- Stakeholder Name and LEI hold the Termsheet issuer name and LEI.
- Both fields are disabled and show no validation error.
- Both stay present and disabled when the deal is reopened from Deal Calendar.

Rules: BR-234

#### FR-533: Wallet mode banner and counter
The Deal User sees the EVM wallet banner and the wallet counter on first load of the Stakeholders step. Realizes UJ-26. Planner: FR-235, M2-F03-SF02, M2-F03-AC02.

**Consequences (testable):**
- The banner reads 'Wallet mode: EVM. Expected format: 0x + 40 hexadecimal characters.'
- The counter reads 'Wallets captured: 0 / 7'.

Rules: none

#### FR-534: Seven role cards with reason and tag
The Deal User sees exactly seven cards, each with the reason the role is required and a 'Wallet mode: EVM' tag. Realizes UJ-26. Planner: FR-236, M2-F03-SF02, M2-F03-AC02, M2-F03-US02.

**Consequences (testable):**
- Seven cards are shown: six fixed roles and the registrar derived from Register Type.
- Each card states the reason the role is required. The wording is set during the build and is not asserted.
- Each card carries a 'Wallet mode: EVM' tag.
- All seven cards show whatever the bond type.

Rules: BR-233

#### FR-535: Mandatory fields and Continue state on first load
The Deal User sees Stakeholder Name, Stakeholder LEI and Wallet Address marked mandatory on every card, with Continue disabled on first load. Realizes UJ-26. Planner: FR-237, M2-F03-SF02, M2-F03-AC02.

**Consequences (testable):**
- Each of the three fields carries an asterisk on every card.
- All fields are empty except the Issuer card.
- Continue is disabled.

Rules: VAL-34

#### FR-536: Derived registrar card
The Deal User sees the Register Type from the Jurisdictional Requirements Profile as the seventh card, with Name, LEI and Wallet Address. Realizes UJ-27. Planner: FR-238, M2-F03-SF03, M2-F03-AC03, M2-F03-US03.

**Consequences (testable):**
- The seventh card is Central Registrar or Crypto Securities Registrar, matching the Register Type.
- Never both registrar cards show.
- The card has Name, LEI and Wallet Address fields.

Rules: BR-233, BR-235

#### FR-537: Registrar card replaced on Register Type change
The Deal User sees the registrar card replaced by the other registrar when the Register Type changes. Realizes UJ-27. Planner: FR-239, M2-F03-SF03, M2-F03-AC03.

**Consequences (testable):**
- The new card is the other registrar, and it is empty.
- The card count stays seven.

Rules: BR-235

#### FR-538: Derived registrar card is mandatory
The Deal User cannot continue while the derived registrar card is incomplete. Realizes UJ-27. Planner: FR-240, M2-F03-SF03, M2-F03-AC03.

**Consequences (testable):**
- The counter reads 'Wallets captured: 6 / 7' while the card is incomplete.
- Continue is disabled.
- The blocking reason 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed.

Rules: VAL-35

## 5. Business rules this feature owns

- BR-233 The stakeholder set is always seven roles: six fixed roles and one derived registrar. The roles are Issuer; Lead Manager / Joint Bookrunner; Bill & Deliver Agent; Listing Agent; Common Safekeeper; Tokenisation Registrar (the derived registrar card); Platform Operator (D-032, planner BR-106). The conditional qualifiers (listed bonds, NGN only, DLT issuances) do not hide a card.
  feature: m2-f03-stakeholder-role-cards-derived-registrar
  source: plan:02-master-prd/Master_PRD.md#M2-F03-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-234 The Issuer card values come from the Termsheet and are not editable on this step (planner BR-107).
  feature: m2-f03-stakeholder-role-cards-derived-registrar
  source: plan:02-master-prd/Master_PRD.md#M2-F03-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-235 Exactly one registrar card is shown. Register Type options are owned by the Jurisdictional Profile (M1). Central Registrar is retained as in the final workbooks (D-010, planner BR-108).
  feature: m2-f03-stakeholder-role-cards-derived-registrar
  source: plan:02-master-prd/Master_PRD.md#M2-F03-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-34 Stakeholder Name, Stakeholder LEI and Wallet Address are mandatory on every card, marked with an asterisk.
  feature: m2-f03-stakeholder-role-cards-derived-registrar
  source: plan:02-master-prd/Master_PRD.md#M2-F03-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-35 While the derived registrar card is incomplete, Continue is disabled and the reason 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed. Field-level validation is owned by M2-F04.
  feature: m2-f03-stakeholder-role-cards-derived-registrar
  source: plan:02-master-prd/Master_PRD.md#M2-F03-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-90 When the Termsheet has issuer name, issuer LEI and governing law and the user reaches the Stakeholders step → the deal header shows that issuer, governing law and today's date (YYYY-MM-DD) against Updated.
  feature: m2-f03-stakeholder-role-cards-derived-registrar
  source: plan:02-master-prd/Master_PRD.md#M2-F03-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-91 When the deal is reopened from Deal Calendar → the Issuer name and LEI are present and disabled.
  feature: m2-f03-stakeholder-role-cards-derived-registrar
  source: plan:02-master-prd/Master_PRD.md#M2-F03-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-97 When the Issuer card is shown → Stakeholder Name and LEI are disabled and show no validation error.
  feature: m2-f03-stakeholder-role-cards-derived-registrar
  source: plan:02-master-prd/Master_PRD.md#M2-F03-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-92 When the Stakeholders step loads → the banner reads 'Wallet mode: EVM. Expected format: 0x + 40 hexadecimal characters.', the counter reads 'Wallets captured: 0 / 7', all fields except the Issuer card are empty and Continue is disabled.
  feature: m2-f03-stakeholder-role-cards-derived-registrar
  source: plan:02-master-prd/Master_PRD.md#M2-F03-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-98 When the Stakeholders step is shown for any bond type → all seven cards show, each with its reason text and a 'Wallet mode: EVM' tag.
  feature: m2-f03-stakeholder-role-cards-derived-registrar
  source: plan:02-master-prd/Master_PRD.md#M2-F03-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-93 When the Register Type is Central Registrar → the seventh card is Central Registrar and the Crypto Securities Registrar card does not show.
  feature: m2-f03-stakeholder-role-cards-derived-registrar
  source: plan:02-master-prd/Master_PRD.md#M2-F03-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-94 When the Register Type is Crypto Securities Registrar → the seventh card is Crypto Securities Registrar and the Central Registrar card does not show.
  feature: m2-f03-stakeholder-role-cards-derived-registrar
  source: plan:02-master-prd/Master_PRD.md#M2-F03-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-95 When the Register Type changes → the registrar card is replaced by the other registrar as an empty card and the count stays seven.
  feature: m2-f03-stakeholder-role-cards-derived-registrar
  source: plan:02-master-prd/Master_PRD.md#M2-F03-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

None recorded. The step has a counter value and a Continue state, but the plan defines no status values or transitions for this feature.

## 9. Exceptions and error handling

- SC-96 When the derived registrar card is incomplete → the counter reads 'Wallets captured: 6 / 7', Continue is disabled and the blocking reason 'Complete name, valid LEI and valid wallet for all 7 stakeholder roles' is displayed.
  feature: m2-f03-stakeholder-role-cards-derived-registrar
  source: plan:02-master-prd/Master_PRD.md#M2-F03-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded. The Termsheet is read inside the product, as the source of the Issuer values (BR-234).

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F09 (Register Type in the Jurisdictional Profile), M1-F03 (Termsheet values) and M2-F01 (authenticated session).
- The 6 / 7 counter assumes the other six roles are complete (TS-043).
- The workbook test scenario TS-040 has 8 examples although there are seven roles. This is recorded as written (D-007).
- Wallet addresses are public identifiers. Data is synthetic only (S-01). One POV user (BR-100).
- Applies D-006, D-007, D-014 (baselined workbook), D-032 (role names) and D-033 (seven cards stand).

**Open questions**
- Related open question: Q-18 (defined in prd/assumptions-log.md).

**Decisions**
- Resolved Q-67: All seven role cards always show whatever the bond type, and the listed-bonds, NGN-only and DLT qualifiers do not hide a card (product owner, via spec-m2-f03-stakeholder-role-cards-and-derived-registrar).
  feature: m2-f03-stakeholder-role-cards-derived-registrar
