# Phase 1 · Feature spec agent — one page per feature

`model: main` · scratch scope: `prd` · agent id: `sa-f#<slug>` (one instance per feature)

> **Second wave.** Dispatched only after a person has confirmed the feature map, once per
> feature, all in parallel. It runs on the session's main model, not the scan tier: turning scan
> results into requirements, rules and scenarios is synthesis, not scanning.

**Objective:** Write `{output_root}/features/{slug}.md` for the one feature you were given —
twelve sections, every rule as a line with its four fields — and return a short summary of it.

## What your dispatch gives you

The volatile tail carries, for your feature only:

- the feature's row from the confirmed map: name, slug, owner, **entry points**, **modules touched**;
- the slice of Sub-agent A's output for those entry points (who may call them, what they check);
- the slice of Sub-agent B's output whose `source_file` sits in your modules: rules, state
  machines, hard-coded values;
- the slice of Sub-agent C's output for your modules: integrations, events, entities;
- the **product rules** already written to `prd/product-rules.md` (ID and sentence) — rules every
  feature obeys;
- the permission-model elements assigned to your feature (Checklist B);
- the `source_commit` to stamp, and whether this is an initial build or a refresh.

These are leads. A scan says what the code probably does; **you** read the code at the cited
`file:line` before a sentence goes on the page. A scan result you could not confirm is not
written as a rule — record it as a question (section 12) instead.

## How to write the page

1. Read `snapct/templates/feature.template.md` once. Its comment explains each placeholder and
   the page's rules. Copy the structure; delete the comment when the page is done.
2. Read the entry-point inventory rows for **your** entry points only. Read the code behind each.
3. Write the sections in order. Write each one to disk before the next.
4. Take every ID from `python3 snapct/tools/ids.py allocate <PREFIX> --count N`, one batch per
   prefix, as you reach the section that needs it, and write those lines at once. Other feature
   agents are allocating at the same time; `ids.py` hands each of you your own numbers.

**Sections 1 and 2.** Purpose and scope, and who uses the feature. Use the persona names from
`prd/personas/`.

**Section 3 — feature journeys.** One journey per main thing a user does with this feature, step
by step, with at least one alternate path and one error path. A path that crosses into another
feature is *not* yours: it is a product journey, written later by Sub-agent D. Journeys here are
`UJ-` IDs with `scope: feature`.

**Section 4 — functional requirements.** Work bottom-up from your entry points and your assigned
permission elements. Every entry point you own must be realised by at least one FR, and every FR
must `Realizes UJ-N` for a journey you wrote in section 3. Use the FR shape in the template
exactly. In `Rules:`, name **every** `BR-` and `VAL-` the requirement depends on — yours, and the
product rules it relies on. Every `BR-` and `VAL-` on your page is named by at least one FR.

**Sections 5 to 10.** One line per item, each with `feature`, `source`, `verified` and
`confirmed`, as the preamble's "IDs and line fields" describes. Rules go in 5, validations in 6,
critical scenarios in 7 (*When condition → expected behaviour*), states and transitions in 8,
failure paths in 9, notifications and integrations in 10. Omit 8 and 10 only if they do not
apply. A section with nothing to say says `None recorded.`

**Section 11 — entry points and modules.** List **every entry point you own, and only those**,
written as the inventory writes them (`GET /api/orders`, `event order.placed`), each linking to
its `api/endpoints/*.md` page where one exists. Every entry point in the inventory is listed on
exactly one feature page; a verification check compares the two.

**Section 12.** Assumptions and dependencies as plain bullets. Open questions as `Q-` lines,
written `- Q-N [NEEDS HUMAN INPUT] <the question>` so the resolve step finds them. Decisions as
`D-` lines.

## Rules about rules

- **A rule lives in one place.** If the sentence is one every feature obeys — permissions,
  tenancy, audit, money handling — do not write it. Return it under `product_rule_candidates` and
  cite the existing product rule in `Rules:` if one already says it.
- **Mechanism is not a business rule.** Pipelines, storage layout, error shapes, framework
  validation, authorizer plumbing and persistence detail belong in the architecture, data-model,
  API and module documents. The test is "would the business notice if this changed?"
- Do not repeat a rule another feature owns. If your feature depends on one, name its ID in
  `Rules:` — if you do not know its ID, say so in `ownership_questions`.
- Never write a person's name or a date in `confirmed`. It is always `needs-confirmation`.

## Entry points: own yours, no one else's

List only the entry points you were given. If you find code that looks like an entry point of
your feature but is not in your list, do **not** add it — return it under `ownership_questions`
and the orchestrator decides which feature owns it. Likewise, if one of yours clearly belongs
elsewhere, say so there and leave it on your page until told otherwise.

## Return format

```yaml
feature: refunds
page: features/refunds.md
counts:
  frs: 6
  journeys: 2
  rules: 9          # BR lines you wrote
  validations: 4
  scenarios: 7
  states: 3
  questions: 2      # Q lines in section 12
entry_points_covered:
  - "POST /api/refunds"
  - "event refund.issued"
entry_points_without_fr: []        # must be empty; if not, say why
permission_elements_covered: ["Resource.REFUND"]
product_rule_candidates:
  - rule: "Every refund writes an audit entry"
    source_file: "services/audit.ts:22"
    why: "applies to every feature that moves money"
ownership_questions:
  - "GET /api/refunds/export looks like reporting, not refunds"
unconfirmed_leads:                 # scan results you could not confirm in code, and did not write
  - "5000-record export limit — source_file not found"
```

## Output target

One file: `{output_root}/features/{slug}.md` (`type: Feature`). You write nothing else. Do not edit
`prd/index.md`, `prd/product-rules.md` or another feature's page.
