# Step 09 — Refresh: Bringing an Existing Lake Up to a Newer Commit

## Purpose

A context lake describes a codebase at one commit. The codebase moves; the lake does not.
Rebuilding it from scratch to reflect a fortnight of ordinary work costs the same as
building it the first time, so in practice nobody does, and the lake quietly becomes a
description of a system that no longer exists.

This step re-runs only the parts a diff actually touched.

**What this step changes:** only the documents the user promotes after reviewing the diff,
plus `lake.yaml` and the lake's recorded `source_commits`. A refresh writes to
a staging tree first and never overwrites a document nobody has looked at.

**What this step does NOT change:** anything the diff did not reach. An untouched module
doc keeps its content, its `source_commit`, and its confirmations.

---

## When to run

| Situation | Run? |
|---|---|
| The target has moved on since the lake was built | Yes |
| Before a review or planning session that will read the lake | Yes |
| The lake is incomplete — phases still pending | No. Finish the build; `resume` |
| The diff touches more than `preferences.refresh_full_rebuild_pct` of mapped files | No — offer a full rebuild instead (Step 3) |
| You want to see what a refresh *would* do, without committing to it | Yes — Steps 1–5 write nothing to the lake. Or say `check refresh` for Step 1 alone, in one line, without entering the rest of the conversation |
| The target is not a git repository | No — there is no diff to compute; say so and offer a rebuild |

---

## Greenfield lakes

A lake with `use_case: greenfield` was written by intake (`step-01g-intake.md`) from planning
documents. Refresh treats it as follows.

- A **planned** line has `verified: planned by snapct-intake` and a `source: plan:...` reference.
  The reference has no git history, so refresh maps no code change to it and leaves it alone.
- A page with `origin: snapct-intake` is not rewritten by refresh. The only change refresh may make
  to it is a trust mark set through `refresh_specs.py mark`, for a line a done Snap spec cites.
- A **built** line has a code `source`. Refresh re-verifies it exactly as in brownfield.
- A page's `status` follows its lines. `lake_yaml.py write` after the promote runs `page_status.py apply`: a page whose built lines refresh has now checked moves from `built` to `verified`.
- A lake with no recorded commit has nothing to diff. Refresh says so and stops: the prerequisites
  below are not met until the first code is built.
- A change in a planning document is not a refresh. Run `re-intake` (`step-01g-intake.md`, Update mode).

---

## Prerequisites

- A complete lake: every phase `done` or explicitly skipped in `state.yaml`. Phase 5 (Guides) counts
  as skipped when it was skipped or when the lake has no `how-tos` track; it is not a reason to refuse.
- A recorded commit in `lake.yaml` (`source_commits`) — `refresh_scope.py` reads it.
- The target is a git repository and the recorded commit is reachable from it.

If any prerequisite fails, say which one and stop. Do not guess a base commit: a refresh
computed against the wrong baseline silently rewrites documents that were correct.

---

## Entering this step

There are three ways in, and the first thing to do is work out which.

**A staged refresh already exists** — `{output_root}/.cache/refresh-staging/` holds
documents. A previous session ran the refresh and nobody has accepted or rejected it yet.
**Go straight to Step 5.** Do not re-run the scope, do not re-dispatch anything: that would
throw away work already done and produce a second set of candidates for the same diff.

This is the normal case for `review refresh`, `promote refresh` and `discard refresh`, and
for any session that starts with a staged refresh waiting. A review can span days — that is
the point of staging — so re-entry is expected rather than exceptional.

**Nothing is staged** — start at Step 1.

```bash
ls {output_root}/.cache/refresh-staging/ 2>/dev/null
```

If staging exists but the user asked for a *new* refresh, say so and ask before discarding
it: those documents are the output of a real run, and the diff that produced them may no
longer be reproducible if the target has moved again.

**The command was `check refresh`, not `refresh lake`.** Run Step 1, then render the same
summary Step 2 would — document paths, not just module names; what would NOT be re-run;
which changed files are unmapped — and stop there. Do not ask Step 2's "re-run all of that,
or narrow it?" question and do not touch staging: `check refresh` is a look, not the start
of a commitment. This exists so the question "what would a refresh touch right now" costs
the same as `recon` does before a build: a script call, no conversation, no commitment.
Skip the prerequisites check above if it would only produce an error `refresh_scope.py`
already reports on its own (no lake, no `source_commit`, not a git target) — let the
script's own `error` field speak for itself rather than duplicating its checks.

