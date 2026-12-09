---
type: PRD Index
title: "[Service Name] — PRD"
description: "Product requirements for [Service Name]: scope, roles, journeys, requirements, business rules, constraints"
resource: "[repo-relative or GitHub blob path to analyzed source tree]"
tags: [prd]
timestamp: "[Date]"
snapct:
  status: in-progress
  reviewed_by: "[Human reviewer name or pending review]"
  source_commit: "[Commit hash]"
  parent: ../index.md
---

<!--
  Placeholders:
  - [Service Name]     the product, as the client names it.
  - [Date]             a date.
  - [Commit hash]      full git hash of the code this index was checked against.
  - [Human reviewer name or pending review]  who reviewed it, or the words "pending review".
  - [repo-relative or GitHub blob path to analyzed source tree]  where the analyzed code lives.
  - [Feature name]     the name a user would give the feature.
  - [feature-slug]     lower-case, hyphenated; the file name under ./features/.
  - [team or person]   who owns the feature. Write [not stated] when the code does not say.
  - [METHOD /path]     an entry point as written in entry-point-inventory.md.
  - [Release]          the release the brief's feature map gives, or — when it gives none.
  - [Persona]          a persona under ./personas/.
  - [Journey name]     a short name for the path.
  - [N]                a number from `snapct/tools/ids.py`.
  - [YYYY-MM-DD]       a date.
  - [Summary]          one line.
  - [file]             a source file path.
  - [pages]            the lake pages that cite it.
  - [note]             why it matters.
-->

# PRD: [Service Name]

### Confidence markers used throughout this PRD's files

| Marker | Meaning |
|--------|---------|
| `[VERIFIED]` | Confirmed by code, tests, or configuration. Directly citable. |
| `[NEEDS CONFIRMATION]` | Code exists but intent or scope is unclear. Flagged for human review. |
| `[ASSUMED]` | Could not determine from code. Reasonable assumption stated. |
| `[NEEDS HUMAN INPUT]` | No code evidence exists. Can only be answered by a product owner, architect, or business stakeholder. Carter cannot guess. |
| `[TODO]` | Not yet analyzed. |

Feature pages also carry two fields on every rule line. `verified` names the commit and the tool that checked the code. `confirmed` names the person who confirmed it, or says `needs-confirmation`. Only tools set the first; only a person's answer sets the second.

---

## 1. Executive summary

<!-- 
  Agent: Fill after every linked file below is complete (this is a synthesis).
  2–3 paragraphs max. Written for non-technical stakeholders (product leaders, 
  executives, business sponsors). 
  
  Answer: What is this product? Who uses it? What business problem does it solve? 
  What is its current state? 
  
  No technical jargon. No code references. Think "elevator pitch for the CTO."
  
  If you need clarification on the business context (e.g., revenue model, 
  competitive positioning, strategic goals), ask the user.
-->

[TODO]

---

## 2. Product scope

<!-- 
  Agent: Fill during Step 0 (orient) or ask the user.
  What is IN scope for this product? What is explicitly OUT of scope?
  What are the boundaries of this system vs. adjacent systems?
  
  This section prevents scope creep during migration — it defines 
  the edges of what this PRD covers. Kept here (not split out) — scope
  is a single narrative, not naturally atomic.
-->

[TODO]

<!-- Example:

### In scope
- Customer-facing order management (browse, cart, checkout, order tracking)
- Payment processing (authorization, capture, refunds)
- Admin dashboard (order management, user management, reporting)

### Out of scope
- Warehouse management system (separate system, communicates via events)
- Mobile app (separate codebase, consumes the same API)
- Marketing website (static site, no shared backend)
- Analytics/BI pipeline (reads from replicated database, separate team)

### System boundaries
- Frontend: React SPA at app.example.com (separate repo, consumes this API)
- Upstream: Product catalog service provides product data via REST API
- Downstream: Warehouse system consumes order.placed events via SQS

-->

---

## 3. Personas

