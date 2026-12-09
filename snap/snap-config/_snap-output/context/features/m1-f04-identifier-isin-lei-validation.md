---
type: Feature
title: "Identifier, ISIN & LEI validation"
slug: m1-f04-identifier-isin-lei-validation
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M1-F04
release: M1
origin: snapct-intake
owner: needs-confirmation
---

# Identifier, ISIN & LEI validation

## 1. Purpose and scope

This feature makes sure identifiers, the ISIN and the LEIs are well-formed before the deal moves on. It serves the Deal User on the Termsheet step (module M1-MOD-02). Priority is Must. It depends on M1-F03. Its results also appear in the BDT panel of M1-F08.

**In scope**
- Deal ID, Tranche ID and Correlation ID: system-generated, incrementing, read-only and unique (M1-F04-SF01).
- ISIN format check: 12 characters, 2 upper-case letters then 10 digits (M1-F04-SF02).
- Issuer LEI format check: 20 characters, 18 alphanumeric then 2 digits (M1-F04-SF03).
- Optional Bill & Deliver Agent LEI, checked only when supplied (M1-F04-SF04).
- Normalization of lower-case ISIN and Issuer LEI to upper case.
- Server-side validation of every rule above.

**Out of scope**
- LEI checksum (ISO 17442). It is not required (D-024).
- ISIN existence lookup.
- ISIN has no modulus-10 check digit: 2 upper-case letters then 10 digits (product owner).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Enter ISIN, Issuer LEI and optional Bill & Deliver Agent LEI. See immediate feedback on malformed values. Read the generated Deal ID, Tranche ID and Correlation ID. Press Continue when no blocking error remains. |
| The system | Generates the identifiers. Validates all values on the server. Normalizes lower-case values when Continue is pressed. |

The POV has one authenticated user and no roles (BR-150).

## 3. Feature journeys

#### UJ-53: Receive generated identifiers
scope: feature
feature: m1-f04-identifier-isin-lei-validation

**Actor:** Deal User · **Goal:** Start a draft that already carries valid, unique identifiers.

1. The Deal User creates a new draft.
2. The system generates Deal ID, Tranche ID and Correlation ID in an incrementing sequence.
3. The three identifiers are shown read-only.

**Alternate paths**
- At step 3: the Deal User tries to edit an identifier → the field is read-only and cannot be changed.

**Error paths**
- At step 2: a request through the API carries an id with a space, separator or symbol → the server rejects it.
- At step 2: a request through the API carries an id that already exists → the server rejects it.

```mermaid
flowchart LR
  A[New draft] --> B[System generates 3 ids] --> C[Ids shown read-only]
```

#### UJ-54: Enter ISIN and Issuer LEI
scope: feature
feature: m1-f04-identifier-isin-lei-validation

**Actor:** Deal User · **Goal:** Give a well-formed ISIN and Issuer LEI so the deal can continue.

1. The Deal User enters the ISIN and the Issuer LEI.
2. The system checks the format as the value is entered.
3. The system shows status 'Valid' and the note 'Valid ISIN format' for the ISIN, and the note 'LEI format appears valid' for the LEI.
4. The Deal User presses Continue.

**Alternate paths**
- At step 2: the value is valid except for lower-case letters → status 'Pending Normalisation' shows and Continue is not blocked. At step 4 the value is rewritten to upper case and the status becomes 'Normalized'.

**Error paths**
- At step 2: the ISIN is malformed → 'Invalid ISIN', field invalid, Continue disabled.
- At step 2: the Issuer LEI is malformed → 'Invalid LEI format', field invalid, Continue disabled.
- At step 2: a field is empty → 'Required field'.

```mermaid
flowchart LR
  A[Enter ISIN and LEI] --> B{Format ok?}
  B -- yes --> C[Valid note] --> D[Continue]
  B -- lower-case only --> E[Pending Normalisation] --> D --> F[Normalized]
  B -- no --> G[Error, Continue disabled]
```

#### UJ-55: Enter the optional Bill & Deliver Agent LEI
scope: feature
feature: m1-f04-identifier-isin-lei-validation

**Actor:** Deal User · **Goal:** Supply an agent LEI without being blocked when it is left out.

1. The Deal User leaves the Bill & Deliver Agent LEI empty, or enters a value.
2. The system checks the value only if one is supplied.
3. A valid value shows the note 'LEI format appears valid'.

**Alternate paths**
- At step 1: the field stays empty → no error, and Continue is enabled.

**Error paths**
- At step 2: the supplied value is invalid → 'Invalid LEI format', Blocking errors = 1, Continue disabled.
- At step 2: the Deal User clears the invalid value → the error is removed, Blocking errors returns to 0 and Continue is enabled.