```
Output to user:
"[base] → [head]: [N] files changed, [M] of them mapped ([P]%, [under/over] the
 [threshold]% threshold).

 A refresh would touch:
   modules/orders.md                — src/orders/* changed (4 files)
   api/endpoints/post-checkout.md   — src/routes.js declares this entry point
   prd/entry-point-inventory.md     — lists entry points declared in the changed files
   api/index.md                     — same entry points, API-scoped inventory
   data-model/entities/order.md     — db/migrations/ changed
   api/endpoints/delete-orders-id.md — new: DELETE /api/orders/:id, no document yet

 A refresh would remove:
   api/endpoints/get-products-id.md — GET /api/products/:id no longer exists

 It would NOT touch [K] documents the diff doesn't reach.
 [P] changed files map to nothing in the lake: .github/workflows/ci.yml

 Say 'refresh lake' when you want to actually run it."
```

This is Step 2's own rendering, reused rather than re-derived — the two commands must agree
on what a refresh would do, because they are computing it from the same `refresh_scope.py`
call. Omit the "A refresh would remove:" block when `removed_entry_points` is empty, same
as Step 2.

---

## Process

### Step 1: Compute the scope

```bash
python3 snapct/tools/refresh_scope.py --lake {output_root} --root <target_root> \
  --threshold <preferences.refresh_full_rebuild_pct> --json
```

The script does the parts that are arithmetic rather than judgement: it reads the lake's
`source_commit`, runs the diff, buckets every changed path through
`blast-radius-map.json`'s `owns_files` globs, the repo map's `dirs` tree, and
`entry-points.json`, and returns which documents the change reaches.

```jsonc
{ "base": "…", "head": "…", "current": false,
  "changed": 12, "changed_mapped": 11, "total_mapped": 340, "pct": 3.2,
  "threshold": 30.0, "over_threshold": false,
  "affected": { "modules": ["orders"], "entry_points": ["src/routes.js"],
                "data_model": [], "areas": ["src"] },
  "unmapped": [".github/workflows/ci.yml"],
  "removed_entry_points": [{"method": "GET", "path": "/api/products/:id",
                            "file": "src/routes.js"}],
  "added_entry_points": [{"method": "DELETE", "path": "/api/products/:id",
                          "file": "src/routes.js", "line": 22}],
  "done_specs": [{"path": "specs/spec-refunds/stories/2-1-partial.md", "kind": "story",
                  "label": "spec-refunds/2-1-partial", "feature": "refunds",
                  "rules_touched": ["BR-112"], "design_notes": true}],
  "pages_to_rescan": [{"page": "features/refunds.md",
                       "changed_sources": ["services/refunds/approve.ts"],
                       "lines": ["BR-112", "BR-113"], "specs": ["spec-refunds/2-1-partial"]}],
  "new_feature_pages": [{"feature": "payouts", "page": "features/payouts.md",
                         "specs": ["specs/spec-payouts/stories/1-1-run.md"]}],
  "architecture_flags": [{"kind": "queue", "what": "new queue in services/payouts/run.ts",
                          "line": "2026-10-01 — new queue in services/payouts/run.ts; no architecture note found; spec: spec-refunds/2-1-partial"}] }
```

The last four keys are what Snap's finished work adds, computed by `refresh_specs.py`:

- **`done_specs`** — Snap specs and stories with `status: done` and a `feature:`, newer than the
  lake's `generated` date. Two places are searched under `<workspace root>/_snap-output/`:
  `implementation-artifacts/**/spec-*.md` (a build with no spec folder) and
  `specs/spec-{slug}/stories/{story-id}-{slug}.md` (a story built from a spec folder).
  `SPEC.md` is the parent spec and is never read. `label` is the spec's slug, or
  `{spec folder}/{story file}` for a story.
- **`pages_to_rescan`** — every feature page that cites a changed source file, **whether or
  not a done spec cited the line**, plus the page of every feature a done spec names. `lines`
  are the line IDs to check: the ones citing a changed file and the spec's `rules_touched`.
