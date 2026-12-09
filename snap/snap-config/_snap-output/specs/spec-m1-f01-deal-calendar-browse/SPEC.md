---
id: SPEC-m1-f01-deal-calendar-browse
companions:
  - ../../context/features/m1-f01-deal-calendar-browse.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m1-f01-deal-calendar-browse
refs: [M1-F01-SF01, M1-F01-SF02, M1-F01-SF03, M1-F01-SF04, M1-F01-SF05, M1-F01-SF06, M1-F01-SF07, M1-F01-SF08, M1-F01-SF09]
covers: [FR-001, FR-002, FR-003, FR-004, FR-005, FR-006, FR-007, FR-008, FR-009, FR-010]
acceptance: [M1-F01-AC01, M1-F01-AC02, M1-F01-AC03, M1-F01-AC04, M1-F01-AC05, M1-F01-AC06, M1-F01-AC07, M1-F01-AC08, M1-F01-AC09, M1-F01-AC10]
planner_rules: [BR-001, BR-002, BR-003, BR-004, BR-005]
epic: FIBB-99161
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99161
order: 1
depends_on_specs: []
rules_touched: [BR-152, BR-250, BR-251, BR-252, BR-253, BR-254, VAL-44, VAL-45, VAL-46, VAL-47]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M1-F01 Deal Calendar browse

## Why

A mandate to meet and a pain to solve. The Smart Contract Orchestrator PoV for S&P Global needs a landing screen where the Deal User (the single POV user) sees every deal and finds an existing one fast, before opening it or starting a new issuance. Without it the 13-step workflow has no entry point. M1 is baselined from the finalized M1 workbook (D-006).

## Capabilities

- **CAP-1**
  - **intent:** The Deal User can see all deals on landing, with their stage and status, to choose which to open or to start a new one.
  - **success:** Heading, sub-heading, 'N deals' count, columns Deal, Issuer, Stage, Status, Updated, Action, one row per deal with DRAFT or SIGNED badge, Stage TERMS/OBLIGATIONS/SETTLEMENT, 'Not provided' for a missing issuer, an Open button per row, Create New Deal, and no Clear filters link (AC01).

- **CAP-2**
  - **intent:** The Deal User can narrow the list by search text and Status, with Governing Law shown fixed, and reset all of it in one action, to find a deal without scanning every row.
  - **success:** Case-insensitive substring search on deal name and issuer lists only matches, count reads '<n> of N deals' and Clear filters appears; Status offers exactly All, DRAFT, SIGNED (All default); Governing Law is disabled on German Law; Clear filters in one action clears search, resets dropdowns to All, returns to page 1 with sort unchanged, restores 'N deals' and hides itself (AC02, AC03, AC04, AC05, AC07).

- **CAP-3**
  - **intent:** The Deal User can sort the list by column to order deals the way they need.
  - **success:** Each header (Deal, Issuer, Governing Law, Stage, Status, Updated) cycles ascending, descending, unsorted with a matching indicator; unsorted means most recently updated first; Stage sorts in workflow order TERMS, OBLIGATIONS, SETTLEMENT (descending reverses); 'Not provided' rows come after rows with a value; sort applies on top of active filters (AC08).

- **CAP-4**
  - **intent:** The Deal User can page through a long list without losing place.
  - **success:** Page 1 by default at 20 rows per page (options 10, 20, 50) with 'Showing x-y of <n> deals', n being the filtered count; Previous/Next enabled and disabled correctly at the boundaries; direct page selection and rows-per-page change work; narrowing returns to page 1; sort orders the whole set with no deal on two pages; the current page is kept after a deal is opened and closed; no control shows when all matches fit one page or the calendar is empty (AC10).

- **CAP-5**
  - **intent:** The Deal User can tell whether filters or a lack of data are hiding deals, and recover from either.
  - **success:** With no match: no rows, 'No deals match these filters', a detail line reading `No deals match "<search text>" with Status <value> and Governing Law <value>.`, '0 of N deals', and 'Show all N deals' restoring everything. With no deals at all: headers and sub-heading shown, no Open button, '0 deals', no filter message, no error on sort/search/filter, Create New Deal displayed and enabled (AC06, AC09).

## Constraints

- One Deal User, no roles or RBAC (D-003); every endpoint passes a deny-by-default authorization check, so view-only role variants are never built.
- Where the final workbook, the UI deck and the older QA pack differ, the workbook wins (D-005..D-007). Garbled or truncated source is built as written, not repaired.
- Status values are fixed to DRAFT and SIGNED and Stage values to TERMS, OBLIGATIONS and SETTLEMENT (PRD BR-001); so are the exact message strings in AC01..AC10, which tests assert verbatim. The Updated column shows `DD MMM YYYY, HH:mm`.
- Search, Status and Governing Law filters apply together; sorting applies on top of them; search ignores case (PRD BR-003, BR-004). Pagination therefore counts the filtered, sorted set.

## Non-goals

- Deal history and holistic deal view: not in the M1 workbook (Scope D-03, D-007).
- Role-based or view-only access: not applicable to the POV (D-003).
- Opening an existing deal and creating a new one: separate spec (M1-F02); this spec only shows the Open and Create New Deal controls.
- Governing Law other than German Law, and Germany-only venue changes (CR-05): not adopted (D-009).

## Success signal

- Scenarios TS-013..025 and TS-029..041 pass on the dev environment, and a tester finds a given deal by search, filter, sort and paging with no error in the empty and no-match states. No baseline or target measure is stated for the calendar itself.

## Assumptions

- Governing Law dropdown offers only German Law (inferred from "disabled, default German Law"); other truncated source text is built as written (D-006).
- Search covers deal name and issuer only; the Deal Id/ISIN mention in TS-016 and WBS Sprint 2 is not built, since the list data carries no such column.
- Landing shows six columns, the empty state seven headers, and Governing Law is sortable; recorded as written in the workbook (BR-005, D-007).

## Open Questions

- Business impact, and the success measure with baseline and target, for the calendar: TBD, deferred by the owner (D-037).
