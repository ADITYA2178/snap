---
type: Feature
title: "Stakeholder field validation"
slug: m2-f04-stakeholder-field-validation
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M2-F04
release: M2
origin: snapct-intake
owner: needs-confirmation
---

# Stakeholder field validation

## 1. Purpose and scope

Makes sure every stakeholder Name, LEI and Wallet Address is present and well formed before it is used on chain. It serves the Deal User on the Stakeholders step, on each of the seven role cards. Depends on M2-F03.

**In scope**
- Required-field errors for Name, LEI and Wallet Address (M2-F04-SF01).
- Whitespace handling for all three fields.
- LEI format validation and upper-case normalisation (M2-F04-SF02).
- EVM wallet format validation, whitespace stripping and the Copy action (M2-F04-SF03).

**Out of scope**
- Cross-card uniqueness (M2-F05).
- ISO 17442 checksum for LEI. Not in the workbook, not baselined (D-025).
- EIP-55 checksum for wallets. Not in the workbook, not baselined (D-025).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Enters Name, LEI and Wallet Address on each role card, sees field errors, fixes them, and copies a wallet address. |

## 3. Feature journeys

#### UJ-14: Complete a role card with valid fields
scope: feature
feature: m2-f04-stakeholder-field-validation

**Actor:** Deal User · **Goal:** Enter a valid Name, LEI and Wallet Address on a role card so Continue is enabled.

1. The Deal User opens the Stakeholders step. Each untouched role card shows its required-field errors.
2. The Deal User enters a Name. The Name error clears. Other field errors stay.
3. The Deal User enters an LEI and leaves the field. The system trims it and converts it to upper case, then validates it.
4. The Deal User pastes a wallet address. The system strips whitespace, then validates it. A valid address increments the counter.
5. With no error standing, Continue is enabled.

**Alternate paths**
- At step 3: the LEI is typed in lower case with surrounding spaces → it is stored trimmed and upper case, with no pending status.
- At step 4: the Deal User uses Copy on a filled wallet field → the system reports that the wallet address was copied.

**Error paths**
- At step 2: the value is whitespace only → the field is treated as missing, the error stays and Continue is disabled.
- At step 3: the LEI is not 18 alphanumeric characters plus 2 digits → '20-char LEI: 18 alphanumeric + 2 digits' shows and Continue is disabled.
- At step 4: the wallet is not 0x plus 40 hex characters, or is the zero address → 'Wallet address must be an EVM address (0x + 40 hex chars).' shows, the counter is unchanged and Continue is disabled.
- At step 4: Copy is used on an empty wallet field → the system reports that there is no wallet address to copy.

```mermaid
flowchart LR
  A[Open step] --> B[Enter Name] --> C[Enter LEI] --> D[Enter wallet] --> E{Any error?}
  E -- no --> F[Continue enabled]
  E -- yes --> G[Continue disabled]
```

## 4. Functional requirements

#### FR-480: Required-field errors on every card
The Deal User sees 'Required field' for an empty Name and an empty LEI, and 'Wallet address is required for DLT issuances.' for an empty Wallet Address, on each of the seven cards. Realizes UJ-14. Source FR-241, M2-F04-SF01, M2-F04-AC01.

**Consequences (testable):**
- An untouched card shows the required-field error on all three fields.
- All seven cards show the errors, not only the first.

Rules: BR-201, VAL-12, BR-160

#### FR-481: Entering a value clears only that field's error
The Deal User clears one field's error by entering a value in it. Other errors stay. Realizes UJ-14. Source FR-242, M2-F04-SF01, M2-F04-AC01.

**Consequences (testable):**
- After a value is entered in Name, the Name error is gone and LEI and Wallet errors remain.

Rules: BR-201

#### FR-482: Whitespace-only values count as missing; Name is trimmed
A whitespace-only value is treated as missing. The error stays and Continue is disabled. Leading and trailing whitespace on a non-empty Name is trimmed before storing. Realizes UJ-14. Source FR-243, M2-F04-SF01, M2-F04-AC01 (amended by the product owner, spec-m2-f04).

**Consequences (testable):**
- A Name of spaces keeps 'Required field' and Continue is disabled.
- A Name of '  Acme  ' is stored as 'Acme'.

