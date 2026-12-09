# M1-F01 Deal Calendar browse — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M1-F01.

Epic: [FIBB-99161](https://teamipreo.atlassian.net/jira/browse/FIBB-99161)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the calendar; there are no roles or role matrix. Every endpoint behind it applies a deny-by-default authorization check, so an unauthorized call returns no deal data. (SPEC constraint; PRD D-003, section 4.1.)
- **CC-2** Message and count strings are exact and tests assert them verbatim: 'No deals match these filters'; 'Show all N deals'; header counts 'N deals', '<n> of N deals', '0 deals', '0 of N deals'; footer 'Showing x-y of <n> deals'. N is the total number of deals in the calendar and n the number after search and filters. Garbled or truncated source is built as written, not repaired.
- **CC-3** Search, Status and Governing Law filters apply together; sorting applies on top of the filtered set; pagination counts the filtered, sorted set. Search is case insensitive. (PRD BR-003, BR-004.)
- **CC-4** Status values are DRAFT and SIGNED; Stage values are TERMS, OBLIGATIONS and SETTLEMENT. A missing Issuer shows 'Not provided'. (PRD BR-001, BR-002.)

## Story 1: View all deals with stage and status

**User Story**

As a Deal User, I want to see every deal on landing with its stage and status, so that I can choose which to open or start a new one.

**Context**

The Deal Calendar is the landing screen and the entry point to the 13-step workflow. This story delivers the screen with heading, count and table. Search, filters, sorting and paging are separate stories. Until a sort is chosen, deals are listed most recently updated first.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** deals exist
**WHEN** the Deal Calendar loads
**THEN** the heading 'Deal Calendar' and sub-heading 'Open existing deals or start a new issuance workflow.' are shown
**AND** the count reads 'N deals' where N is the number of deals
**AND** the table has the six columns Deal, Issuer, Stage, Status, Updated, Action.

_Scenario 2_
**GIVEN** deals exist
**WHEN** the Deal Calendar loads
**THEN** there is one row per deal, listed most recently updated first
**AND** each row shows a DRAFT or SIGNED badge and the deal's Stage (TERMS, OBLIGATIONS or SETTLEMENT), so deals in every Stage display.

_Scenario 3_
**GIVEN** a deal has no Issuer
**WHEN** the Deal Calendar loads
**THEN** that row shows 'Not provided' in the Issuer cell.

_Scenario 4_
**GIVEN** deals exist
**WHEN** the Deal Calendar loads
**THEN** each row has an Open button in the Action cell
**AND** a Create New Deal button is displayed
**AND** no Clear filters link is displayed.

**Validations**

- Status is only DRAFT or SIGNED; Stage is only TERMS, OBLIGATIONS or SETTLEMENT (CC-4).
- The Updated cell is formatted `DD MMM YYYY, HH:mm`.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-- | :-- |
| Deals exist in all three Stages | All three Stage values display. |
| Issuer missing | 'Not provided' shown in the Issuer cell. |

**Out of Scope**

Search, Status and Governing Law controls, sorting, pagination, no-match and empty-calendar states, what the Open and Create New Deal buttons do (M1-F02), deal history and holistic view, role-based views.

**References & Dependencies**

CC-1, CC-2, CC-4. PRD M1-F01 SF01, FR-001, BR-001, BR-002, BR-005, AC01 (TS-013). Landing shows six columns and the empty state seven headers, as written in the workbook (D-007). Layout per UI deck of 18-Nov where it does not differ from the workbook (D-005). Opening a deal and creating a new one is M1-F02. Dependencies: none.

**Traceability:** SF M1-F01-SF01; FR FR-001; AC M1-F01-AC01; BR BR-001, BR-002, BR-005; Lake rules BR-152, BR-250, BR-251, BR-254, VAL-45.

## Story 2: Search deals by text

**User Story**

As a Deal User, I want to search the list by text, so that I can find a deal without scanning every row.

**Context**

Search covers deal name and issuer only. Deal Id/ISIN is not searched, because the list data carries no such column.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the list is shown
**WHEN** the user enters text contained in a deal name or an issuer
**THEN** only matching deals are listed
**AND** the count reads '<n> of N deals'
**AND** the Clear filters link appears.

_Scenario 2_
**GIVEN** the list is shown
**WHEN** the user enters the text in a different case from the stored value
**THEN** the same deals are listed as for the stored case.

_Scenario 3_
**GIVEN** the search field shows its placeholder 'Deal name, issuer,...'
**WHEN** the user enters an existing issuer
**THEN** the deal carrying it is listed and the count reads '1 of N deals'.

_Scenario 4_
**GIVEN** search text is entered
**WHEN** the user clears the text
**THEN** all N deals are listed again and the count reads 'N deals'.

**Validations**

- Search is a case-insensitive substring match on deal name and issuer only (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-- | :-- |
| Text matches no deal | Handled by the no-match state (story 4). |
| Search entered while a Status filter is active | Both apply together (CC-3). |
| Text is a part of a deal name or issuer, not the whole value | The deal is listed (substring match). |
| Text equals only a Deal Id or ISIN | Not matched; those fields are not searched. |

**Out of Scope**

What the Clear filters link does when pressed and the no-match message (story 4); searching Deal Id/ISIN.

**References & Dependencies**

CC-1, CC-2, CC-3. PRD SF02, FR-002, FR-003, BR-003, AC02, AC03 (TS-014..016). Depends on story 1.

**Traceability:** SF M1-F01-SF02; FR FR-002, FR-003; AC M1-F01-AC02, M1-F01-AC03; BR BR-003, BR-004; Lake rules BR-252, BR-253, VAL-45.

## Story 3: Filter by Status and see Governing Law fixed

**User Story**

As a Deal User, I want to filter deals by Status and see Governing Law fixed to German Law, so that I can narrow the list to DRAFT or SIGNED deals.

**Context**

Governing Law is shown but disabled, with German Law as the default; German Law is the only value in the POV (D-009).

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the list is shown
**WHEN** the user opens the Status dropdown
**THEN** exactly All, DRAFT and SIGNED are offered
**AND** All is selected by default.

_Scenario 2_
**GIVEN** the list is shown
**WHEN** the user selects DRAFT or SIGNED
**THEN** only deals with that badge are listed
**AND** the count reads '<n> of N deals'.

_Scenario 3_
**GIVEN** DRAFT or SIGNED is selected
**WHEN** the user selects All
**THEN** all N deals are listed and the count reads 'N deals'.

_Scenario 4_
**GIVEN** the Deal Calendar is shown
**WHEN** the Governing Law dropdown is viewed
**THEN** it is disabled with German Law as the default value.

**Validations**

- Status offers exactly All, DRAFT, SIGNED. Governing Law cannot be changed by the user.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-- | :-- |
| Status filter combined with search text | Both apply together (CC-3). |

**Out of Scope**

Other Governing Law values and Germany-only venue changes (CR-05, D-009); Clear filters and the no-match state (story 4); sorting by Governing Law (story 5).

**Assumptions**

- The Governing Law dropdown offers only German Law (SPEC assumption; source text truncated and built as written).

**References & Dependencies**

CC-1, CC-2, CC-3, CC-4. PRD SF03, SF04, FR-004, FR-005, AC04, AC05 (TS-017..020). Depends on story 1.

**Traceability:** SF M1-F01-SF03, M1-F01-SF04; FR FR-004, FR-005; AC M1-F01-AC04, M1-F01-AC05; BR BR-004; Lake rules BR-253, VAL-44, VAL-46.

## Story 4: Recover from filters: Clear filters and no-match state

**User Story**

As a Deal User, I want to reset my search and filters in one action and to be told when nothing matches, so that I can tell whether filters are hiding deals and get them back.

**Context**

Covers both recovery controls: the Clear filters link and the 'Show all N deals' button on the no-match state. Both restore the full list.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a search or filter is active
**WHEN** the user presses Clear filters
**THEN** in one action the search is cleared, both dropdowns are reset to All, all N deals are listed and the count reads 'N deals'
**AND** the list returns to page 1 and the current sort is unchanged
**AND** the Clear filters link is no longer displayed.

_Scenario 2_
**GIVEN** no search or filter is active
**WHEN** the list is viewed
**THEN** the Clear filters link is not displayed.

_Scenario 3_
**GIVEN** the active search text and filters match no deal
**WHEN** the list refreshes
**THEN** no rows are listed
**AND** 'No deals match these filters' is shown with the detail line `No deals match "<search text>" with Status <value> and Governing Law <value>.`
**AND** the count reads '0 of N deals'.

_Scenario 4_
**GIVEN** the no-match state is shown
**WHEN** the user presses 'Show all N deals'
**THEN** all N deals are listed, the count reads 'N deals', Search is empty and both dropdowns are on All.

**Validations**

- Clear filters is displayed only while a search or filter is active (FR-007).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-- | :-- |
| Only Status is set to a value (no search text) | Treated as an active filter: Clear filters is displayed. |

**Out of Scope**

Empty calendar (story 8); pagination controls beyond returning to page 1.

**References & Dependencies**

CC-1, CC-2, CC-3. PRD SF05, SF06, FR-006, FR-007, AC06, AC07 (TS-021, TS-022). Depends on stories 2 and 3.

**Traceability:** SF M1-F01-SF05, M1-F01-SF06; FR FR-006, FR-007; AC M1-F01-AC06, M1-F01-AC07; BR BR-004; Lake rules BR-253, VAL-45.

## Story 5: Sort the list by column

**User Story**

As a Deal User, I want to sort the list by column, so that I can order deals the way I need.

**Context**

Sortable headers are Deal, Issuer, Governing Law, Stage, Status, Updated. Governing Law is sortable though not among the six landing columns (BR-005, as written in the workbook). Unsorted means most recently updated first.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the list is shown
**WHEN** the user clicks a sortable header repeatedly
**THEN** it cycles ascending, descending, unsorted
**AND** the sort indicator matches the current state
**AND** the unsorted state lists deals most recently updated first.

_Scenario 2_
**GIVEN** the list is sorted by Stage
**WHEN** the sort is ascending
**THEN** deals are ordered TERMS, OBLIGATIONS, SETTLEMENT
**AND** descending reverses that order.

_Scenario 3_
**GIVEN** rows with 'Not provided' in the sorted column
**WHEN** the list is sorted ascending or descending
**THEN** those rows are placed after all rows with a value.

_Scenario 4_
**GIVEN** a search or filter is active
**WHEN** the user sorts
**THEN** only the filtered deals are listed, ordered by the sort.

**Validations**

- Sortable headers are exactly Deal, Issuer, Governing Law, Stage, Status, Updated.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-- | :-- |
| Sorting on Issuer with missing values | Missing rows after rows with a value, in both directions (BR-002). |
| Sorting an empty calendar | No error (story 8). |

**Out of Scope**

Multi-column sort; sort across pages (story 7).

**References & Dependencies**

CC-1, CC-3, CC-4. PRD SF07, FR-008, BR-002, AC08 (TS-023..025). Depends on story 1.

**Traceability:** SF M1-F01-SF07; FR FR-008; AC M1-F01-AC08; BR BR-002, BR-004; Lake rules BR-251, BR-253, BR-254.

## Story 6: Page through the deal list

**User Story**

As a Deal User, I want the list paged, so that I can browse a long list without losing my place.

**Context**

Applies when there are more matching deals than fit one page. Default is 20 rows per page; rows-per-page options are 10, 20 and 50.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** more matching deals than one page of 20
**WHEN** the calendar loads
**THEN** page 1 is shown with 20 rows and a pagination control
**AND** 'Showing x-y of <n> deals' is displayed, n being the filtered count.

_Scenario 2_
**GIVEN** the user is on the first or last page
**WHEN** the control is viewed
**THEN** Previous is disabled on the first page and Next is disabled on the last page
**AND** both are enabled on a page in between.

_Scenario 3_
**GIVEN** more than one page
**WHEN** the user selects a page directly
**THEN** that page is shown with the matching 'Showing x-y of <n> deals'.

_Scenario 4_
**GIVEN** more than one page
**WHEN** the user changes rows-per-page to 10, 20 or 50
**THEN** the list shows that number of rows per page with the matching 'Showing x-y of <n> deals'.

_Scenario 5_
**GIVEN** all matching deals fit on one page
**WHEN** the list is shown
**THEN** no pagination control is displayed.

**Validations**

- Rows-per-page offers exactly 10, 20, 50; default 20.
- The footer follows CC-2, with n the filtered count.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-- | :-- |
| First page, last page | Previous or Next disabled respectively. |
| Calendar empty | No pagination control (story 8). |

**Out of Scope**

Interaction of paging with search, filter, sort and open/close (story 7).

**References & Dependencies**

CC-1, CC-2, CC-3. PRD SF08, FR-009, AC10 (TS-033..041, part). Depends on story 1.

**Traceability:** SF M1-F01-SF08; FR FR-009; AC M1-F01-AC10; Lake rules VAL-45, VAL-47.

## Story 7: Keep paging consistent with search, filter, sort and open/close

**User Story**

As a Deal User, I want paging to stay correct when I narrow, sort or open a deal, so that I never lose my place or see a deal twice.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the user is on a page other than page 1
**WHEN** search or a filter narrows the results
**THEN** page 1 of the narrowed results is shown
**AND** the footer shows the filtered count n while the header shows '<n> of N deals'.

_Scenario 2_
**GIVEN** more than one page
**WHEN** the user sorts
**THEN** the whole result set is ordered across pages
**AND** no deal appears on two pages.

_Scenario 3_
**GIVEN** the user is on a given page
**WHEN** the user opens a deal and closes it to return to the calendar
**THEN** the same page is shown.

**Validations**

- Pagination counts the filtered, sorted set (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-- | :-- |
| Narrowed result fits one page | No pagination control (story 6). |

**Out of Scope**

Opening and creating a deal (M1-F02).

**References & Dependencies**

CC-1, CC-2, CC-3. PRD FR-009, AC10 (TS-033..041, part). Depends on stories 2, 3, 5, 6. Scenario 3 is only testable once M1-F02 opening is built; M1-F02 owns open/close behaviour, this story owns the retained page.

**Traceability:** SF M1-F01-SF08; FR FR-009; AC M1-F01-AC10; BR BR-004; Lake rules BR-253, VAL-45.

## Story 8: Empty calendar state

**User Story**

As a Deal User, I want a clear empty state when there are no deals, so that I know there is nothing to show and not a filter problem.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** no deals exist
**WHEN** the calendar loads
**THEN** the heading and sub-heading are shown
**AND** the empty table keeps all seven column headers with no Open button
**AND** the count reads '0 deals'.

_Scenario 2_
**GIVEN** no deals exist
**WHEN** the calendar loads
**THEN** Search is empty, dropdowns are on All, no Clear filters link is displayed and no filter-implying message is shown.

_Scenario 3_
**GIVEN** no deals exist
**WHEN** the user sorts, searches or filters
**THEN** no error is raised.

_Scenario 4_
**GIVEN** no deals exist
**WHEN** the calendar loads
**THEN** Create New Deal is displayed and enabled.

**Validations**

- Count string is '0 deals' (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-- | :-- |
| No deals, pagination | No pagination control (story 6). |

**Out of Scope**

What Create New Deal does (M1-F02).

**References & Dependencies**

CC-1, CC-2. PRD SF09, FR-010, BR-005, AC09 (TS-029..032). Seven headers in the empty state versus six columns on landing is as written in the workbook (D-007). Depends on story 1; scenario 3 needs stories 2, 3, 5.

**Traceability:** SF M1-F01-SF09; FR FR-010; AC M1-F01-AC09; BR BR-005; Lake rules BR-254, VAL-45.
