---
id: SPEC-m2-f02-okta-password-and-okta-verify-mfa
companions:
  - ../../context/features/m2-f02-okta-password-okta-verify-mfa-authentication.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m2-f02-okta-password-okta-verify-mfa-authentication
refs: [M2-F02-SF01, M2-F02-SF02, M2-F02-SF03, M2-F02-SF04, M2-F02-SF05]
covers: [FR-218, FR-219, FR-220, FR-221, FR-222, FR-223, FR-224, FR-225, FR-226, FR-227, FR-228, FR-229, FR-230, FR-231, FR-232]
acceptance: [M2-F02-AC01, M2-F02-AC02, M2-F02-AC03, M2-F02-AC04]
planner_rules: [BR-104, BR-105]
epic: FIBB-99157
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99157
order: 16
depends_on_specs:
  - spec-m2-f01-okta-sign-in-redirect-and-sso-session
rules_touched: [BR-152, BR-236, BR-237, BR-238, VAL-36, VAL-37, VAL-38]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M2-F02 Okta password and Okta Verify MFA authentication

## Why

A mandate to meet. A Deal User with no active Okta session must prove their identity with a password and a second factor before reaching the application, so that only that person can sign in. Okta performs the authentication, and this feature is the acceptance of that flow inside the platform's sign-in journey. M2 is baselined from the finalized M2 workbook (D-006, D-007, D-014), with the product owner's answer noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The user proves knowledge of their password.
  - **success:** The Okta password screen shows a Password field, with typed characters masked as dots, and a Verify button. A correct password goes to the multi-factor screen. An incorrect password shows an error, keeps the user on the screen and allows re-entry. Verify with an empty Password shows a required-field message and keeps the user on the screen (AC01).

- **CAP-2**
  - **intent:** The user chooses how to prove the second factor, and cannot skip it.
  - **success:** After the correct password, 'Verify it is you with a security method' offers 'Okta Verify: enter a code' and 'Okta Verify: get a push notification', each with a Select button. The code option opens 'Enter the code from Okta Verify' with a Code field and a Verify button. The push option sends a push to the registered device and waits. Without a method chosen, the user stays unsigned-in on that screen (AC02).

- **CAP-3**
  - **intent:** The user can verify with a code from the Okta Verify app.
  - **success:** The app lists the SPGlobal account against the work email and shows a 6-digit code that refreshes every 30 seconds. The current code plus Verify succeeds and shows 'Signing in to SPGlobal'. An invalid, expired, short or non-numeric code shows an error, keeps the user on the code screen and lets the user enter the next code. The next rotated code after an expired one succeeds (AC03).

- **CAP-4**
  - **intent:** The user can verify with a push, and the whole journey reaches the Deal Calendar.
  - **success:** Approving the push on the registered phone completes verification with no code typed, and shows 'Signing in to SPGlobal'. Denying the push fails verification and the user cannot reach the Deal Calendar. A valid username, the correct password and a valid code or approved push pass through 'Signing in to SPGlobal' and 'Completing sign-in...' to the Deal Calendar with the avatar top right (AC04).

## Constraints

- Okta performs all authentication, and the application builds no screen, field or validation for these steps; it receives only the OIDC result (product owner answer; PRD API note). The second factor cannot be bypassed and the application is unreachable until Okta Verify succeeds (PRD BR-104). Okta Verify by code or push are the only second-factor methods (BR-105).
- Strings are asserted verbatim as acceptance checks on the Okta-hosted flow: 'Verify it is you with a security method', 'Okta Verify: enter a code', 'Okta Verify: get a push notification', 'Enter the code from Okta Verify', 'Signing in to SPGlobal' and 'Completing sign-in...'. Error wording is not asserted (D-014).
- Retry and lock-out limits are Okta policy and are not asserted. The code has 6 digits and refreshes every 30 seconds (FR-226). The password is masked, and the second factor cannot be bypassed (TS-022, TS-029).

## Non-goals

- Okta enrolment, account provisioning, any other factor type, error wording, and retry or lock-out limits.
- Anything the application would build for authentication.
- The redirect, the session, the landing and sign out: M2-F01.

## Success signal

- AC01..AC04 pass on the dev and QA environments against the S&P Okta tenant (TS-021..036): a tester with no Okta session enters the password, chooses a code or a push, signs in and reaches the Deal Calendar, is kept out by a wrong password, a bad code or a denied push, and cannot reach the application without the second factor. No baseline or target measure is stated.

## Assumptions

- Okta test accounts and registered Okta Verify devices are available in dev and QA as preconditions (PRD Definition of Done, WBS Sprint 4).

## Open Questions

- Business impact and success measure for Okta MFA: TBD, deferred by the owner (D-037).
