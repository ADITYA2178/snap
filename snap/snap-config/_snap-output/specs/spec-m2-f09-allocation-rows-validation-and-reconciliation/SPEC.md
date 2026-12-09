---
id: SPEC-m2-f09-allocation-rows-validation-and-reconciliation
companions:
  - ../../context/features/m2-f09-allocation-rows-validation-reconciliation.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m2-f09-allocation-rows-validation-reconciliation
refs: [M2-F09-SF01, M2-F09-SF02, M2-F09-SF03, M2-F09-SF04]
covers: [FR-278, FR-279, FR-280, FR-281, FR-282, FR-283, FR-284, FR-285, FR-286]
acceptance: [M2-F09-AC01, M2-F09-AC02, M2-F09-AC03, M2-F09-AC04, M2-F09-AC05]
planner_rules: [BR-122, BR-123, BR-124]
epic: FIBB-99208
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99208
order: 23
depends_on_specs:
  - spec-m2-f08-allocation-record-and-system-generated-fields
rules_touched: [BR-160, BR-166, BR-416, BR-417, BR-418, BR-419, BR-420, BR-421, BR-430, VAL-140, VAL-141, VAL-142, VAL-143, VAL-144, VAL-145, VAL-146, ST-63, ST-64, ST-65, ST-66, ST-67, ST-68]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M2-F09 Allocation rows, validation and reconciliation

## Why

A mandate to meet. Investor allocations must be captured row by row, checked, and reconciled to the final issuance amount before the deal can go on, because a wrong or unbalanced allocation would put the wrong investors or amounts on chain. M2 is baselined from the finalized M2 workbook (D-006, D-007, D-014), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The Deal User sees whether the allocations add up to the final issuance amount.
  - **success:** The Issuance inputs section holds the Final Issuance Amount: required, greater than 0, with the Termsheet currency shown beside it, and empty until filled. When the sum of the Allocation Amount column equals it, Reconciliation reports the allocation total and the target as the same figure with a MATCH badge and no difference text. Otherwise it shows a MISMATCH badge and a signed difference equal to allocation total minus target, positive for over-allocation and negative for under-allocation (AC01, AC02).

- **CAP-2**
  - **intent:** The Deal User adds and removes investor rows.
  - **success:** The rows table is empty on load and shows the empty-state message. + Add Allocation Row appends one row with all editable columns empty and removes the message. Per-row Remove deletes the row, and the last removal returns to the empty-state message, not an empty grid (AC03).

- **CAP-3**
  - **intent:** The Deal User is told exactly what is wrong in each row.
  - **success:** Row validation shows 'Required field' for an empty Investor ID, Investor Name, Allocation Amount or Investor Wallet Address, 'Numeric amount' for a non-numeric Allocation Amount, 'Amount must be greater than 0' for an amount of 0 or less, '0x + 40 hexadecimal characters' for a malformed or unprefixed Investor Wallet Address, and 'Invalid LEI format' for a malformed Investor LEI. Investor LEI is the only optional column, so it can show a format error and never a required error. The server enforces the same rules (AC04).

- **CAP-4**
  - **intent:** The Deal User cannot continue with bad rows or an unbalanced total, and is told why.
  - **success:** Continue is disabled with a stated reason while the set is not ready: 'Complete required fields in every allocation row' for a missing required value, 'Fix invalid allocation row values' for a malformed wallet or an invalid amount, and 'Allocation total must equal the final issuance amount' on a MISMATCH. A valid value in the same column re-enables Continue and clears the reason (AC05).

## Constraints

- The reconciliation difference is the allocation total minus the Final Issuance Amount, signed (PRD BR-122). Investor LEI is the only optional row column (BR-123). Continue is blocked until every row is complete and valid and the total equals the Final Issuance Amount (BR-124, amended by the product owner so that a MISMATCH blocks). The pre-deployment reconciliation gate stays in M2-F13.
- Allocation Amount is a number greater than 0, and decimals are allowed (product owner answer; the PRD had only 'Numeric amount', D-007). The whole-unit, checksummed-wallet, row-level-error and formula-injection checks of Scope D-11 and S-08 are candidate enhancements and are not baselined (D-025).
- Strings are exact and tests assert them verbatim: the seven messages and reasons listed in the capabilities, the badges MATCH and MISMATCH, and the two empty-state messages. 'Amount must be greater than 0' and the MISMATCH reason are product wording agreed with the owner and are not in the PRD.
- The empty-state message is 'No allocation rows. Add a row, or use Load Test Data to load test allocation data.' where Load Test Data is shown (non-production), and 'No allocation rows. Add a row.' in production.
- Validation runs on the server with the same messages, and the rows are persisted with the allocation record. Row values are rendered as plain text (PRD Security). If saving fails, the user stays on the step and the error message from the response is shown in a toaster. One Deal User, no roles (BR-100). Synthetic data only (S-01).
- The action bar is Back, Load Test Data and Continue (M2-F08), so the PRD's Next is Continue here.

## Non-goals

- The step frame, the identifiers and Load Test Data: M2-F08. File upload, draft persistence and versioned uploads: M2-F10.
- The pre-deployment reconciliation gate: M2-F13. On-chain registration: M2-F15.
- The whole-unit, checksum and formula-injection checks (D-025), and uniqueness of investors or wallets across rows, which the workbook does not require.

## Success signal

- AC01..AC05 pass on the dev environment (TS-090..093, TS-095), adjusted for Continue and the MISMATCH block: a tester sees MATCH with equal figures and MISMATCH with the signed difference both ways, the empty state, add and remove, every row error on every editable column, and Continue blocked with each reason, re-enabled when the value is fixed, and a direct server call with invalid rows rejected. No baseline or target measure is stated.

## Assumptions

- Until the Final Issuance Amount is valid, Reconciliation shows no MATCH or MISMATCH badge. Its 'Required field' error shows once the user leaves the field, and Continue stays blocked.
- Load Test Data stays non-production only (M2-F08), and the production empty-state message is 'No allocation rows. Add a row.', because the owner kept the recommended answer to an ambiguous reply.

## Open Questions

- Business impact and success measure for the allocation rows and reconciliation: TBD, deferred by the owner (D-037).
