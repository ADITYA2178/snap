---
type: Intake Change List
title: "[Product name] — Intake Changes"
plan_revision: [N]
timestamp: "[YYYY-MM-DD]"
---

<!--
  Placeholders:
  - [Product name]   the product, as the brief names it.
  - [N]              the plan_revision this run produced (after `source_register.py bump`).
  - [YYYY-MM-DD]     a date.
  - [outcome]        updated | change-needed | added | retired | removed-from-plan | not-in-plan | matched | kept-as-built.
  - [ID]             the lake line ID (FR-12, BR-7). Write "—" for a whole page or persona.
  - [ref]            the PM sub-feature ID (F-01.4), or a heading slug.
  - [old text]       the sentence in the lake now. Leave empty for `added`.
  - [new text]       the sentence in the changed document. Leave empty for `retired`,
                     `removed-from-plan` and `not-in-plan`.
  - [specs]          spec slugs from `source_register.py covering-specs`, comma separated.
                     Empty when no spec covers the line.

  How to fill this page:
  - Intake writes it in merge mode and update mode and rebuilds it on every run, from this run's decisions plus every
    line or page that has `plan:` (`source_register.py changes`). A `change-needed` or `removed-from-plan` entry stays until the code matches. Snap's `snap-spec`
    reads it to update specs. Nothing in the lake changes for `change-needed` until it is built.
  - One row per affected line. A section that did not change has no row.
  - Outcomes:
      updated            planned line, rewritten in place, same ID
      change-needed      built line, not rewritten; a person picked the plan, so it has `plan:`
      added              new planned line
      retired            planned line, removed from the FSD, moved to ## Retired
      removed-from-plan  built line or page the FSD no longer has; a person picked remove (`plan: remove`)
      not-in-plan        a line (or page) the FSD does not mention; a person kept it
      matched            merge mode: the FSD says what the code already does
      kept-as-built      a person picked the code over the plan; the PM should update the FSD
  - Write each sentence as it is in its source. Do not paraphrase.
  - Delete this comment when the page is done.
-->

# Intake changes: revision [N]

| Outcome | Line | Ref | Old text | New text | Covering specs |
|---|---|---|---|---|---|
| [outcome] | [ID] | [ref] | [old text] | [new text] | [specs] |
