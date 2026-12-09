---
type: Feature
title: "Issuance sign-off & terms lock"
slug: m3-f04-issuance-sign-off-terms-lock
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M3-F04
release: M3
origin: snapct-intake
owner: needs-confirmation
---

# Issuance sign-off & terms lock

## 1. Purpose and scope

Step 9 freezes the agreed terms with a verifiable hash, so the contract is generated from exactly what was approved. It follows the Smart Contract Code Preview (Step 8). The Deal User acknowledges the governance checklist, signs, and the deal is locked.

**In scope**
- Governance checklist and acknowledgement (M3-F04-SF01).
- Signer capture, UTC timestamp and deal lock (M3-F04-SF02).
- SHA-256 terms hash over the stored values of the five deal-setup steps, labelled "Termsheet SHA" (M3-F04-SF03).

**Out of scope**
- Multi-party signature collection and role-based signers (D-003).
- Sign-off states (blocked, ready, completed) in the UI.
- Reopening or re-signing a signed deal.
- A non-signer denial path: there is no role model in the POV.
- The price-required-before-sign-off rule (withdrawn, D-024).
- The Smart Contract Code Preview itself (M3-F05).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Acknowledge the checklist, sign off the deal and lock its terms. The signer is this logged-in user. |

## 3. Feature journeys

#### UJ-88: Sign off the deal and lock its terms
scope: feature
feature: m3-f04-issuance-sign-off-terms-lock

**Actor:** Deal User · **Goal:** Sign off the deal so its terms are locked and hashed.

1. The Deal User opens Step 9 Sign-off. Sign and Lock is disabled.
2. The Deal User reads the governance checklist and checks the acknowledgement. Sign and Lock is enabled.
3. The Deal User selects Sign and Lock. The signer name is the logged-in user and is not editable.
4. The system records signer, UTC timestamp and the terms hash, and locks the deal.
5. The page shows the hash labelled "Termsheet SHA". Every upstream step is read-only.

**Alternate paths**
- At step 1: the deal is unsigned and the user opens Step 8 → the code preview is available, with the terms hash and signer shown as not yet set.
- At step 5: the user opens an upstream step → its fields are read-only and the message "This step is locked after the deal is signed off." is shown.

**Error paths**
- At step 3: a mandatory obligation is neither resolved nor overridden → sign-off is blocked.
- After step 4: the user tries to reopen or sign the deal again → the deal stays signed and no new hash is created.

```mermaid
flowchart LR
  A[Open Step 9] --> B[Check acknowledgement] --> C[Sign and Lock] --> D[Hash, signer, UTC time recorded] --> E[Deal locked]
  C -. open mandatory obligation .-> X[Blocked]
```

## 4. Functional requirements

#### FR-739: Acknowledge the governance checklist
The Deal User can enable Sign and Lock only by checking the governance acknowledgement (planner FR-415). Realizes UJ-88. Covers M3-F04-SF01.

**Consequences (testable):**
- With the checkbox unchecked, Sign and Lock is disabled (M3-F04-AC01).
- With the checkbox checked, Sign and Lock is enabled (M3-F04-AC01).

Rules: VAL-132

#### FR-740: Signer is the logged-in user
The Deal User signs as the logged-in user. The signer name is taken from the session and cannot be edited (planner FR-416). Realizes UJ-88. Covers M3-F04-SF02.

**Consequences (testable):**
- The signer name shown at sign-off equals the logged-in user (M3-F04-AC02).
- The signer name field cannot be edited (M3-F04-AC02).

Rules: VAL-133, BR-410

**Out of Scope:** Non-signer denial (SO-03 not applicable, D-003).

#### FR-741: Sign and lock the deal
The Deal User can sign off the deal. The system records signer, UTC timestamp and the terms hash, and locks the deal (planner FR-417). Realizes UJ-88. Covers M3-F04-SF02.

**Consequences (testable):**
- After sign-off, the stored sign-off record holds the signer, a UTC timestamp and the terms hash.
- After sign-off, the deal is locked.
- A second sign-off on the same deal creates no new record and no new hash.

Rules: BR-409, BR-153, BR-151

#### FR-742: Upstream steps read-only after sign-off
After sign-off, every upstream step is read-only and shows "This step is locked after the deal is signed off." (planner FR-418). Realizes UJ-88. Covers M3-F04-SF02.

**Consequences (testable):**
- On a signed deal, opening any upstream step shows its fields read-only (M3-F04-AC03).
- On a signed deal, the lock message is shown on that step (M3-F04-AC03).
- A signed deal cannot be reopened.

Rules: VAL-135, BR-409, BR-153

#### FR-743: Open mandatory obligations block sign-off
The system blocks sign-off while any mandatory obligation is neither resolved nor overridden (planner FR-419, BR-202). Realizes UJ-88. Covers M3-F04-SF02.

**Consequences (testable):**
- With one open mandatory obligation, sign-off does not complete.
- When every mandatory obligation is resolved or overridden, this rule no longer blocks sign-off.

Rules: BR-148

#### FR-744: Compute the terms hash
The system computes the terms hash as SHA-256 over the stored values of the five deal-setup steps, in a fixed order (planner FR-417, BR-206, BR-207). Realizes UJ-88. Covers M3-F04-SF03.