```mermaid
flowchart LR
  A[Agent LEI] --> B{Supplied?}
  B -- no --> C[No error]
  B -- yes --> D{Valid?}
  D -- yes --> E[Valid note]
  D -- no --> F[Blocking errors = 1]
```

## 4. Functional requirements

#### FR-624: Generate read-only identifiers
The system generates Deal ID, Tranche ID and Correlation ID at draft creation in an incrementing sequence. They are read-only, not user-entered. The server accepts only unique ids. Realizes UJ-53. Planner ref: FR-022, M1-F04-SF01, M1-F04-AC01.

**Consequences (testable):**
- A new draft has a Deal ID, a Tranche ID and a Correlation ID, generated in an incrementing sequence.
- The Deal User cannot edit any of the three fields.
- An id that contains a space, separator or symbol and reaches the server through the API is rejected.
- An id that already exists is rejected.
- No identifier format-error text is shown to the Deal User, because identifiers are system-generated.

Rules: BR-300, BR-304, VAL-74

#### FR-625: Validate the ISIN
The Deal User gets immediate feedback on the ISIN. The ISIN must be exactly 12 characters: 2 upper-case letters then 10 digits, with no modulus-10 check-digit step. Realizes UJ-54. Planner ref: FR-023, M1-F04-SF02, M1-F04-AC02.

**Consequences (testable):**
- A conforming ISIN shows no error, status 'Valid' and the note 'Valid ISIN format'.
- A wrong length, a non-letter in the first two positions, a non-digit in the last ten, or a separator gives 'Invalid ISIN', the field is marked invalid and Continue is disabled.
- An otherwise valid lower-case ISIN shows status 'Pending Normalisation' and does not block Continue.
- When Continue is pressed, that ISIN is rewritten to upper case and its status becomes 'Normalized'.
- An empty ISIN shows 'Required field'.

Rules: BR-301, BR-302, BR-166, BR-160, VAL-75, VAL-77

#### FR-626: Validate the Issuer LEI
The Deal User gets immediate feedback on the Issuer LEI. It must be exactly 20 characters: 18 alphanumeric then 2 digits, with no spaces, hyphens or punctuation. Realizes UJ-54. Planner ref: FR-024, M1-F04-SF03, M1-F04-AC03.

**Consequences (testable):**
- A conforming Issuer LEI shows no error and the note 'LEI format appears valid'.
- A wrong length, non-numeric final two characters, hyphen, space or symbol gives 'Invalid LEI format', the field is marked invalid and Continue is disabled.
- An otherwise valid lower-case Issuer LEI shows status 'Pending Normalisation' and does not block Continue.
- When Continue is pressed, that LEI is rewritten to upper case and its status becomes 'Normalized'.
- An empty Issuer LEI shows 'Required field'.

Rules: BR-301, BR-302, BR-166, BR-160, VAL-76, VAL-77

**Out of Scope:** ISO 17442 checksum (D-024).

#### FR-627: Validate the optional Bill & Deliver Agent LEI
The Deal User may leave the Bill & Deliver Agent LEI empty. When a value is supplied it must satisfy the 20-character LEI rule. Realizes UJ-55. Planner ref: FR-025, M1-F04-SF04, M1-F04-AC04.

**Consequences (testable):**
- An empty agent LEI shows no error and Continue stays enabled.
- A valid supplied value shows the note 'LEI format appears valid'.
- An invalid supplied value shows 'Invalid LEI format', sets Blocking errors to 1 and disables Continue.
- Clearing the value removes the error, returns Blocking errors to 0 and enables Continue.

Rules: BR-303, VAL-76, VAL-77, BR-160

## 5. Business rules this feature owns

- BR-300 Deal ID, Tranche ID and Correlation ID are system-generated in an incrementing sequence at draft creation, are read-only, and must be unique.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F04-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-301 A lower-case ISIN or Issuer LEI is normalized to upper case with status 'Normalized'. It shows as 'Pending Normalisation', without blocking Continue, until Continue is pressed (see M1-F08). Planner ref: BR-012.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#BR-012
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-302 ISIN and Issuer LEI are mandatory. An empty value shows 'Required field'. Planner ref: BR-013.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#BR-013
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-303 The Bill & Deliver Agent LEI is optional, but an invalid supplied value is blocking. Planner ref: BR-014.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#BR-014
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-304 The Bill & Deliver Agent name stays mandatory, and the Correlation ID format and visibility stay as in the final workbook (CR-08 and CR-09 are not adopted, D-011). Planner ref: BR-015.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#BR-015
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-74 The server accepts only unique identifiers and rejects any identifier that contains a space, separator or symbol, if one reaches it through the API.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#FR-022
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-75 An ISIN is valid only if it has exactly 12 characters, 2 upper-case letters then 10 digits, with no modulus-10 check-digit step (product owner).
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F04-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-76 A LEI (Issuer or Bill & Deliver Agent) is valid only if it has exactly 20 characters, 18 alphanumeric then 2 digits, with no space, hyphen or punctuation. There is no ISO 17442 checksum.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#FR-024
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-77 Each outcome shows the fixed text and status in the table below.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#m1-f04-identifier-isin-and-lei-validation
  verified: planned by snapct-intake
  confirmed: needs-confirmation

