---
type: Feature
title: "Okta password & Okta Verify MFA authentication"
slug: m2-f02-okta-password-okta-verify-mfa-authentication
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M2-F02
release: M2
origin: snapct-intake
owner: needs-confirmation
---

# Okta password & Okta Verify MFA authentication

## 1. Purpose and scope

A user with no active Okta session authenticates with a password and a second factor (Okta Verify) before reaching the application. Okta performs all authentication and the application builds nothing for this feature (M2-F02). It enhances M1-F11 and depends on M2-F01.

**In scope**
- Okta password screen (M2-F02-SF01)
- Security method selection (M2-F02-SF02)
- Okta Verify code entry (M2-F02-SF03) and push approval (M2-F02-SF04)
- End-to-end journey from username to Deal Calendar (M2-F02-SF05)

**Out of scope**
- Okta enrolment and account provisioning
- Any other factor type
- Error message wording (not asserted)
- Retry and lock-out limits (left to Okta policy)

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Enter the password, choose code or push, complete Okta Verify and reach Deal Calendar. |
| Okta (system actor) | Shows the hosted screens, checks the password and the second factor, and returns the OIDC result (see M2-F01). |

## 3. Feature journeys

#### UJ-28: Sign in with password and Okta Verify code
scope: feature
feature: m2-f02-okta-password-okta-verify-mfa-authentication

**Actor:** Deal User · **Goal:** Reach Deal Calendar after password and a 6-digit Okta Verify code.

1. The user, with no active Okta session, submits a valid username. Okta shows the password screen with masked input.
2. The user enters the correct password and selects Verify. Okta shows 'Verify it is you with a security method'.
3. The user selects 'Okta Verify: enter a code'. Okta shows 'Enter the code from Okta Verify'.
4. The user reads the 6-digit code in the Okta Verify app and enters it with Verify. Okta shows 'Signing in to SPGlobal'.
5. Okta shows 'Completing sign-in...' and the user lands on Deal Calendar with the avatar top right.

**Alternate paths**
- At step 3: the user selects 'Okta Verify: get a push notification' → see UJ-29.
- At step 4: the code has expired → the user enters the next rotated code and it verifies.

**Error paths**
- At step 2: the password is wrong → error shown, user stays on the password screen and can re-enter.
- At step 2: the password is empty → required-field message, user stays on the screen.
- At step 4: the code is invalid, expired, shorter than 6 digits or non-numeric → error shown, user stays on code entry and can enter the next code.

```mermaid
flowchart LR
  A[Valid username] --> B[Password screen] --> C[Method selection] --> D[Code entry] --> E[Signing in to SPGlobal] --> F[Deal Calendar]
```

#### UJ-29: Sign in with password and Okta Verify push
scope: feature
feature: m2-f02-okta-password-okta-verify-mfa-authentication

**Actor:** Deal User · **Goal:** Reach Deal Calendar after approving a push on the registered phone.

1. The user completes the password screen (UJ-28 steps 1 and 2).
2. The user selects 'Okta Verify: get a push notification'. Okta sends a push to the registered Okta Verify device and waits.
3. The user approves the push on the phone. Okta shows 'Signing in to SPGlobal' with no code typed in the browser.
4. Okta shows 'Completing sign-in...' and the user lands on Deal Calendar with the avatar top right.

**Alternate paths**
- At step 2: the user goes back and selects the code option → see UJ-28.

**Error paths**
- At step 3: the user denies the push → verification fails and the user cannot reach Deal Calendar.

```mermaid
flowchart LR
  A[Method selection] --> B[Push sent] --> C{Approve?}
  C -- yes --> D[Signing in to SPGlobal] --> E[Deal Calendar]
  C -- no --> F[Verification fails]
```

## 4. Functional requirements

#### FR-539: Password screen
A Deal User with no active Okta session who submits a valid username is shown the Okta password screen. Realizes UJ-28, UJ-29. (FR-218, M2-F02-SF01)

**Consequences (testable):**
- The screen has a Password field and a Verify button.
- Typed characters appear as dots.

Rules: VAL-37, BR-238

#### FR-540: Correct password leads to MFA
A Deal User who enters the correct password and selects Verify moves to the multi-factor authentication screen. Realizes UJ-28, UJ-29. (FR-219, M2-F02-SF01)

