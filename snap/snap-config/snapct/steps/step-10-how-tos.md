# Step 10 — Phase 5: Developer how-to guides

## Goal

Turn the finished lake into a `{output_root}/how-to/` folder of short guides: "how do I add an
endpoint here", "how do I add an environment variable here". Each guide names real files and points
at a working example. The guides are read by developers and by AI assistants.

This is **Phase 5, and it is optional.** It always asks first. Nobody pays for it unless they say
yes. It never changes a concept file in the lake, and it never changes `lake.yaml`.

**It reads the lake and not the codebase.** The method is the forked skill at
`snapct/skills/generate-how-tos/`. This file is the process around it: the gate, the state, the
dispatch, the run log and the checks. Read `snapct/skills/generate-how-tos/SKILL.md` once before
Step 2.

**Phase 4 does not verify these guides.** `how-to/` is not an OKF concept folder, so
`check_lake.py` never scans it, and verification ran before the guides existed. A lake marked
`verified` does not mean the guides are verified. Step 5 runs a small check of its own, and says
what that check is and is not.

---

## Tasks

The track is `how-tos` in `state.yaml`. Skipping is a status, never a deletion.

| Task | What it does |
|------|--------------|
| `how-1` | The gate and the Phase 5 question |
| `how-2` | Research the lake for guide material |
| `how-3` | Choose the guides to write |
| `how-4` | Write the guides into `how-to/` |
| `how-5` | Check paths, commands and examples; write `how-to/README.md` |

---

## Entering this step

There are two ways in. They differ only in how the question is handled.

| Entry | When | What changes |
|-------|------|--------------|
| **Phase 5 route** | `SNAPCT.md` § Phase routing: Phase 4 is `done`, `lake.yaml` `status` is `verified`, and Phase 5 is `pending` | Ask the Phase 5 question (Step 1). |
| **Command** | The operator says `generate how-tos`, `developer guides`, `onboarding guides` or `how-to folder` | The operator has already said yes. Do not ask the question. Run the gate's warnings, then set the Phase 5 tasks to `pending` and run. This is also how guides are regenerated after a refresh. |

**A missing track.** If `state.yaml` has no `how-tos` track (an older lake), add the five tasks
above as `pending`, with `how-1` depending on `verify-3`, then continue. Log it in the audit log.

**A re-run.** If `{output_root}/how-to/` already exists, this is a re-run. Follow "Re-running" in
`snapct/skills/generate-how-tos/SKILL.md`: nothing on disk is replaced without a diff the operator
has seen.

---

## Prerequisites

- **Phase 2 is `done`.** The guides need architecture, API and data model. If not, stop and say so.
- `python3 snapct/tools/lake_paths.py` gives the lake root. Do not search for it.
- `{output_root}/lake.yaml` exists. If it does not, this is a legacy lake: say so and stop. The
  guides record `lake_version` and `source_commits` from that file.

**The Phase 5 route additionally requires** `verify-3` `done` and `lake.yaml` `status: verified`.
If Phase 4 finished with `status: issues-found` or the lake is `stale`, do not ask. Leave Phase 5
`pending`, say that the guides need a verified lake, and tell the operator that `generate how-tos`
still works and will warn.

**The command path only warns:**

```
Output to user:
"The lake is [not verified / marked stale / has N open questions]. Guides built now will rest on
 claims that may change. I can still write them, and I will mark every unconfirmed claim instead of
 turning it into a step.

 Continue? (yes / no — default: no)"
```

**In rewrite mode** there is no `modules/` and no `agents-candidates.md`. Say once that the guides
will be thinner: `getting-started`, `api`, `testing`, `shipping`, and feature guides built from
`features/`.

---

## Step 1 — The gate and the question (`how-1`)

Set `how-1` to `in-progress` in `state.yaml` and write it. Write a `phase` event
(`how-tos`, `started`) at the first flush.

### 1.1 Count the open questions

```bash
python3 snapct/tools/resolve.py --output-dir {output_root} --status
```

If any are open, you will say the number in the question. Guides built on a claim that a person has
not confirmed go stale as soon as it is answered.

### 1.2 Ask (Phase 5 route only)

```
Output to user:
"Phase 4 is done and the lake is verified. Generate developer how-to guides now?

 They are short, step-by-step guides ("how do I add an endpoint here") built from the lake. They
 cost sub-agent time and tokens, and Phase 4 will not verify them.
 [Open questions: N — say 'resolve' first if you want them settled before the guides are written.]
 [Rewrite mode: there are no module docs, so the guides will be thinner.]

 (yes / skip — default: skip)"
```

Leave out the two bracketed lines when they do not apply. If the operator says `resolve`, do that
first, then ask again.

### 1.3 Record the answer

Write a `gate` event: `at: "phase-5"`, `asked: "Generate developer how-to guides now?"`,
`answered: "yes"` or `"skip"`.

