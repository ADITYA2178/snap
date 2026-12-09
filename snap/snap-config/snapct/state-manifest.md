# Context Lake Decisions & Audit Log

## How this file works

This file is the **human-readable record** of a context-lake run: what was decided, and
what happened, in the order it happened. It is written for a person to read later.

Machine state — every task, its status, dependencies, and timestamps — lives in
`snapct/state.yaml`, not here. That is the file the agent reads to decide what to do next
and the file `snapct status` parses. Keeping the two apart means a status query never has
to parse prose, and this log never has to stay machine-readable.

| | `snapct/state.yaml` | `snapct/state-manifest.md` (this file) |
|---|---|---|
| Holds | tasks, statuses, timestamps, dependencies, `overall_status` | audit log, user decisions |
| Written | before and after every task | as things happen and as questions are answered |
| Read by | the agent (to resume) and `snapct status` | a person, later |
| Format | strict YAML — a parse error breaks resume | markdown; free-form entries |

**Do not record task status here.** If you find yourself writing "prd-2a is done" into
this file, it belongs in `state.yaml`.

> **Greenfield.** For `use_case: greenfield` the tasks live in the `intake` track of
> `state.yaml`, not here. This file still holds the decisions log and tooling gaps. Intake logs
> `[NEEDS CONFIRMATION]` decisions for the classification table, the feature map and unattended
> defaults in the decisions log below. An unattended run that stops because
> `preferences.planning_root` is not set writes `[NEEDS HUMAN INPUT]` with the question here
> first. A `state.yaml` with no `intake` track means intake does not apply.

> **Upgrading from SnapCT 2.x?** Earlier versions kept the task blocks (TRACK 0–4) in this
> file. On the first run against such a lake, the agent moves them into `snapct/state.yaml`
> once, preserving every status and timestamp, and reduces this file to the two logs below.
> See `SNAPCT.md` § State management. Nothing is lost and no output document is touched.

---

## Audit log

<!-- What happened is recorded in `.snapct/run-log.jsonl`, written by
  snapct/tools/run_log.py — every task, dispatch, gate, decision, fallback, skip and
  script call, with its timestamps and counts. This section is NOT that. Do not
  restate the log here.

  An entry belongs here only when there is judgement the log's fields cannot carry:
  why a decision went the way it did, what a finding actually means, what a reader
  should do differently. Most events generate no entry at all.

  Cite the log's timestamp and state the reasoning. Never repeat counts or file
  lists — two records of the same facts drift, and the drift is invisible until
  someone compares them.
-->

```
# Format: [timestamp of the event in the run log] [what it means]
# Example entries:
#
# 2026-08-31T14:02:00Z  The Kinesis junk skip is a property of the CALL SITE, not the
#                       record: sfn.ts:62 gates on serviceType &&, and 3 dispatch call
#                       sites omit it. Documented as a call-site rule, not a schema one.
#
# 2026-09-01T09:40:00Z  entry_points.py fell back because the stack is a custom router,
#                       not because the parser is wrong. Worth a tooling-backlog entry
#                       only if a second client turns up on the same shape.
#
# (A task that simply started and completed needs no entry. The log has it.)
```

---

---

## Tooling gaps

<!-- Where SnapCT's own scripts came up short on THIS codebase.
  Not defects in the lake and not user decisions — observations about SnapCT
  itself, kept so they can be reported upstream and the tool can improve as it
  meets more real legacy codebases. Never blocks a run: every consumer of a
  script's output has a fallback, and the run completes either way.

  Two sources:
    - repo_map.py's `diagnostics` array (step-00 Step C.5) — mechanical: a
      framework fingerprinted but no entry-point glob matched, manifests present
      but no framework recognized, and so on.
    - Sub-agents reporting a large delta between what a script predicted and
      what they actually found (e.g. step-01's entry-point inventory finding
      many endpoints the candidate list missed).
-->

```yaml
tooling_gaps:
  - date: "2026-12-09"
    source: "check_lake.py"
    code: "page-frontmatter-ref-pattern"
    severity: "warning"
    detail: "Expects a feature ref like F-01. This PRD numbers features M1-F01 to M4-F07, so all 51 pages warn."
    context: "intake-2c"
  - date: "2026-12-09"
    source: "check_lake.py"
    code: "orphan-ids-planner-refs"
    severity: "warning"
    detail: "887 planner IDs (BR-001, FR-022 and so on) written in line text are read as lake IDs with no declaration. The PRD's own IDs share the BR-/FR- prefixes with lake IDs."
    context: "intake-2c"
  - date: "2026-12-09"
    source: "intake step"
    code: "no-fsd-files"
    severity: "info"
    detail: "Planning folder has one Master PRD and no per-feature FSDs. Features were read from PRD section 5.1 by line range. Worked by hand with briefs."
    context: "intake-0"
# Example:
# tooling_gaps:
#   - date: "2026-03-30"
#     source: "repo_map.py"
#     code: "entry-points-empty"
#     severity: "warning"
#     detail: "framework 'flask' was fingerprinted, but none of the 11 entry-point globs matched any file"
#     context: "disco-1b"
#   - date: "2026-03-30"
#     source: "step-01 entry-point inventory"
#     code: "candidate-list-thin"
#     severity: "warning"
#     detail: "inventory found 84 entry points; repo-map candidates covered 11 of them"
#     context: "prd-0.5"
```

---

## User decisions log

<!-- Record decisions the user made during the process.
  This makes the process reproducible — if you regenerate, you can 
  replay these decisions without re-asking.
-->

```yaml
decisions: []
# Example:
# decisions:
#   - date: "2026-03-30"
#     context: "prd-0: scope confirmation"
#     question: "Should I include the admin dashboard module?"
#     answer: "Yes, include it"
#   - date: "2026-03-30"
#     context: "prd-2b: business rule BR-4.2.1"
#     question: "Free shipping threshold: code says $50, comment says $75"
#     answer: "$50 is correct, comment is outdated"
#   - date: "2026-11-13"
#     context: "intake-0: classification checkpoint"
#     question: "Rank for the file notes/2026-11-12-call.md?"
#     answer: "note, lowest rank"
#   - date: "2026-03-30"
#     context: "module selection"
#     question: "Which modules to deep-dive?"
#     answer: "orders and payments only for now"
```
