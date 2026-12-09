# M1-F11 Sign-in with demo credentials and session audit — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M1-F11 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99157](https://teamipreo.atlassian.net/jira/browse/FIBB-99157)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single demo Deal User uses the workflow; there are no roles. Every endpoint applies a deny-by-default check: a call with no valid session is refused and returns no data. (SPEC constraint; PRD BR-037, D-003, Scope D-02.)
- **CC-2** Authentication and the audit record are handled on the server; client state is a convenience only. Demo credentials live in Secrets Manager and never in the repository, and no credential value appears in a story or test data. (SPEC constraint; PRD S-05.)
- **CC-3** Session length and token lifetime are set during the build; no value is asserted. (SPEC constraint; PRD D-014.)
- **CC-4** The message is exact and asserted verbatim: 'Invalid username or password'. It does not say whether the username or the password was wrong. (SPEC constraint.)
- **CC-5** An audit record carries the user, the event and a timestamp. A password is never written to the audit record. (SPEC constraint; PRD data note.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: the sign-in form, the message text, the Sign out action in the user avatar menu, the redirect to the sign-in screen and landing always on the Deal Calendar. Okta is M2 and audit viewing screens are separate. (SPEC constraint.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: Sign in with demo credentials and land on the Deal Calendar

**User Story**

As a Deal User, I want to sign in with the demo credentials, so that I can use the application on the demo environment.

**Context**

The sign-in screen has a username field, a password field and a Sign in button for the single shared demo user. A valid sign-in starts a session and opens the Deal Calendar. The Deal Calendar is always the landing page, even if the user last visited another page before the session ended. Credential values are held in Secrets Manager and are not stated here.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the sign-in screen is shown
**WHEN** the screen loads
**THEN** a username field, a password field and a Sign in button are shown.

_Scenario 2_
**GIVEN** valid demo credentials are entered
**WHEN** the user presses Sign in
**THEN** a session starts
**AND** the Deal Calendar is displayed.

_Scenario 3_
**GIVEN** the user was last on another page, such as a Termsheet, before the session ended
**WHEN** the user signs in again
**THEN** the Deal Calendar is displayed, not the last visited page.

_Scenario 4_
**GIVEN** the username or the password is empty
**WHEN** the user presses Sign in
**THEN** no session starts
**AND** the user stays on the sign-in screen.

**Validations**

- Both fields are required before a sign-in is attempted.
- Authentication is decided on the server (CC-2).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The user presses Sign in twice quickly | One session is started and the Deal Calendar is shown once. |
| A signed-in user opens the sign-in screen address | The user is taken to the Deal Calendar. |

**Out of Scope**

Okta SSO and the fallback (M2); the Deal Calendar content (M1-F01); the header and navigation (M1-F12); credential values and environment setup (M1-F14).

**Assumptions**

- The demo user is a single shared user; the PRD names no roles.

**References & Dependencies**

CC-1 to CC-3, CC-6, CC-7. PRD M1-F11 SF01, FR-053, BR-036, BR-037, AC01. Depends on M1-F14 for environments and secrets and on M1-F01 for the Deal Calendar.

**Traceability:** SF M1-F11-SF01; FR FR-053; AC M1-F11-AC01; BR BR-036, BR-037; Lake rules BR-150, BR-362, BR-363, BR-405, ST-40.

## Story 2: Refuse invalid credentials and unauthenticated access

**User Story**

As a Deal User, I want access refused without a valid session, so that only a signed-in user can reach deal data.

**Context**

Invalid credentials are refused with the message 'Invalid username or password', no session starts and the form stays on screen. Every server endpoint refuses a call with no valid session and returns no data. A page opened without a valid session, or a session that is no longer valid, sends the user to the sign-in screen, and after signing in the user lands on the Deal Calendar. The attempt is audited in story 3.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the sign-in screen is shown
**WHEN** the user enters invalid credentials and presses Sign in
**THEN** 'Invalid username or password' is shown on the sign-in screen
**AND** no session starts
**AND** the form stays on screen.

_Scenario 2_
**GIVEN** a server endpoint is called with no valid session
**WHEN** the call is processed
**THEN** it is refused
**AND** no deal data is returned and nothing is changed.

_Scenario 3_
**GIVEN** the user opens an application page without a valid session
**WHEN** the page is requested
**THEN** the user is sent to the sign-in screen.

_Scenario 4_
**GIVEN** the session is no longer valid
**WHEN** the user takes any action
**THEN** the user is sent to the sign-in screen
**AND** the next valid sign-in opens the Deal Calendar.

**Validations**

- The message is exact (CC-4).
- Every endpoint refuses an unauthenticated call (CC-1).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The message after a wrong username and after a wrong password | The same message is shown in both cases. |
| A call with a malformed or expired token | It is refused in the same way as no token. |

**Out of Scope**

Okta (M2); session length and token lifetime values (CC-3); the audit record of the attempt (story 3).

**Assumptions**

- The server answers an unauthenticated call with a refusal; the exact status code is set during the build.

**References & Dependencies**

CC-1 to CC-4, CC-6, CC-7. PRD M1-F11 SF03, FR-055, AC03, AC04. Depends on story 1.

**Traceability:** SF M1-F11-SF03; FR FR-055; AC M1-F11-AC03, M1-F11-AC04; BR BR-037; Lake rules ST-42, VAL-110, VAL-111.

## Story 3: Session event audit and Sign out

**User Story**

As a Deal User, I want my sign-in and sign-out recorded and a way to sign out, so that my sessions are traceable.

**Context**

The user avatar menu in the header has a Sign out action. Pressing it ends the session and opens the sign-in screen with empty fields and no message; the browser Back button does not return to a Deal Calendar page. A sign-in, a failed sign-in attempt and a sign-out each write an audit record with the user, the event and a timestamp. The record is not visible to the user in M1; it is checked through the server or the database only.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the user is signed in
**WHEN** the user chooses Sign out from the avatar menu
**THEN** the session ends
**AND** the sign-in screen opens with empty fields and no message.

_Scenario 2_
**GIVEN** the user has signed out
**WHEN** the browser Back button is pressed
**THEN** no Deal Calendar or deal data is shown
**AND** the sign-in screen stays shown.

_Scenario 3_
**GIVEN** a valid sign-in occurs
**WHEN** the event completes
**THEN** an audit record exists under the acting user with the sign-in event and a timestamp.

_Scenario 4_
**GIVEN** a sign-in with invalid credentials is attempted
**WHEN** the attempt is refused
**THEN** an audit record exists with the entered username, the failed sign-in event and a timestamp
**AND** no password is stored in it.

_Scenario 5_
**GIVEN** a sign-out occurs
**WHEN** the event completes
**THEN** an audit record exists under the acting user with the sign-out event and a timestamp.

**Validations**

- Each audit record carries user, event and timestamp (CC-5).
- No password is written to the audit record (CC-5).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Sign out pressed with an already ended session | The user is sent to the sign-in screen and no second sign-out record is written. |
| Two failed attempts in a row | Two separate failed sign-in records exist. |

**Out of Scope**

Audit viewing screens and the tamper-evident audit log; the deal audit trail beyond session events; further audit fields (set during the build).

**Assumptions**

- A failed attempt is audited with the entered username and the event 'sign-in failed'.

**References & Dependencies**

CC-1, CC-2, CC-5 to CC-7. PRD M1-F11 SF02, FR-054, AC02, AC04. Depends on stories 1 and 2.

**Traceability:** SF M1-F11-SF02; FR FR-054, FR-055; AC M1-F11-AC02, M1-F11-AC04; Lake rules BR-364, ST-41.
