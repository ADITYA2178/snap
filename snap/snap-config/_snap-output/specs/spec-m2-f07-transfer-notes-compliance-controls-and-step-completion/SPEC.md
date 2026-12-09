---
id: SPEC-m2-f07-transfer-notes-compliance-controls-and-step-completion
companions:
  - ../../context/features/m2-f07-transfer-notes-compliance-controls-step-completion.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m2-f07-transfer-notes-compliance-controls-step-completion
refs: [M2-F07-SF01, M2-F07-SF02, M2-F07-SF03]
covers: [FR-265, FR-266, FR-267, FR-268, FR-269, FR-270, FR-271]
acceptance: [M2-F07-AC01, M2-F07-AC02, M2-F07-AC03]
planner_rules: [BR-117, BR-118, BR-119]
epic: FIBB-99202
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99202
order: 21
depends_on_specs:
  - spec-m2-f06-eligibility-policy-and-lock-up-controls
rules_touched: [BR-153, BR-165, BR-286, BR-287, BR-288, VAL-68, ST-14, ST-15, ST-16]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M2-F07 Transfer notes, compliance controls and step completion

## Why

A mandate to meet. The Deal User must record transfer context and the compliance enforcement choices with the deal, and finish the Transfer Controls step, so that the later review and the contract configuration have them. The notes and switches are stored as configuration only, and the step must be safe against script text and locked once the deal is signed off. M2 is baselined from the finalized M2 workbook (D-006, D-007), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The Deal User records a short transfer note that is stored safely.
  - **success:** Transfer Notes accepts 0, 1, 127 or 128 characters, the counter shows the length out of 128 and no error is raised. A typed 129th character or a pasted 500-character note is capped at 128, the counter reads '128 / 128' and 'Transfer notes cannot exceed 128 characters.' is shown. A saved note is redisplayed after reload exactly as typed, as plain text, with no script run and no popup. The server rejects a note over 128 characters (AC01).

- **CAP-2**
  - **intent:** The Deal User records which compliance controls the deal needs.
  - **success:** Wallet Registration Required, Freeze Wallet Capability and Forced Transfer Capability start Off, switch on and off independently, and are shown in the state selected with no validation error. They are stored as configuration only, with no on-chain enforcement (AC02).

- **CAP-3**
  - **intent:** The Deal User completes the step, keeps what was captured, and cannot change it after sign-off.
  - **success:** A note (optional), the compliance controls and the locked Lock-up Days of 0 complete the step on Continue. The step moves to the next step in the rail, is marked 'Complete' and raises no validation error. Captured values survive navigating away, returning and reloading, with Lock-up still 0 and disabled and the counter restored, and are displayed on the Review step. Once the deal is signed off every field and control is read-only with 'This step is locked after the deal is signed off.' Completing the step writes the step-completion audit record of M1-F12 (AC03).

## Constraints

- Transfer Notes are limited to 128 characters, stored and displayed as plain text and never executed. Output is encoded to prevent script execution, and the length is enforced on the server (PRD BR-117).
- Freeze Wallet Capability and Forced Transfer Capability are stored as configuration only, with no on-chain enforcement of freeze, forced transfer or lock-up (BR-118, D-026, D-028). KYC Required and AML Required are not in the finalized workbook, since Discussions V2 removed them.
- The step is read-only after sign-off (BR-119). Strings are exact and tests assert them verbatim: 'Transfer notes cannot exceed 128 characters.', the counter 'n / 128' including '128 / 128', and 'This step is locked after the deal is signed off.'
- The configuration is persisted on the server and audited by the step-completion record only. No extra audit record is written when the transfer controls are saved (product owner answer). If saving fails, the user stays on the step and the error message from the response is shown in a toaster. One Deal User, no roles (BR-100).
- Product owner answers that settle the PRD: the switches start Off, the note is optional, the same automatic draft save as the other steps also covers this step, and the Review display and the sign-off lock stay here as scenarios that depend on later specs.

## Non-goals

- On-chain enforcement of freeze, forced transfer and lock-up (D-026, D-028), and the KYC and AML controls.
- The sign-off transition itself and the Review step content: later M3 specs.
- The eligibility policy and Lock-up Days: M2-F06.
- An audit record for every save of the transfer controls.

## Success signal

- AC01..AC03 pass on the dev environment (TS-077..083): a tester enters notes of each length and sees the counter and the cap, finds script-like text redisplayed as plain text, toggles each switch on and off, completes the step and sees it marked 'Complete', finds all values still present after navigating and reloading and on the Review step, and finds every field read-only with the locked message after sign-off. No baseline or target measure is stated.

## Assumptions

- The Review display and the post-sign-off lock are verified once the Review and sign-off specs exist; until then those scenarios depend on them.
- A deal with Status SIGNED is already non-editable from M1-F02; the lock here covers the sign-off in the review and authorization phase.

## Open Questions

- Business impact and success measure for the transfer notes and compliance controls: TBD, deferred by the owner (D-037).