Reference table for VAL-77 (owned by FR-625, FR-626 and FR-627):

| Outcome | Text or status |
|---|---|
| Valid ISIN | status 'Valid', note 'Valid ISIN format' |
| Invalid ISIN | 'Invalid ISIN' |
| Valid LEI | note 'LEI format appears valid' |
| Invalid LEI | 'Invalid LEI format' |
| Empty mandatory field | 'Required field' |
| Lower-case, otherwise valid | status 'Pending Normalisation' |
| After Continue is pressed | status 'Normalized' |

## 7. Critical scenarios

- SC-200 When a new draft is created → Deal ID, Tranche ID and Correlation ID are generated in an incrementing sequence and are read-only.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F04-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-201 When a 12-character ISIN of 2 upper-case letters then 10 digits is entered → no error shows, status is 'Valid' and the note is 'Valid ISIN format'.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F04-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-202 When an otherwise valid ISIN is entered in lower case → status 'Pending Normalisation' shows and Continue is not blocked.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F04-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-203 When Continue is pressed with a lower-case ISIN or Issuer LEI → the value is rewritten to upper case and the status becomes 'Normalized'.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#BR-012
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-204 When a 20-character Issuer LEI (18 alphanumeric, last 2 digits, no punctuation) is entered → no error shows and the note is 'LEI format appears valid'.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F04-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-205 When an otherwise valid Issuer LEI is entered in lower case → status 'Pending Normalisation' shows and Continue is not blocked.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F04-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-206 When the Bill & Deliver Agent LEI is empty → no error shows.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F04-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-207 When a valid Bill & Deliver Agent LEI is supplied → the note 'LEI format appears valid' shows.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F04-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-208 When an invalid Bill & Deliver Agent LEI is supplied → 'Invalid LEI format' shows, Blocking errors is 1 and Continue is disabled.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F04-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-209 When the invalid Bill & Deliver Agent LEI is cleared → the error is removed, Blocking errors returns to 0 and Continue is enabled.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F04-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-21 ISIN or Issuer LEI status: none → Valid when a conforming upper-case value is entered
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F04-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-22 ISIN or Issuer LEI status: none → Pending Normalisation when an otherwise valid lower-case value is entered
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#BR-012
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-23 ISIN or Issuer LEI status: Pending Normalisation → Normalized when Continue is pressed
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#BR-012
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> Valid: upper-case, conforming
  [*] --> PendingNormalisation: lower-case, otherwise valid
  PendingNormalisation --> Normalized: Continue pressed
```

## 9. Exceptions and error handling

- SC-210 When the ISIN has the wrong length, a non-letter in the first two positions, a non-digit in the last ten, or a separator → 'Invalid ISIN' shows, the field is marked invalid and Continue is disabled.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F04-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-211 When the ISIN is empty → 'Required field' shows.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#BR-013
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-212 When the Issuer LEI has the wrong length, non-numeric final two characters, a hyphen, a space or a symbol → 'Invalid LEI format' shows, the field is marked invalid and Continue is disabled.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F04-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-213 When the Issuer LEI is empty → 'Required field' shows.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#BR-013
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-214 When an identifier with a space, separator or symbol reaches the server through the API → the server rejects it.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F04-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-215 When an identifier that already exists reaches the server → the server rejects it.
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#M1-F04-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- This feature depends on M1-F03 (Termsheet workspace, auto-generated values and step gating).
- M1-F08 (BDT validation and normalization panel) shows the results of this feature. It depends on M1-F03, M1-F04 and M1-F05.
- Validation lives on the server. Angular validators are a convenience only (BR-160).
- Shared validation values are in BR-166. The M1 workbook is the sole authority for M1 (BR-163).
- The PRD amended FR-022, FR-023, BR-012 and the identifier validation text (product owner, spec-m1-f04). The page follows the amended text.
- Scope D-04 requires server-side validation. S-08 is the input-validation pattern.
- Module: M1-MOD-02 Termsheet. Definition of Done: Global DoD (PRD section 5.0) plus TS-046..063 pass and negative tests for each rejected pattern.

**Open questions**
- Q-105 [NEEDS HUMAN INPUT] BR-304 says the Bill & Deliver Agent name rule and the Correlation ID format and visibility "stay as in the final workbook". The workbook text is not in the PRD. What are the exact rule and format?
  feature: m1-f04-identifier-isin-lei-validation
  source: plan:02-master-prd/Master_PRD.md#BR-015

**Decisions**

None recorded.
