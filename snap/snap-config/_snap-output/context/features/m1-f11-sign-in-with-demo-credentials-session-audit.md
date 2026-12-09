---
type: Feature
title: "Sign-in with demo credentials & session audit"
slug: m1-f11-sign-in-with-demo-credentials-session-audit
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M1-F11
release: M1
origin: snapct-intake
owner: needs-confirmation
---

# Sign-in with demo credentials & session audit

## 1. Purpose and scope

The Deal User signs in to the demo environment with one shared demo user. Session events are recorded in the audit trail. Okta SSO replaces this feature in M2. Module: M1-MOD-04 Platform Foundation. Priority: Must.

**In scope**
- Demo-credential sign-in (M1-F11-SF01).
- Session event audit: sign-in, failed sign-in attempt, sign-out (M1-F11-SF02).
- Refusal of unauthenticated access, redirect to sign-in, Sign out (M1-F11-SF03).

**Out of scope**
- Okta SSO (M2, D-014).
- Role management (not applicable, D-003).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Sign in with the shared demo credentials, use the application, sign out. |

## 3. Feature journeys

#### UJ-72: Sign in with demo credentials
scope: feature
feature: m1-f11-sign-in-with-demo-credentials-session-audit

**Actor:** Deal User · **Goal:** Sign in to the demo environment and reach the Deal Calendar.

1. The Deal User opens the application without a valid session.
2. The system shows the sign-in screen: username field, password field, Sign in button.
3. The Deal User enters the demo credentials and chooses Sign in.
4. The system creates a session, audits the sign-in and opens the Deal Calendar.

**Alternate paths**
- At step 4: the user last visited another page → the Deal Calendar still opens.

**Error paths**
- At step 3: the credentials are invalid → the system shows 'Invalid username or password', keeps the form, creates no session and audits the failed attempt.

```mermaid
flowchart LR
  A[Sign-in screen] --> B[Enter credentials] --> C{Valid?}
  C -- yes --> D[Session + audit] --> E[Deal Calendar]
  C -- no --> F[Error message + audit] --> A
```

#### UJ-73: Sign out or lose the session
scope: feature
feature: m1-f11-sign-in-with-demo-credentials-session-audit

**Actor:** Deal User · **Goal:** End the session, or be sent to sign-in when no valid session exists.

1. The Deal User opens the user avatar menu in the header and chooses Sign out.
2. The system ends the session and audits the sign-out.
3. The system shows the sign-in screen with empty fields and no message.

**Alternate paths**
- At step 1: the session is no longer valid → the system sends the user to the sign-in screen.

**Error paths**
- At step 1: a page is opened without a valid session → the system sends the user to the sign-in screen; an API call without a valid session is refused.

```mermaid
flowchart LR
  A[Signed in] --> B[Avatar menu: Sign out] --> C[Session ended + audit] --> D[Sign-in screen]
  A --> E[Session invalid] --> D
```

## 4. Functional requirements

#### FR-693: Demo-credential sign-in
Deal User can sign in through a form with a username field, a password field and a Sign in button, for one shared demo user. Realizes UJ-72. Planner ref: FR-053 (M1-F11-SF01).

**Consequences (testable):**
- Valid demo credentials create a session.
- The Deal Calendar opens after every sign-in, never the last visited page (M1-F11-AC01).
- Invalid credentials show 'Invalid username or password', the form stays and no session exists (M1-F11-AC04).
- Credential values come from Secrets Manager, not the repository.

Rules: BR-362, BR-363, BR-405, VAL-110, BR-150

**Out of Scope:** Okta SSO and role management.

#### FR-694: Session event audit
The system records sign-in, failed sign-in attempt and sign-out in the audit trail under the acting user, with user, event and timestamp. Realizes UJ-72, UJ-73. Planner ref: FR-054 (M1-F11-SF02).

**Consequences (testable):**
- A sign-in produces one audit record with user, event and timestamp (M1-F11-AC02).
- A failed sign-in attempt produces an audit record with the entered username.
- No audit record holds the password.
- A sign-out produces an audit record (M1-F11-AC04).

Rules: BR-364, BR-144, BR-151

#### FR-695: Refusal of unauthenticated access
The system refuses an unauthenticated call, sends a user without a valid session to the sign-in screen, and ends the session on Sign out. Realizes UJ-73. Planner ref: FR-055 (M1-F11-SF03).

