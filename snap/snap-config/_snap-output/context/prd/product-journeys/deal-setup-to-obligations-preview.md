---
type: Product Journey
title: "Deal setup to obligations preview"
slug: deal-setup-to-obligations-preview
status: proposed
source_commit: "planned by snapct-intake"
timestamp: 2026-12-09
---

# UJ-95: Deal setup to obligations preview
scope: product

**Entity:** Deal · **Goal:** Sign in, open or create a deal, complete Termsheet and Jurisdictional Profile, and read the obligations preview.
source: plan:02-master-prd/Master_PRD.md#34-user-journeys (UJ-1) · planner ID: UJ-1
lifecycle source: plan:02-master-prd/Master_PRD.md#34-user-journeys (UJ-1); status values in BR-250, ST-26, ST-61, ST-62
verified: planned by snapct-intake · confirmed: needs-confirmation

## Swimlane

| Step | Persona | Feature | What happens | Status after | Handoff to |
|---|---|---|---|---|---|
| 1 | Deal User | m1-f11-sign-in-with-demo-credentials-session-audit | Signs in with the demo credentials | session active (ST-40) | none |
| 2 | Deal User | m1-f01-deal-calendar-browse | Finds the deal on the Deal Calendar, or starts a new one | Deal Calendar shown | none |
| 3 | Deal User | m1-f02-open-existing-deal-create-new-deal | Opens a deal or creates a new draft on the Termsheet step | DRAFT, Termsheet open | none |
| 4 | Deal User | m1-f03-termsheet-workspace-auto-generated-values-step | Enters valid terms (checked by M1-F04 to M1-F08) and selects Continue | Termsheet Complete (ST-26) | none |
| 5 | Deal User | m1-f09-jurisdictional-profile-questionnaire-dlt-gating | Answers the four profile questions, DLT answer Yes | Jurisdictional Profile Complete, stage Jurisdictional (ST-61, ST-62) | none |
| 6 | Deal User | m1-f10-transferability-rule-obligations-preview | Answers Transferability and reads the Total and Blocking counts from M1-F13 | preview 2 Total, 2 Blocking (Whitelist Only) | none |

```mermaid
sequenceDiagram
  participant P0 as Deal User
  P0->>P0: 1. session active (ST-40)
  P0->>P0: 2. Deal Calendar shown
  P0->>P0: 3. DRAFT, Termsheet open
  P0->>P0: 4. Termsheet Complete (ST-26)
  P0->>P0: 5. Jurisdictional Profile Complete, stage Jurisdictional (ST-61, ST-62)
  P0->>P0: 6. preview 2 Total, 2 Blocking (Whitelist Only)
```

## Alternate paths

- At step 1: the Deal User signs in through Okta instead (M2-F01, UJ-96).
- At step 3: the Deal User opens an existing deal → it opens on the Termsheet step (BR-203).
- At step 5: the DLT answer is No → the popup blocks Continue until the Deal User acknowledges it (UJ-90).

## Error paths

- At step 1: invalid credentials → no session, the failed attempt is audited (BR-364).
- At step 4: Blocking errors above 0 → Continue stays disabled (BR-307).
- At step 6: Unrestricted selected → the popup shows, Continue stays disabled (BR-219, BR-221).

## Rules applied

Cited from the feature pages and prd/product-rules.md: BR-362, BR-363, BR-203, BR-307, BR-411, BR-413, BR-219, BR-344, BR-150.