**Consequences (testable):**
- After a correct password and Verify, the multi-factor authentication screen is shown.

Rules: BR-236

#### FR-541: Wrong or empty password
A Deal User who submits a wrong or empty password stays on the password screen. Realizes UJ-28. (FR-220, FR-221, M2-F02-SF01)

**Consequences (testable):**
- A wrong password shows an error (wording not asserted), keeps the user on the password screen and allows re-entry.
- Verify with an empty Password shows a required-field message and keeps the user on the screen.

Rules: VAL-36

#### FR-542: Security method selection
After the correct password, a Deal User sees the security method screen and cannot reach the application without choosing a method. Realizes UJ-28, UJ-29. (FR-222, FR-225, M2-F02-SF02)

**Consequences (testable):**
- The screen 'Verify it is you with a security method' offers 'Okta Verify: enter a code' and 'Okta Verify: get a push notification'.
- Each option has a Select button.
- A user who tries to reach the application without choosing a method remains unsigned-in on the security method screen.

Rules: BR-236, BR-237

#### FR-543: Code option and Okta Verify code display
A Deal User can choose the code option and read the code in the Okta Verify app. Realizes UJ-28. (FR-223, FR-226, M2-F02-SF02, M2-F02-SF03)

**Consequences (testable):**
- Selecting the code option opens 'Enter the code from Okta Verify' with a Code field and a Verify button.
- The Okta Verify app on the registered mobile lists the SPGlobal account against the user's work email.
- The app displays a 6-digit code that refreshes every 30 seconds.

Rules: BR-237

#### FR-544: Verify a valid code
A Deal User who enters the current code and selects Verify is signed in. Realizes UJ-28. (FR-227, M2-F02-SF03)

**Consequences (testable):**
- The current code plus Verify succeeds and shows 'Signing in to SPGlobal'.

Rules: VAL-38

#### FR-545: Reject a bad code and accept the next
A Deal User who enters a bad code stays on code entry and can enter the next code. Realizes UJ-28. (FR-228, FR-229, M2-F02-SF03)

**Consequences (testable):**
- An invalid code, an expired code, fewer than 6 digits, or non-numeric characters each show an error (wording not asserted).
- The user stays on the code entry screen after each error and can enter the next code.
- The next rotated code after an expired one verifies successfully.
- Retry and lock-out limits are Okta policy.

Rules: VAL-38, BR-236

#### FR-546: Push notification approval
A Deal User can choose the push option and approve it on the registered phone. Realizes UJ-29. (FR-224, FR-230, M2-F02-SF02, M2-F02-SF04)

**Consequences (testable):**
- Selecting the push option sends a push to the registered Okta Verify device and waits for approval on the phone.
- Approving the push completes verification with no code typed in the browser.
- After approval the screen shows 'Signing in to SPGlobal'.

Rules: BR-237

#### FR-547: Denied push
A Deal User who denies the push does not sign in. Realizes UJ-29. (FR-231, M2-F02-SF04)

**Consequences (testable):**
- Denying the push fails verification.
- The user cannot reach Deal Calendar.

Rules: BR-236

#### FR-548: Full sign-in journey to Deal Calendar
A Deal User with a valid username, the correct password and a valid code or approved push is taken to Deal Calendar. Realizes UJ-28, UJ-29. (FR-232, M2-F02-SF05)

**Consequences (testable):**
- The user passes through the 'Signing in to SPGlobal' card and the 'Completing sign-in...' card.
- Deal Calendar opens with the avatar top right.
- The result is an authenticated session (see M2-F01).

Rules: BR-236, BR-238, BR-152

## 5. Business rules this feature owns

