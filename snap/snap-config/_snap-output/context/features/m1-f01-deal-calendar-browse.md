---
type: Feature
title: "Deal Calendar browse"
slug: m1-f01-deal-calendar-browse
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M1-F01
release: M1
origin: snapct-intake
owner: needs-confirmation
---

# Deal Calendar browse

## 1. Purpose and scope

The Deal Calendar is the landing screen. It gives the Deal User one list of all deals that can be searched, filtered, sorted and paged, so an existing deal is found quickly. The planned workbook is the final M1 workbook (D-006).

**In scope**
- Heading, sub-heading, result count, table columns, status and stage badges, `Not provided` placeholder (M1-F01-SF01).
- Search by text (SF02), Status filter (SF03), Governing Law filter (SF04).
- No-match state with Show all button (SF05), Clear filters link (SF06).
- Sorting (SF07), pagination (SF08), empty calendar state (SF09).
- Display of the Open button and the Create New Deal button. Their actions belong to M1-F02.

**Out of scope**
- Deal history and holistic view (Scope D-03, not in the M1 workbook, D-007).
- Role-based view-only access (D-003).
- Opening a deal and creating a deal (M1-F02).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Views, searches, filters, sorts and pages the deal list. This is the only user; there are no roles (D-003, BR-150). |

## 3. Feature journeys

#### UJ-32: Find a deal in the list
scope: feature
feature: m1-f01-deal-calendar-browse

**Actor:** Deal User · **Goal:** Locate an existing deal without scanning every row.

1. The Deal User opens the Deal Calendar.
2. The system shows the heading, sub-heading, `N deals`, the table and Create New Deal. Clear filters is not shown.
3. The Deal User types search text, picks a Status, or clicks a column header.
4. The system narrows or orders the list and shows `<n> of N deals` while a search or filter is active.
5. The Deal User presses Open on the wanted row.

**Alternate paths**
- At step 3: the Deal User clears the search text → the system restores all N deals and `N deals`.
- At step 3: the Deal User clicks a sorted header again → the sort cycles ascending, descending, unsorted.

**Error paths**
- At step 4: no deal matches → see UJ-33.

```mermaid
flowchart LR
  A[Open calendar] --> B[Search / filter / sort] --> C[Narrowed list] --> D[Open deal]
```

#### UJ-33: Recover from a no-match result
scope: feature
feature: m1-f01-deal-calendar-browse

**Actor:** Deal User · **Goal:** Return to the full list after filters hide every deal.

1. The Deal User enters search text or a Status that matches no deal.
2. The system lists no rows, shows `No deals match these filters` with a detail line, and `0 of N deals`.
3. The Deal User presses `Show all N deals`.
4. The system restores all N deals and `N deals`, empties Search and sets both dropdowns to All.

**Alternate paths**
- At step 3: the Deal User presses Clear filters instead → the system clears search, resets both dropdowns to All, restores all N deals and hides the link.

**Error paths**
- None. The no-match state is the handled condition.

```mermaid
flowchart LR
  A[No match] --> B[Show all or Clear filters] --> C[Full list]
```

#### UJ-34: Page through a long list
scope: feature
feature: m1-f01-deal-calendar-browse

**Actor:** Deal User · **Goal:** Move through more deals than fit on one page.

1. The system shows page 1 with a pagination control and `Showing x-y of N deals`.
2. The Deal User uses Next, Previous, a page number, or changes rows-per-page.
3. The system shows the selected page. Previous and Next are enabled or disabled at the boundaries.

**Alternate paths**
- At step 2: the Deal User opens a deal and closes it → the system shows the page the user left.
- At step 2: the Deal User narrows the result set → the system returns to page 1.

**Error paths**
- At step 1: all matches fit one page → the system shows no pagination control.

```mermaid
flowchart LR
  A[Page 1] --> B[Change page or size] --> C[Selected page]
```

