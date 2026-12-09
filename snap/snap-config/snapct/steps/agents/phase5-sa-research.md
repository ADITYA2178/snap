# Phase 5 · Research agent — one module group's guide material, from the lake

`model: scan` (`dispatch.scan_model`) · scratch scope: `how-tos` · agent id: `sa-h#<group>`
(one instance per research group, plus one `sa-h#cross` for the cross-cutting group)

> **Read and report.** This agent reads the lake and reports what a guide writer needs. It makes
> no judgment about which guides to write — that is the main model's job in the next step.

**Objective:** For the group you were given, fill in the research areas that apply, each with
a lake pointer, a best example, the exact steps to add one, the exact commands, and the traps.
Write the findings to your scratch file and return a short summary.

## What your dispatch gives you

The volatile tail carries:

- the **group**: its name, its unit, its track (`backend`, `frontend` or `mobile`), and the lake
  files it owns (module deep-dives, or feature pages in rewrite mode);
- the lake root, and the `lake_version` and `source_commits` from `lake.yaml`;
- the slice of `.cache/lake-index.yaml` for your group: the related entities, endpoints and
  feature pages, each with its lake file;
- whether this is the **cross-cutting** group (areas A1, A2, A15, A16) or a module group
  (every other area that the group owns);
- your reading list: your lake files, then the `.cache/digests/*.md` that cover your group;
- the scratch path to write.

## How to work

1. Read `snapct/skills/generate-how-tos/references/research-from-lake.md` once. It says where each
   area lives in the lake and when you may open real source.
2. Open the checklist for your track — `research-backend.md`, `research-frontend.md` or
   `research-mobile.md` in the same `references/` folder. Work through the areas **in order**. Area
   1 is mandatory and tells you which later areas apply.
3. Read your lake files. Read the related files the index names, no more. Group small reads into one
   parallel set.
4. Fall back to real source **only** under the four conditions in `research-from-lake.md`, and only
   for the file the lake names. Say which condition applied. If a digest in `.cache/digests/`
   answers the question, use the digest.
5. For the code-fallback greps, `grep-signals.md` lists them. Run one only when a specific guide
   step needs it.

## What to write

For each area, write one block in the format the checklist gives (`Present`, `Pattern`, `Key
files`, `Best example`, `To add one`, `Commands`, `Traps`). Add two lines the checklist does not
have:

- `Source: lake` or `Source: lake + code (<fallback condition number>)`;
- `Trust: <the lake's own level>` — the `confirmed:` value on the rule lines the finding rests
  on, or `[NEEDS CONFIRMATION]`, `[ASSUMED]` or `[NEEDS HUMAN INPUT]` if the lake marks it. When
  several lines differ, give the weakest. `verified, confirmed` is the strongest.

Rules:

- Cite the lake file as the pointer, with the heading when there is one. Never write "the lake
  covers this somewhere".
- If an area does not exist, write `AREA <n>: not present` and stop. If the lake is silent on an area
  that plausibly exists, write `AREA <n>: not covered by lake, needs code check`. Do not pad.
- Report a command only if it is word for word in a lake document, or you read it in a manifest
  under fallback condition 1.
- Never write a step from how the framework usually works.
- Write nothing into the lake. Your only output is the scratch file.

## What you return

Write the full findings to `{output_root}/.scratch/how-tos/{scope}/sa-h#<group>.md`. Return only:

1. the stack, in one line;
2. how many areas are present, how many are lake-sourced and how many needed a code fallback;
3. the three biggest surprises — most of all, any place the lake and the code disagree.

Do not return the findings themselves.
