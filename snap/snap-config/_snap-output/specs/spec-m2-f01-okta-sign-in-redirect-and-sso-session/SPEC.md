---
id: SPEC-m2-f01-okta-sign-in-redirect-and-sso-session
companions:
  - ../../context/features/m2-f01-okta-sign-in-redirect-sso-session-establishment.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
refs: [M2-F01-SF01, M2-F01-SF02, M2-F01-SF03, M2-F01-SF04, M2-F01-SF05]
covers: [FR-200, FR-201, FR-202, FR-203, FR-204, FR-205, FR-206, FR-207, FR-208, FR-209, FR-210, FR-211, FR-212, FR-213, FR-214, FR-215, FR-216, FR-217]
acceptance: [M2-F01-AC01, M2-F01-AC02, M2-F01-AC03, M2-F01-AC04, M2-F01-AC05, M2-F01-AC06]
planner_rules: [BR-100, BR-101, BR-102, BR-103]
epic: FIBB-99157
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99157
order: 15
depends_on_specs:
  - spec-m1-f11-sign-in-and-session-audit
  - spec-m1-f01-deal-calendar-browse
rules_touched: [BR-150, BR-151, BR-152, BR-356, BR-357, BR-358, BR-359, BR-360, BR-361, ST-38, ST-39, VAL-106, VAL-107, VAL-108, VAL-109]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M2-F01 Okta sign-in redirect and SSO session establishment

## Why

A mandate to meet. From M2 the Deal User must reach the Deal Calendar through the S&P Global corporate identity provider, not through demo credentials. Okta single sign-on replaces the M1 demo sign-in and keeps the session audit and deny-by-default access that M1 started. M2 is baselined from the finalized M2 workbook (D-006, D-007, D-014), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** An unauthenticated Deal User is sent to the corporate sign-in and can only start with a provisioned work email.
  - **success:** Opening the application URL with no Okta session redirects to the Okta Sign In page. Its first screen has a Username field, a 'Keep me signed in' check box and a red Next button, and no Password field. A returning user who chose 'Keep me signed in' sees the work email pre-filled and editable. Next with an empty Username keeps the user on the page with a required-field error. A valid work email is sent to Okta unchanged on screen, and a username not provisioned in Okta shows an authentication error and never reaches the SSO page (AC01, AC02).

- **CAP-2**
  - **intent:** The identity check completes without extra steps for a user with a valid Okta session, and a failed check keeps the user out.
  - **success:** An accepted username goes through the SSO service, where a brief blank page is tolerated, to the SSO page and the 'Verifying your identity' card with a 'Back to sign in' link. With a valid Okta session the check completes by itself within 5 seconds, with no one-time passcode. 'Back to sign in' returns to Okta Sign In without signing in. A failed check shows an error, does not reach the Deal Calendar and lets the user return to Okta Sign In (AC03, AC04).

- **CAP-3**
  - **intent:** A verified user gets an application session, and every call is tied to the acting user.
  - **success:** On successful verification the card shows 'Signing in to SPGlobal' and the browser goes to the application's configured sign-in return address. The return screen shows 'Completing sign-in...' while the session is established, and the whole flow from Next to the Deal Calendar completes within 15 seconds with no screen stuck on a spinner. The sign-in is audited under the acting user. Every endpoint refuses an unauthenticated call (AC05).

- **CAP-4**
  - **intent:** The Deal User lands on the Deal Calendar, stays signed in, and can sign out.
  - **success:** A completed sign-in lands on the Deal Calendar with header 'Smart Contracts for Fixed Income Bond Issuance', title 'Deal Calendar', the user's avatar top right, the user's deals in Draft and Signed status and a Create New Deal button. A browser refresh keeps the user signed in. Sign out ends the application session, returns the user to the Okta Sign In page and is audited (AC06).

## Constraints

- Okta sign-in supersedes the M1 demo-credential sign-in, and demo credentials are not kept as a fallback (PRD BR-102, D-014). The WBS and the final workbook prevail over the note that Okta is not part of the POV. After this feature the M1 username and password screen no longer exists.
- Authentication is Okta OIDC with short-lived tokens, validated as a resource server by the api role, and no token is kept in local storage (BR-101, S-06, S-10). Every endpoint denies by default, and the acting user is recorded on every write and audit entry (S-07). One Deal User, no roles (BR-100, D-003).
- The Sign In page, the SSO page and the verification screens are hosted by Okta and S&P. The application builds only the redirect, the 'Completing sign-in...' return screen, the session and the landing. The quoted strings are asserted verbatim as acceptance checks on the flow: 'Sign in with your account to access SPGlobal', 'Verifying your identity', 'Back to sign in', 'Signing in to SPGlobal', 'Completing sign-in...' and 'Smart Contracts for Fixed Income Bond Issuance'.
- Error wording is not asserted: for an empty username, an unprovisioned username and a failed identity check, only that an error is shown and the user does not progress.
- Product owner time limits, configurable: 5 seconds for the identity check with a valid session and 15 seconds for the whole flow (the PRD gives no value, D-014). Session lifetime and the duration of 'Keep me signed in' are not specified (BR-103) and are not asserted.

## Non-goals

- The password and Okta Verify steps: M2-F02.
- Roles and role management (D-003), and a demo-credential fallback.
- Okta tenant, client ID and redirect configuration, which is environment configuration (D-014).
- The Deal Calendar content beyond the landing: M1-F01.

## Success signal

- AC01..AC06 pass on the dev environment against the S&P Okta tenant (TS-001..020): a tester opens the application URL, goes through the Okta Sign In and SSO screens, lands on the Deal Calendar within 15 seconds, stays signed in after a refresh, is refused on an unprovisioned username and a failed check, and finds the sign-in and sign-out audited. No baseline or target measure is stated.

## Assumptions

- 'Keep me signed in' and the pre-filled work email are Okta-side behaviours, and the application does not store the username.
- Sign out ends the application session and sends the user to the Okta Sign In page; whether it also ends the Okta session is not specified.

## Open Questions

- Business impact and success measure for Okta sign-in: TBD, deferred by the owner (D-037).
