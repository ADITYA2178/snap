# M2-F01 Okta sign-in redirect and SSO session establishment — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M2-F01 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99157](https://teamipreo.atlassian.net/jira/browse/FIBB-99157)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint denies by default: a call with no valid session is refused and returns no data. The acting user is recorded on every write and audit entry. (SPEC constraint; PRD BR-100, D-003, S-07.)
- **CC-2** Authentication is Okta OIDC with short-lived tokens, validated by the api role as a resource server. No token is kept in local storage. (SPEC constraint; PRD BR-101, S-06, S-10.)
- **CC-3** Stories 1 to 3 are acceptance checks on the Okta- and S&P-hosted flow. Stories 4 and 5 are the application's own behaviour. The application builds only the redirect, the 'Completing sign-in...' return screen, the session and the landing. (SPEC constraint; memlog direction.)
- **CC-4** Strings are exact and asserted verbatim: 'Sign in with your account to access SPGlobal', 'Verifying your identity', 'Back to sign in', 'Signing in to SPGlobal', 'Completing sign-in...' and 'Smart Contracts for Fixed Income Bond Issuance'. Error wording is not asserted for any error; only that an error is shown and the user does not progress. (SPEC constraint.)
- **CC-5** Time thresholds are configurable: 5 seconds for the identity check with a valid Okta session and 15 seconds for the whole flow from Next to the Deal Calendar, with no screen stuck on a spinner. Session lifetime and the duration of 'Keep me signed in' are not asserted. (SPEC constraint; PRD BR-103, D-014.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: Okta replaces the M1 demo-credential sign-in, with no fallback and no M1 username and password screen; the password and Okta Verify steps belong to M2-F02. (SPEC constraint; PRD BR-102, D-014.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: Redirect to Okta Sign In and the username-first screen

**User Story**

As an unauthenticated Deal User, I want to be redirected to the Okta Sign In page when I open the application, so that I sign in with my S&P Global identity.

**Context**

An unauthenticated user with no active Okta session who opens the application URL is redirected to the S&P Global Okta Sign In page, which shows a Sign In card. The first screen asks for the username only: a Username field, a 'Keep me signed in' check box and a red Next button, with no Password field. For a returning user who chose 'Keep me signed in', Username is pre-filled with the work email and stays editable. The screen is hosted by Okta; the application builds only the redirect.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** an unauthenticated user with no active Okta session
**WHEN** the user opens the application URL
**THEN** the user is redirected to the S&P Global Okta Sign In page
**AND** a Sign In card is shown.

_Scenario 2_
**GIVEN** the Okta Sign In page is shown
**WHEN** the first screen is viewed
**THEN** a Username field, a 'Keep me signed in' check box and a red Next button are shown
**AND** no Password field is shown.

_Scenario 3_
**GIVEN** a returning user chose 'Keep me signed in'
**WHEN** the Okta Sign In page is shown
**THEN** Username is pre-filled with the work email
**AND** the value can be edited.

_Scenario 4_
**GIVEN** Username is cleared
**WHEN** the user presses Next
**THEN** the user stays on the Okta Sign In page
**AND** a required-field validation message is shown.

**Validations**

- Next with an empty Username is not accepted.
- The validation message wording is not asserted (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The user opens a deep link to a deal while unauthenticated | The user is redirected to Okta Sign In and, after signing in, lands on the Deal Calendar (M1-F11, M2-F01 story 5). |
| The user has an active Okta session | The Okta Sign In page is not shown and the flow continues from the check (story 3). |

**Out of Scope**

The password and Okta Verify steps (M2-F02); the demo-credential screen and fallback; Okta tenant and client configuration.

**Assumptions**

- The pre-fill and 'Keep me signed in' are Okta-side behaviours; the application does not store the username.

**References & Dependencies**

CC-1 to CC-7. PRD M2-F01 SF01, FR-200..203, BR-102, AC01 (TS-001..004). Depends on M1-F11 (replaced by this flow).

**Traceability:** SF M2-F01-SF01; FR FR-200, FR-201, FR-202, FR-203; AC M2-F01-AC01; BR BR-102; Lake rules BR-152, BR-357, BR-358, VAL-106.

## Story 2: Submit the username and reject an unprovisioned one

**User Story**

As a Deal User, I want Okta to check my work email, so that only provisioned users go on to sign in.

**Context**

Next with a valid work email sends the username to Okta for verification, and the value is unchanged on screen. A username that is not provisioned in Okta raises an authentication error, keeps the user on the Okta Sign In page and never redirects to the SSO page. The error wording is Okta's and is not asserted.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a valid provisioned work email is entered
**WHEN** the user presses Next
**THEN** the username is sent to Okta for verification
**AND** the value is unchanged on screen.

_Scenario 2_
**GIVEN** a username not provisioned in Okta is entered
**WHEN** the user presses Next
**THEN** an authentication error is shown
**AND** the user stays on the Okta Sign In page
**AND** the SSO page is never shown.

_Scenario 3_
**GIVEN** an authentication error is shown
**WHEN** the user edits the username and presses Next with a provisioned one
**THEN** the flow continues as for a valid username.

**Validations**

- A not provisioned username never reaches the SSO page.
- The error wording is not asserted (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The same unprovisioned username entered twice | The error is shown each time. |
| An email with different letter case | It is handled by Okta; the application adds no rule. |

**Out of Scope**

Creating or provisioning Okta users; the SSO hand-off (story 3).

**Assumptions**

- Provisioning is managed in the S&P Okta tenant.

**References & Dependencies**

CC-1 to CC-4, CC-6, CC-7. PRD M2-F01 SF02, FR-204, FR-205, AC02 (TS-005, TS-006). Depends on story 1.

**Traceability:** SF M2-F01-SF02; FR FR-204, FR-205; AC M2-F01-AC02; Lake rules BR-361, VAL-107.

## Story 3: SSO hand-off and identity verification

**User Story**

As a Deal User, I want my identity verified through the corporate SSO, so that I get in without extra steps.

**Context**

After a provisioned username is accepted, the browser goes to the SSO service; a brief blank white page of about one second is expected and the flow continues. The SSO page shows 'Sign in with your account to access SPGlobal', the S&P Global header and a card with the S&P Global logo and a spinner. The card then shows the Okta check icon, 'Verifying your identity', a spinner and a 'Back to sign in' link. With a valid existing Okta session the check completes by itself within 5 seconds, with no one-time passcode or code. 'Back to sign in' returns to Okta Sign In without signing in. A failed check shows an error, does not reach the Deal Calendar and lets the user return to Okta Sign In.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a provisioned username was accepted
**WHEN** the browser is redirected to the SSO service
**THEN** a brief blank white page of about one second may show
**AND** the flow continues without error.

_Scenario 2_
**GIVEN** the SSO page has loaded
**WHEN** it is viewed
**THEN** it shows 'Sign in with your account to access SPGlobal' and the S&P Global header
**AND** a card with the S&P Global logo and a spinner is shown.

_Scenario 3_
**GIVEN** the SSO page has contacted the identity provider
**WHEN** verification runs
**THEN** the card shows the Okta check icon, 'Verifying your identity', a spinner and a 'Back to sign in' link.

_Scenario 4_
**GIVEN** the user has a valid existing Okta session
**WHEN** verification runs
**THEN** the check completes by itself within 5 seconds
**AND** no one-time passcode field is shown and no code is required.

_Scenario 5_
**GIVEN** the verification card is shown
**WHEN** the user presses 'Back to sign in'
**THEN** the user returns to the Okta Sign In page
**AND** the user is not signed in.

_Scenario 6_
**GIVEN** the identity check fails
**WHEN** the failure is returned
**THEN** an error is shown
**AND** the Deal Calendar is not shown
**AND** the user can return to the Okta Sign In page.

**Validations**

- Strings are exact (CC-4).
- The 5 second threshold is configurable (CC-5).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The check takes longer than the threshold | The check is reported as failed in the acceptance run; no screen stays on a spinner. |
| The user presses 'Back to sign in' and tries again | The flow starts again from Okta Sign In. |

**Out of Scope**

The password and Okta Verify steps (M2-F02); the return to the application (story 4).

**Assumptions**

- The SSO screens are hosted by Okta and S&P; these scenarios are acceptance checks on that flow (CC-3).

**References & Dependencies**

CC-3 to CC-7. PRD M2-F01 SF03, FR-206..211, BR-103, AC03, AC04 (TS-007..012). Depends on story 2.

**Traceability:** SF M2-F01-SF03; FR FR-206, FR-207, FR-208, FR-209, FR-210, FR-211; AC M2-F01-AC03, M2-F01-AC04; BR BR-103; Lake rules BR-358, BR-361, VAL-108.

## Story 4: Return to the application, establish the session and audit

**User Story**

As a Deal User, I want the application to establish my session after Okta confirms me, so that I can use the application securely.

**Context**

On successful verification the card shows 'Signing in to SPGlobal' with a spinner and the browser is sent to the application's configured sign-in return address; an empty card on the S&P Global page during the redirect is expected. On return the application shows 'Completing sign-in...' on a light grey background while it establishes the session. The whole flow from Next to the Deal Calendar completes within 15 seconds with no screen stuck on a spinner. The sign-in is audited under the acting user, and every endpoint refuses a call with no valid session. If the session cannot be established, an error is shown on the return screen with a link back to the Okta Sign In page, and the Deal Calendar is never shown.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** verification succeeded
**WHEN** Okta confirms the sign-in
**THEN** the card shows 'Signing in to SPGlobal' with a spinner
**AND** the browser is sent to the application's configured sign-in return address.

_Scenario 2_
**GIVEN** the user is back in the application
**WHEN** the session is being established
**THEN** the card shows 'Completing sign-in...' on a light grey background.

_Scenario 3_
**GIVEN** the user presses Next
**WHEN** the flow runs to the Deal Calendar
**THEN** it completes within 15 seconds
**AND** no screen is stuck on a spinner.

_Scenario 4_
**GIVEN** the sign-in completes
**WHEN** the session is established
**THEN** an audit record exists under the acting user with the sign-in event and a timestamp.

_Scenario 5_
**GIVEN** a server call has no valid session or an invalid token
**WHEN** the call is processed
**THEN** it is refused
**AND** no data is returned and nothing is changed.

_Scenario 6_
**GIVEN** the application cannot establish the session on return
**WHEN** the failure occurs
**THEN** an error is shown on the return screen with a link back to the Okta Sign In page
**AND** the Deal Calendar is not shown.

**Validations**

- Tokens are short-lived Okta OIDC tokens validated on the server (CC-2).
- The audit record carries user, event and timestamp (M1-F11).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The return address is opened directly with no Okta session | The user is sent to the Okta Sign In page. |
| A token that has expired | The call is refused and the user is sent to the Okta Sign In page. |

**Out of Scope**

Okta tenant, client ID and redirect configuration (environment configuration); roles; session lifetime values.

**Assumptions**

- The audit record fields beyond user, event and timestamp are set during the build, as in M1-F11.

**References & Dependencies**

CC-1, CC-2, CC-4 to CC-7. PRD M2-F01 SF04, FR-212..214, FR-217, BR-101, AC05 (TS-013..016). Depends on story 3 and on M1-F11 (session audit).

**Traceability:** SF M2-F01-SF04; FR FR-212, FR-213, FR-214, FR-217; AC M2-F01-AC05; BR BR-100, BR-101; Lake rules BR-151, BR-152, BR-356, BR-359, BR-360, BR-361, ST-38, VAL-109.

## Story 5: Land on the Deal Calendar, stay signed in and sign out

**User Story**

As a Deal User, I want to land on the Deal Calendar after SSO and stay signed in on refresh, so that I can continue my deals.

**Context**

A completed sign-in lands on the Deal Calendar with header 'Smart Contracts for Fixed Income Bond Issuance', title 'Deal Calendar', the signed-in user's avatar top right, the user's deals in Draft and Signed status and a Create New Deal button. A browser refresh leaves the user signed in. Sign out, in the user avatar menu, ends the application session, returns the user to the Okta Sign In page and is audited. Whether it also ends the Okta session is not specified.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** sign-in has completed
**WHEN** the application loads
**THEN** the Deal Calendar shows the header 'Smart Contracts for Fixed Income Bond Issuance' and the title 'Deal Calendar'
**AND** the signed-in user's avatar is shown top right
**AND** the user's deals in Draft and Signed status and a Create New Deal button are shown.

_Scenario 2_
**GIVEN** the user is signed in on the Deal Calendar
**WHEN** the browser is refreshed
**THEN** the user stays signed in
**AND** the Deal Calendar is shown.

_Scenario 3_
**GIVEN** the user is signed in
**WHEN** Sign out is chosen from the avatar menu
**THEN** the application session ends
**AND** the user is returned to the Okta Sign In page
**AND** an audit record exists under the acting user with the sign-out event and a timestamp.

_Scenario 4_
**GIVEN** the user has signed out
**WHEN** the browser Back button is pressed
**THEN** no Deal Calendar or deal data is shown.

**Validations**

- Strings are exact (CC-4).
- The user always lands on the Deal Calendar, never on the last visited page (M1-F11).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The user was last on a Termsheet before the session ended | After signing in again the Deal Calendar is shown. |
| Sign out with an already ended session | The user is sent to the Okta Sign In page and no second record is written. |

**Out of Scope**

The Deal Calendar listing, filters and sorting (M1-F01); ending the Okta session; roles.

**Assumptions**

- Sign out ends only the application session and returns the user to the Okta Sign In page.

**References & Dependencies**

CC-1, CC-4, CC-6, CC-7. PRD M2-F01 SF05, FR-215, FR-216, AC06 (TS-017..020). Depends on story 4 and on M1-F01 (Deal Calendar).

**Traceability:** SF M2-F01-SF05; FR FR-215, FR-216; AC M2-F01-AC06; Lake rules BR-150, BR-151, ST-39.
