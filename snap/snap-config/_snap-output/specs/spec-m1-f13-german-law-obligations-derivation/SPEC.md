---
id: SPEC-m1-f13-german-law-obligations-derivation
companions:
  - ../../context/features/m1-f13-german-law-obligations-derivation-no-rule-engine.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m1-f13-german-law-obligations-derivation-no-rule-engine
refs: [M1-F13-SF01, M1-F13-SF02, M1-F13-SF03]
covers: [FR-062, FR-063, FR-064, FR-065]
acceptance: [M1-F13-AC02, M1-F13-AC03]
planner_rules: [BR-033, BR-040]
epic: FIBB-99174
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99174
order: 13
depends_on_specs:
  - spec-m1-f09-jurisdictional-profile-and-dlt-gating
rules_touched: [BR-147, BR-148, BR-149, BR-218, BR-344, BR-345, BR-346, VAL-91]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M1-F13 German-law obligations derivation

## Why

A mandate to meet. The Deal User needs to know which obligations the deal's jurisdiction profile creates under German law (eWpG, BaFin), so that the obligations preview and the later review steps are explainable. German law is the only jurisdiction and there is no rule engine (D-038). M1 is derived from the WBS and the Scope Report, with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The platform holds one fixed set of German-law obligations, loaded from a trusted source.
  - **success:** The obligations come from a static extract loaded by the seed script. There is no rule engine, no rule pack and no generic default. A missing or invalid extract is rejected at load with a specific reason (D-038).

- **CAP-2**
  - **intent:** The Deal User's profile answers turn into explained obligations.
  - **success:** Evaluating the profile returns Total and Blocking obligations consistent with the contribution rules: 2 total and 2 blocking for Whitelist Only. Each obligation carries its source rule, its status and a reason (AC02, AC03).

- **CAP-3**
  - **intent:** The preview is live and the counts are not lost.
  - **success:** The totals are stored with the deal and are computed again each time a profile answer changes. Reopening a deal shows the stored counts, and they match the preview (AC02).

## Constraints

- Counts follow PRD BR-033: Token Representation Model contributes 0, Register Type contributes 1 for either option, Whitelist Only contributes 1, so the total is 2 and all are blocking. Unrestricted is never evaluated, because M1-F10 rejects it.
- Obligation content comes only from the static extract loaded by the seed script, and only that load changes it (D-023). Every obligation carries a source rule, a status and a reason, and the source rule is shown with the explanation (D-012). All obligations can be overridden, and the override action is M3 (BR-040).
- Evaluation and persistence run on the server, in the Obligations module of the api role. One Deal User, no roles (D-003).
- The profile answers are validated by M1-F09 and M1-F10 before evaluation.
- Product owner answers that settle the PRD: each obligation carries a status taken from the extract, which resolves the "mandatory or overridable" wording of FR-065 against BR-040; the totals are recomputed on each answer change; a failed extract load stops the seed script with a specific reason.

## Non-goals

- A rule engine, rule packs and other jurisdictions (withdrawn, D-038), and the "rule content changes without a code release" rule (BR-041).
- Overrides and the obligation detail list: M3.
- The preview display, popups and Continue state: M1-F09, M1-F10. M1 shows counts only.

## Success signal

- AC02 and AC03 pass on the dev environment: a tester completes a profile with Whitelist Only and finds 2 total and 2 blocking persisted for the deal and shown in the preview, finds that each obligation carries a source rule, a status and a reason, and sees a bad extract rejected with a reason at load. No baseline or target measure is stated.

## Assumptions

- The wording of obligations, source rules and reasons comes from the static extract as a build input, so stories do not assert it.
- The load failure message wording is set during the build.

## Open Questions

- Business impact and success measure for the obligations derivation: TBD, deferred by the owner (D-037).
