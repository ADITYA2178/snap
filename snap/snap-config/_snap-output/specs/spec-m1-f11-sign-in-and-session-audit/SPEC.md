---
id: SPEC-m1-f11-sign-in-and-session-audit
companions:
  - ../../context/features/m1-f11-sign-in-with-demo-credentials-session-audit.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m1-f11-sign-in-with-demo-credentials-session-audit
refs: [M1-F11-SF01, M1-F11-SF02, M1-F11-SF03]
covers: [FR-053, FR-054, FR-055]
acceptance: [M1-F11-AC01, M1-F11-AC02, M1-F11-AC03, M1-F11-AC04]
planner_rules: [BR-036, BR-037]
epic: FIBB-99157
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99157
order: 11
depends_on_specs: []
rules_touched: [BR-150, BR-362, BR-363, BR-364, BR-405, ST-40, ST-41, ST-42, VAL-110, VAL-111]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M1-F11 Sign-in with demo credentials and session audit

## Why

A mandate to meet. The Deal User must sign in to the demo environment, and every session must be recorded in the audit trail, ahead of Okta SSO in M2. Without it, the demo environment has no access control and no record of who did what. M1 is derived from the WBS and the Scope Report (D-002), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The Deal User signs in with demo credentials and starts at the Deal Calendar.
  - **success:** The sign-in screen has a username field, a password field and a Sign in button. A valid sign-in opens the Deal Calendar, whichever page the user last visited (AC01).

- **CAP-2**
  - **intent:** Every session event is on the audit record under the person who caused it.
  - **success:** A sign-in, a failed sign-in attempt and a sign-out each leave an audit record with the user, the event and a timestamp (AC02, AC04).

- **CAP-3**
  - **intent:** Nobody without a valid session gets in or gets data.
  - **success:** Invalid credentials are refused with 'Invalid username or password' and no session. A server call with no valid session is refused. A page opened without a valid session, or a session that ends, sends the user to the sign-in screen. Sign out ends the session (AC03, AC04).

## Constraints

- M1 authentication uses demo credentials, not Okta. Okta SSO is committed for M2 (PRD BR-036; the WBS wins over the Scope Report's Okta assumption, D-001, D-014). One Deal User, no role management (BR-037, D-003).
- The server denies by default: every endpoint refuses a call with no valid session and returns no data (Scope D-02).
- Demo credentials are stored in Secrets Manager only, never in the repository, and short-lived tokens are the intent (S-05, S-06). Session length and token lifetime are set during the build and no value is asserted (D-014).
- Strings are exact and tests assert them verbatim: 'Invalid username or password'. The audit record carries user, event and timestamp; further fields are set during the build (D-002).
- Product owner answers that settle the PRD: the sign-in form is a username, a password and a Sign in button for one shared demo user; the Sign out action is in the user avatar menu in the header; a page opened without a valid session sends the user to the sign-in screen; after sign-in the user always lands on the Deal Calendar (resolving the bug where the last visited page opened instead).

## Non-goals

- Okta SSO and the demo-credential fallback: M2.
- Role management and audit viewing screens.
- The tamper-evident audit log and the deal audit trail beyond session events.
- The header layout and navigation: M1-F12. The Deal Calendar content: M1-F01.
- Environment and secret setup: M1-F14. The credential values themselves.

## Success signal

- The M1 acceptance checks AC01..AC04 pass on the dev environment: a tester signs in with the demo credentials and lands on the Deal Calendar, sees 'Invalid username or password' for a wrong password with no session, finds an audit record for the sign-in, the failed attempt and the sign-out, and sees an unauthenticated call refused. No baseline or target measure is stated.

## Assumptions

- A failed attempt is audited with the entered username (never the password) and the event 'sign-in failed'; the PRD requires only that the attempt is audited.
- Sign out is in the user avatar menu in the header, as in the UI deck (D-005); the PRD names the sign-out event but not the control.

## Open Questions

- Business impact and success measure for sign-in: TBD, deferred by the owner (D-037).
