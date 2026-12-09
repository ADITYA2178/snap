---
type: Feature
title: "Okta sign-in redirect & SSO session establishment"
slug: m2-f01-okta-sign-in-redirect-sso-session-establishment
status: proposed
source_commit: none
timestamp: 2026-12-09
owner: needs-confirmation
ref: M2-F01
release: M2
origin: snapct-intake
---

# Okta sign-in redirect & SSO session establishment

## 1. Purpose and scope

This feature replaces the M1 demo-credential sign-in with S&P Global Okta single sign-on. A Deal User reaches the Deal Calendar through the corporate identity provider. It enhances M1-F11 and belongs to module M2-MOD-01 Authentication (Okta). Priority is Must.

**In scope**
- Redirect of an unauthenticated user to the Okta Sign In page.
- Username-first screen, with a remembered username.
- Username submission and provisioning check.
- SSO service hand-off and the "Verifying your identity" screen.
- Return to the application sign-in return address and session establishment.
- Landing on the Deal Calendar, session survival on refresh, sign out and session audit.

**Out of scope**
- Password and Okta Verify steps (M2-F02).
- Roles and role management (BR-150).
- Okta tenant and clientID provisioning details.
- A demo-credential fallback. The final workbook does not keep it (BR-357).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Opens the application, signs in with the S&P Global work email through Okta, lands on the Deal Calendar, stays signed in on refresh and signs out. |
| Okta (identity provider) | Verifies the username and confirms the sign-in. See section 10. |
| api role | Validates the Okta token on every endpoint call. See BR-359. |

## 3. Feature journeys

#### UJ-70: Sign in through Okta SSO
scope: feature
feature: m2-f01-okta-sign-in-redirect-sso-session-establishment

**Actor:** Deal User · **Goal:** Reach the Deal Calendar with an S&P Global identity.

1. The user opens the Application URL with no active Okta session.
2. The browser goes to the Okta Sign In page. A Sign In card asks for Username only.
3. The user enters the work email and clicks Next.
4. Okta accepts the username. The browser goes to the SSO service. A blank white page of about 1 second can show.
5. The SSO page shows "Verifying your identity" with a spinner and a "Back to sign in" link.
6. With a valid Okta session the check completes on its own. The card shows "Signing in to SPGlobal".
7. The browser returns to the application sign-in return address. The card shows "Completing sign-in...".
8. The Deal Calendar opens.

**Alternate paths**
- At step 2: the user chose "Keep me signed in" earlier → Username is pre-filled with the work email and can be edited.
- At step 5: the user clicks "Back to sign in" → the Okta Sign In page shows and the user is not signed in.

**Error paths**
- At step 3: Username is empty → the user stays on the Sign In page with a required-field error.
- At step 3: the username is not provisioned in Okta → an authentication error shows and the SSO page is never reached.
- At step 5: the identity check fails → an error shows, the Deal Calendar does not open and the user can return to the Okta Sign In page.
- At step 7: the session cannot be established → an error with a link to the Okta Sign In page shows.

```mermaid
flowchart LR
  A[Open Application URL] --> B[Okta Sign In: username]
  B --> C[SSO page: Verifying your identity]
  C --> D[Signing in to SPGlobal]
  D --> E[Completing sign-in...]
  E --> F[Deal Calendar]
  B -->|not provisioned or empty| B
  C -->|Back to sign in or failed check| B
  E -->|session error| B
```

#### UJ-71: Stay signed in and sign out
scope: feature
feature: m2-f01-okta-sign-in-redirect-sso-session-establishment

**Actor:** Deal User · **Goal:** Keep working across a browser refresh, then end the session.

1. The user is on the Deal Calendar after sign-in.
2. The user refreshes the browser. The user stays signed in on the Deal Calendar.
3. The user signs out. The application session ends and the Okta Sign In page shows.
4. The system records the sign-out in the audit.

**Alternate paths**
- At step 2: none recorded.

**Error paths**
- At step 2: an unauthenticated call is made to an endpoint → the call is refused (SC-296).

```mermaid
flowchart LR
  A[Deal Calendar] --> B[Refresh] --> A
  A --> C[Sign out] --> D[Okta Sign In page]
```

## 4. Functional requirements

#### FR-679: Redirect to Okta Sign In
A Deal User with no active Okta session who opens the Application URL is redirected to the S&P Global Okta Sign In page, which shows a Sign In card. Realizes UJ-70.

**Consequences (testable):**
- The browser URL changes to the Okta Sign In page.
- The page shows a Sign In card.
- The M1 username and password screen does not show.

