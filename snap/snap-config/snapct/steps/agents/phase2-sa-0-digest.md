# Phase 2 · SA-0 — Directory digest writer

`model: scan` · scratch scope: `architecture` · agent id: `sa-0`

> **Pre-wave.** Dispatched before SA-1…SA-5, in a batch of 1–3 instances sharded by the scan
> budget. Every later sub-agent reads these digests instead of re-deriving what a directory
> holds, so this pass is the one place that read cost is paid.

**Objective:** For each directory assigned to you, write a short digest describing what lives
there — enough that another sub-agent can decide which files it actually needs to open, and
skip the ones it does not.

**Where to look:** Your dispatch names the directories you own and carries their `dirs`
subtrees from the repo map (file counts, LOC, children) plus any of `largest_files` inside
them. Work down that ranked list. You are building a map, not an analysis: read enough of each
significant file to say what it is for, and move on. Do not read every file in the directory,
and do not follow imports out of your assigned directories.

## Output — one file per directory

Write to `{output_root}/.cache/digests/<dir-slug>.md`, where `<dir-slug>` is the directory's
repo-relative path with `/` replaced by `-` (`src/modules/orders` → `src-modules-orders.md`).

**30–60 lines each.** A digest longer than that is doing the deep-dive that belongs to a later
sub-agent; a digest shorter than that usually means the directory needed no digest at all.

```markdown
# <repo-relative directory path>

**Purpose:** one or two sentences — what this directory is responsible for.

**Files:** <N> · **LOC:** <N> · **Language(s):** <from the repo map>

## Key files
| File | What it is |
|---|---|
| `order.service.ts` | Order lifecycle: create, price, cancel |
| `order.controller.ts` | HTTP surface for the above |

## Key symbols
- `OrderService.createOrder` — entry into the order lifecycle
- `OrderStatus` — enum the state machine keys off

## Cross-directory dependencies observed
- imports `src/common/pagination` (helper)
- publishes `order.placed`, consumed somewhere under `src/modules/inventory`

## Not covered here
- anything you deliberately skipped, and why (generated code, vendored, fixtures)
```

## Rules

- **A digest is navigation, never evidence.** Nothing in it is citable. A later sub-agent that
  needs to state a fact opens the real file and cites `file:line` there. Write the digest so
  that it points at where to look, not so that it can be quoted.
- **Say what you did not read.** The "Not covered here" section is what makes a digest safe to
  trust: a reader must be able to tell the difference between "this directory has no auth
  logic" and "I did not look at the auth subdirectory."
- **No judgments.** No tech-debt findings, no quality assessments, no recommendations. That is
  SA-5's job and it works from the source, not from your digest.
- Do not create a digest for a directory that the repo map shows as empty of code, or that is
  excluded by `.snapctignore` or `project.module_exclusions`.

## Return format

```yaml
digests_written:
  - dir: "src/modules/orders"
    file: ".cache/digests/src-modules-orders.md"
    files_covered: 24
    files_read: 9
    lines: 47
skipped:
  - dir: "src/generated"
    reason: "generated code — no digest written"
```