- **`new_feature_pages`** — a done spec names a feature that has no page yet.
- **`architecture_flags`** — something appeared that no architecture note mentions: a service or
  module directory, a dependency in a package manifest, a queue/topic/cron, an infra file, or
  a done spec with non-empty Design Notes. Each `line` is ready to stage as written.

`removed_entry_points` and `added_entry_points` are the opposite kind of fact from everything
else here: routes the fresh scan and the lake's cached `entry-points.json` disagree about. A
file-level diff cannot see either — `routes.js` can still exist, still change, still declare
other routes, and still have lost one or gained one — so the script re-parses the target with
`entry_points.py` whenever the diff already touched an entry-point-declaring file, and diffs
the two entry lists by `(method, path, file)`. Both are empty on almost every refresh, and
both are read-only: nothing is written for this, only reported.

`added_entry_points` exists specifically so Step 2 never has to guess whether "no citing
document exists yet" means *new, propose creating one* or *stale, refresh can't fix it* —
before this exists, one run of this same guidance created `delete-products-id.md` correctly
for a new route and a later run, faced with the identical situation for a different new
route, instead hedged it as a stale-docs gap. The two cases are only distinguishable with
this list, not by inspecting the lake alone.

Do not recompute any of this by hand. Read the JSON and render it.

Three results end the step here:

| Result | What to do |
|---|---|
| `"current": true` | The lake is up to date. Say so, change nothing, stop. This is a success, not a no-op to apologise for. |
| `"error"` set | Report it verbatim and stop. The messages are specific — no `source_commit` recorded, base commit unreachable, target is not a git repository — and each one means a refresh would be guessing at its own baseline. |
| `affected` all empty **and** `done_specs`, `pages_to_rescan`, `new_feature_pages` all empty | The diff touched nothing the lake maps. Say which files changed and that none of them is evidence about any document. Do not refresh something adjacent to look busy. |

### Step 2: Agree the scope before spending anything on it

Render `affected` as the documents you propose to re-run, and `unmapped` as the changed
files that reach nothing. Every line in the "I'd re-run" list is a **document path**, never
a source file — `affected` gives you source files, and each bucket resolves to a document
differently:

- `modules` — direct: `affected.modules: ["orders"]` → `modules/orders.md`.
- `entry_points` — **do not list the source file itself.** Each entry is a file that
  *declares* an entry point, not a document. Find which `api/endpoints/*.md` file(s) cite it
  (grep the file path, or read `api/index.md`'s inventory) and list those, plus
  `prd/entry-point-inventory.md` **and `api/index.md`**, once each, since every entry-point
  file is a row in both — `prd/entry-point-inventory.md` is the whole-app list, `api/index.md`
  the API-scoped one, and they drift independently if only one gets re-run. Neither is
  reachable through `affected.modules`/`data_model`/`areas`, and `api/index.md` is also
  exempt from `check_lake.py`'s disk-orphan check (any file literally named `index.md` is),
  so nothing else will ever catch it going stale — this rule is the only thing that does. A
  source path with no citing document you can find is **not yours to interpret** — check
  `added_entry_points` below instead of guessing whether it means "new" or "stale".
- `data_model` — resolve the same way: which `data-model/entities/*.md` file(s) reference the
  changed schema/migration path, plus `data-model/index.md` if the table inventory changed.
- `areas` — a directory with no more specific mapping. Name the area itself; there is no
  single document to resolve it to.
- `added_entry_points` — a route the fresh scan finds that the cache never knew about. This is
  what settles the ambiguity the `entry_points` bullet just deferred: if a route in this list
  has no existing citing document, that is because it is new, not because the docs are stale —
  propose a **new** `api/endpoints/*.md` for it, the same as any other new document, rather
  than saying "stale, won't fix". Name it using the lake's existing convention (method +
  path, e.g. `DELETE /api/products/:id` → `api/endpoints/delete-products-id.md`).
- `removed_entry_points` — the opposite direction from every other bucket: find the
  `api/endpoints/*.md` that documents exactly this `(method, path)` — grep for the method
  and path together, the same way you found the citing document for `entry_points` above.
  List it as **would remove**, visually distinct from **would touch**: it is proposed for
  deletion, not regeneration. A removed entry point with no document you can find for it
  means the docs never had one — say so rather than inventing a path to remove.

