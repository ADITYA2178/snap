---
id: SPEC-{slug}
companions: []     # files downstream MUST read alongside SPEC.md. Paths may point inside the spec folder (spec-authored) or outside it (adopted from an upstream skill).
sources: []        # files fully absorbed into the SPEC (audit only; downstream does NOT read these). Never the memlog.
feature: ""        # slug of the context-lake feature this spec changes (e.g. refunds). Required when a lake exists; omit the key when there is no lake. A new feature gets its slug here and its page when it is built.
epic: ""           # Jira epic key the stories go under (e.g. TRAVEL-12), from the latest `Jira epic:` memlog entry. Omit the key when there is none.
refs: []           # PM sub-features this spec covers (e.g. [F-01.4, F-01.5]). Greenfield only; omit otherwise.
covers: []         # FR IDs this spec covers, copied from the resolver output (e.g. [FR-31, FR-32]). Never typed by hand. Omit when not greenfield.
order: 0           # build position among the specs split from the same input. Omit when the spec was not split.
depends_on_specs: []  # spec slugs that must be built first (e.g. [spec-category-forms]).
user_journeys: []  # journey IDs this spec builds or changes (e.g. [UJ-2]), only when a lake journey or the input states them. Never invented. Omit when none is known.
rules_touched: []  # lake rule IDs only (e.g. [BR-112, VAL-7]) this spec bends or changes; spec-local SBR-nn rules never go here. Empty when it touches none.
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# {Spec Title}

## Why

{One paragraph naming the force behind this work. A spec can exist for any of:
  - **a pain to solve** — a user or operator is stuck on a specific gap;
  - **an opportunity to capture** — something newly possible we want to claim;
  - **a vision to realize** — a thing we want to make exist because we want it to exist;
  - **a mandate to meet** — a regulation, deprecation, deadline, or contractual obligation.

Name which (or which combination) applies, who is affected, and the backdrop that makes it matter now. When the input states the business impact (revenue, cost, risk, customer experience), add it as one closing sentence. Never invent it. This is the anchor every downstream trade-off resolves against.}

## Capabilities

- **CAP-1**
  - **intent:** {One sentence. "User or system can do X to achieve Y." WHAT, not HOW.}
  - **success:** {Testable or demonstrable criterion. Something a test or a real demonstration can decide.}

## Constraints

- {A non-negotiable that bends design. If it doesn't rule anything out, it doesn't belong. When the change bends a lake rule, cite its lake ID (local rules are SBR-nn), e.g. "Refunds stay inside the 45-day window (BR-112) unless CAP-2 widens it."}

## Non-goals

- {Explicit out-of-scope item: short reason (later increment, separate spec, not needed). At least one. Stops downstream from filling the vacuum.}

## Success signal

- {One or two sentences. World-change moment, not dashboard. Concrete enough to write a test or run a demonstration against. When the input gives a measure, state baseline and target (e.g. "setup completion 60% -> 85% within 8 weeks"). Never invent a number.}

## Impact on existing

<!-- Optional. Omit this section entirely if empty. What this change touches in the product that exists today: modules, roles, integrations, data, reports, notifications. One line each: area, what changes, what to check. Fed by the context scan (current-state.md holds the detail). -->

- {Area affected: what changes, and what needs to be checked or updated.}

## Dependencies

<!-- Optional. Omit this section entirely if empty. External dependencies only: client teams, systems, data, decisions. Other specs go in `depends_on_specs`, not here. -->

- {Dependency.}

## Assumptions

<!-- Optional. Omit this section entirely if empty. Inferred calls made without direct confirmation from the input. -->

- {Statement of fact the Spec proceeded under, e.g. "Assumed mobile-first since input mentioned GPS but no platform."}

## Open Questions

<!-- Optional. Omit this section entirely if empty. Gaps the input did not resolve that need a human decision before downstream skills consume the Spec. -->

- {Question phrased so a human can answer it, e.g. "Is offline playback in scope for CAP-2?"}
