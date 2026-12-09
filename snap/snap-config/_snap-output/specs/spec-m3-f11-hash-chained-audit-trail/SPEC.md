---
id: SPEC-m3-f11-hash-chained-audit-trail
companions:
  - ../../context/features/m3-f12-hash-chained-audit-trail.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m3-f12-hash-chained-audit-trail
refs: [M3-F12-SF01, M3-F12-SF02, M3-F12-SF03, M3-F12-SF04]
covers: [FR-12, FR-460, FR-461, FR-462, FR-463, FR-464]
acceptance: [M3-F12-AC01, M3-F12-AC02]
planner_rules: []
epic: FIBB-99255
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99255
order: 41
depends_on_specs:
  - spec-m3-f10-settlement-failure-handling-and-retry
  - spec-m1-f11-sign-in-and-session-audit
  - spec-m1-f12-workflow-navigation-header-and-draft-resume
rules_touched: [BR-153, BR-154, BR-155, BR-267, BR-268, BR-269, ST-10, VAL-55, VAL-56, VAL-57]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M3-F12 Hash-chained audit trail

## Why

Provide an append-only, tamper-evident record of every material event. Session and deal audit rows become a hash chain that the application cannot rewrite, whose latest hash is anchored outside the database, and that a reviewer can check on demand. M3 is derived from non-workbook sources (D-019, S-11), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** Every state change leaves an audit row that cannot be skipped.
  - **success:** Every state change writes a pending audit row in the same database transaction as the change, and later a chained entry exists for it (FR-460, AC02). This includes session events, deal events and the failure and retry events of M3-F11.

- **CAP-2**
  - **intent:** Entries are linked so that any change shows.
  - **success:** Only the worker appends. Each entry holds the SHA-256 of the previous entry, plus the functional-requirement link and the transaction hash where relevant, starting from a genesis entry (FR-461).

- **CAP-3**
  - **intent:** The application cannot alter the record.
  - **success:** The application database user has UPDATE and DELETE revoked on audit rows, and an attempt by that user fails (FR-462).

- **CAP-4**
  - **intent:** The latest hash lives somewhere the database cannot reach.
  - **success:** At the completion of each step (1 to 13) the latest hash is anchored to S3 Object Lock in governance mode with 90-day retention, recording the step and the hash (FR-463).

- **CAP-5**
  - **intent:** A reviewer can check the record and get it out.
  - **success:** An on-demand verify job walks the chain, compares the latest hash with the anchored copy, and fails when any row is altered, deleted or re-ordered, naming the first bad row (FR-464, AC01). One API exports audit rows for a start date and an end date. There is no front end for either.

## Constraints

- Only the worker appends (FR-461); the worker, its queue and its signing are M3-F15. The api writes pending rows only.
- Retention is 90 days (D-021). S3 Object Lock runs on a real bucket in dev and QA, and a local S3-compatible store in unit tests.
- M1 audit rows stay as they are; the chain starts from a genesis entry. No audit screen or verify button is built; the M1-F12 deal audit view is unchanged.
- Product owner answers that settle the PRD: the tamper test alters a row directly in the database as a privileged user, and also deletes and re-orders rows; verify also compares with the anchored hash; export takes a start date and an end date.
- The export API and the verify job are authenticated and deny-by-default under the one-Deal-User rule (D-003).

## Non-goals

- An audit viewing screen or verify button, reconciliation (M3-F13), the traceability view (M3-F14), the worker and signing (M3-F15).
- Migrating earlier M1 audit rows into the chain, and role management.

## Success signal

- AC01 and AC02 pass on dev and QA: a tester commits a state change and finds a pending row in the same commit and later a chained entry; alters, deletes and re-orders rows directly in the database and sees verify fail and name the first bad row; sees the application user refused on UPDATE and DELETE; finds the step hashes in the S3 bucket; and exports the rows for a date range. The tamper test evidence is kept. No baseline or target measure is stated.

## Assumptions

- The form of the verify job (API or command) and the format of the export are set in the build.
- Anchoring happens when each step completes; Step 9 is the sign-off, so no extra anchor is added.

## Open Questions

- Business impact and success measure for the audit trail: TBD, deferred by the owner (D-037).