Rules: BR-152, BR-357

#### FR-680: Username-only first screen
The Okta first screen shows a Username field, a "Keep me signed in" check box and a red Next button. Realizes UJ-70.

**Consequences (testable):**
- Username, "Keep me signed in" and a red Next button are visible.
- No Password field is visible.

Rules: BR-358

#### FR-681: Remembered username
A returning Deal User who selected "Keep me signed in" sees Username pre-filled with the work email. Realizes UJ-70.

**Consequences (testable):**
- Username holds the work email on load.
- The user can edit the value.

Rules: none

#### FR-682: Required Username on Next
A Deal User who clicks Next with Username cleared stays on the Sign In page and sees a required-field validation error. Realizes UJ-70.

**Consequences (testable):**
- The user remains on the Okta Sign In page.
- A required-field error shows. The wording is not asserted.

Rules: VAL-106

#### FR-683: Username submission and provisioning check
A Deal User who clicks Next with a valid work email sends the username to Okta for verification. A username not provisioned in Okta is refused. Realizes UJ-70.

**Consequences (testable):**
- The username value is unchanged on screen after Next.
- An unprovisioned username raises an authentication error and keeps the user on the Okta Sign In page.
- An unprovisioned username never leads to the SSO page.

Rules: VAL-107, BR-361

#### FR-684: SSO redirect and SSO page
After Okta accepts a provisioned username, the browser is redirected to the SSO service and the SSO page loads. Realizes UJ-70.

**Consequences (testable):**
- A blank white page of about 1 second can show, and the flow continues without error.
- The page shows "Sign in with your account to access SPGlobal", the S&P Global header, and a card with the S&P Global logo and a spinner.

Rules: BR-361

#### FR-685: Identity verification screen and automatic completion
After the SSO page contacts the identity provider, the card shows the verification state. With a valid existing Okta session the check completes on its own. Realizes UJ-70.

**Consequences (testable):**
- The card shows the Okta check icon, "Verifying your identity", a spinner and a "Back to sign in" link.
- With a valid Okta session the check completes within 5 seconds.
- No one-time passcode field shows and no code is required.

Rules: VAL-108, BR-358

#### FR-686: Back to sign in and failed identity check
A Deal User can leave the verification screen with "Back to sign in". A failed identity check keeps the user out. Realizes UJ-70.

**Consequences (testable):**
- "Back to sign in" returns to the Okta Sign In page and does not sign the user in.
- A failed check shows an error message. The wording is not asserted.
- A failed check does not redirect to the Deal Calendar.
- After a failed check the user can return to the Okta Sign In page.

Rules: BR-361

#### FR-687: Signing in and return to the application
After successful verification the card shows "Signing in to SPGlobal" and the browser goes to the application's configured sign-in return address. Realizes UJ-70.

**Consequences (testable):**
- The card shows "Signing in to SPGlobal" with a spinner.
- An empty card on the S&P Global page during the redirect is expected.
- The browser arrives at the configured sign-in return address.

Rules: BR-356, BR-359, BR-361

#### FR-688: Completing sign-in and session establishment
On return, the application shows "Completing sign-in..." while it establishes the session. Realizes UJ-70.

**Consequences (testable):**
- The card shows "Completing sign-in..." on a light grey background.
- If the session cannot be established, an error with a link to the Okta Sign In page shows.
- The Deal Calendar never shows when the session is not established.
- The browser holds no token in local storage.

Rules: BR-356, BR-359, BR-360

#### FR-689: Time limit for the automatic flow
The whole automatic flow from Next to the Deal Calendar completes within 15 seconds. Realizes UJ-70.

**Consequences (testable):**
- The elapsed time from Next to the Deal Calendar is 15 seconds or less.
- No screen stays on a spinner.

Rules: VAL-109

#### FR-690: Land on the Deal Calendar
A completed sign-in lands the Deal User on the Deal Calendar. Realizes UJ-70.

**Consequences (testable):**
- The header reads "Smart Contracts for Fixed Income Bond Issuance".
- The title reads "Deal Calendar".
- The signed-in user's avatar shows top right.
- The user's deals show in Draft or Signed status.
- A Create New Deal button shows.

Rules: BR-150

#### FR-691: Session persistence and sign out
A signed-in Deal User stays signed in on a browser refresh and can sign out. Realizes UJ-71.

**Consequences (testable):**
- After a refresh the user is still on the Deal Calendar and signed in.
- Sign out ends the application session.
- Sign out returns the user to the Okta Sign In page.
- Sign out is recorded in the audit.

