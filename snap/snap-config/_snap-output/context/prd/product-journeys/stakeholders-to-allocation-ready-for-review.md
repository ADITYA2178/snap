---
type: Product Journey
title: "Stakeholders to allocation, ready for Review"
slug: stakeholders-to-allocation-ready-for-review
status: proposed
source_commit: "planned by snapct-intake"
timestamp: 2026-12-09
---

# UJ-96: Stakeholders to allocation, ready for Review
scope: product

**Entity:** Deal · **Goal:** Sign in through Okta, complete Stakeholders, Transfer Controls and Allocation (Step 5) so the deal is ready for Review.
source: plan:02-master-prd/Master_PRD.md#34-user-journeys (UJ-2) · planner ID: UJ-2
lifecycle source: plan:02-master-prd/Master_PRD.md#34-user-journeys (UJ-2); step statuses in ST-4, ST-15, ST-13; reconciliation in ST-63, ST-64
verified: planned by snapct-intake · confirmed: needs-confirmation

## Swimlane

| Step | Persona | Feature | What happens | Status after | Handoff to |
|---|---|---|---|---|---|
| 1 | Deal User | m2-f01-okta-sign-in-redirect-sso-session-establishment | Signs in through Okta; the api role validates the token on each call | session established (ST-38) | Deal User |
| 2 | Deal User | m2-f03-stakeholder-role-cards-derived-registrar | Reads the seven role cards, with the registrar derived from Register Type | Stakeholders open | none |
| 3 | Deal User | m2-f05-uniqueness-wallet-counter-step-progression | Enters Name, LEI and Wallet for seven roles (M2-F04 formats) and continues | Stakeholders Complete (ST-4) | none |
| 4 | Deal User | m2-f06-eligibility-policy-lock-up-controls | Reads the fixed Eligibility Policy and Lock-up Days | Transfer Controls open | none |
| 5 | Deal User | m2-f07-transfer-notes-compliance-controls-step-completion | Enters the note, sets three controls and continues | Transfer Controls Complete (ST-15) | none |
| 6 | Deal User | m2-f08-allocation-record-system-generated-fields | Opens Allocation; the system creates the record | Allocation record created, version 1 | none |
| 7 | Deal User | m2-f09-allocation-rows-validation-reconciliation | Enters rows (or uploads a file, M2-F10) until reconciliation is MATCH | reconciliation MATCH (ST-64), Continue enabled | none |
| 8 | Deal User | m2-f11-cross-step-journey-integrity-deal-calendar | Continues; downstream steps stay reachable only while upstream steps are Complete | deal ready for Review | none |

```mermaid
sequenceDiagram
  participant P0 as Deal User
  P0->>P0: 1. session established (ST-38)
  P0->>P0: 2. Stakeholders open
  P0->>P0: 3. Stakeholders Complete (ST-4)
  P0->>P0: 4. Transfer Controls open
  P0->>P0: 5. Transfer Controls Complete (ST-15)
  P0->>P0: 6. Allocation record created, version 1
  P0->>P0: 7. reconciliation MATCH (ST-64), Continue enabled
  P0->>P0: 8. deal ready for Review
```

## Alternate paths

- At step 3: Register Type changes after Stakeholders is Complete → Stakeholders returns to not Complete (ST-19).
- At step 7: the Deal User uploads a .csv or .xlsx file → rows are replaced and Allocation Version increases (ST-12).

## Error paths

- At step 3: a duplicate Name, LEI or Wallet → the edited card is invalid and Continue stays disabled (BR-207, BR-209).
- At step 7: total differs from Final Issuance Amount → MISMATCH and Continue disabled (BR-418).
- At step 6: a client changes a system-generated allocation field → the server rejects it (BR-299).

## Rules applied

Cited from the feature pages and prd/product-rules.md: BR-357, BR-359, BR-233, BR-207, BR-231, BR-297, BR-298, BR-418, BR-190.