<!-- Agent: One row per persona, linking to its own concept file under ./personas/. -->

[TODO]

<!-- Example:

| Persona | Summary | Detail |
|---------|---------|--------|
| [Persona] | [Summary] | [persona](./personas/persona-slug.md) |

-->

---

## 4. Feature map

<!--
  Agent: The map of what the product does, in the words a user would use. One row per feature.
  Built in step-01 after the scans, then shown to a person, who confirms or edits it BEFORE any
  feature page is written. Record the date, never the person: the operator's name does not go in
  a lake document. A feature is what a user would name, not a module or a controller.

  Every entry point in entry-point-inventory.md belongs to exactly one feature. Step-04 checks that.
  Link each row to its page under ./features/ once the page exists.
-->

[TODO]

<!-- Example:

| Feature | Slug | Owner | Entry points | Detail |
|---------|------|-------|--------------|--------|
| [Feature name] | [feature-slug] | [team or person] | [METHOD /path] | [feature](../features/feature-slug.md) |

Feature map confirmed on [YYYY-MM-DD].

-->

---

### Feature dependencies

<!--
  Agent (greenfield intake only): one row per feature in the brief's feature map, including
  features with no FSD. Built from each FSD's "Depends on / Used by" and the brief's release plan.
  A feature with no FSD has FSD `no-fsd` and no page. `check_lake.py --deps` warns on an unknown
  F-nn, a cycle, and a feature with an FSD that depends on a feature with no FSD. The Release
  column is optional: write — when the brief gives no release.
  Brownfield lakes leave this table out.
-->

<!-- Example:

| Feature | Ref | Release | FSD | Depends on | Used by |
|---------|-----|---------|-----|------------|---------|
| [Feature name] | F-[N] | [Release] | has-fsd | F-[N] | F-[N] |
| [Feature name] | F-[N] | — | no-fsd | — | — |

-->

---

## 5. Product journeys

<!--
  Agent: A SUMMARY TABLE only. One row per journey that crosses more than one persona and more
  than one feature, linking to its own file under ./product-journeys/. A path inside one feature
  belongs on that feature's page.
  Greenfield: a journey gets its own file only when at least two of its steps belong to features
  with an FSD. Otherwise it is a row whose Detail reads "waiting for FSDs: F-nn, F-nn" and links
  to nothing. `re-intake` writes the file once enough of those FSDs exist.
-->

[TODO]

<!-- Example:

| Journey | Personas | Features | Detail |
|---------|----------|----------|--------|
| UJ-[N] [Journey name] | [Persona] | [feature-slug] | [journey](./product-journeys/journey-slug.md) |

-->

---

## 6. Product rules

See [product-rules.md](./product-rules.md) — the rules every feature obeys. A rule one feature
owns is on that feature's page, not here.

---

## 7. System constraints

See [constraints.md](./constraints.md) — technical limitations that affect the user experience.

---

## 8. Non-functional requirements

See [nfr.md](./nfr.md) — performance, availability, security/compliance, scalability, observability, and data retention requirements (code-derived and human-input).

Edge cases and error handling are not a separate document: each feature page carries its own (sections 7 and 9).

---

## 9. Glossary

See [glossary.md](./glossary.md) — the product's own words, defined once.

---

## 10. Integration points

See [integrations.md](./integrations.md) — external services, events published/consumed, and databases.

---

## 11. Assumptions log

See [assumptions-log.md](./assumptions-log.md) — every item tagged `[ASSUMED]` anywhere across this PRD's files, with rationale and review status.

---

## Appendix: Entry-point inventory

See [entry-point-inventory.md](./entry-point-inventory.md).

---

## Appendix: Files analyzed

<!-- 
  Agent: Automatically populated during analysis.
  List the key files that informed this PRD.
  This helps future reviewers trace claims back to source.
-->

[TODO]

<!-- Example format:

| File | Relevant pages | Notes |
|------|----------------|-------|
| [file] | [pages] | [note] |

-->