- **yes** → set `how-1` to `done` and go to Step 2.
- **skip** → set `how-1` through `how-5` to `skipped` in `state.yaml`, write a `phase` event
  (`how-tos`, `skipped`) and a `skipped` event for the track with the reason, tell the operator one
  line — "Skipped. Say 'generate how-tos' any time to create them." — and **return to `SNAPCT.md`**,
  which shows the completion banner.

### 1.4 Unattended mode

Nobody is there to answer. **The default is skip.** Take it, and log it to `state-manifest.md`
§ User decisions log:

```
[NEEDS CONFIRMATION] Generate developer how-to guides? — assumed skip, unattended run
```

Write a `decision` event too (`who: "carter"`), then follow the **skip** branch above. The completion
banner's `Decisions needing review` count picks the line up. Reasons: it costs tokens nobody asked
for, guides built over open questions go stale, and skip is undone by one command.

---

## Step 2 — Research the lake (`how-2`)

Set `how-2` to `in-progress` and write it.

### 2.1 Build the lake map

Read `lake.yaml` (the `lake_version`, `source_commits` and `status`), `.cache/lake-index.yaml` and
`architecture/index.md` yourself. In brownfield also read `modules/index.md`. Do not delegate this.
End with a lake map and print it, one line per unit, no prose:

```
Lake root: {output_root}    lake_version: 1.2.0    status: verified
Stack: FastAPI / Python 3.12 + Postgres (from architecture/index.md)
Units: orders (backend)  ·  web (frontend)  ·  cross-cutting
```

A unit is a deployable app or service named in `architecture/index.md`. Its **track** is
`backend`, `frontend` or `mobile`. A combined repo has one unit per app. **There is one
`how-to/` folder for everything.** In rewrite mode the units come from the feature pages.

If the lake's recorded commit is far behind the repo's HEAD, say so (`git log --oneline
<commit>..HEAD | wc -l`). It raises how often a research agent will use the code fallback.

### 2.2 Size the research groups

Do not use a fixed number of agents. Use the scan-scope budget in `SNAPCT.md` § State management →
Parallel task handling:

1. For each module (feature page in rewrite mode), read the size of the source it owns from
   `{output_root}/.cache/repo-map.json` — the `dirs` entries for its `owns_files` globs in
   `blast-radius-map.json`, or for the directories its page names. A lookup, not an estimate. This is
   the worst case a research agent could read if it falls back to code.
2. Group related modules (use the dependency matrix in `modules/index.md`) so that **each group's
   total is at most `dispatch.max_files_per_agent`**. A module that alone exceeds it is its own group.
3. Add one **cross-cutting group** (`cross`) for areas A1, A2, A15 and A16.
4. If `repo-map.json` is missing, say so once and group by the module list, about five modules per
   group.

Run up to 4 groups at a time and queue the rest.

### 2.3 Dispatch

Assemble each dispatch prompt in the order `SNAPCT.md` § Sub-agent dispatch model requires: the
shared preamble verbatim, then `snapct/steps/agents/phase5-sa-research.md` verbatim, then the volatile
tail — the group, its track, the lake root, `lake_version` and `source_commits`, the slice of
`lake-index.yaml` for the group, its reading list (its lake files, then `.cache/digests/*.md`), and
the scratch path:

```
{output_root}/.scratch/how-tos/{scope}/sa-h#<group>.md
```

`{scope}` is `_` for a single group, or the unit name. The research agents are **scan-type**: dispatch
them on `dispatch.scan_model` where the platform supports it. If one returns outside its return
format, redo that one dispatch on the main model before failing the task. Without a fork primitive,
run them one at a time and make the scratch files mandatory.

Write one `dispatch` event per agent (`agent`, `model`, `shard` for the group, `files`). Do not read
the findings files back into your own context yet.

### 2.4 Close the task

Collect the three-line summaries. Report any place the lake and the code disagree: it is a finding
about the lake, so tell the operator. Set `how-2` to `done` with its `metrics:` block
(`dispatches`, `scratch_bytes`, and `tokens` only if the platform reports it).

---

## Step 3 — Choose the guides (`how-3`)

Set `how-3` to `in-progress`. This is synthesis, so it stays on the **main model**.

1. Read every findings file in `.scratch/how-tos/`, then
   `snapct/skills/generate-how-tos/references/guide-catalog.md`.
2. Apply the selection test from `SKILL.md`. A topic needs a real pattern with a real example, and
   something to get wrong. Cut the rest. A short, true folder beats a padded one.
3. Group the topics into files as `SKILL.md` describes (4–8 files, 4–10 guides each, one `how-to/`
   folder, grouped by unit inside it).
4. Write `.scratch/how-tos/PLAN.md`: the file list, and under each file the exact guide titles and the
   findings file each answer comes from.
5. Drop any topic whose only support is an unconfirmed claim. Say which.

Show the operator the plan in a few lines (files and guide titles). In interactive mode, give them a
chance to cut or add topics; in unattended mode, continue.

Set `how-3` to `done`.

---

## Step 4 — Write the guides (`how-4`)

Set `how-4` to `in-progress`. One writer per output file, up to 4 at a time, on the **main model**.