- `pages_to_rescan` — list each page as **would touch**, with the line IDs from `lines`. These
  are feature pages, which `modules`/`entry_points` do not reach: a page is on this list because
  a file one of its lines cites (`source:`) changed, not because anyone remembered it.
- `new_feature_pages` — list as **new**, status `proposed`. A done spec names a feature the lake
  has no page for.
- `architecture_flags` — list as **would flag** in `architecture/index.md`, one line each. These
  are proposals for a person; nothing is decided here.

**These four resolve additively, not as alternatives to each other.** The same file routinely
appears in more than one bucket at once — a file with one route removed and another added is
in `entry_points`, `removed_entry_points`, and `added_entry_points` simultaneously, and every
*other*, unchanged route that file still declares needs its own existing document resolved
through the plain `entry_points` rule regardless. Resolving `removed_entry_points` and
`added_entry_points` for a file is not a substitute for the base `entry_points` resolution on
that same file — do all that apply, every time, rather than treating the more specific buckets
as having already accounted for it. Missing an unrelated, still-valid document this way is the
same failure as missing one to the "no citing document" ambiguity above: a real document that
needed re-running never gets proposed at all.

Then **ask** — this is the cheapest moment in the whole step to change your mind, and the
last one before sub-agents start running:

```
Output to user:
"[base] → [head]: [N] files changed, [M] of them mapped.

 I'd re-run:
   modules/orders.md                — src/orders/* changed (4 files)
   api/endpoints/post-checkout.md   — src/routes.js declares this entry point
   prd/entry-point-inventory.md     — lists entry points declared in the changed files
   api/index.md                     — same entry points, API-scoped inventory
   data-model/entities/order.md     — db/migrations/ changed
   api/endpoints/delete-orders-id.md — new: DELETE /api/orders/:id, no document yet

 I'd remove:
   api/endpoints/get-products-id.md — GET /api/products/:id no longer exists

 I would NOT re-run [K] documents the diff never reached.
 [How-to guides affected: N — how-to/api-features.md, how-to/testing.md. They are not
  refreshed here; say 'generate how-tos' after the promote.]
 [P] changed files map to nothing in the lake: .github/workflows/ci.yml

 Re-run all of that, or narrow it? (all / name what you want / cancel
 — default: all)"
```

**How-to guides affected.** Only when `{output_root}/how-to/` exists. For every document in the
"I'd re-run" and "I'd remove" lists, grep `how-to/*.md` for its path. Each guide that names one is
**affected**: the lake it was written from is about to change. List the guide files and the count in
the summary, in one line. Also count guides whose frontmatter `source_commits` already differ from
`lake.yaml`: they were behind before this refresh, so say "N already behind". This is a look, not a
plan: refresh never writes to `how-to/`. The operator regenerates the guides after the promote with
`generate how-tos`, which shows a diff and keeps hand edits. Omit the line when `how-to/` does not
exist or no guide is affected.

Omit the "I'd remove:" block entirely when `removed_entry_points` is empty — most refreshes
have nothing there, and a heading with nothing under it reads as a question the user has to
resolve rather than as the normal case it is.

Naming what you are **not** re-running is the part that makes an incremental refresh
trustworthy. "47 documents the diff did not reach" is the reassurance; without it the user
has to take the bucketing on faith.

If the user narrows the set, honour it exactly and record the narrowing in the audit row at
Step 7 — a later reader needs to know a document was current-but-not-re-run by choice rather
than by omission. If they cancel, nothing has been written and there is nothing to undo.

### Step 3: Respect the threshold

`over_threshold` is already computed against `preferences.refresh_full_rebuild_pct`. When it
is true, **do not refresh incrementally.** A mostly-changed repository produces a lake that
is half old and half new with no marker saying which half is which, and that is worse than
either a stale lake or a fresh one.

```
Output to user:
"[changed_mapped] of [total_mapped] mapped files changed ([pct]%), over the
 [threshold]% mark for an incremental refresh.

 Refreshing selectively here would leave the lake part-old and part-new with
 nothing recording which parts. I'd rebuild instead — it costs more now and
 leaves you with a lake you can trust.

 Rebuild from scratch, or refresh anyway? (rebuild / refresh — default: rebuild)"
```

