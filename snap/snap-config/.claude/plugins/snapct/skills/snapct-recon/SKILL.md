---
name: snapct-recon
description: >
  Pre-flight recon for a SnapCT build — decides whether a codebase is ready for one,
  and whether SnapCT's own tools understand its stack. Runs automatically at the start
  of a fresh snapct-build and blocks it on a failure. Use whenever the user asks to
  'run recon', 'check this repo before snapct', 'is this repo ready for snapct', asks
  how to scale or scope a SnapCT run on a large repo, or is about to start a fresh
  context lake on a codebase SnapCT has not seen before.
---

# SnapCT recon

Answers two questions before a build commits to anything:

1. **Will SnapCT's tools understand this stack**, or will they return something
   confident and wrong?
2. **How should this build be run** — one sitting or phase by phase, every module
   boundary or a chosen subset?

Run it:

```bash
python snapct/tools/recon.py --root [target_root]
```

Read-only. It never edits the target, never writes into `_snap-output/context/`, and
takes seconds even on a large repo.

## Why it exists

A tool that finds nothing says so loudly — `entry_points.py` reports strategy
`unsupported` and emits a diagnostic. A tool that finds *a little* says nothing
at all. Two Express routes in a 398-operation GraphQL monorepo come back as
`confidence: high` with an empty diagnostics array, and Phase 1 builds its
controller inventory on them.

So recon counts entry points a second way, from evidence the parsers do not use
(GraphQL schema operations, serverless handlers, gRPC services, queue workers),
and reports the gap.

## Reading the output

Findings carry an **owner**:

- `project` — this repo needs a change or a decision before a good build.
- `snapct` — **SnapCT itself is missing something.** These recur on every repo
  of this shape until fixed upstream, and the report names the specific file and
  function. Working around them per project is how a tooling gap becomes
  permanent. They belong in `state-manifest.md` § Tooling gaps whether or not the
  build proceeds.

The **HOW TO RUN THIS BUILD** section is the recommendation: run sequence, Phase 3
mode with a ranked starting set, and whether the blast-radius script is worth
running on this stack at all.

## The gate

| Exit | Meaning |
|---|---|
| 0 | go |
| 1 | blocking findings — a fresh build must not proceed |
| 2 | could not run — not a blocker; note it and continue |

On exit 1, present the findings and stop. Proceeding requires the human to say so
explicitly; record the approval and its reason in `state-manifest.md` § Tooling
gaps. Never make that call on the user's behalf.

This runs automatically as **Step C.6** of `snapct/steps/step-00-discovery.md` on
a fresh build. Resuming an existing build skips it — it answers a question about
starting, and that answer was already given.