- BR-236 The second factor cannot be bypassed. The application is unreachable until Okta Verify succeeds. (BR-104)
  feature: m2-f02-okta-password-okta-verify-mfa-authentication
  source: plan:02-master-prd/Master_PRD.md#M2-F02-BR-104
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-237 Okta Verify (code or push) are the only second-factor methods in scope. (BR-105)
  feature: m2-f02-okta-password-okta-verify-mfa-authentication
  source: plan:02-master-prd/Master_PRD.md#M2-F02-BR-105
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-36 Verify with an empty Password shows a required-field message and keeps the user on the password screen. (FR-221)
  feature: m2-f02-okta-password-okta-verify-mfa-authentication
  source: plan:02-master-prd/Master_PRD.md#M2-F02-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-37 Password characters are masked as dots on the Okta password screen. (FR-218)
  feature: m2-f02-okta-password-okta-verify-mfa-authentication
  source: plan:02-master-prd/Master_PRD.md#M2-F02-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-38 The code step accepts only the current 6-digit numeric code. An invalid code, expired code, fewer than 6 digits, or non-numeric characters are rejected with an error (wording not asserted). (FR-228)
  feature: m2-f02-okta-password-okta-verify-mfa-authentication
  source: plan:02-master-prd/Master_PRD.md#M2-F02-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-99 When the correct password is submitted with Verify → the multi-factor authentication screen is shown.
  feature: m2-f02-okta-password-okta-verify-mfa-authentication
  source: plan:02-master-prd/Master_PRD.md#M2-F02-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-100 When the current Okta Verify code is submitted with Verify → verification succeeds and 'Signing in to SPGlobal' is shown.
  feature: m2-f02-okta-password-okta-verify-mfa-authentication
  source: plan:02-master-prd/Master_PRD.md#M2-F02-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-101 When the push is approved on the registered phone → verification completes with no code typed and 'Signing in to SPGlobal' is shown.
  feature: m2-f02-okta-password-okta-verify-mfa-authentication
  source: plan:02-master-prd/Master_PRD.md#M2-F02-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-102 When a user with no active Okta session gives a valid username, the correct password and a valid code or approved push → the user passes 'Signing in to SPGlobal' and 'Completing sign-in...' and reaches Deal Calendar with the avatar top right.
  feature: m2-f02-okta-password-okta-verify-mfa-authentication
  source: plan:02-master-prd/Master_PRD.md#M2-F02-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 9. Exceptions and error handling

- SC-103 When an incorrect password is submitted → an error is shown (wording not asserted), the user stays on the password screen and can re-enter it. (TS-024)
  feature: m2-f02-okta-password-okta-verify-mfa-authentication
  source: plan:02-master-prd/Master_PRD.md#M2-F02-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-104 When Verify is selected with an empty Password → a required-field message is shown and the user stays on the screen.
  feature: m2-f02-okta-password-okta-verify-mfa-authentication
  source: plan:02-master-prd/Master_PRD.md#M2-F02-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-105 When a user tries to reach the application without choosing a security method → the user stays unsigned-in on the security method screen.
  feature: m2-f02-okta-password-okta-verify-mfa-authentication
  source: plan:02-master-prd/Master_PRD.md#M2-F02-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-106 When the code is invalid, shorter than 6 digits or non-numeric → an error is shown, the user stays on code entry and can enter the next code. (TS-032)
  feature: m2-f02-okta-password-okta-verify-mfa-authentication
  source: plan:02-master-prd/Master_PRD.md#M2-F02-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-107 When the code has expired → an error is shown, the user stays on code entry, and the next rotated code verifies successfully.
  feature: m2-f02-okta-password-okta-verify-mfa-authentication
  source: plan:02-master-prd/Master_PRD.md#M2-F02-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-108 When the push is denied on the phone → verification fails and the user cannot reach Deal Calendar. (TS-035)
  feature: m2-f02-okta-password-okta-verify-mfa-authentication
  source: plan:02-master-prd/Master_PRD.md#M2-F02-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-109 When a user tries to skip the second factor → the application stays unreachable until Okta Verify succeeds. (TS-029)
  feature: m2-f02-okta-password-okta-verify-mfa-authentication
  source: plan:02-master-prd/Master_PRD.md#M2-F02-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

- BR-238 Okta performs all authentication in this feature. The application builds no screen, field or validation for these steps and receives only the OIDC result (see M2-F01).
  feature: m2-f02-okta-password-okta-verify-mfa-authentication
  source: plan:02-master-prd/Master_PRD.md#M2-F02-api--backend
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M2-F01 (Okta sign-in redirect and SSO session). The Master PRD marks M2-F02 as an Enhancement of M1-F11.
- Okta test accounts and registered Okta Verify devices are available in dev and QA (WBS Sprint 4 dependency).
- Error wording, retry limits and lock-out limits are Okta policy and are not asserted here.
- Product rule BR-152 (authenticated access for all features) applies.

**Open questions**
- Related open question: Q-41 (defined in prd/assumptions-log.md).

**Decisions**
- None recorded.

## Retired

None.
