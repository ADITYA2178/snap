---
id: SPEC-m3-f03-issuance-sign-off-and-terms-lock
companions: []
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
epic: FIBB-99223
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99223
order: 33
depends_on_specs:
  - spec-m3-f01-review-step
  - spec-m3-f02-obligations-resolution-and-overrides
rules_touched: []
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M3-F04 Issuance sign-off and terms lock

## Why

A mandate to meet. The contract must be generated from exactly the terms the Deal User approved, and the approval must be provable afterwards. Sign-off is the one deliberate act that freezes the terms: it records who approved, when, and a hash of the terms, and locks the deal so nothing can change behind the approval. M3 is derived from non-workbook sources (D-003, D-013, D-024), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** Signing is a deliberate act by an identified user.
  - **success:** 'Sign and Lock' is disabled until the governance acknowledgement is checked and is enabled once it is checked. The signer name comes from the logged-in user and cannot be edited (AC01, AC02).

- **CAP-2**
  - **intent:** The approval is recorded and the approved terms can be proven.
  - **success:** Signing records the signer, the UTC timestamp and the SHA-256 terms hash. The hash covers the stored values of the five deal-setup steps (Termsheet, Jurisdictional Profile, Stakeholders, Transfer Controls and Allocation) in a fixed order, and recomputing it from the stored terms gives the same value. The screen shows the three values read-only, with the hash labelled 'Termsheet SHA' and shown as 64 hexadecimal characters (AC02, AC04).

- **CAP-3**
  - **intent:** Nothing changes after the approval.
  - **success:** Signing sets the deal Status to SIGNED. Every upstream step becomes read-only with 'This step is locked after the deal is signed off.', the server rejects writes to the locked steps, and the Edit links on Review are disabled. The deal cannot be reopened or signed again (AC03).

- **CAP-4**
  - **intent:** A deal with unmet obligations cannot be signed.
  - **success:** An open mandatory obligation blocks sign-off. The server refuses the attempt with a stated reason, and nothing is recorded or locked.

## Constraints

- One Deal User signs. There is no role model, no multi-party or role-based signers and no non-signer denial (D-003, D-024). The acting user is recorded and every endpoint is deny-by-default. The signing, the hash and the lock are written in one commit with their audit row.
- 'Termsheet SHA', 'Sign and Lock' and 'This step is locked after the deal is signed off.' are asserted verbatim. The acknowledgement text, the refusal reason wording and the timestamp format are not asserted. The hash is SHA-256 with controls included (BR-207).
- There are no blocked, ready and completed screens. The price-required-before-sign-off rule is withdrawn (FR-421, D-024). The Code Preview comes before Sign-off, and its behaviour is decided in M3-F05.
- Product owner answers that settle the PRD: the preview comes first and Sign-off follows, overriding FR-422 and AC05; the hash scope is the five steps; a signed deal is final and the sentence that a change requires a new hash is not built; the label is 'Termsheet SHA'.

## Non-goals

- Multi-party signature collection and role-based signers.
- Reopening or re-signing a signed deal, and a new hash after a change.
- The Code Preview and its export (M3-F05) and the Review step (M3-F01).
- Sign-off states in the UI.

## Success signal

- AC01 to AC04 pass on the dev environment: a tester sees Sign and Lock disabled until the acknowledgement is checked, signs with the logged-in user, finds the signer, UTC timestamp and 'Termsheet SHA' recorded, recomputes the same hash from the stored terms, is refused while a mandatory obligation is open, and finds every upstream step read-only with the lock message. No baseline or target measure is stated.

## Assumptions

- The deal Status values Draft and Signed are those of M1-F02.
- The allocation is final when the deal is signed off (M2-F15), so no allocation re-upload is possible afterwards.

## Open Questions

- Business impact and success measure for sign-off: TBD, deferred by the owner (D-037).