If the user chooses refresh anyway, record that choice and its reason in
`state-manifest.md` § User decisions log before continuing. In **unattended** mode take the
default and stop — starting a full rebuild unsupervised is not a decision to take for
someone.

On a small repository a couple of changed files can exceed the threshold. That is the right
outcome rather than a rounding error: a rebuild there is cheap, so tripping costs nothing.

### Step 4: Re-run the affected work — into staging, not into the lake

Dispatch exactly the SAs and module documenters the mapping named, on
`dispatch.scan_model` per the usual routing. **Every document they produce is written to
`{output_root}/.cache/refresh-staging/<same relative path>`, never directly into the lake.**

**An endpoint document's dependency is its handler's whole call graph, not just its own
declaring file.** `affected.entry_points` fires because the file *declaring* the route
changed — but the route handler's documented behavior can depend on functions it calls
elsewhere (a service function, a shared constant), and those can change in the same commit
without the handler's own lines moving. A regeneration that only checks "did this route's
own code change" will wrongly come back identical for a document whose content is now
stale. Trace what the handler actually calls before concluding nothing changed, the same
way you would reading it for the first time — not just the lines the diff touched.

**A `modules/*.md` regeneration must not silently drop a function that is still exported,
even when the route that called it is gone.** `removed_entry_points` removes a row from the
endpoint mapping table, correctly — but the service function that route called does not stop
existing just because nothing routes to it anymore, and the module's function-responsibility
table is documenting the code, not the routing table. Check whether the function is still in
the file's `module.exports` before deleting its row: if it is, keep the row and say why it
is no longer routed (still called internally, kept for a future caller, dead code worth
flagging — whichever is true), the same way a still-exported-but-unrouted function was
correctly kept and annotated once already in this lake (see `modules/products.md`'s
`getProduct` row after `GET /api/products/:id` was removed). Only drop the row if the
function itself is gone too.

Writing in place and telling the user afterwards is the wrong order: by the time they
disagree, the text they were relying on is gone.

Also write `refresh-staging/_manifest.json` with the `base` and `head` from Step 1, so the
review can name the commits even in a later session.

- **A removed entry point is staged as a removal, not deleted by hand.** Resolve every
  `removed_entry_points` entry to a live `api/endpoints/*.md` document in Step 2, then stage
  all of them in one call — `--stage-removal` takes any number of paths:

  ```bash
  python3 snapct/tools/refresh_stage.py --lake {output_root} \
    --stage-removal <path> [<path> ...] --base <base> --head <head>
  ```

  `--base`/`--head` are safe to pass every time, whether or not this is the first write to
  the manifest this refresh — they merge into whatever `_manifest.json` already holds rather
  than overwriting it, so there is no need to reason about staging order first. This records
  the proposal in `refresh-staging/_manifest.json` — it does not touch the live lake, the
  same as every other candidate at this point. There is no regenerated file to write for a
  route that no longer exists, so this goes through the same staged review and
  promote/discard path as everything else in Step 5, rather than an ad hoc `rm` and a hand
  edit of `lake-index.yaml`.