Assemble each dispatch as the shared preamble, then `snapct/steps/agents/phase5-sa-writer.md`, then the
volatile tail: the file name and its guide titles, its `PLAN.md` rows, the lake root, `lake_version`
and `source_commits` copied from `lake.yaml`, and `preferences.writing_rules` (default
`snapct/writing-rules.md`).

- **New folder:** writers write straight to `{output_root}/how-to/`.
- **Re-run:** writers write to `.scratch/how-tos/new/`. Compare each file with the one on disk,
  using the `lake_version` and `source_commits` in its frontmatter to see what the lake changed since.
  Show the operator a diff for each changed file and replace only the ones they approve. A file edited
  by hand is kept unless they say otherwise. Report what changed and what was left alone.

Write one `dispatch` event per writer. Set `how-4` to `done` with its `metrics:` block.

---

## Step 5 — Check, index, finish (`how-5`)

Set `how-5` to `in-progress`.

### 5.1 The Phase 5 check

This is **not** Phase 4 verification. It checks that what the guides name exists. It does not check
that a guide is correct. Run it by looking: never run a command to test it.

1. **Paths.** Every lake file path named in a guide exists in the lake. Every source file path that
   came from a code fallback exists in the target repo. Do not flag a name that is not meant to
   exist: a glob (`*.test.js`), a file the reader is told to create (`src/orders/cancel.test.js`),
   or a file the guide says is **missing** (a "Watch out for" that warns the lake names a file that
   does not exist). Flag a path only when a step sends the reader to open or edit it. A path written
   relative to the folder the guide states ("all paths are relative to `src/`") is resolved from there.
2. **Commands.** Every command in a guide is defined in the lake document it came from, or in the
   repo's manifest: a script in `package.json`, a target in a `Makefile`, a task in the build file.
   Built-in tool commands (`npm install`, `npm test`, `git status`) need no definition. Also search the
   guides for any command the research found to be wrong (it was listed as a lake-versus-code
   disagreement) and confirm it appears only as a warning, never as a step.
3. **Examples.** Every `Copy this example:` names a file that exists, and the symbol it points at is
   in that file.
4. **Security-sensitive guides** — authentication, permissions, deletion, migrations — have each step
   confirmed against real source, not only the lake.
5. **No markers.** `grep -rnE "\[(NEEDS CONFIRMATION|ASSUMED|NEEDS HUMAN INPUT)\]" {output_root}/how-to/`
   finds nothing. A marker in a guide would show up as a question for `resolve.py`.
6. **Frontmatter.** Every file in `how-to/`, `README.md` included, carries `lake_version` and
   `source_commits` that match `lake.yaml`.

Fix or cut anything that fails. Write a `fallback` event for any check you could not run, with the
reason. Write a `script` event if you ran one.

### 5.2 Index and style pass

1. Write `how-to/README.md` from `snapct/skills/generate-how-tos/templates/README.md`. Link every guide
   and every section anchor. Check each anchor: the section title, lowercased, punctuation dropped,
   spaces to hyphens.
2. End the README with a one-line note: `Checked: paths, commands and examples — N guides, M items
   fixed or cut. This is not Phase 4 verification.`
3. Read each guide once against `snapct/writing-rules.md`. The usual failures are a sentence over 25
   words and a step that does three things. Rewrite them.

### 5.3 Finish

1. Delete `{output_root}/.scratch/how-tos/`. A resume may still need it until now, so do this last.
2. Set `how-5` to `done` with its `metrics:` block. Flush the events and write a `phase` event
   (`how-tos`, `completed`, `tasks: 5`).
3. Tell the operator: the folder, the number of files and guides, anything left out and why, how
   many items the check fixed or cut, and that the guides are **not** verified by Phase 4.
4. **Return to `SNAPCT.md`**, which shows the completion banner.

---

## State and the run log

- Set each task `in-progress` before it starts and `done` after, writing `state.yaml` each time,
  with the `metrics:` block in the same write (schema: the header of `state.yaml`).
- Events go through `snapct/tools/run_log.py append` only, batched at task boundaries. Anything
  exceptional (a fallback, a failed check, a refused answer) flushes at once. Kinds used here:
  `phase` (`how-tos`: `started`, `completed`, `skipped`), `task` (`track: "how-tos"`), `gate`,
  `decision`, `dispatch`, `fallback`, `skipped`, `script`.
- Phase 5 writes only to `{output_root}/how-to/`, `{output_root}/.scratch/how-tos/`, `state.yaml`,
  the run log and `state-manifest.md`. It never edits a concept file, never runs
  `lake_yaml.py write`, and never changes `verified` to anything else.

## Failure handling

Follow `SNAPCT.md` § State management → Failure handling: mark the task `failed` with a note, log it in the audit log, tell
the operator, and ask whether to retry or skip. If a research task is skipped, `how-3` cannot run. If
the operator skips Phase 5 after a failure, mark the remaining tasks `skipped`.

---

# End of Step 10 — Developer how-to guides
