# M3-F12 Hash-chained audit trail — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M3-F12 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99255](https://teamipreo.atlassian.net/jira/browse/FIBB-99255)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature has no screen: the export and the verify job are not on the front end.

## Cross-cutting rules

- **CC-1** The export API and the verify job are authenticated and deny-by-default under the one-Deal-User rule. An unauthenticated call returns nothing and changes nothing. (SPEC constraint; PRD D-003.)
- **CC-2** Only the worker appends chained entries. The api writes pending rows only. The worker, its queue and its signing are M3-F15. (SPEC constraints; PRD FR-461.)
- **CC-3** Each chained entry holds the SHA-256 of the previous entry, the functional-requirement link and the transaction hash where relevant. The chain starts from a genesis entry, and earlier M1 audit rows are left as they are. (SPEC CAP-2, constraints.)
- **CC-4** Anchoring uses S3 Object Lock in governance mode with 90-day retention. Dev and QA use a real bucket, and unit tests a local S3-compatible store. (SPEC constraints.)
- **CC-5** No audit screen or verify button is built, and the M1-F12 deal audit view is unchanged. Reconciliation is M3-F13 and the traceability view M3-F14. (SPEC non-goals.)
- **CC-6** The form of the verify job (API or command) and the export format are set in the build. Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence. Test data is synthetic only. (SPEC assumptions.)

## Story 1: Every state change writes a pending audit row in the same commit

**User Story**

As a reviewer, I want every change to leave a record that cannot be skipped, so that nothing material goes unrecorded.

**Context**

The api writes a pending audit row in the same database transaction as the state change. Session, deal, and failure and retry events are all covered.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a state change such as a sign-off or a trade status change
**WHEN** it is committed
**THEN** a pending audit row exists in the same commit

_Scenario 2_
**GIVEN** a state change that fails and rolls back
**WHEN** the transaction ends
**THEN** no pending audit row remains

_Scenario 3_
**GIVEN** a sign-in, a failed sign-in and a sign-out
**WHEN** they happen
**THEN** each leaves a pending audit row

_Scenario 4_
**GIVEN** a failure or a Retry of M3-F11
**WHEN** it happens
**THEN** it leaves a pending audit row

**Validations**

- The row and the change commit or fail together (CC-2).
- The api writes pending rows only.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Two changes commit at once | Each has its own pending row. |

**Out of Scope**

Chaining (story 2).

**Assumptions**

- Pending rows are chained later by the worker.

**References & Dependencies**

CC-2. PRD M3-F12 SF01, FR-460, AC02. Depends on M1-F11, M3-F11.

**Traceability:** SF M3-F12-SF01; FR FR-460; AC M3-F12-AC02; Lake rules BR-155.

## Story 2: The worker appends hash-chained entries from a genesis entry

**User Story**

As a reviewer, I want entries linked by hash, so that any change to the past shows.

**Context**

Only the worker turns pending rows into chained entries. Each entry holds the previous entry's SHA-256, the functional-requirement link and the transaction hash where relevant.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a pending audit row
**WHEN** the worker processes it
**THEN** a chained entry is appended holding the previous entry's SHA-256

_Scenario 2_
**GIVEN** an event with a chain transaction
**WHEN** its entry is viewed
**THEN** it holds the transaction hash

_Scenario 3_
**GIVEN** the first chained entry
**WHEN** it is viewed
**THEN** it follows a genesis entry
**AND** earlier M1 rows are untouched

_Scenario 4_
**GIVEN** the api
**WHEN** it tries to append a chained entry
**THEN** it is refused; only the worker appends

**Validations**

