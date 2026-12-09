# M2-F02 Okta password and Okta Verify MFA authentication — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M2-F02 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99157](https://teamipreo.atlassian.net/jira/browse/FIBB-99157)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Okta performs all authentication. The application builds no screen, field or validation for these steps and receives only the OIDC result; every story here is an acceptance check on the Okta-hosted flow. (SPEC constraint; product owner answer.)
- **CC-2** The second factor cannot be bypassed: the application is unreachable until Okta Verify succeeds. Okta Verify by code or push are the only second-factor methods. (SPEC constraint; PRD BR-104, BR-105.)
- **CC-3** Strings are exact and asserted verbatim: 'Verify it is you with a security method', 'Okta Verify: enter a code', 'Okta Verify: get a push notification', 'Enter the code from Okta Verify', 'Signing in to SPGlobal' and 'Completing sign-in...'. Error wording is not asserted for any error; only that an error is shown and the user does not progress. (SPEC constraint; PRD D-014.)
- **CC-4** Retry and lock-out limits are Okta policy and are not asserted. (SPEC constraint; product owner answer.)
- **CC-5** Preconditions, not requirements to build: Okta test accounts and registered Okta Verify devices exist in dev and QA. (SPEC assumption; PRD Definition of Done.)
- **CC-6** Where this spec and the PRD differ, the product owner's decision in the SPEC takes precedence: Okta handles all authentication concerns. The redirect, session, landing and sign out belong to M2-F01. (SPEC constraint.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: Okta password screen

**User Story**

As a Deal User with no active Okta session, I want to enter my password, so that only I can continue to sign in.

**Context**

A user with no active Okta session who submits a valid username is shown the Okta password screen. It has a Password field, where typed characters are masked as dots, and a Verify button. A correct password and Verify move the user to the multi-factor authentication screen. An incorrect password shows an error, keeps the user on the password screen and allows re-entry. Verify with an empty Password shows a required-field message and keeps the user on the screen. The screen is hosted by Okta.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a user with no active Okta session submits a valid username
**WHEN** the password screen loads
**THEN** a Password field and a Verify button are shown
**AND** typed characters are masked as dots.

_Scenario 2_
**GIVEN** the correct password is entered
**WHEN** the user presses Verify
**THEN** the user goes to the multi-factor authentication screen.

_Scenario 3_
**GIVEN** an incorrect password is entered
**WHEN** the user presses Verify
**THEN** an error is shown
**AND** the user stays on the password screen
**AND** the password can be entered again.

_Scenario 4_
**GIVEN** the Password field is empty
**WHEN** the user presses Verify
**THEN** a required-field message is shown
**AND** the user stays on the password screen.

**Validations**

