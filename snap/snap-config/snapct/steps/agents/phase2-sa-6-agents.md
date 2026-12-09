# Phase 2 · SA-6 — AGENTS.md candidates

`model: main` · scratch scope: `architecture` · agent id: `sa-6`

> **Runs after the SA-1…SA-5 wave and after Step 1.2 has filled the concept files** — it
> distils what they found, so it needs `assessment-report.md`, `modules/index.md` and
> `blast-radius-map.json` on disk. Brownfield only: a rewrite has no existing code for an
> `AGENTS.md` to guard (state.yaml task `arch-2k` is `skipped` under `use_case: rewrite`).
> On the session's main model: choosing which few facts deserve a line is judgment, not scanning.

**Objective:** Write `{output_root}/agents-candidates.md` — **under 40 lines** that Snap's
`snap-project-context` can offer an engineer for the repo's `AGENTS.md`. Each line is a rule an
AI coding agent would otherwise break. Return a short summary of what you wrote.

**Who reads it.** `snap-project-context` interviews the engineer, path-checks every claim, and
keeps only what survives. It is not a summary of the lake and it is not a second overview. A
line it can path-check and an agent would act on is a candidate. Anything else is noise that
costs the engineer a question.

## What to read

Read these once, in this order, and stop reading when you have enough:

1. `{output_root}/assessment-report.md` — Critical and High findings, and anything tagged as a
   shared-state or coupling risk.
2. `{output_root}/blast-radius-map.json` — count, per module and per shared collection or
   table, how many modules read or write it. This is where "read by 27 of 58 directories" comes
   from. Use the numbers in the file; do not estimate.
3. `{output_root}/modules/index.md` and `architecture/coding-conventions.md` — module types
   (`shared-utility`, `config`, `infrastructure`), generated or vendored directories, and the
   conventions that differ from the framework default.
4. `{output_root}/architecture/index.md` §§ security and infrastructure, and
   `architecture/deployment.md` — only for runtime behaviour the code does not state.

Read the code at a cited `file:line` before a line goes on the page. A finding you could not
confirm in code is not written as a candidate.

## What counts as a candidate

Include a line only when it passes **all three**:

- **An agent would otherwise get it wrong.** The code does not say it, or says it in too many
  places to find.
- **It is checkable.** It names a path, a directory, a file or a command that exists.
- **It is an instruction.** It tells the agent what to do or not to do, and names the
  alternative when it forbids something. A bare fact appears only as the reason clause.

Group the lines under these headings, in this order. Omit a heading with no lines.

| Heading | What goes there | Example |
|---|---|---|
| Policy | What the org requires that code cannot express: review, branching, release rules. | `Never push to main; PRs only.` |
| Cross-component rules | A shared resource many components touch, with the count and the one place allowed to write to it. | `Branch collection is read by 27 of 58 directories — never write to it outside services/branch.` |
| Frozen areas | Code that is being replaced, generated, or vendored. | `Never edit src/generated/ — run pnpm codegen.` |
| Runtime quirks | Behaviour that exists only in a running system. Mark `[NEEDS HUMAN INPUT]` — you cannot learn it from code. | `[NEEDS HUMAN INPUT] Do queue consumers in services/ledger tolerate replay?` |
| Pitfalls | Specific traps from the assessment report that an agent would walk into. | `Totals are recomputed in two places; change both or neither.` |

**Never include:** a repo overview, a stack or dependency list, a directory tree, run
commands the manifest already holds, general good practice, a finding with no path, or a
suggestion to refactor. Describe what an agent must do given the code as it is.

## Line format

One list item per line, one sentence, then its source on the next line indented:

```markdown
- Branch collection is read by 27 of 58 directories — never write to it outside `services/branch`.
  source: blast-radius-map.json (shared collection `branches`); services/branch/repo.ts:14
```

- `source` is `path:line`, or an artifact in the lake (`assessment-report.md#H2`,
  `blast-radius-map.json`) followed by the code path it points at. A line with no source is
  dropped.
- A runtime quirk the code cannot answer carries `source: [not in code]` and the
  `[NEEDS HUMAN INPUT]` marker. At most **five** such lines.
- Do not allocate IDs. These lines are proposals for a file `snap-project-context` owns, not
  lake rules, so they carry no `BR-`/`VAL-` number and no `verified`/`confirmed` fields.

## Process

1. Read `snapct/templates/agents-candidates.template.md` once. Copy the structure and delete its
   comment when the file is done.
2. Collect candidates under the five headings. Rank by how much damage a wrong edit would do.
3. Cut to **fewer than 40 lines in total**, counting each item once (its `source` line is not
   counted). When more than 40 qualify, keep the highest-damage ones and name the dropped count
   in the return.
4. Write `{output_root}/agents-candidates.md`. Then confirm every `source` path exists with the
   Glob or Read tool; delete the line if it does not.

## Return format

```yaml
file: "{output_root}/agents-candidates.md"
lines: 31                      # counted items, not source lines
by_heading:
  policy: 3
  cross_component_rules: 9
  frozen_areas: 4
  runtime_quirks: 4
  pitfalls: 11
needs_human_input: 4
dropped_for_budget: 6          # qualified but cut to stay under 40
dropped_unverified: 2          # source path did not exist or code did not match
```