#### UJ-35: See an empty calendar
scope: feature
feature: m1-f01-deal-calendar-browse

**Actor:** Deal User · **Goal:** Understand that no deals exist yet, and start one.

1. The Deal User opens the Deal Calendar with no deals.
2. The system shows heading, sub-heading, an empty table body with all column headers, `0 deals`, empty Search, dropdowns on All, and an enabled Create New Deal button.
3. The Deal User uses Create New Deal (M1-F02).

**Alternate paths**
- At step 2: the Deal User sorts, searches or filters → the system raises no error.

**Error paths**
- At step 2: none. No filter-implying message and no Clear filters link appear.

```mermaid
flowchart LR
  A[No deals] --> B[Empty table + 0 deals] --> C[Create New Deal]
```

## 4. Functional requirements

#### FR-555: Display the deal list
The Deal User can see the landing list on opening the calendar. Realizes UJ-32. Planner ref: FR-001 (M1-F01-SF01); acceptance M1-F01-AC01.

**Consequences (testable):**
- Heading reads `Deal Calendar`; sub-heading reads `Open existing deals or start a new issuance workflow.`
- The count reads `N deals`.
- The table has columns Deal, Issuer, Stage, Status, Updated, Action, one row per deal.
- Each row shows a DRAFT or SIGNED badge and a Stage of TERMS, OBLIGATIONS or SETTLEMENT.
- Each row has an Open button in the Action cell.
- A missing Issuer shows `Not provided`.
- A Create New Deal button is shown.
- Clear filters is not shown.

Rules: BR-250, BR-251, BR-254, VAL-45, BR-152

#### FR-556: Search the list
The Deal User can narrow the list by typing search text. Realizes UJ-32. Planner ref: FR-002 (M1-F01-SF02); acceptance M1-F01-AC02.

**Consequences (testable):**
- Only deals matching the text are listed.
- The count reads `<n> of N deals`.
- The Clear filters link appears.
- Clearing the text restores all N deals and `N deals`.

Rules: BR-252, BR-253, VAL-45

#### FR-557: Searchable fields
The Deal User can search by deal name and issuer. Deal Id and ISIN are not searched. Realizes UJ-32. Planner ref: FR-003 (M1-F01-SF02); acceptance M1-F01-AC03.

**Consequences (testable):**
- Entering an existing issuer lists the deal that carries it and the count reads `1 of N deals`.
- The search placeholder reads `Deal name, issuer,...` as written in the workbook.

Rules: BR-252

#### FR-558: Filter by Status
The Deal User can filter the list by Status. Realizes UJ-32. Planner ref: FR-004 (M1-F01-SF03); acceptance M1-F01-AC04.

**Consequences (testable):**
- The Status dropdown offers exactly All, DRAFT, SIGNED, with All selected.
- Selecting DRAFT or SIGNED lists only deals with that badge and the count reads `<n> of N deals`.
- Selecting All restores all N deals and `N deals`.

Rules: VAL-44, BR-253

#### FR-559: Governing Law filter
The Deal User sees a Governing Law dropdown that cannot be changed. Realizes UJ-32. Planner ref: FR-005 (M1-F01-SF04); acceptance M1-F01-AC05.

**Consequences (testable):**
- The Governing Law dropdown is disabled.
- Its default value is German Law (source text truncated, Q-75).

Rules: VAL-46, BR-253

#### FR-560: No-match state
The Deal User sees a no-match state when no deal matches the search and filters. Realizes UJ-33. Planner ref: FR-006 (M1-F01-SF05); acceptance M1-F01-AC06.

**Consequences (testable):**
- No rows are listed.
- `No deals match these filters` is shown with a detail line naming the search text and the active Status and Governing Law filters.
- The count reads `0 of N deals`.
- A `Show all N deals` button is shown.
- Pressing it restores all N deals, `N deals`, empty Search and both dropdowns on All.

Rules: VAL-45