**Consequences (testable):**
- The hash is shown as 64 hexadecimal characters.
- Recomputing the hash from the stored terms gives the same value (M3-F04-AC04).
- A change to a stored Transfer Controls value changes the hash.
- The five steps are Termsheet, Jurisdictional Profile, Stakeholders, Transfer Controls and Allocation.

Rules: BR-406, BR-407, VAL-134

#### FR-745: Show the hash as "Termsheet SHA"
The Sign-off page labels the hash "Termsheet SHA", and the hash shown equals the one embedded in generated code (planner FR-420, BR-206). Realizes UJ-88. Covers M3-F04-SF03.

**Consequences (testable):**
- The label on the Sign-off page reads "Termsheet SHA".
- At sign-off, the displayed hash equals TERMS_HASH_SHA256 in the generated code (M3-F04-AC04).

Rules: BR-408, VAL-136

#### FR-746: Preview before sign-off
The Deal User can open Step 8 "Smart Contract Code Preview" on an unsigned deal. The preview shows the terms hash and signer as not yet set (M3-F04-AC05, overriding 05_AC SO-07). Realizes UJ-88. Covers M3-F04-SF02.

**Consequences (testable):**
- On an unsigned deal, Step 8 is available.
- On an unsigned deal, the preview shows the terms hash and signer as not yet set.

Rules: BR-408

**Out of Scope:** The preview content and export (M3-F05).

## 5. Business rules this feature owns

- BR-406 The terms hash is SHA-256 over the stored values of the five deal-setup steps in a fixed order. It can be recomputed from the stored terms to the same value.
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-BR-206
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-407 Transfer controls are included in the terms hash (planner BR-207, reused from 05_AC TC-17, D-025).
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-BR-207
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-408 The hash shown in the UI equals the hash embedded in the generated code (TERMS_HASH_SHA256).
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-409 A signed deal is final: it cannot be reopened or signed again, and no new hash is created.
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-FR-418
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-410 Sign-off has one signer, the single POV user. There is no multi-party signing, no role-based signer and no sign-off state (blocked, ready, completed).
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-description-scope
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-132 Sign and Lock is disabled until the governance acknowledgement is checked.
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-FR-415
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-133 The signer name equals the logged-in user and is not editable.
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-FR-416
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-134 The terms hash is shown as 64 hexadecimal characters.
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-BR-206
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-135 The lock message on an upstream step of a signed deal reads "This step is locked after the deal is signed off."
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-FR-418
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-136 The Sign-off page labels the hash "Termsheet SHA".
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-FR-420
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-365 When the acknowledgement is unchecked → Sign and Lock is disabled; when it is checked → Sign and Lock is enabled.
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-366 When a logged-in user signs → the signer name equals that user and cannot be edited.
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-367 When a deal is signed and any upstream step is opened → its fields are read-only and the lock message is shown.
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-368 When sign-off is done and the hash is displayed → it is the SHA-256 of the stored values of the five deal-setup steps and equals TERMS_HASH_SHA256 in the generated code.
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-369 When a deal is unsigned and the user views Step 8 "Smart Contract Code Preview" → the preview is available, with the terms hash and signer shown as not yet set.
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-59 Deal sign-off: Unsigned → Signed (locked) when the Deal User selects Sign and Lock. There is no other transition.
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-FR-418
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> Unsigned
  Unsigned --> Signed: Sign and Lock
```

## 9. Exceptions and error handling

- SC-370 When a mandatory obligation is neither resolved nor overridden → sign-off is blocked.
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-FR-419
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-371 When a user tries to reopen or sign a signed deal again → the deal stays signed and no new hash is created.
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-FR-418
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M3-F01 (Review step) and M3-F02 (Obligations resolution and overrides).
- The generated code that embeds TERMS_HASH_SHA256 comes from M3-F05.
- Module: M3-MOD-02 Sign-off. Priority: Must.

**Open questions**
- Q-156 [NEEDS HUMAN INPUT] What items does the governance checklist contain? The document names the checklist and one acknowledgement but does not list its items.
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-SF01
- Q-157 [NEEDS HUMAN INPUT] How are the stored values of the five steps serialised before hashing? The document gives the step order but not the field order or encoding.
  feature: m3-f04-issuance-sign-off-terms-lock
  source: plan:02-master-prd/Master_PRD.md#M3-F04-SF03

**Decisions**
- D-49 Planner FR-421 is withdrawn: the price-required-before-sign-off rule (05_AC SO-08/Q12) is not required beyond the M1/M2 workbooks (planner D-024). No FR is written for it.
  feature: m3-f04-issuance-sign-off-terms-lock
- D-50 The code preview (Step 8) is available before sign-off. 05_AC SO-07 is not adopted (product owner).
  feature: m3-f04-issuance-sign-off-terms-lock
- D-51 There is no role model, so no non-signer denial is built (05_AC SO-03 not applicable, planner D-003).
  feature: m3-f04-issuance-sign-off-terms-lock
- Resolved Q-154: A signed deal is final and cannot be reopened or re-signed, and no new hash is created after a change (product owner, via spec-m3-f03-issuance-sign-off-and-terms-lock).
  feature: m3-f04-issuance-sign-off-terms-lock
- Resolved Q-155: The hash is labelled "Termsheet SHA" (CR-S1 adopted) (product owner, via spec-m3-f03-issuance-sign-off-and-terms-lock).
  feature: m3-f04-issuance-sign-off-terms-lock

## Retired

None.
