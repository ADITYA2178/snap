# M1-F02 Open existing deal and create new deal — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M1-F02.

Epic: [FIBB-99161](https://teamipreo.atlassian.net/jira/browse/FIBB-99161)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles or role matrix. Every endpoint behind it applies a deny-by-default authorization check, so an unauthorized call returns no deal data and creates no deal. (SPEC constraint; PRD D-003, Security & permissions.)
- **CC-2** The breadcrumb string is exactly 'Deal Calendar / Deal <Deal ID>', where <Deal ID> is the auto-generated Deal ID defined in M1-F03. Tests assert it verbatim. (SPEC constraint; PRD Validations; user decision that <code> is the Deal ID.)
- **CC-3** Whichever way an existing deal is opened, it lands on the Termsheet step, never at the deal's last Stage. (PRD BR-007, D-025.)
- **CC-4** Status values are DRAFT and SIGNED; the count string is 'N deals' with N the total number of deals in the calendar, as in M1-F01 CC-2 and CC-4.

## Story 1: Open an existing deal from its row or Open button

**User Story**

As a Deal User, I want to open a deal by clicking its Open button or anywhere on its row, so that I can continue working on its terms.

**Context**

The Deal Calendar (M1-F01) shows the Open button in every Action cell and makes the entire row clickable; this story defines what both do. The result is identical whichever way the deal is opened. The workflow opens on the Termsheet step even if the deal has progressed to Obligations or Settlement; resume at the last Stage is not built (D-025). The deal context shows the deal's Issuer, Governing Law and Status.

Decision outside the PRD: a deal with Status SIGNED opens with every Termsheet field non-editable. This is a user decision; the PRD is silent. No edit path for a SIGNED deal is built.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Deal Calendar lists deals
**WHEN** the user clicks the Open button of a DRAFT deal
**THEN** the deal workflow opens on the Termsheet step
**AND** the breadcrumb reads 'Deal Calendar / Deal <Deal ID>' with that deal's Deal ID
**AND** the deal context shows that deal's correct Issuer, Governing Law and Status.

_Scenario 2_
**GIVEN** the Deal Calendar lists deals
**WHEN** the user clicks anywhere on a deal's row other than the Open button
**THEN** the same result as Scenario 1 is shown for that deal.

_Scenario 3_
**GIVEN** a deal is at Stage OBLIGATIONS or SETTLEMENT
**WHEN** the user opens it
**THEN** the workflow opens on the Termsheet step, not at the deal's Stage.

_Scenario 4_
**GIVEN** a deal with Status SIGNED
**WHEN** the user opens it
**THEN** the Termsheet step opens with every field non-editable, with the same breadcrumb and deal context as Scenario 1.

**Validations**

- Breadcrumb string is exact (CC-2).
- Issuer, Governing Law and Status shown are those of the opened deal, not of another row.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-- | :-- |
| Click on the Open button versus elsewhere on the row | Same destination and result; no double navigation. |

**Out of Scope**

The calendar list, search, filters, sort, paging and the page kept after return (M1-F01); returning to the calendar (story 2); creating a new deal (story 3); Termsheet fields, validation and step gating (M1-F03); resume at the deal's last Stage (D-025); editing a SIGNED deal.

**Assumptions**

- The effect of read-only on step navigation of a SIGNED deal is left to M1-F03 and later features (SPEC assumption). Issuer is a required Termsheet field, so no special display for a missing Issuer is specified.

**References & Dependencies**

CC-1, CC-2, CC-3, CC-4. PRD M1-F02 SF01, FR-011, BR-007, AC01 first part (TS-026, TS-027). Depends on M1-F01 (rows, Open button) and on the Deal ID defined in M1-F03.

**Traceability:** SF M1-F02-SF01; FR FR-011; AC M1-F02-AC01; BR BR-007; Lake rules BR-152, BR-203, VAL-15.

## Story 2: Return to the Deal Calendar through the breadcrumb

**User Story**

As a Deal User, I want to click 'Deal Calendar' in the breadcrumb of an open deal, so that I can go back to the list of all deals.

**Context**

The breadcrumb is the only return path defined by this spec. Which page of the list is shown on return is owned by M1-F01 (page retention); this story owns the navigation and the full listing.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal is open on the Termsheet step
**WHEN** the user clicks 'Deal Calendar' in the breadcrumb
**THEN** the Deal Calendar is shown
**AND** the count reads 'N deals' and the calendar lists all N deals.

_Scenario 2_
**GIVEN** a SIGNED deal is open with every Termsheet field non-editable
**WHEN** the user clicks 'Deal Calendar' in the breadcrumb
**THEN** the Deal Calendar is shown listing all N deals, as in Scenario 1.

**Validations**

- 'Deal Calendar' in the breadcrumb is the clickable part; the string is exact (CC-2). The count follows CC-4.

**Out of Scope**

Which page, search, filter or sort is shown on return (M1-F01); saving or discarding changes on leaving a deal (M1-F12 save and resume).

**References & Dependencies**

CC-1, CC-2, CC-4. PRD SF02, FR-012, AC01 second part (TS-027). Depends on story 1. M1-F01 story 7 scenario 3 (same page after open and close) is testable once this story is built.

**Traceability:** SF M1-F02-SF02; FR FR-012; AC M1-F02-AC01; Lake rules VAL-15.

## Story 3: Create a new draft deal

**User Story**

As a Deal User, I want to create a new deal, so that I can start an issuance workflow.

**Context**

Create New Deal is displayed by M1-F01 (also when the calendar is empty); this story defines what it does. A new draft opens on the Termsheet step with every mandatory field empty and Continue disabled. An untouched draft is not counted in the calendar: after returning through the breadcrumb the count is still 'N deals'. Persisting the draft happens through Continue on the Termsheet (M1-F03 BR-011), so pressing Create New Deal must not create a counted deal record.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Deal Calendar is shown
**WHEN** the user presses Create New Deal
**THEN** a new draft opens on the Termsheet step
**AND** the breadcrumb reads 'Deal Calendar / Deal <Deal ID>' with the draft's auto-generated Deal ID
**AND** all mandatory fields are empty
**AND** Continue is disabled.

_Scenario 2_
**GIVEN** a new draft has just been created and not changed
**WHEN** the user clicks 'Deal Calendar' in the breadcrumb
**THEN** the Deal Calendar is shown
**AND** the count reads 'N deals', unchanged from before the draft was created.

_Scenario 3_
**GIVEN** the Deal Calendar has no deals
**WHEN** the user presses Create New Deal
**THEN** a new draft opens as in Scenario 1.

**Validations**

- A new draft has all mandatory fields empty and Continue disabled (BR-006). Which fields are mandatory is defined in M1-F03.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-- | :-- |
| Draft created then abandoned through the breadcrumb | No deal is added to the calendar; count unchanged (FR-013). |
| Several drafts created and abandoned in a row | Count stays 'N deals' each time (follows from FR-013). |

**Out of Scope**

Termsheet fields, validation, the Deal ID generation and step gating (M1-F03); how a draft is saved and resumed (M1-F12); blocking blank drafts (D-025); the Create New Deal button itself and its enabled state (M1-F01).

**Assumptions**

- An untouched new draft is not persisted until Continue (inferred from M1-F03 BR-011 and "N deals unchanged"; M1-F02 is silent, D-007).

**References & Dependencies**

CC-1, CC-2, CC-4. PRD SF03, FR-013, BR-006, AC02 (TS-028). Depends on M1-F01 (control) and story 2 (breadcrumb return); Termsheet field set and Continue behaviour from M1-F03.

**Traceability:** SF M1-F02-SF03; FR FR-013; AC M1-F02-AC02; BR BR-006; Lake rules BR-152, BR-202.
