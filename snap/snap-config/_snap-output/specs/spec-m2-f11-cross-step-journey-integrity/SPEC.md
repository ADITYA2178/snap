---
id: SPEC-m2-f11-cross-step-journey-integrity
companions:
  - ../../context/features/m2-f11-cross-step-journey-integrity-deal-calendar.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m2-f11-cross-step-journey-integrity-deal-calendar
refs: [M2-F11-SF01, M2-F11-SF02, M2-F11-SF03]
covers: [FR-292, FR-293, FR-294, FR-295, FR-296, FR-297, FR-298]
acceptance: [M2-F11-AC01, M2-F11-AC02, M2-F11-AC03, M2-F11-AC04, M2-F11-AC05, M2-F11-AC06]
planner_rules: [BR-127, BR-128]
epic: FIBB-99263
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99263
order: 25
depends_on_specs:
  - spec-m1-f01-deal-calendar-browse
  - spec-m1-f10-transferability-rule-and-obligations-preview
  - spec-m2-f05-uniqueness-wallet-counter-and-step-progression
  - spec-m2-f07-transfer-notes-compliance-controls-and-step-completion
  - spec-m2-f09-allocation-rows-validation-and-reconciliation
rules_touched: [BR-297, BR-298, BR-299, VAL-70, VAL-71, VAL-72, VAL-73, ST-19, ST-20]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M2-F11 Cross-step journey integrity

## Why

A mandate to meet. Each step can work on its own and still fail the Deal User when the steps are chained: a value may not be carried, a step may be reachable too early, or an upstream change may leave a stale Complete mark. The proof of value must show that a deal moves intact from the Deal Calendar through the Termsheet, the Jurisdictional Profile, Stakeholders, Transfer Controls and Allocation to Review, and that invalid input stops it until corrected. This feature builds no new screen. It is the end-to-end check on the earlier specs. M2 is baselined from the finalized M2 workbook (D-006, D-007, D-014), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The deal's values and statuses carry from the Termsheet to Transfer Controls, whichever registrar is chosen.
  - **success:** A deal created from the Deal Calendar carries the Termsheet values through the Jurisdictional Profile to a complete seven-card stakeholder set, for both registrar types. Termsheet, Jurisdictional Profile and Stakeholders are each 'Complete' on hand-off to Transfer Controls. Changing Register Type after Stakeholders is complete replaces the registrar card with an empty one, the counter drops to 'Wallets captured: 6 / 7', Continue is disabled and the 'Complete' mark goes, while the other six cards keep their values (AC01, AC02).

- **CAP-2**
  - **intent:** Invalid input stops the journey where it happens, and the valid journey reaches the end of Transfer Controls.
  - **success:** A new deal passes the Termsheet, the Jurisdictional Profile and Stakeholders and reaches Transfer Controls with Eligibility Policy Professional Only (disabled), Lock-up Days 0 (disabled) and the settlement date shown. A transfer note with the three compliance controls On completes the step with no validation error along the journey. Invalid input on the Termsheet and on Stakeholders holds the user on the step with the stated field error, and the next step is unreachable until a valid value is entered. Unrestricted on the Profile raises the M1 popup, disables Continue and leaves Transfer Controls unreachable until it is changed to Whitelist Only (AC03, AC04).

- **CAP-3**
  - **intent:** A complete allocation reaches Review with the deal's identity intact, and a tampered or invalid one never does.
  - **success:** A complete pass through Allocation, with the record fields generated and disabled, a Final Issuance Amount entered and two valid investor rows that sum to it, shows MATCH, enables Continue and advances to Review with Deal ID, Tranche ID and Correlation ID unchanged. Tampering with Allocation ID, Allocation Source or Settlement Date keeps the system values. An incomplete row or a malformed value never reaches Review, and an under-allocated set ends on MISMATCH with the signed difference and Continue disabled (AC05, AC06).

## Constraints

- A downstream step is reachable only when its upstream step is valid and Complete (PRD BR-127). Changing an upstream value that affects a derived downstream value removes the downstream Complete mark (BR-128). This spec asserts only the Register Type case, and the other links are owned by the step specs.
- Field errors come from the owning step specs (M1 and M2-F04, M2-F05, M2-F09), and this feature verifies the chaining. The invalid ISIN and invalid wallet errors are those of M1-F04 and M2-F04. Server rejection of tampered system-generated fields stays with M2-F08. One Deal User, no roles (BR-100). Synthetic data only (S-01).
- Earlier decisions these journeys follow: Next is Continue (M2-F08). A MISMATCH blocks Continue (M2-F09). The allocation dates carry the Termsheet dates, not today's date (M2-F08). The Unrestricted popup text is the M1 string 'Unrestricted transferability is not permitted. Please select "Whitelist Only" to proceed.' (M1-F10), and the other two wordings in the workbook and the Discussions log are not adopted. Reaching Review depends on the later Review spec (M3).
- Verification: automated end-to-end journeys with Playwright in Java and BDD (Given, When, Then) on the QA environment, covering TS-097..TS-104 (product owner answer replacing the PRD's dev environment). The journeys run on two synthetic data sets, one per registrar type, each a full set of Termsheet, Profile, Stakeholders, Transfer Controls and Allocation values.

## Non-goals

- The Review step content and the sign-off: M3.
- The Termsheet and Jurisdictional field rules (M1) and the field rules of the later steps (M2-F04, M2-F05, M2-F09).
- New screens or fields, the DvP failure scenarios, the test framework itself, and any upstream-change invalidation beyond Register Type.

## Success signal

- The automated journeys for AC01..AC06 (TS-097..TS-104) run green on the QA environment for both data sets: a tester sees the deal carried from the Deal Calendar to Transfer Controls and on to Allocation with every step 'Complete', the Register Type change take Stakeholders back to incomplete, invalid input and Unrestricted block the next step until fixed, tampering leave the system values, and an under-allocated set end on MISMATCH with Continue disabled. No baseline or target measure is stated.

## Assumptions

- Reaching the Review step is asserted once the Review spec exists; until then those scenarios depend on it.
- A step's 'Complete' status is the one shown in the workflow rail (M1-F12).

## Open Questions

- Business impact and success measure for the end-to-end journeys: TBD, deferred by the owner (D-037).