- Verify with an empty Password is not accepted.
- Error wording is not asserted (CC-3); limits are Okta policy (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The correct password is entered after a wrong one | The user goes to the multi-factor screen. |
| The user has an active Okta session | The password screen is skipped (M2-F01 story 3). |

**Out of Scope**

Okta enrolment and provisioning; password rules and reset; retry and lock-out limits; the username screen (M2-F01).

**Assumptions**

- The password is masked by Okta's own screen.

**References & Dependencies**

CC-1, CC-3 to CC-7. PRD M2-F02 SF01, FR-218..221, AC01 (TS-021..025). Depends on M2-F01 (username submission).

**Traceability:** SF M2-F02-SF01; FR FR-218, FR-219, FR-220, FR-221; AC M2-F02-AC01; Lake rules BR-236, BR-238, VAL-36, VAL-37.

## Story 2: Security method selection

**User Story**

As a Deal User, I want to choose code or push verification, so that I can use whichever is convenient.

**Context**

After the correct password, the screen 'Verify it is you with a security method' offers 'Okta Verify: enter a code' and 'Okta Verify: get a push notification', each with a Select button. Selecting the code option opens 'Enter the code from Okta Verify' with a Code field and a Verify button. Selecting the push option sends a push to the registered Okta Verify device and waits for approval on the phone. A user who does not choose a method stays unsigned-in on this screen and cannot reach the application.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the correct password was entered
**WHEN** the next screen loads
**THEN** 'Verify it is you with a security method' is shown
**AND** 'Okta Verify: enter a code' and 'Okta Verify: get a push notification' are offered
**AND** each has a Select button.

_Scenario 2_
**GIVEN** the method screen is shown
**WHEN** the user selects the code option
**THEN** 'Enter the code from Okta Verify' opens
**AND** a Code field and a Verify button are shown.

_Scenario 3_
**GIVEN** the method screen is shown
**WHEN** the user selects the push option
**THEN** a push is sent to the registered Okta Verify device
**AND** the screen waits for approval on the phone.

_Scenario 4_
**GIVEN** the method screen is shown and no method is chosen
**WHEN** the user tries to reach the application
**THEN** the user stays unsigned-in on the method screen
**AND** the application is not shown.

**Validations**

- Only the two Okta Verify methods are offered (CC-2).
- Strings are exact (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The user opens the application address directly on this screen | The user is sent back to the Okta Sign In page and is not signed in. |
| The user switches from the code option back to the method list | The method screen is shown again. |

**Out of Scope**

Other factor types; Okta enrolment of a device; the code and push outcomes (stories 3 and 4).

**Assumptions**

- A registered Okta Verify device exists for the test user (CC-5).

**References & Dependencies**

CC-1 to CC-3, CC-5 to CC-7. PRD M2-F02 SF02, FR-222..225, BR-104, BR-105, AC02 (TS-026..029). Depends on story 1.

**Traceability:** SF M2-F02-SF02; FR FR-222, FR-223, FR-224, FR-225; AC M2-F02-AC02; BR BR-104, BR-105; Lake rules BR-236, BR-237.

## Story 3: Okta Verify code verification

**User Story**

As a Deal User, I want to verify with the code from Okta Verify, so that I can sign in with my second factor.

**Context**

The Okta Verify app on the registered mobile lists the SPGlobal account against the user's work email and shows a 6-digit code that refreshes every 30 seconds. Entering the current code and pressing Verify succeeds and shows 'Signing in to SPGlobal'. An invalid code, an expired code, fewer than 6 digits or non-numeric characters each show an error, keep the user on the code entry screen and let the user enter the next code. The next rotated code after an expired one succeeds.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the code option was chosen
**WHEN** the Okta Verify app is read
**THEN** it lists the SPGlobal account against the user's work email
**AND** it shows a 6-digit code that refreshes every 30 seconds.

_Scenario 2_
**GIVEN** the current code is entered
**WHEN** the user presses Verify
**THEN** verification succeeds
**AND** 'Signing in to SPGlobal' is shown.

_Scenario 3_
**GIVEN** an invalid code, an expired code, fewer than 6 digits or non-numeric characters are entered
**WHEN** the user presses Verify
**THEN** an error is shown
**AND** the user stays on the code entry screen
**AND** the next code can be entered.

_Scenario 4_
**GIVEN** an expired code was rejected
**WHEN** the user enters the next rotated code and presses Verify
**THEN** verification succeeds
**AND** 'Signing in to SPGlobal' is shown.

**Validations**

- Each of the four bad inputs is rejected on its own.
- Error wording is not asserted (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The code expires while it is being typed | It is rejected and the next code can be entered. |
| A code with letters and digits mixed | It is rejected as non-numeric. |

**Out of Scope**

Retry and lock-out limits (CC-4); push verification (story 4); Okta enrolment.

**Assumptions**

- The 30 second refresh and the 6 digit length are as given by the PRD.

**References & Dependencies**

CC-1 to CC-5, CC-7. PRD M2-F02 SF03, FR-226..229, AC03 (TS-030..033). Depends on story 2.

**Traceability:** SF M2-F02-SF03; FR FR-226, FR-227, FR-228, FR-229; AC M2-F02-AC03; Lake rules BR-236, BR-237, VAL-38.

## Story 4: Okta Verify push verification and the full sign-in journey

**User Story**

As a Deal User, I want to approve a push on my phone and reach the Deal Calendar, so that I can sign in without typing a code.

**Context**

Approving the push on the registered phone completes verification with no code typed in the browser and shows 'Signing in to SPGlobal'. Denying the push fails verification and the user cannot reach the Deal Calendar. The full journey for a user with no active Okta session passes from a valid username, the correct password and a valid code or an approved push through the 'Signing in to SPGlobal' and 'Completing sign-in...' cards to the Deal Calendar with the avatar top right. The return and the session are M2-F01.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the push option was chosen
**WHEN** the user approves the push on the registered phone
**THEN** verification completes with no code typed in the browser
**AND** 'Signing in to SPGlobal' is shown.

_Scenario 2_
**GIVEN** the push option was chosen
**WHEN** the user denies the push
**THEN** verification fails
**AND** the user cannot reach the Deal Calendar.

_Scenario 3_
**GIVEN** a user with no active Okta session
**WHEN** the user submits a valid username, the correct password and a valid code
**THEN** the 'Signing in to SPGlobal' and 'Completing sign-in...' cards are shown
**AND** the Deal Calendar is shown with the avatar top right.

_Scenario 4_
**GIVEN** a user with no active Okta session
**WHEN** the user submits a valid username, the correct password and approves the push
**THEN** the 'Signing in to SPGlobal' and 'Completing sign-in...' cards are shown
**AND** the Deal Calendar is shown with the avatar top right.

_Scenario 5_
**GIVEN** a second-factor bypass is attempted
**WHEN** the application address is opened before Okta Verify succeeds
**THEN** the application is not shown
**AND** the user is not signed in.

**Validations**

- The application is unreachable until Okta Verify succeeds (CC-2).
- Strings are exact (CC-3).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The push is not answered | The user stays unsigned-in and can choose another method or start again. |
| The push is approved after a denied one is retried | Verification succeeds and the journey continues. |

**Out of Scope**

Session establishment, the return and sign out (M2-F01); other factor types; Okta enrolment.

**Assumptions**

- The push is delivered to the registered Okta Verify device (CC-5).

**References & Dependencies**

CC-1 to CC-3, CC-5 to CC-7. PRD M2-F02 SF04, SF05, FR-230..232, BR-104, AC04 (TS-034..036). Depends on story 2 and on M2-F01 (return and session).

**Traceability:** SF M2-F02-SF04, M2-F02-SF05; FR FR-230, FR-231, FR-232; AC M2-F02-AC04; BR BR-104; Lake rules BR-152, BR-236, BR-237, BR-238.