**Consequences (testable):**
- Any endpoint called with no valid session is refused (M1-F11-AC03).
- A page opened without a valid session shows the sign-in screen.
- A session that is no longer valid sends the user to the sign-in screen.
- Sign out in the avatar menu ends the session and shows the sign-in screen with empty fields and no message (M1-F11-AC04).

Rules: VAL-111, BR-151, BR-152

**Out of Scope:** Session timeout and token lifetime values (see Q-135).

## 5. Business rules this feature owns

- BR-362 M1 authentication uses demo credentials, not Okta. Okta SSO is committed for M2. (Planner BR-036)
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#BR-036
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-363 After sign-in the Deal Calendar always opens, whichever page the user last visited.
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#FR-053
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-364 A failed sign-in attempt is audited with the entered username and never with the password.
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#FR-054
  verified: planned by snapct-intake
  confirmed: needs-confirmation

Planner BR-037 (single POV user, no role management) is held as product rule BR-150.

## 6. Critical validations

- VAL-110 A sign-in with invalid credentials is refused with the message 'Invalid username or password'. The form stays and no session is created.
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#M1-F11-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-111 A call to any endpoint without a valid session is refused (deny-by-default).
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#M1-F11-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-297 When the user signs in with demo credentials → the Deal Calendar is displayed, whichever page the user last visited.
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#M1-F11-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-298 When a sign-in, a failed sign-in attempt or a sign-out occurs → an audit record exists under the acting user with user, event and timestamp.
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#M1-F11-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-299 When the user chooses Sign out in the avatar menu → the session ends, the sign-in screen shows with empty fields and no message, and the sign-out is audited.
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#M1-F11-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-40 Session: none → active when valid demo credentials are submitted
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#M1-F11-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-41 Session: active → ended when the user chooses Sign out
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#M1-F11-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-42 Session: active → ended when the session is no longer valid
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#M1-F11-SF03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> None
  None --> Active: valid credentials
  Active --> Ended: Sign out
  Active --> Ended: session no longer valid
```

## 9. Exceptions and error handling

- SC-300 When the credentials are invalid → 'Invalid username or password' shows on the sign-in screen, the form stays and no session is created.
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#M1-F11-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-301 When a sign-in attempt fails → the attempt is audited with the entered username and without the password.
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#FR-054
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-302 When any endpoint is called without a valid session → the call is refused.
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#M1-F11-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-303 When a page is opened without a valid session, or the session ends → the user is sent to the sign-in screen.
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#M1-F11-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

The feature sends no notification.

- BR-405 Demo credentials are stored in Secrets Manager only, not in the repository.
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#M1-F11-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

Session events are written to the audit trail (see FR-694).

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F14 (environments, CI/CD and key vault baseline).
- Okta SSO in M2-F01 supersedes this feature; demo credentials are not kept as a fallback (planner BR-102).
- The Scope Report assumes Okta in M1. WBS v3 wins (D-001, D-014).
- Planner Q-40 and Q-41 record one-sided dependencies from M3-F12 and M2-F02 to M1-F11.

**Open questions**
- Q-134 [NEEDS HUMAN INPUT] What are the demo credential values? No source specifies them.
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#FR-053
- Q-135 [NEEDS HUMAN INPUT] What are the session timeout and the token lifetime? No source specifies them; they are set during build (D-014). Scope S-06 states an intent of short-lived tokens.
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#FR-055
- Q-136 [NEEDS HUMAN INPUT] Which fields does the session audit record hold beyond user, event and timestamp? They are set during build (D-002).
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#M1-F11-SF02
- Q-138 [NEEDS HUMAN INPUT] What is the API contract for sign-in, sign-out and the refusal response? The Master PRD says the contract is not specified.
  feature: m1-f11-sign-in-with-demo-credentials-session-audit
  source: plan:02-master-prd/Master_PRD.md#M1-F11-SF03
- Related open question: Q-40 (defined in prd/assumptions-log.md).

**Decisions**
- Resolved Q-137: The sign-in form (username, password, Sign in button), the error text 'Invalid username or password' and the audit of failed sign-in attempts are specified as in the amended Master PRD (product owner, via spec-m1-f11-sign-in-and-session-audit).
  feature: m1-f11-sign-in-with-demo-credentials-session-audit

None recorded.
