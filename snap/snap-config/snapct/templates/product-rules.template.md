---
type: Product Rules
title: "[Product name] — Product Rules"
slug: product-rules
status: proposed
source_commit: [commit]
timestamp: [YYYY-MM-DD]
---

<!--
  Placeholders:
  - [Product name]   the product, as the client names it.
  - [commit]         full git hash of the code this page was checked against.
  - [YYYY-MM-DD]     a date.
  - [N]              a number from `snapct/tools/ids.py allocate BR --count N`. Never invent one.
  - [One sentence]   the whole rule.
  - [path:line]      where the code enforces it. Write [not in code] for human-input items.
  - [tool]           what checked it: `Initial build` (the first SnapCT build), `refresh`, or `snap-build (spec-slug)`.
  - [spec-slug]      the Snap spec that retired a line.

  How to fill this page:
  - Only rules every feature obeys belong here: permissions, tenancy, audit, money handling,
    retention. A rule one feature owns goes on that feature's page.
  - A rule lives in one place. If two feature pages carry the same sentence, move it here and
    have each feature's FR name it in `Rules:`.
  - Describe what the system does today. Do not suggest changes.
  - Copy the four fields exactly. `verified` is set by a tool that checked the code;
    `confirmed` is set only when a person answers a question.
  - Never reuse or renumber an ID. A removed line moves to ## Retired.
  - Delete this comment when the page is done.
-->

# Product rules: [Product name]

Rules that apply across every feature. Feature pages name the ones they depend on in their
`Rules:` lines.

- BR-[N] [One sentence]
  feature: product
  source: [path:line]
  verified: [commit] by [tool]
  confirmed: needs-confirmation

## Retired

- BR-[N] [One sentence] — retired by [spec-slug], [YYYY-MM-DD]