Rules: BR-151

#### FR-692: Session audit and deny-by-default
The system records session events under the acting user and refuses every unauthenticated endpoint call. Realizes UJ-71.

**Consequences (testable):**
- A sign-in writes an audit entry that names the acting user.
- An endpoint call with no valid session is refused.

Rules: BR-151, BR-152, BR-359

## 5. Business rules this feature owns

- BR-356 Authentication is by Okta (OIDC) with short-lived tokens (M2-F01 BR-101, Scope S-06).
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-BR-101
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-357 Okta sign-in supersedes the M1 demo-credential sign-in (M1-F11). Demo credentials are not kept as a fallback and the M1 username and password screen no longer exists (M2-F01 BR-102, D-014).
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-BR-102
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-358 With a valid existing Okta session the password step is skipped (M2-F01 BR-103).
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-BR-103
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-359 The api role validates the Okta token on every endpoint call, as an OIDC resource server (M2-F01 API / backend).
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-api-backend
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-360 The application keeps no token in browser local storage (Scope S-10).
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-security-permissions
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-106 Next with Username cleared is refused with a required-field error. The wording is not asserted.
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-107 A username not provisioned in Okta is refused with an authentication error. The wording is not asserted.
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-108 With a valid existing Okta session the identity check completes within 5 seconds. The threshold is configurable by the product owner (FR-209, M2-F01-AC04).
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-109 The automatic flow from Next to the Deal Calendar completes within 15 seconds. The threshold is configurable by the product owner (FR-214, M2-F01-AC05).
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-285 When an unauthenticated user with no Okta session opens the Application URL → the browser is redirected to the Okta Sign In page with a Sign In card and a username-only first screen.
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-286 When a returning user who chose "Keep me signed in" opens the Sign In page → Username is pre-filled with the work email and can be edited.
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-287 When the user has a valid existing Okta session on the verification screen → the check completes on its own within 5 seconds, with no one-time passcode and no code.
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-288 When the browser is redirected to the SSO service → a blank white page of about 1 second is expected and the flow continues without error.
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-289 When the user clicks "Back to sign in" on the verification screen → the Okta Sign In page shows and the user is not signed in.
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-290 When a signed-in user refreshes the browser on the Deal Calendar → the user stays signed in on the Deal Calendar.
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-AC06
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-291 When a signed-in user signs out → the application session ends, the Okta Sign In page shows and the sign-out is audited.
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-SF05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-38 Application session: none → established when the application completes "Completing sign-in..." after a successful Okta verification
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-39 Application session: established → ended when the user signs out
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-SF05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> None
  None --> Established: sign-in completed
  Established --> Ended: sign out
  Ended --> [*]
```

## 9. Exceptions and error handling

- SC-292 When the user clicks Next with Username empty → the user stays on the Sign In page and a required-field error shows.
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-293 When the username is not provisioned in Okta → an authentication error shows, the user stays on the Okta Sign In page and is never sent to the SSO page.
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-294 When the identity check fails → an error message shows, the Deal Calendar does not open and the user can return to the Okta Sign In page.
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-295 When the application cannot establish the session after the return → an error with a link to the Okta Sign In page shows and the Deal Calendar never shows.
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-296 When an endpoint is called without an authenticated session → the call is refused (deny-by-default).
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-FR-217
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

- BR-361 Okta is the identity provider. The browser goes from the Okta Sign In page to the SSO service and back to the application sign-in return address. Tenant, clientID and redirect address are environment configuration.
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-api-backend
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F11. This feature replaces its demo-credential sign-in and continues its session audit.
- M2-F02 adds the password and Okta Verify steps after this feature.
- Okta screens and SSO card strings are quoted as in the Master PRD. Error wording is not asserted.
- The POV has one authenticated user and no roles (BR-150).

**Open questions**
- Q-131 [NEEDS HUMAN INPUT] What are the session lifetime and the "Keep me signed in" duration? The final workbook does not specify them (BR-358).
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-BR-103
- Q-132 [NEEDS HUMAN INPUT] What are the Okta tenant, clientID and sign-in return address? The final workbook does not specify them (D-014).
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
  source: plan:02-master-prd/Master_PRD.md#M2-F01-api-backend
- Related open question: Q-41 (defined in prd/assumptions-log.md).

**Decisions**
- Resolved Q-133: Okta sign-in is committed in M2 and demo credentials are not kept as a fallback (product owner, via spec-m2-f01-okta-sign-in-redirect-and-sso-session).
  feature: m2-f01-okta-sign-in-redirect-sso-session-establishment