Rules: BR-200, VAL-12

#### FR-483: LEI accepted only in the 18 plus 2 format
An LEI is accepted only if it is 20 characters: 18 alphanumeric characters followed by 2 digits. Realizes UJ-14. Source FR-244, M2-F04-SF02, M2-F04-AC02.

**Consequences (testable):**
- A 20-character value with 18 alphanumeric and 2 trailing digits is valid.

Rules: BR-198, BR-166

#### FR-484: Invalid LEI is marked and blocks Continue
A wrong length, non-numeric trailing characters, a hyphen, space or special character, or placeholder text is invalid. The field shows '20-char LEI: 18 alphanumeric + 2 digits' and Continue is disabled. Realizes UJ-14. Source FR-245, M2-F04-SF02, M2-F04-AC02.

**Consequences (testable):**
- Each of the eight outline examples (TS-048) shows the message and disables Continue.

Rules: BR-198, VAL-13, BR-201

#### FR-485: LEI is trimmed and upper-cased on leaving the field
When the Deal User leaves the LEI field, surrounding whitespace is trimmed and lower case becomes upper case. The change is immediate, with no pending status, and happens before validation and storage. Realizes UJ-14. Source FR-246, M2-F04-SF02, M2-F04-AC02 (amended by the product owner, spec-m2-f04).

**Consequences (testable):**
- ' abcdefghij1234567 89 ' style input with surrounding spaces is stored trimmed and in upper case.
- No pending or loading status shows during the change.

Rules: BR-200

#### FR-486: Wallet accepted only as 0x plus 40 hex characters
A wallet is accepted only if it is 0x followed by 40 hexadecimal characters in lower, upper or mixed case. Each accepted address increments the counter. Realizes UJ-14. Source FR-247, M2-F04-SF03, M2-F04-AC03.

**Consequences (testable):**
- Lower, upper and mixed-case addresses are accepted.
- The counter rises by one for each accepted address.

Rules: BR-199, BR-166

#### FR-487: Invalid wallet is marked and blocks Continue
A wallet that is shorter or longer than 40 characters after the prefix, has a missing prefix, has a capital X, has a non-hex character, is the prefix alone, or is the zero address is invalid. The field shows 'Wallet address must be an EVM address (0x + 40 hex chars).', the counter is unchanged and Continue is disabled. Realizes UJ-14. Source FR-248, M2-F04-SF03, M2-F04-AC03.

**Consequences (testable):**
- Each of the eight outline examples (TS-051) shows the message, leaves the counter unchanged and disables Continue.

Rules: BR-199, VAL-14, BR-201

#### FR-488: Pasted whitespace is stripped from the wallet
Whitespace pasted into the wallet field is stripped before validation and storage. Realizes UJ-14. Source FR-249, M2-F04-SF03, M2-F04-AC03.

**Consequences (testable):**
- A valid address pasted with spaces is accepted and stored without them.

Rules: BR-200

#### FR-489: Copy action reports its result
The Deal User can use Copy on the wallet field. The system reports either that the wallet address was copied or that there is no wallet address to copy. The message wording is not asserted. Realizes UJ-14. Source FR-250, M2-F04-SF03, M2-F04-AC03 (amended by the product owner, spec-m2-f04).

**Consequences (testable):**
- Copy on a filled field reports a copied result.
- Copy on an empty field reports that there is nothing to copy.

Rules: BR-199

**Out of Scope:** Exact message text (Q-55).

## 5. Business rules this feature owns

