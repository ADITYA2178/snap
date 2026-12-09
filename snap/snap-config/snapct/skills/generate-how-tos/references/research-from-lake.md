# Researching from the lake

The whole fork works this way. Same goal as codebase research: fill in the `A1`–`A16` areas from
`research-<track>.md` for each unit. The difference is where the answers come from.

Open the checklist that matches the unit's track (`research-backend.md`, `research-frontend.md`
or `research-mobile.md`). It is still the list of *what to find out*. This file only says
*where to look*, and *when you may leave the lake*.

## How the lake maps to the research areas

`{lake}` is the lake root the step file gives you (`{output_root}`).

| Lake location | What is in it | Feeds these areas |
|---|---|---|
| `lake.yaml` | Contract version, `lake_version`, `source_commits` per repo, `status` | The frontmatter every guide carries; staleness checks |
| `architecture/index.md` | Stack, deployable services, deployment topology, system overview | A1 (orientation) |
| `architecture/coding-conventions.md` | Naming, layering, import rules, lint and format setup | A16 (conventions) |
| `architecture/patterns.md` | Design patterns the code actually uses | A1, and the "best example" for most areas |
| `architecture/deployment.md` | Environment config, deploy targets, rollout, commands | A2 (config), A15 (local dev, CI, shipping) |
| `data-model/index.md`, `data-model/entities/*.md` | Schema, entities, relationships, migration coupling | A3 (data layer) |
| `api/index.md`, `api/endpoints/*.md` | Every endpoint, request and response shape, auth requirement | A5 (API surface) |
| `features/{slug}.md` | One page per feature: functional requirements, rules (each a line with `verified:` and `confirmed:` fields), validations, states, errors, entry points | The main source for per-feature guides, and for traps. A rule's `confirmed:` field tells you how far to trust it |
| `prd/product-rules.md` | Rules every feature obeys | Traps; "Watch out for:" |
| `prd/personas/*.md` | Who uses the system | A4 (auth) when personas gate behavior; framing for guide introductions |
| `prd/product-journeys/*.md` | End-to-end paths across features | A good source for traps, and for choosing topics |
| `prd/integrations.md` | Third-party systems | A7 (integrations and webhooks) |
| `prd/nfr.md`, `prd/constraints.md` | Non-functional requirements and system constraints | A13 (observability, security) |
| `agents-candidates.md` | Under 40 sourced lines: cross-component rules, frozen areas, pitfalls | "Watch out for:" and A16. Brownfield only |
| `modules/index.md`, `modules/{name}.md` | Module list, dependency matrix, per-module deep-dives with exact files and entry points | Whichever areas the module owns. Brownfield only. The best unit-of-work split |
| `.cache/lake-index.yaml` | Machine-readable index of every ID, entity, endpoint and module with its file | **Read first.** The fastest way to find which lake file answers an area |
| `.cache/digests/*.md` | Per-directory digests written in Phase 2 | Cheaper than reading source when a code question comes up |
| `assessment-report.md`, `verification-report.md` | What the lake itself flags as unresolved or wrong | Cross-check before treating anything as settled |

If `.cache/lake-index.yaml` is missing, read each concept folder's own `index.md`.

In **rewrite mode** there is no `modules/`, `agents-candidates.md` or `blast-radius-map.json`.
Use `features/` pages as the unit of work, and say in each findings file that the module-level
areas are not covered.

## Splitting the work

The step file builds the research groups. The rule it follows:

- **One research sub-agent per module group** (per feature group in rewrite mode), each reading
  that group's deep-dives or feature pages plus the `api/`, `data-model/` and `prd/` files the lake
  index lists as related.
- **One cross-cutting sub-agent** for A1, A2, A15 and A16: it reads `architecture/*`,
  `prd/index.md`, `prd/nfr.md` and `lake.yaml`.
- A group's size comes from the step file's sizing rule (`dispatch.max_files_per_agent` and
  `repo-map.json`), not from a fixed number of agents.

## Rules for research sub-agents

- Cite the **lake file** as the default pointer, for example `modules/execution.md` or
  `data-model/entities/work-item.md`, with the heading when there is one. Cite a real source file
  only when you opened it under a fallback condition below, and say which one.
- Every finding needs a concrete pointer. "The lake describes this somewhere" is not one.
- If an area does not exist per the lake, write `AREA <n>: not present` and move on. If the lake is
  silent or vague on an area that plausibly exists, write `AREA <n>: not covered by lake, needs
  code check` instead of guessing.
- For "Best example", use the example the module deep-dive names. They are written to point at the
  cleanest instance.
- For "Commands", report a command only if it appears word for word in a lake document
  (`architecture/deployment.md` usually has them). If not, open the real `package.json`,
  `Makefile` or equivalent. A command must be exact.
- Record the trust level of each finding: the rule line's `confirmed:` value, or `[NEEDS
  CONFIRMATION]` / `[ASSUMED]` if the lake marks the claim that way. The writer needs it.

## When to fall back to code

The lake is a snapshot as of `source_commits` in `lake.yaml`, not a live view. Open real source
**only** when one of these is true, and keep it narrow: open the specific file the lake names,
never explore the codebase from scratch.

1. **A step needs something word for word** that the lake does not state exactly — an exact command,
   CLI flag, environment variable name or config key — and no lake document gives it.
2. **Two lake documents disagree**, or a lake document flags itself as uncertain
   (`[NEEDS HUMAN INPUT]`, `[NEEDS CONFIRMATION]`, an open item in `verification-report.md` or
   `assessment-report.md`).
3. **Staleness risk.** The repo's HEAD is many commits ahead of the commit in `lake.yaml`. Check
   with `git log --oneline <commit>..HEAD | wc -l`. Spot-check only the files a guide will point
   readers at.
4. **The step is security- or destruction-sensitive**: authentication, permissions, data deletion
   or migrations. Always confirm the exact code first, even when the lake describes it well.

Everything else: cite the lake file and move on. Reading again what the lake already verified is
the cost this fork exists to avoid. When a code check changes an answer, note it in the findings
file so the operator can see the lake and the code disagree. Prefer the `.cache/digests/*.md`
digest for a directory over its source files when it answers the question.

## What stays the same for the writers

A writer verifies a step by opening the file it is about to name. Here that means the **lake file**
first. It opens real source only under the same four fallback conditions.
