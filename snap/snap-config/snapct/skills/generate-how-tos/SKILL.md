---
name: generate-how-tos
description: SnapCT's fork of the generate-how-tos skill. Turns a finished, verified context lake into a how-to/ folder of plain-language, task-oriented developer guides ("how do I add X here"). Lake-only: it never detects a lake and never researches the codebase from scratch. Run only through snapct/steps/step-10-how-tos.md, which owns gating, state, dispatch and the run log. Not a standalone skill.
---

# Generate how-to guides (SnapCT fork)

Turn the context lake into a `{output_root}/how-to/` folder: short, plain-language guides
that answer "I need to do X in this repo — what are the exact steps?"

These guides are read by people and by AI assistants. Every step must name a real file, and
every guide must point at a real working example.

**This file is the method. `snapct/steps/step-10-how-tos.md` is the process.** The step file
decides when this runs, tracks it in `state.yaml`, dispatches the sub-agents and writes the run
log. Do not run this folder on its own.

## What this fork changed

The upstream skill detects a lake, detects the repo shape, and has a second path that researches
the codebase directly. SnapCT always has a lake and already knows its shape, so this fork:

- has **no lake detection** and **no repo-shape detection** — the step file names the lake root
  and the unit split;
- has **no codebase-research path** — the code is opened only under the narrow fallback rules in
  `references/research-from-lake.md`;
- has **no `writing-style.md`** — the prose rules are `snapct/writing-rules.md`;
- has **no sample lake** and no installer.

## What you are NOT doing

You are not writing an audit report, scoring the codebase, or listing risks. The research
briefs in `references/research-*.md` look like an audit. They are only a **coverage map** so no
area is missed. The output is always task-oriented guides.

## The method

### 1. Research (the step file dispatches this)

Research reads the lake, area by area, for each unit. How the lake maps to the research areas,
and when a step may open real source, is in `references/research-from-lake.md`. Pick the
checklist that matches the unit's track: `research-backend.md`, `research-frontend.md` or
`research-mobile.md`. Findings go to scratch files, never back through the orchestrator's
context.

### 2. Pick the guides

Read every findings file, then `references/guide-catalog.md`. A topic earns a place only if
**all three** are true:

1. A developer will plausibly need to do it in this repo.
2. The research found a real pattern for it, with a real example to point at.
3. Doing it wrong is possible — there is an order, a gotcha, or a second file to touch.

Drop everything else. A repo with no queue gets no "add a background job" guide. **A short, true
`how-to/` folder beats a long one padded with generic advice.**

Group the topics into files:

| File | Holds |
|---|---|
| `how-to/README.md` | index — every guide, linked, grouped |
| `how-to/getting-started.md` | run it locally, seed data, common commands |
| `how-to/<unit>-features.md` | one file per app, service or feature group |
| `how-to/auth-and-permissions.md` | cross-cutting auth work, if auth spans units |
| `how-to/testing.md` | writing each kind of test here |
| `how-to/shipping.md` | env vars, migrations, release, rollback — if non-trivial |

Aim for 4–8 files, 4–10 guides each. Merge thin files rather than shipping a 2-guide file. In a
multi-repo workspace there is still **one** `how-to/` folder: group by repo or unit inside it.
In rewrite mode there is no `modules/`, so build the unit files from `features/` pages and
expect fewer guides: `getting-started`, `api`, `testing`, `shipping` plus feature guides.

Write the plan to scratch as `PLAN.md`: the file list, and under each file the exact guide
titles and which findings file each answer comes from.

### 3. Write

One writer per output file. Each writer follows:

- the **section shape** in `templates/guide.md` — `**When you need this:**` / `**Steps:**` /
  `**Copy this example:**` / `**Watch out for:**` (the shape is this skill's; the *prose* rules
  are `snapct/writing-rules.md`);
- the tone and density of `templates/example-output.md`;
- the **frontmatter** in the template: `lake_version` and `source_commits`, copied from
  `lake.yaml`. Every file carries it, `README.md` included.

Before writing a step, **open the file you are about to name** and confirm the function, export
or config key is there. Here that means the **lake file** first. Drop to real source only under
the fallback conditions in `references/research-from-lake.md`. A step you cannot verify is cut.
Never write a step from memory of how the framework works.

**Confidence markers.** A step built on a lake claim marked `[NEEDS CONFIRMATION]`, `[ASSUMED]`
or `[NEEDS HUMAN INPUT]`, or on a rule line whose `confirmed:` field is `needs-confirmation` and
whose claim the step depends on, is either cut or written as a `Watch out for:` note that says
what is unconfirmed. **Never turn an unconfirmed claim into an imperative step.** Do not copy
the bracketed marker into a guide: `resolve.py` reads every `.md` in the lake, and a marker in a
guide would show up as a question nobody can answer from there.

### 4. Assemble and check

The step file runs the checks (paths, commands, examples) and the plain-language pass. The checks
are described in the step file because they write to the run log.

## Re-running on a lake that already has how-to/

Read the existing guides first. Compare each file's `lake_version` and `source_commits` with the
lake's current `lake.yaml`. Regenerate only the guides whose cited lake files changed, plus any
new patterns. **Never overwrite a guide silently**: write the new version to scratch, show the
operator a diff against the file on disk, and replace the file only after they approve it. A
guide a person edited by hand is kept as it is unless they say otherwise. Say plainly what
changed and what was left alone.
