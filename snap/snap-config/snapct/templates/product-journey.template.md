---
type: Product Journey
title: "[Journey name]"
slug: [journey-slug]
status: proposed
source_commit: [commit]
timestamp: [YYYY-MM-DD]
---

<!--
  Placeholders:
  - [Journey name]     what a person would call the whole path: "Job created to claim".
  - [journey-slug]     lower-case, hyphenated; the file name.
  - [commit]           full git hash of the code this page was checked against.
  - [YYYY-MM-DD]       a date.
  - [N]                a number from `snapct/tools/ids.py allocate UJ --count N`. Never invent one.
  - [Entity]           the thing whose status runs through the journey, e.g. "Job".
  - [Persona]          a persona under ./personas/.
  - [feature-slug]     a feature under ../features/.
  - [Status]           the entity's status when this step is done.
  - [Next persona]     who picks it up next, or "none" at the end.
  - [What happens]     one sentence, from the actor's side.
  - [path:line]        where the code defines the lifecycle. Write [not in code] if it is only in people's heads.
  - [condition]        what is true when the alternate or error path starts.
  - [expected behaviour]  what the system does then.
  - [BR-N]             a rule ID, from ../prd/product-rules.md or a feature page.

  How to fill this page:
  - A product journey crosses more than one persona and more than one feature. A path inside
    one feature is a feature journey and lives on that feature's page (section 3).
  - Start from a status lifecycle that two or more roles move forward. Each row of the swimlane is
    one hand-off.
  - Describe what the system does today. Do not suggest changes.
  - Never reuse or renumber an ID.
  - Delete this comment when the page is done.
-->

# UJ-[N]: [Journey name]
scope: product

**Entity:** [Entity] · **Goal:** [What happens]
lifecycle source: [path:line]

## Swimlane

| Step | Persona | Feature | What happens | Status after | Handoff to |
|---|---|---|---|---|---|
| 1 | [Persona] | [feature-slug] | [What happens] | [Status] | [Next persona] |

```mermaid
sequenceDiagram
  participant A as Persona
  participant B as Next persona
  A->>B: Handoff
```

## Alternate paths

- At step [N]: [condition] → [expected behaviour]

## Error paths

- At step [N]: [condition] → [expected behaviour]

## Rules applied

- [BR-N]