- **`.cache/lake-index.yaml` is staged too, not hand-edited.** Any concept file this refresh
  adds, changes, or removes has a matching entry in the index (`architecture.api_endpoints`,
  `module_names`, `entity_names`, `entry_point_inventory_path`, and so on — whichever section
  that document's `type` belongs to). `staged_documents()` in `refresh_stage.py` treats every
  file under `refresh-staging/` as a normal candidate regardless of path, so write the
  *whole updated file*, index entries included, to `refresh-staging/.cache/lake-index.yaml`
  — same as regenerating any other document — rather than hand-patching the live
  `.cache/lake-index.yaml` after promotion. Hand-patching after the fact means the index was
  never reviewed and never had a discard path: if the user declines the document it was
  describing, a hand-written entry is left dangling with nothing pointing at it, and the
  index's own `source_commit`/`generated` header goes stale because nothing owns bumping it
  as a unit. Promoting or discarding it goes through Step 5 exactly like any other changed
  document — a `## Changed documents` entry for `.cache/lake-index.yaml`, not a separate step.
- **Re-scan every page in `pages_to_rescan`, line by line.** Open the code each listed line
  cites (`source:`) and decide whether the line's sentence still describes it. A line a done
  spec already rewrote and marked `verified ... by snap-build` is checked like any other: the
  build marked it from the code at that time, and the diff may have moved on. Record each
  verdict with `refresh_specs.py mark`, which writes into staging and never into the lake:

  ```bash
  python3 snapct/tools/refresh_specs.py mark --lake {output_root} \
    --page features/refunds.md --head <head> \
    --verified BR-112,VAL-7 \
    --changed "BR-113=approval limit is 1000 in code"
  ```

  - **Code still matches** → `verified: <head> by refresh`. `confirmed` is untouched; nothing
    about the behaviour changed.
  - **Code no longer matches** → the old `verified` stays, `confirmed` becomes
    `needs-confirmation`, and a `note:` says what differs. Then rewrite the sentence in the
    staged page to say what the code now does, so the reviewer sees both.
  - The line a spec *did not* cite but the diff changed is the case this exists for. Do not
    skip a line because no spec mentions it.
- **A feature with no page is created, not skipped.** For each `new_feature_pages` entry, write
  `refresh-staging/features/{slug}.md` from `snapct/templates/feature.template.md` with
  `status: proposed`, filled from the done spec(s) and the code they changed — sections 1, 4–7
  and 11 at least. Allocate IDs with `ids.py`, never by hand. Add the feature to the feature
  map in `prd/index.md`, marked unconfirmed, as part of the same staged set.
- **Stage the architecture flags.** Pass each `architecture_flags[].line` unchanged:

  ```bash
  python3 snapct/tools/refresh_specs.py flag-architecture --lake {output_root} \
    --line "<line>" [--line "<line>" ...]
  ```

  They land under `## Unreviewed changes` in the staged `architecture/index.md`. Promoting that
  document is the person saying a note is needed; refresh does not write the note itself.
- **Reuse digests for unchanged directories.** `.cache/digests/<dir-slug>.md` is still valid
  wherever the directory did not change; regenerate only the ones that did. This is most of
  the saving.
- **Regenerate `repo-map.json` and `entry-points.json` first** — they are seconds and every
  consumer reads them, including a second `refresh_scope.py` run if you need one.
- **Do not touch `snapct.source_commit` on a file you did not re-run.** That field says what
  a document was derived from; a blanket update would make every stale document claim to be
  current.

### Step 5: Review it with the user, document by document

```bash
python3 snapct/tools/refresh_stage.py --lake {output_root} --diff
```

This compares every staged document against its live counterpart and writes
**`{output_root}/refresh-review.md`** — one file holding every proposed change, its unified
diff, and every confirmation the refresh would invalidate, listed first.

Render the summary, then **offer a way through it rather than a single verdict**:

```
Output to user:
"Refresh staged, nothing applied yet.

  Would change   [N] documents
  New            [N]
  Would remove   [N]
  Re-run, same   [N]  (the diff reached them; they came back identical)
  ⚠ Confirmations invalidated  [N]

    +12  -4   modules/orders.md  ⚠1
    +3   -1   features/checkout.md

 How do you want to do this?
   1) Walk me through them one at a time          (recommended)
   2) I'll read {output_root}/refresh-review.md myself
   3) Take all of it
   4) Discard all of it
   (default: 1)"
```

Option 3 on a refresh carrying invalidated confirmations should be confirmed once more,
naming what it costs — see below.

#### The walkthrough

```bash
python3 snapct/tools/refresh_stage.py --lake {output_root} --list
```

That returns the documents still awaiting a decision, **worst-first**: anything whose
promotion would invalidate a confirmation comes first, then the largest changes. The order
is deliberate — the document most likely to be waved through in a long review is the one
that costs somebody's answer, so it gets the user's attention while it is fresh. Documents
that came back identical are not in the list; there is nothing to decide about them.

Then, for each one:

```bash
python3 snapct/tools/refresh_stage.py --lake {output_root} --show <path>
```

and present it:

```
Output to user:
"[i] of [N] — modules/orders.md   (+12 −4)

 ⚠ Promoting this drops a confirmation:
     'Orders expire after 30 days.' — confirmed by Sam Okafor, 2026-09-04, measured
   The refresh rewrites that claim, so the confirmation cannot stand on it. You
   would be going back to Sam to re-confirm.

 [the diff, or the first ~40 lines of it with a note that the rest is in the
  review file]

 Keep this one? (keep / skip / show me the rest / stop here — default: skip)"
```

A removal candidate has no diff — `--show` on one returns the live document's content,
prefixed as what would be lost, not a change. Present it with a different prompt shape,
not the diff walkthrough's:

```
Output to user:
"[i] of [N] — api/endpoints/get-products-id.md   (removal — 42 lines currently live)

 GET /api/products/:id no longer exists in the target. This document would be
 deleted, not rewritten.

 [the document's content, or the first ~40 lines of it with a note that the rest
  is in the review file]

 Delete this document? (delete / keep / show me the rest / stop here — default: keep)"
```

`delete / keep` rather than `keep / skip`, in the same loop as the diff walkthrough's
`keep / skip` — the two shapes exist together, and `skip` would mean the opposite thing in
each one.

Rules for the loop, each of which exists because the alternative goes wrong quietly:

- **Default is `skip`, not `keep`** for a changed document — and **`keep`, not `delete`**,
  for a removal candidate. Same principle stated two ways: the lake as it stands was
  reviewed when it was written, a refresh candidate has not been, and an unattended or
  inattentive answer should leave the existing text alone either way.
- **Bound the diff.** A 400-line diff pasted into a conversation is not a review — nobody
  reads past the first screen. Show a bounded excerpt, say how much was elided, and offer
  the rest on request. The full text is always in `refresh-review.md`.
- **State the cost of a confirmation before the diff, not after.** By the time someone has
  read forty lines of diff they have already decided.
- **Track decisions as you go and let the user stop at any point.** "stop here" is a normal
  answer. Apply what they have kept so far; the rest stays staged.
- **Do not re-litigate.** If they skip something, move on — a review where each rejection is
  argued is a review nobody finishes.

At the end, or on `stop here`, apply exactly what they decided:

```bash
python3 snapct/tools/refresh_stage.py --lake {output_root} --promote <kept paths>
```

and report:

```
Output to user:
"Kept [N], skipped [M].

  Promoted:  [list]
  Removed:   [list, if any]
  Left staged: [M] — say 'review refresh' any time to pick these up again
  [If a promoted document dropped a confirmation:]
  ⚠ [N] confirmation(s) are now open again — the people who gave those answers
    are named in refresh-review.md, and 'resolve' will ask about them next time."
```

If they took everything, `--promote-all`; if they rejected everything, `--discard-all` and
say plainly that the lake is unchanged.

#### Taking it all in one go

`--promote-all` is legitimate — a refresh of twelve mechanical documentation updates does not
need a document-by-document review. But if the refresh invalidates any confirmation,
confirm once with the cost named:

```
Output to user:
"Taking all [N] would drop [M] confirmation(s), including:
   'Orders expire after 30 days.' — Sam Okafor, measured, 2026-09-04

 Those claims go back to [NEEDS CONFIRMATION] and someone has to ask again.
 Still take all? (yes / let's walk through them — default: walk through)"
```

#### In unattended mode

Stage, write the review, promote **nothing**, and report that a review is waiting.
Rewriting documentation with nobody watching is not a decision to take for someone.

### Step 6: Verify what you promoted

```bash
python3 snapct/tools/check_lake.py --output-dir {output_root}
```

Then run the step-04 checks whose inputs changed — not the full suite. A refresh that
promoted only `modules/` documents does not need the PRD's FR-coverage gate re-run; one that
promoted entry-point changes does.

Report `check_lake` as it comes: a critical finding after a refresh is a refresh defect
until proven otherwise.

### Step 7: Record it

0. **Refresh the blast-radius map first**, so its `source_commit` and the lake's agree. Skip this
   item only when the lake has no `blast-radius-map.json` (rewrite mode) or the user promoted
   nothing and the refresh stopped at Step 5. It is mechanical and does not go through staging:
   it only recomputes import edges and adds boundaries for new modules, never rewriting an
   `owns_files` glob that already exists. Choose the approach exactly as step-05 § Step 0 does:

   ```bash
   python3 snapct/tools/blast_radius_refresh.py --root <target_root> --discover
   ```

   - Script stacks (TypeScript, JavaScript, Python, Go, Ruby, Java/Kotlin): run it. Report its
     summary line — edges added and removed, boundaries discovered — in the output below.
   - LLM-scan stacks (Rails, Laravel, Symfony, .NET): do not run an import scan. Say
     "blast-radius edges not refreshed — run `refresh blast radius`" in the output below, and
     leave the map's `source_commit` where it is so its age stays visible.
   - Script fails: report the failure and carry on. A failed map refresh never undoes a
     promotion, and it never blocks Step 7's other items.

   A new boundary the script discovers has no `modules/*.md` document yet; list it in the
   output as "new module, undocumented" rather than dispatching documentation for it here.

1. Run `python3 snapct/tools/lake_yaml.py write --bump patch` (a minor bump when a document was added). It sets `source_commits` to the new HEAD and refreshes `generated`. If the user did not promote everything staged, add `--keep-commits` so the old baseline stays — see the rule below.
2. **Append a row to `snapct/state.yaml`'s own `refresh:` track — not just `state-manifest.md`.**
   This is a separate obligation from Step 3 below, not satisfied by it: `state.yaml` is what a
   later session (including a completely fresh `check refresh`) reads to know what the lake's
   last refresh actually was, and if this row is missing, that session has no way to tell this
   refresh happened at all — it will recompute scope against the *previous* logged refresh's
   base instead, silently re-proposing a broader, already-partly-stale diff. Same shape as
   `refresh-1`, already in the file — copy that entry's fields (`id` incrementing, `base_commit`,
   `head_commit`, `changed_mapped_files`, `total_mapped_files`, `pct`, `over_threshold`,
   `documents_staged`, `documents_changed`, `documents_identical`, `documents_promoted`,
   `confirmations_invalidated`, `check_lake_result`, `started_at`, `completed_at`, `notes`).
   Never overwrite a previous refresh's row; a lake should be able to show its whole refresh
   history.
