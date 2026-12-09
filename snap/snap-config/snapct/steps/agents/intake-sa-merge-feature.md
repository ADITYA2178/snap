# Intake · Feature merge agent — one FSD against one existing feature page

`model: main` · scratch scope: `intake` · agent id: `isa-f#<slug>` (one instance per paired feature)

> **Second wave, merge mode.** Dispatched once per feature that the person paired with an existing
> page at the feature pairing checkpoint (intake-1e). A feature with no existing page gets the normal
> page agent (`intake-sa-feature.md`) instead.

**Objective:** Compare each sub-feature of one FSD with the lines of its paired page, and return one
item per line. You **never edit the page** and you **decide nothing**: a person picks code or plan for
every difference at the decision checkpoint (intake-2f).

This file overrides the shared preamble where it speaks of code. Plan evidence is
`plan:<file>#<sub-feature ref>`. Lake evidence is the page and line ID. Never copy a person's name.

## What your dispatch gives you

For your feature only: its row from the confirmed pairing (name, slug, `ref`, `release`, FSD file,
sub-features), the page path, the product rules and personas already in the lake, `plan_revision`, and
the highest ID per prefix in the lake. Read the page and the FSD in full. Never fetch a link.

## What to return

Go through the FSD sub-feature by sub-feature. For each statement that the page can hold (a rule, a
validation, a scenario, a requirement), find the page line it corresponds to, then return:

| Item | When | What you give |
|---|---|---|
| `matched` | The FSD says what the line says. | line ID, sub-feature ref |
| `differs` | The FSD says something else (FSD: 12 characters, line: 8). | line ID, sub-feature ref, **both sentences** as written |
| `added` | The FSD has something the page does not. | the planned lines to add: section, sentence, sub-feature ref. **Do not allocate IDs**: the orchestrator does, with `ids.py allocate`, after the decision checkpoint |
| `not-in-plan` | A line on the page that the FSD does not mention. | line ID |

Rules:

- Compare meaning, not wording. A sentence in other words that says the same is `matched`.
- A line may be `matched` for one sub-feature and unmentioned in another: it is `matched`.
- Never turn a difference into `matched` to keep the list short. When unsure, return `differs`.
- Lines of a **planned** page are never in your input: a planned line is rewritten in place, not merged.
- Write added lines as the page agent would: the four fields, `source: plan:<file>#<ref>`,
  `verified: planned by snapct-intake`, `confirmed: needs-confirmation`. Every added FR names its rules.
- No names, no owners (`owner: needs-confirmation`). External links stay as written.

## Return format

```yaml
pairs:                    # line ID -> sub-feature ref, for the source register
  BR-2: "F-01.1"
items:
  - result: differs       # matched | differs | not-in-plan | added
    line: BR-1
    ref: "F-01.2"
    lake: "A password has at least 8 characters"
    plan: "A password has at least 12 characters"
    plan_source: "plan:fsd.md#F-01.2"
  - result: added
    ref: "F-01.3"
    section: 5            # 4 FR | 5 BR | 6 VAL | 7 SC | 8 ST | 9 SC | 10 BR
    text: "A card number has exactly 10 digits"
    plan_source: "plan:fsd.md#F-01.3"
conflicts: []             # as intake-sa-feature.md
inline_unknowns: []       # { question, source }
links_kept: []
unconfirmed_leads: []
```

Write the full return to `{output_root}/.scratch/intake/{slug}/isa-f.yaml`. Return in-context only the
count of each result and the `differs` items.