#### FR-561: Clear filters
The Deal User can clear all search and filters in one action while a search or filter is active. Realizes UJ-33. Planner ref: FR-007 (M1-F01-SF06); acceptance M1-F01-AC07.

**Consequences (testable):**
- Clear filters is shown only while a search or filter is active (source wording garbled).
- One press clears the search, resets both dropdowns to All, restores all N deals and `N deals`.
- The link is hidden afterwards.

Rules: BR-253, VAL-45

#### FR-562: Sort the list
The Deal User can sort by a column header. Realizes UJ-32. Planner ref: FR-008 (M1-F01-SF07); acceptance M1-F01-AC08.

**Consequences (testable):**
- The sortable headers are Deal, Issuer, Governing Law, Stage, Status, Updated.
- Successive clicks cycle ascending, descending, unsorted, with a matching sort indicator.
- Rows with `Not provided` are placed after all rows with a value.
- Sorting applies on top of active search and filters.
- Sorting orders the whole result set across pages.

Rules: BR-251, BR-253, BR-254

#### FR-563: Paginate the list
The Deal User can page through the list. Realizes UJ-34. Planner ref: FR-009 (M1-F01-SF08); acceptance M1-F01-AC10.

**Consequences (testable):**
- Page 1 is the default and a pagination control is shown with `Showing x-y of N deals`.
- Previous and Next are enabled or disabled correctly at the first and last page.
- The Deal User can select a page directly and change rows-per-page (default 20 rows, options 10, 20, 50).
- Narrowing the result set returns to page 1.
- No deal appears on two pages.
- The current page is kept after a deal is opened and closed.
- No pagination control is shown when all matches fit one page or the calendar is empty.

Rules: VAL-47, VAL-45

#### FR-564: Empty calendar state
The Deal User sees a clear empty state when no deals exist. Realizes UJ-35. Planner ref: FR-010 (M1-F01-SF09); acceptance M1-F01-AC09.

**Consequences (testable):**
- Heading and sub-heading are shown.
- The table body is empty and keeps all column headers (seven, see BR-254), with no Open button.
- The count reads `0 deals`.
- Search is empty, both dropdowns are on All, no Clear filters link and no filter-implying message are shown.
- Sorting, searching and filtering raise no error.
- Create New Deal is displayed and enabled.

Rules: BR-254, VAL-45

## 5. Business rules this feature owns

- BR-250 Deal Status values are DRAFT and SIGNED. Stage values are TERMS, OBLIGATIONS and SETTLEMENT (planner BR-001).
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-BR-001
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-251 Where Issuer or the sorted column value is missing, the row shows `Not provided`. In sorting, such rows are placed after all rows with a value (planner BR-002).
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-BR-002
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-252 Search is case insensitive (planner BR-003).
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-BR-003
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-253 Search, Status and Governing Law filters apply together. Sorting applies on top of them (planner BR-004).
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-BR-004
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-254 The landing table has six columns, the empty-state table has seven column headers, and Governing Law is sortable but not among the six. This is recorded as written in the workbook (planner BR-005, D-007).
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-BR-005
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-44 The Status dropdown offers exactly All, DRAFT and SIGNED, with All as the default (planner FR-004).
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-45 Message and count strings are exact, as listed in the table below (planner Validations).
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

| Where | Exact text |
|---|---|
| Count, all deals | `N deals` |
| Count, narrowed | `<n> of N deals` |
| Count, no deals | `0 deals` |
| Count, no match | `0 of N deals` |
| No-match heading | `No deals match these filters` |
| Show all button | `Show all N deals` |
| Page range | `Showing x-y of N deals` |
| Missing value | `Not provided` |

