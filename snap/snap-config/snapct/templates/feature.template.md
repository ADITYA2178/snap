---
type: Feature
title: "[Feature name]"
slug: [feature-slug]
status: proposed
source_commit: [commit]
timestamp: [YYYY-MM-DD]
owner: [team or person]
---

<!--
  Placeholders:
  - [Purpose]             one paragraph: what the feature is for and who it serves.
  - [Scope item]          one thing the feature covers (in scope) or does not cover (out of scope).
  - [Step]                what the actor does, written from their side.
  - [System response]     what the actor sees or receives.
  - [Feature name]        the name a user would give it: "Refunds", not "RefundService".
  - [feature-slug]        lower-case, hyphenated; the file name and the `feature:` field on every line.
  - [commit]              full git hash of the code this page was checked against.
  - [YYYY-MM-DD]          a date.
  - status                leave `proposed`. Never set it by hand: page_status.py (run by lake_yaml.py write)
                          sets proposed | in-progress | built | verified from the lines.
  - [team or person]      who owns the feature. Write [not stated] when the code does not say.
  - [N]                   a number from `snapct/tools/ids.py allocate <PREFIX> --count N`. Never invent one.
  - [Persona]             a persona under ../prd/personas/.
  - [Journey name]        a short name for one path through the feature.
  - [Short capability name]  three to six words: what the actor can do.
  - [Actor]               who does it; a persona, or "the system".
  - [capability]          what they can do, in the user's words.
  - [under conditions]    when it applies. Leave out when it always does.
  - [One sentence]        the whole rule, validation, scenario, state change or behaviour on that line.
  - [path:line]           where the code enforces it. Write [not in code] for human-input items.
  - [tool]                what checked it: `Initial build` (the first SnapCT build), `refresh`, or `snap-build (spec-slug)`.
  - [condition]           what is true when the scenario starts.
  - [expected behaviour]  what the system does then.
  - [Entity]              the thing that has a status.
  - [from]                the status before.
  - [to]                  the status after.
  - [trigger]             what moves it.
  - [Observable result]   something a test could assert.
  - [What this does not cover]  an exclusion, in one sentence.
  - [METHOD /path]        an entry point as written in the inventory.
  - [module]              a module under ../modules/.
  - [Question]            something the code cannot answer.
  - [Decision]            a choice already made, and why.
  - [spec-slug]           the Snap spec that retired a line.

  How to fill this page:
  - Write what the system does today. Do not suggest changes or call behaviour a defect.
  - Twelve sections, in this order. Leave a section out only when it says "where applicable".
  - Every item in sections 4 to 10 is a line: an ID, one sentence, then its fields.
    Copy the four fields exactly. `verified` is set by a tool that checked the code.
    `confirmed` is set only when a person answers a question — write needs-confirmation until then.
  - Section 4 keeps the FR shape Snap's PRD uses, so `snap-create-epics-and-stories` reads it as is.
    An FR names every BR and VAL it depends on in `Rules:`. Every BR and VAL is named by at least one FR.
  - A rule lives on one page. If another feature obeys it too, move it to ../prd/product-rules.md.
  - Never reuse or renumber an ID. A removed line moves to ## Retired with its ID.
  - If the page grows past the feature budget in lake.yaml, split it: this page becomes
    features/[feature-slug]/index.md (sections 1, 2, 4 and a journey table) beside journeys/*.md,
    rules.md, states.md and edge-cases.md.
  - Draw diagrams in Mermaid. Generate them from the entry-point inventory and module graph where you can.
  - A page written by intake from planning documents (greenfield) adds three frontmatter keys:
    `ref` (the planner's feature ID), `release` and `origin`. Its lines carry a `source: plan:<file>#<ref>`
    and `verified: planned by snapct-intake`. `step-01g-intake.md` says how.
  - Two sparse fields exist, written only on the few lines that need them. `was:` keeps the planned
    sentence after `snap-build` changed it. `plan:` keeps the plan's version of a **built** line (or, in
    page frontmatter, `plan: remove (...)` for a whole page) after a person picked the plan over the code,
    until the code matches. `plan: <sentence> (<ref>, plan rev N)`, `plan: rename to <name> (<ref>, plan
    rev N)` or `plan: remove (not in <ref>, plan rev N)`. Never write either by hand; intake and `snap-build` do.
  - Delete this comment when the page is done.
-->

# [Feature name]

## 1. Purpose and scope

[Purpose]

**In scope**
- [Scope item]

**Out of scope**
- [Scope item]

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Persona] | [capability] |

## 3. Feature journeys

<!-- One block per journey. Include at least one alternate path and one error path. -->

#### UJ-[N]: [Journey name]
scope: feature
feature: [feature-slug]

**Actor:** [Persona] · **Goal:** [One sentence]

1. [Step]
2. [System response]

**Alternate paths**
- At step [N]: [condition] → [expected behaviour]

**Error paths**
- At step [N]: [condition] → [expected behaviour]

```mermaid
flowchart LR
  A[Start] --> B[Step] --> C[Outcome]
```

## 4. Functional requirements

#### FR-[N]: [Short capability name]
[Actor] can [capability] [under conditions]. Realizes UJ-[N].

**Consequences (testable):**
- [Observable result]

Rules: BR-[N], VAL-[N]

**Out of Scope:** [What this does not cover]   <!-- optional -->

## 5. Business rules this feature owns

- BR-[N] [One sentence]
  feature: [feature-slug]
  source: [path:line]
  verified: [commit] by [tool]
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-[N] [One sentence]
  feature: [feature-slug]
  source: [path:line]
  verified: [commit] by [tool]
  confirmed: needs-confirmation

## 7. Critical scenarios

<!-- Write each as: When <condition> → expected behaviour. -->

- SC-[N] When [condition] → [expected behaviour]
  feature: [feature-slug]
  source: [path:line]
  verified: [commit] by [tool]
  confirmed: needs-confirmation

## 8. States and transitions

<!-- Where applicable: leave this section out if the feature has no status that changes. -->

- ST-[N] [Entity]: [from] → [to] when [trigger]
  feature: [feature-slug]
  source: [path:line]
  verified: [commit] by [tool]
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> Draft
  Draft --> Done
```

## 9. Exceptions and error handling

<!-- Failure paths use the SC- prefix, the same as section 7: When <failure> → expected behaviour. -->

- SC-[N] When [condition] → [expected behaviour]
  feature: [feature-slug]
  source: [path:line]
  verified: [commit] by [tool]
  confirmed: needs-confirmation

## 10. Notifications and integrations

<!-- Where applicable: leave this section out if the feature sends nothing and calls nothing outside. -->

- BR-[N] [One sentence]
  feature: [feature-slug]
  source: [path:line]
  verified: [commit] by [tool]
  confirmed: needs-confirmation

## 11. Entry points and modules

**Entry points**
- [METHOD /path] — [endpoint page](../api/endpoints/endpoint-slug.md)

**Modules**
- [module] — [module page](../modules/module-slug.md)

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- [One sentence]

**Open questions**
- Q-[N] [Question]
  feature: [feature-slug]

**Decisions**
- D-[N] [Decision]
  feature: [feature-slug]

## Retired

<!-- A removed line keeps its ID here, so numbering stays contiguous. -->

- BR-[N] [One sentence] — retired by [spec-slug], [YYYY-MM-DD]