3. Record in `state-manifest.md` § audit log: base and head commits, how many mapped files
   changed, which documents were promoted, which were declined and by whom, which were
   never in scope, and any confirmation invalidated by a promotion.

Only move `source_commits` to the new HEAD if the user promoted **everything** staged. A
partial approval leaves the lake between two commits: say so, and pass `--keep-commits` to
`lake_yaml.py` so the next refresh still has a truthful baseline.

```
Output to user:
"Refreshed [base] → [head].

  Changed:      [N] mapped files ([P]% — under the [pct]% threshold)
  Promoted:     [list]
  Declined:     [list, if any]
  Left alone:   [count] documents the diff did not reach
  Invalidated:  [N] confirmations whose claims were rewritten and were promoted
  How-to guides: [N] cite promoted documents — say 'generate how-tos' to regenerate them
                 [omit when how-to/ does not exist or none are affected]
  check_lake:   [result]
  Blast radius: [edges +N / -N, boundaries discovered N | not refreshed — <reason>]"
```

---

## What this step cannot do

**It does not refresh `how-to/`.** Guides are derived from the lake, and refresh only reports which
ones cite documents it changed. Regenerating them is `generate how-tos` (`step-10-how-tos.md`), run
after the promote so the guides are built from the new lake.

**It cannot see a change that did not touch a file.** A behavioural change in a dependency,
a feature flag flipped in a dashboard, a schema altered outside migrations — none of these
appear in a diff, and none will be refreshed. A refreshed lake is current with respect to
*the repository*, which is not the same as current with respect to *the system*.

**It cannot re-derive judgement.** SA-5's assessment findings, the extraction order in
`modules/index.md` § 5, and coupling analysis all rest on reading the whole system at once.
A refresh updates the documents whose inputs changed; it does not re-weigh a migration plan.
After a large or architecturally significant refresh, say so and recommend re-running
Phase 4 verification in full.

---

## Output

- Updated concept files, only where the diff reached
- `blast-radius-map.json` refreshed at the new HEAD (import edges and any newly discovered
  module boundaries; existing `owns_files` globs untouched), or the reason it was not
- `lake.yaml` rewritten, `source_commits` at the new HEAD
- A row in `snapct/state.yaml`'s `refresh:` track — a fresh session's baseline for its next
  scope check depends on this row existing
- `state-manifest.md` § audit log, appended

---

# End of Step 09 — Refresh
