---
type: Design Pattern Set
title: "[System Name] — Design Patterns"
description: "Recurring structural and behavioural patterns an AI coding agent must recognize and follow in [System Name]"
resource: "[repo-relative or GitHub blob paths to the clearest example of each pattern]"
tags: [patterns, architecture]
timestamp: "[Date]"
snapct:
  status: in-progress
  source_commit: "[Commit hash]"
  parent: ./index.md
---

# Design Patterns: [System Name]

<!-- Agent: Fill from SA-3's `design_patterns` return. Linked from architecture/index.md §10,
  which carries only a one-line summary per pattern and points here.

  Descriptive, not prescriptive: record the pattern the codebase actually uses, where it is
  used, and what it is for. Do not recommend patterns it does not use, and do not frame a
  pattern as a mistake — the assessment report is the one place that judges. -->

## 1. Pattern inventory

[TODO]

<!-- Example:

| Pattern | Where used | Purpose | Clearest example |
|---------|-----------|---------|------------------|
| Repository | All modules | Abstracts data access from business logic | `src/orders/order.repository.ts:14` |
| Service Layer | All modules | Encapsulates business logic away from controllers | `src/orders/order.service.ts:22` |
| Domain Events | Orders → Inventory | Decouples modules via async events | `src/orders/events/order-placed.ts:8` |

-->

---

## 2. Pattern detail

<!-- Agent: One subsection per pattern that an agent writing code here would get wrong
  without being told. A pattern that is both obvious and consistently applied needs a row
  in the table above and nothing more. Prefer depth on the few that carry real consequence
  over a paragraph each on all of them. -->

[TODO]

<!-- Example:

### Repository

**What it looks like.** Every entity has a `<name>.repository.ts` exposing intention-revealing
methods (`findActiveByCustomer`), never raw query builders. Callers never import the ORM model
directly.

**Where it holds.** All 8 modules under `src/`.

**Where it does not.** `src/reporting/` queries the ORM directly for read-only aggregates
(`src/reporting/revenue.query.ts:31`) — a deliberate exception, noted in that file's header.

**Writing new code.** Add a method to the repository rather than a query at the call site.

-->

---

## 3. Anti-patterns present

<!-- Agent: Structures that recur often enough to look intentional but are not the house
  style — an agent copying a nearby file would otherwise propagate them. State them
  neutrally and cite them. Remedies belong in assessment-report.md, not here.

  If none were observed, say so explicitly rather than deleting the section — "none found"
  and "nobody looked" are different findings. -->

[TODO]

<!-- Example:

| Structure | Where | Why it is not the house style |
|-----------|-------|-------------------------------|
| Business logic in a controller | `src/legacy/billing.controller.ts:120-260` | Every other module puts this in a service; predates the service layer |
| Two schema definitions for one table | `packages/schema` and `modules/schema` | Neither imports the other, so they can drift silently |

-->

---

## Appendix: Files analyzed

[TODO]