- BR-198 An LEI is valid only as 20 characters: 18 alphanumeric followed by 2 digits. It is not an ISO 17442 checksum rule (BR-109).
  feature: m2-f04-stakeholder-field-validation
  source: plan:02-master-prd/Master_PRD.md#M2-F04-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-199 A wallet is valid only as 0x plus 40 hex characters, in lower, upper or mixed case. The zero address is rejected. EIP-55 checksum is not checked (BR-110).
  feature: m2-f04-stakeholder-field-validation
  source: plan:02-master-prd/Master_PRD.md#M2-F04-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-200 Whitespace is handled before validation and storage: Name is trimmed, LEI is trimmed and upper-cased on leaving the field, wallet whitespace is stripped, and a whitespace-only value counts as missing.
  feature: m2-f04-stakeholder-field-validation
  source: plan:02-master-prd/Master_PRD.md#M2-F04-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-201 An error shows against the offending field only, and Continue is disabled while any error stands.
  feature: m2-f04-stakeholder-field-validation
  source: plan:02-master-prd/Master_PRD.md#m2-f04-stakeholder-field-validation
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-12 Required fields per card: Name and LEI show 'Required field'; Wallet Address shows 'Wallet address is required for DLT issuances.'
  feature: m2-f04-stakeholder-field-validation
  source: plan:02-master-prd/Master_PRD.md#M2-F04-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-13 An invalid LEI shows '20-char LEI: 18 alphanumeric + 2 digits'. Server-side validation is the control; Angular validators are a convenience (BR-160).
  feature: m2-f04-stakeholder-field-validation
  source: plan:02-master-prd/Master_PRD.md#M2-F04-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-14 An invalid wallet shows 'Wallet address must be an EVM address (0x + 40 hex chars).'
  feature: m2-f04-stakeholder-field-validation
  source: plan:02-master-prd/Master_PRD.md#M2-F04-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-32 When a role card is untouched → all seven cards show the required-field errors for Name, LEI and Wallet Address.
  feature: m2-f04-stakeholder-field-validation
  source: plan:02-master-prd/Master_PRD.md#M2-F04-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-33 When a value is entered in one field → only that field's error clears.
  feature: m2-f04-stakeholder-field-validation
  source: plan:02-master-prd/Master_PRD.md#M2-F04-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-34 When a field holds only whitespace → the error stays and Continue is disabled.
  feature: m2-f04-stakeholder-field-validation
  source: plan:02-master-prd/Master_PRD.md#M2-F04-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-35 When an LEI has a wrong length, non-numeric trailing characters, a hyphen, space or special character, or placeholder text → it is marked invalid and Continue is disabled.
  feature: m2-f04-stakeholder-field-validation
  source: plan:02-master-prd/Master_PRD.md#M2-F04-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-36 When the user leaves the LEI field with lower case or surrounding spaces → the value is trimmed and upper-cased at once, with no pending status.
  feature: m2-f04-stakeholder-field-validation
  source: plan:02-master-prd/Master_PRD.md#M2-F04-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-37 When a wallet is 0x plus 40 hex characters → it is accepted and the counter increments.
  feature: m2-f04-stakeholder-field-validation
  source: plan:02-master-prd/Master_PRD.md#M2-F04-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-38 When a wallet breaks the format or is the zero address → it is marked invalid, the counter is unchanged and Continue is disabled.
  feature: m2-f04-stakeholder-field-validation
  source: plan:02-master-prd/Master_PRD.md#M2-F04-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 9. Exceptions and error handling

- SC-39 When Copy is used on a wallet field with an address → the system reports that the wallet address was copied.
  feature: m2-f04-stakeholder-field-validation
  source: plan:02-master-prd/Master_PRD.md#M2-F04-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-40 When Copy is used on an empty wallet field → the system reports that there is no wallet address to copy.
  feature: m2-f04-stakeholder-field-validation
  source: plan:02-master-prd/Master_PRD.md#M2-F04-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M2-F03 (role cards). M2-F05 depends on this feature.
- Module: M2-MOD-02 Stakeholders.
- Definition of Done adds server-side validation with negative tests for every outline example (TS-044, TS-048, TS-051).

**Open questions**
- Q-55 [NEEDS HUMAN INPUT] What is the wording of the Copy action messages? The product owner will supply it later (D-024).
  feature: m2-f04-stakeholder-field-validation
  source: plan:02-master-prd/Master_PRD.md#M2-F04-AC03

**Decisions**
- Resolved Q-56: Placeholder text is not a special case for an LEI: it is invalid because it does not match the 20-character format (product owner, via spec-m2-f04-stakeholder-field-validation).
  feature: m2-f04-stakeholder-field-validation
- Resolved Q-57: The Master PRD amendments stand (Name trim, LEI cleaned at once with no pending status, Copy result reported) and the spec follows them (product owner, via spec-m2-f04-stakeholder-field-validation).
  feature: m2-f04-stakeholder-field-validation
