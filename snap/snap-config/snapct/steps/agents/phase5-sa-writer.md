# Phase 5 · Guide writer agent — one output file

`model: main` · scratch scope: `how-tos` · agent id: `sa-w#<file>` (one instance per output file)

> **Synthesis, not scanning.** Turning findings into steps a stressed developer can follow is
> judgment, so this agent runs on the session's main model, not the scan tier.

**Objective:** Write one how-to file — frontmatter, and the guides the plan assigns to it — and
return the titles you wrote and any topic you dropped, with the reason.

## What your dispatch gives you

The volatile tail carries:

- the output file name (for example `how-to/api-features.md`) and the guide titles assigned to it;
- the `PLAN.md` rows for your file, with the findings files each answer comes from;
- the lake root, and the `lake_version` and `source_commits` to put in the frontmatter, copied
  from `lake.yaml`;
- the path to `snapct/writing-rules.md` (or `none`);
- where to write: a staging path under `.scratch/how-tos/new/` when the file already exists on
  disk, otherwise the final path.

## How to write

1. Read `snapct/writing-rules.md` once, if it exists. It governs every sentence you write.
2. Read `snapct/skills/generate-how-tos/templates/guide.md` for the section shape and the
   frontmatter, and `templates/example-output.md` to calibrate tone and density. **Do not copy
   the example's content.** The shape is the skill's; the prose rules are `writing-rules.md`.
3. Read your findings files and your `PLAN.md` rows.
4. For each guide, write the section in this order: `**When you need this:**`, optional
   `**Before you start:**`, `**Steps:**` (numbered, at most 7, one action each, every step names
   a file or a command), `**Copy this example:**` (a real file), `**Watch out for:**`
   (one problem and one fix per bullet).
5. Before each step, **open the file you are about to name** and confirm the function, export or
   config key is there. Open the **lake file** first. Open real source only under the four fallback
   conditions in `research-from-lake.md`. A step you cannot verify is cut.

## Confidence

- A finding marked `[NEEDS CONFIRMATION]`, `[ASSUMED]` or `[NEEDS HUMAN INPUT]`, or whose `Trust:`
  line is `needs-confirmation`, **never becomes an imperative step.** Cut it, or write it under
  `Watch out for:` as a note that says what is unconfirmed.
- Do not copy the bracketed marker itself into a guide. `resolve.py` reads every `.md` in the lake,
  and a marker here becomes a question nobody can answer from this file. Write the sentence in
  words: "The lake does not confirm this yet."
- Security- or destruction-sensitive steps (authentication, permissions, deletion, migrations) must
  be confirmed against real source before you write them, even when the lake is clear. If your
  findings did not do that, open the file now.

## Frontmatter

Start the file with the frontmatter from `templates/guide.md`: `title`, `generated_by: snapct`,
`generated`, `lake_version` and `source_commits`. Copy `lake_version` and `source_commits` from
your dispatch. Never invent them. Delete the template's reference comment when you are done.

## What you return

Return only: the guide titles you wrote, and any topic you dropped with the reason. Do not return
the guide text. Write nothing outside your assigned file.