- VAL-46 The Governing Law dropdown is disabled and its default is German Law (planner FR-005, truncated in source, Q-75).
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-47 On the first page Previous is disabled. On the last page Next is disabled. No page control is shown when all matches fit one page (planner AC-10).
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-AC10
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-119 When deals exist and the calendar loads → it shows heading, sub-heading, `N deals`, six columns, a badge and Stage per row, `Not provided` for a missing issuer, an Open button per row, Create New Deal, and no Clear filters link.
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-120 When the user searches by deal name or issuer in any case → only matching deals are listed, the count reads `<n> of N deals` and Clear filters appears; clearing the text restores all N deals and `N deals`.
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-121 When an existing issuer is entered in Search → the deal carrying it is listed and the count reads `1 of N deals`.
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-122 When the user selects DRAFT or SIGNED → only deals with that badge are listed and the count reads `<n> of N deals`; selecting All restores all N deals and `N deals`.
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-123 When the Governing Law dropdown is viewed → it is disabled with German Law as the default.
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-124 When a search or filter is active and the user presses Clear filters → in one action search is cleared, dropdowns reset to All, all N deals and `N deals` are restored and the link is hidden.
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-AC07
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-125 When a sortable header is clicked repeatedly → it cycles ascending, descending, unsorted with the matching indicator, and sorting applies on top of active filters.
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-AC08
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-126 When a column is sorted and some rows have `Not provided` → those rows are placed after rows with values.
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-AC08
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-127 When there are more deals than one page and the user pages, narrows, sorts, or opens and closes a deal → page 1 is the default, narrowing returns to page 1, sort orders the whole set with no deal on two pages, and the current page is kept after open and close.
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-AC10
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

None recorded.

## 9. Exceptions and error handling

- SC-128 When search text and filters match no deal → no rows are listed, `No deals match these filters` shows with a detail line naming the search text and active Status and Governing Law filters, the count reads `0 of N deals`, and `Show all N deals` restores all N deals, `N deals`, empty Search and both dropdowns on All.
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-AC06
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-129 When no deals exist → heading and sub-heading show, the empty table keeps all seven column headers with no Open button, the count reads `0 deals`, Search is empty, dropdowns are on All, and no Clear filters link or filter-implying message shows.
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-AC09
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-130 When the user sorts, searches or filters an empty calendar → no error is raised and Create New Deal stays displayed and enabled.
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-AC09
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- This feature has no dependencies. M1-F02 and M2-F11 depend on it.
- The final workbook wins over the 18-Nov UI deck where they differ (D-005, D-006).
- The API and backend are not specified in the final workbook (D-007). Scope D-03 requires the deal to be persisted and deal events audited.
- Access is for the authenticated Deal User only (BR-152, D-003).

**Open questions**
- Q-75 [NEEDS HUMAN INPUT] The Governing Law dropdown text is truncated in the source. Which options does it hold besides German Law?
  feature: m1-f01-deal-calendar-browse
  source: plan:02-master-prd/Master_PRD.md#M1-F01-FR-005

**Decisions**
- Resolved Q-71: Search covers deal name and issuer only, as a case-insensitive substring match; Deal Id and ISIN are not searched (product owner, via spec-m1-f01-deal-calendar-browse).
  feature: m1-f01-deal-calendar-browse
- Resolved Q-72: The landing table shows six columns and the empty state seven headers, with Governing Law sortable, recorded as written in the workbook (product owner, via spec-m1-f01-deal-calendar-browse).
  feature: m1-f01-deal-calendar-browse
- Resolved Q-73: Clear filters is shown only while a search or filter is active (product owner, via spec-m1-f01-deal-calendar-browse).
  feature: m1-f01-deal-calendar-browse
- Resolved Q-74: Status values are DRAFT and SIGNED and Stage values TERMS, OBLIGATIONS and SETTLEMENT (product owner, via spec-m1-f01-deal-calendar-browse).
  feature: m1-f01-deal-calendar-browse
- Resolved Q-76: Rows-per-page defaults to 20 with options 10, 20 and 50 (product owner, via spec-m1-f01-deal-calendar-browse).
  feature: m1-f01-deal-calendar-browse