- Entries are in order and never changed (CC-3).
- Only the worker appends (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The worker is down | Pending rows wait and are chained in order when it returns. |

**Out of Scope**

The worker itself (M3-F15).

**Assumptions**

- Hashing is SHA-256 over the entry content and the previous hash.

**References & Dependencies**

CC-2, CC-3. PRD M3-F12 SF02, FR-461, AC02. Depends on story 1.

**Traceability:** SF M3-F12-SF02; FR FR-12, FR-461; AC M3-F12-AC02; Lake rules BR-154, BR-267, BR-268, ST-10.

## Story 3: The application database user cannot update or delete audit rows

**User Story**

As a reviewer, I want the application to be unable to rewrite history, so that a bug or a bad actor in the app cannot hide events.

**Context**

UPDATE and DELETE are revoked on audit rows for the application database user.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the application database user
**WHEN** it tries to update an audit row
**THEN** the attempt fails

_Scenario 2_
**GIVEN** the application database user
**WHEN** it tries to delete an audit row
**THEN** the attempt fails

_Scenario 3_
**GIVEN** the application database user
**WHEN** it inserts a pending row
**THEN** the insert succeeds

**Validations**

- Revoked grants are checked by a test (CC-3).
- Only inserts of pending rows are allowed for the app.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A migration needs to change the table structure | It runs as a separate privileged user, never as the application user. |

**Out of Scope**

The tamper test as a privileged user (story 6).

**Assumptions**

- The worker uses its own database user.

**References & Dependencies**

CC-2, CC-3. PRD M3-F12 FR-462. Depends on story 1.

**Traceability:** SF M3-F12-SF01; FR FR-462; Lake rules BR-153.

## Story 4: The latest hash is anchored to S3 Object Lock at each step's completion

**User Story**

As a reviewer, I want the latest hash kept where the database cannot reach, so that a rewritten chain is detected.

**Context**

When each step (1 to 13) completes, the latest hash is written to S3 Object Lock in governance mode with 90-day retention.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a step that completes
**WHEN** the anchor is written
**THEN** the latest hash is stored in the bucket with the step and the hash recorded

_Scenario 2_
**GIVEN** an anchored object
**WHEN** it is changed or deleted before 90 days
**THEN** Object Lock refuses a normal change or delete

_Scenario 3_
**GIVEN** sign-off at Step 9
**WHEN** it completes
**THEN** it is anchored as the Step 9 anchor, with no extra anchor

_Scenario 4_
**GIVEN** dev and QA
**WHEN** anchoring runs
**THEN** a real bucket is used; unit tests use a local store

**Validations**

- Governance mode, 90 days (CC-4).
- One anchor per step completion.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The bucket is unreachable | The anchor is retried and the missing anchor is shown by the verify job. |

**Out of Scope**

Verifying the anchor (story 6).

**Assumptions**

- The anchor holds the hash of the last entry written when the step completed.

**References & Dependencies**

CC-2, CC-4. PRD M3-F12 SF03, FR-463. Depends on story 2.

**Traceability:** SF M3-F12-SF03; FR FR-463; Lake rules BR-269.

## Story 5: One API exports audit rows for a start date and an end date

**User Story**

As a reviewer, I want to get the audit rows for a period, so that I can examine them outside the system.

**Context**

There is no front end. One API takes a start date and an end date and returns the audit rows with their hashes.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** audit rows on different days
**WHEN** the API is called with a start date and an end date
**THEN** it returns the rows within the range with their hashes

_Scenario 2_
**GIVEN** a range with no rows
**WHEN** the API is called
**THEN** it returns an empty result

_Scenario 3_
**GIVEN** an end date before the start date
**WHEN** the API is called
**THEN** it is refused

_Scenario 4_
**GIVEN** an unauthenticated call
**WHEN** the API is called
**THEN** it is refused and returns nothing

**Validations**

- Both dates are required (CC-6).
- Rows include their hashes and order.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The range spans the genesis entry | The earlier M1 rows in the range are returned as they are. |

**Out of Scope**

A screen or download button (CC-5).

**Assumptions**

- The export format is set in the build.

**References & Dependencies**

CC-1, CC-5, CC-6. PRD M3-F12 US01; user answers. Depends on story 2.

**Traceability:** FR FR-464; Lake rules VAL-57.

## Story 6: The verify job fails on any altered row, with the tamper test as evidence

**User Story**

As a reviewer, I want an on-demand check that fails when the record has been touched, so that I can trust it.

**Context**

The verify job walks the chain and compares the latest hash with the anchored copy. It is run on demand without a screen.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an untouched chain
**WHEN** the verify job runs
**THEN** it passes

_Scenario 2_
**GIVEN** a row altered directly in the database as a privileged user
**WHEN** the verify job runs
**THEN** it fails
**AND** it names the first bad row

_Scenario 3_
**GIVEN** a row deleted or two rows re-ordered
**WHEN** the verify job runs
**THEN** it fails and names the first bad row

_Scenario 4_
**GIVEN** a chain rewritten consistently so its own hashes agree
**WHEN** the verify job runs
**THEN** it fails because the latest hash differs from the anchored copy

_Scenario 5_
**GIVEN** the tamper test
**WHEN** it is run
**THEN** its evidence is kept for the proof of value

**Validations**

- The verify job reads only (CC-1).
- Alter, delete, re-order and anchor mismatch are separate cases.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The anchor for a step is missing | The job reports the missing anchor. |

**Out of Scope**

A verify button or screen (CC-5).

**Assumptions**

- The verify job form is set in the build.

**References & Dependencies**

CC-1, CC-4, CC-5. PRD M3-F12 SF04, FR-464, AC01. Depends on stories 2 and 4.

**Traceability:** SF M3-F12-SF04; FR FR-464; AC M3-F12-AC01; Lake rules VAL-55, VAL-56.
