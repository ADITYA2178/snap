# SnapCT Version

```yaml
snapct_version: "3.4.0"
released: "2026-11-17"
min_compatible_output_version: "1.0.0"
```

> **Carter reads the block above and stops there.** Everything below is a changelog for
> people. It is long by design — every entry says what changed and why — and reading it on
> every activation would spend several thousand tokens to learn one version string. See
> `SNAPCT.md` § First action, step 0.

## Changelog

### 3.4.0 — greenfield intake (the work first planned as 3.3.0 ships here; there is no SnapCT 3.3.0 release)
- **New use case `greenfield`.** For a project with no code yet. A PO or PM keeps a Product Brief, an FSD overview and one FSD per feature in a folder. SnapCT reads them and writes the same lake shape that brownfield writes, so Snap has feature pages to read before the first line of code. `SNAPCT.md` now says there are exactly three use cases; an unknown value is still read as `brownfield`.
- **Routing.** Step 00 runs partly: it asks the goal and the planning folder, and skips target, recon, repo map and stack check. Phase 1 is replaced by the intake track (`step-01g-intake.md`). Phases 2, 3 and 5 and blast radius are skipped. Phase 4 is partial: checks that need no code. `pii-log.md` is always generated.
- **`preferences.planning_root`.** New key, no default and no fixed folder name. Intake asks for the folder, checks it exists and has files, and saves the answer. A relative value is taken from `snapct/`, like `output_root`. A later run asks "same folder as before?". An unattended run with the key unset stops with the question and the command to resume; it never guesses the folder. This is the third decision unattended mode never takes.
- **`intake` track in `state.yaml`.** Tasks `intake-0`, `intake-1a`, `intake-1b`, `intake-1c`, `intake-1e`, `intake-2-cov`, `intake-2c`, `intake-2f`, `intake-2d`, `intake-2e`, `intake-3`, `intake-4`. `verify-1` also waits on `intake-4`. Discovery marks the intake tasks `skipped` for brownfield and rewrite, and the prd, architecture, module and how-to tasks `skipped` for greenfield. A state file with no `intake` track is read as "not applicable".
- **CLI.** `status`, `status --json`, `stats` and `reset intake` know the track. For a greenfield lake `status` shows Intake and Phase 4, and says nothing about modules or blast radius. `run_log.py` accepts `intake` as a phase and task track. `snapct init` works in a directory with no code.
- **New commands.** `intake`, `re-intake` and `check intake` (read-only: scans the planning folder, diffs it against the source register, says what intake would do). `switch use case` accepts `greenfield`.
- **Derived page status.** A feature page's `status` is now `proposed`, `in-progress`, `built` or `verified`, worked out from its lines by the new `page_status.py`. `lake_yaml.py write` and `migrate` run it, so it is never typed by hand. `check_lake.py` warns (`page-status`) when a 2.1.0 lake's stored status disagrees with its lines. A page from a first brownfield build is now `verified`, not `proposed`.
- **Journeys and releases.** Coverage checklist C asks that every brief journey maps to a journey; it no longer looks at releases, so a brief with no release plan works. A product journey gets its own page only when at least two of its steps belong to features with an FSD. Otherwise it is a "waiting for FSDs" row in the journey table, and `re-intake` writes the page once those FSDs exist. `check_lake.py --deps` now warns when any feature with an FSD depends on a feature with no FSD (check `deps-no-fsd`, was `deps-release1`, which only looked at Release 1).
- **Merge mode: intake into an existing lake.** A lake with feature pages and no `prd/sources.md` (a project made from the starter kit, or any brownfield team that starts writing FSDs) is merged with the plan instead of rebuilt. Intake picks the mode from the lake and never asks; `use_case` stays `brownfield`. New agents `intake-sa-merge-shared.md` and `intake-sa-merge-feature.md` list every item `matched`, `differs`, `not-in-plan` or `added` and decide nothing. New task `intake-2f` is a **decision checkpoint**: for every disagreement with a built line, a person picks code or plan (proposed: plan for a difference, code for something the plan does not mention). Plan: the line keeps describing the code and gets a sparse **`plan:`** field (change, `rename to ...`, `remove (not in ...)`, also allowed in page frontmatter), and the change list asks for a spec. Code: no change, `kept-as-built` or `not-in-plan`. Update mode uses the same rule for built lines. Unattended runs stop at the checkpoint. A git baseline check (`lake_yaml.py baseline`) asks whether the code is unchanged when the lake's commits are not in the repo.
- **Tools for merge mode.** `check_lake.py` accepts `plan:` (warns on a planned line or a wrong form), counts it in `--coverage` and `--signoff`, and a line with `plan:` counts as planned for the page status. `source_register.py changes` builds `prd/intake-changes.md` from this run's decisions plus every `plan:` line and page, with new outcomes `matched` and `kept-as-built`. `resolve.py --decisions` applies the checkpoint's answers (stamps the person, writes `plan:`); a later "keep the code" answer removes `plan:` and adds `kept-as-built`. The contract stays 2.1.0.
- **Docs.** README gains a Greenfield section, the new commands and the `planning_root` key. `migrate` was missing from the README command menu and is added.
- **Not in this entry.** The intake step and agents, the `snapct-intake` skill, `planning_scan.py`, `source_register.py`, the `check_lake.py` flags (`--deps`, `--coverage`, `--signoff`) and the new templates are separate parts of the same release. Release notes: `docs/release-notes/release-notes-3.4.0.md`.

### Unreleased — Writing rule 4: keep it short
- **New rule in `snapct/writing-rules.md`.** Rule 4, "Keep it short": one fact per line, no restated headings or nearby lines, no page summaries, cite a source instead of copying it, keep IDs and paths exact. Agents read the lake on every task, so padding costs tokens on every run; the lake's readers are often non-native English speakers under time pressure. The rule keeps Rule 3's limit: drop padding, never a specific fact.
- **`SNAPCT.md`** now says the file ships with four rules.
- **Existing installs.** `writing-rules.md` is the team's file, so an upgrade may not replace an edited copy; teams that kept the shipped three rules can copy Rule 4 in.

### Unreleased — Phase 5: developer how-to guides (optional)
- **New optional Phase 5 (Guides).** After verification passes and `lake.yaml` is `verified`, Carter asks `Generate developer how-to guides now? (yes / skip — default: skip)`. Yes runs `snapct/steps/step-10-how-tos.md`; skip marks the Phase 5 tasks `skipped`. The completion banner now shows after Phase 5 is done or skipped. Unattended runs take the default (skip) and log it as a decision.
- **How it works.** Research sub-agents read the lake, in groups sized by `dispatch.max_files_per_agent` and `repo-map.json`, and open real source only for exact commands and security-sensitive steps. Writers produce `{output_root}/how-to/*.md` in the house style, each file carrying `lake_version` and `source_commits` in its frontmatter. A small check confirms that every named path, command and example exists. **Phase 4 does not verify the guides.**
- **New files.** `snapct/steps/step-10-how-tos.md`, `snapct/steps/agents/phase5-sa-research.md`, `phase5-sa-writer.md`, and the forked skill `snapct/skills/generate-how-tos/`. The upstream lake detection, repo detection, codebase-research path, writing-style file and sample lake are removed.
- **New command.** `generate how-tos` (also `developer guides`, `onboarding guides`, `how-to folder`) runs Phase 5 on demand: after a skip, or to regenerate after a refresh. A re-run shows a diff and never replaces a hand-edited guide silently.
- **State and tools.** New `how-tos` track in `state.yaml` (`how-1` to `how-5`); `run_log.py` and `bin/snapct.js` know the track (`status`, `status --json`, `stats`, `reset how-tos`). A `state.yaml` with no `how-tos` track is read as Phase 5 skipped.
- **Refresh.** `step-09-refresh.md` reports `How-to guides affected: N` and tells the operator to say `generate how-tos`. Refresh does not write to `how-to/`.
- **Not in this change.** Snap reading `how-to/` is a separate spec; `lake.yaml` and its load profiles are unchanged.


### 3.2.0 (final) — Phase 2 bridge and the end of the handoff
- **CI and Python 3.8 fix.** `.gitlab-ci.yml` runs the tool self-tests on Python 3.8, 3.9 and 3.13 and installs `git` first (the slim images have none, and the self-tests build throwaway git repos). `check_lake.py` no longer uses `Path.is_relative_to` (3.9+), which crashed the `index-unreadable` finding on 3.8.
- **Refresh also refreshes the blast-radius map.** `step-09` Step 7 now runs
  `blast_radius_refresh.py --discover` before `lake_yaml.py write`, so the map's imports,
  boundaries and `source_commit` move with the lake. The retired handoff step used to do this;
  nothing did after B7. LLM-scan stacks (Rails, PHP, .NET) report "not refreshed" instead of
  running an import scan. Existing `owns_files` globs are never rewritten.
- **Phase 2 writes `agents-candidates.md`.** A new sub-agent, SA-6 (`steps/agents/phase2-sa-6-agents.md`),
  runs after the concept files and the assessment report are written (`step-02` Step 1.2b, state
  task `arch-2k`). It distils under 40 lines for Snap's `snap-project-context`: cross-component
  rules with counts taken from the blast-radius map, frozen areas, runtime quirks marked
  `[NEEDS HUMAN INPUT]`, and pitfalls from the assessment. Every line cites its source; no
  overview, no stack list. Brownfield only. New template `agents-candidates.template.md`.
- **The handoff copy is retired — breaking.** `step-06-handoff.md` and
  `context-lake-manifest.template.yaml` are deleted. Snap reads `_snap-output/context/` in
  place, so there is nothing to copy and no manifest to write. "hand off to snap" now prints
  where the lake is and how Snap finds it (its `context_lake` key), then stops. The two
  handoff-only stops (`pii-log.md` in a handoff, choosing a Snap workspace) are gone with it.
  `docs/snap-handoff-contract.md` is now a pointer to Part A of `docs/context-lake-redesign.md`.
  The `handoff` track is removed everywhere: the `state.yaml` template, `bin/snapct.js` and
  `run_log.py`. Rows an old state file holds for it are no longer counted, and a new run-log
  event tagged `handoff` is refused. Old run logs still read.

### 3.2.0 — contract v2 (first part, 2026-10-01)
- **The lake moves to `<workspace root>/_snap-output/context/` — breaking.** The new config key
  `preferences.output_root` (default `../_snap-output/context`, taken from the `snapct/` folder)
  replaces `preferences.output_dir`. Every script reads it through `tools/lake_paths.py`; no
  script or prompt carries a lake path of its own. Prompts write the lake as `{output_root}`.
  Snap reads the lake in place, so nothing is copied.
- **New `snapct/tools/lake_yaml.py`** writes `lake.yaml` at the lake root: contract version
  (`2.0.0`), `snapct_version`, branch, the commit of every target repo, the lake's own version
  and status, and the load profiles. It runs at the end of every phase and after every refresh
  promote.
- **`context-lake-version.md` is retired** and folded into `lake.yaml`. `refresh_scope.py` now
  reads the baseline commit from `lake.yaml`'s `source_commits`.
- New template `lake.template.yaml`.
- **New templates for contract v2:** `feature.template.md` (twelve sections, ID-and-fields line
  format, Snap's FR shape), `product-journey.template.md` (a swimlane across personas and
  features), `product-rules.template.md`, and a feature-map table in `prd-index.template.md`.
  Each documents its own placeholders in a `Placeholders:` comment.
- **Retired templates:** `feature-requirement-group`, `business-rule-group`, `edge-case-set`
  and `user-journey`. Their content moves into the feature page.
- **`check_docs.py` gains two checks.** `templates` fails on a prompt that names a missing or
  retired template; `placeholders` fails when a new-shape template uses a `[placeholder]` it does
  not document, or documents one it does not use.
- **New `snapct/tools/ids.py`.** `allocate <PREFIX> --count N` prints the next free IDs
  (`FR UJ NFR SM BR VAL SC ST Q D`) from the highest number already in the lake, retired lines
  included; `verify` fails on a duplicate definition. Allocations are recorded in the git-ignored
  `.cache/ids-reserved.json` so parallel agents never get the same number. After a merge,
  `verify --renumber-incoming <base>` renumbers the incoming branch's colliding IDs, in the lake
  and in that branch's own specs.
- **`check_lake.py` checks contract v2 pages.** Every rule line needs an ID, `feature`, `source`,
  `verified` (`<commit> by <tool>`; a commit with no `by` is refused) and `confirmed`
  (`needs-confirmation` or `<person>, <date>`). It also checks the ID prefix against the section,
  every FR's `Rules:`, and the sections a page must have. New flags: `--stale` lists lines whose
  source changed after they were verified, and `--budgets` fails a load profile over its token
  budget, naming the page to split. A lake in the old layout still passes.
- **`resolve.py` reads the new field.** A rule line with `confirmed: needs-confirmation` is an open
  question, and step-07b answers it by writing `confirmed: <person>, <date>` — the only place that
  field is set.
- The Phase 1 agents take every new ID from `ids.py` (shared preamble, "IDs and line fields").
- `snapct init` writes `.gitignore` (`.cache/`, `.scratch/`) into the lake.
- **Phase 1 is organised by feature — breaking.** After the wave-1 scans, Carter proposes a
  **feature map** (feature, slug, entry points, modules touched) and **halts until a person
  confirms or edits it**. Every entry point has exactly one owning feature. Then **one feature
  spec agent per feature** (`steps/agents/phase1-sa-feature.md`) writes `features/{slug}.md` in
  parallel, and Sub-agent D, now in a third wave, writes only the product journeys that cross
  personas and features (`prd/product-journeys/`). `prd/requirements/`, `prd/business-rules/`,
  `prd/edge-cases.md` and `prd/journeys/` are gone; `prd/roles/` is now `prd/personas/`. New:
  `prd/product-rules.md` (written at the checkpoint, so the feature agents can cite it) and
  `prd/glossary.md`. In an unattended run the checkpoint takes the proposed map and logs it as an
  assumption.
- **Verification** gains CC-A10 (every entry point owned once), CC-A11 (every multi-persona
  lifecycle has a product journey) and CC-A12 (every rule has one owner). `check_lake.py` does the
  mechanical halves — `ownership` and `rule-duplicate` — and CC-A09 now reads feature journeys
  and product journeys.
- Sub-agents A and B return the data the map is built from (`module`, `permission_elements`,
  `scope`, `by_role`) and write no feature or rule page themselves. `state.yaml` gains the
  checkpoint task (`prd-1e`) and the wave structure.

### 3.0.0 — 2026-09-07
- **Only Claude Code and Codex are supported — breaking.** The installer's agent registry
  went from twenty-two entries to two.
- **Codex installs to the layout Codex reads.** All three skills go to
  `.agents/skills/<name>/`, verified against codex-cli 0.142.3.
- **New `recon` command** in the user-command table — recon already ran inside step-00 and
  gated a fresh build, but could not be asked on its own.
- **New `step-08-write-back.md`** and a coherence pass (Step 4b) in `step-07b`.
- **New `snapct/tools/check_docs.py`** — checks the prompt pack's own internal references.

- **Run telemetry.** Every task in `state.yaml` that completes carries a `metrics:`
  block (`dispatches`, `scratch_bytes`, and `tokens:` where the platform reports
  sub-agent usage — `{in, out}` where a split is reported, `{total: N}` where the
  platform returns one combined figure per sub-agent, as Claude Code's Task result
  does). Writing it is part of the task-completion contract, not an optional extra: a
  run measured on some of its tasks cannot be used to size the next one. New
  `npx @snap/snapct stats` renders a per-phase and run-total table from it — live tasks
  and compaction-archived ones alike — and `status --json` gains the same numbers under
  a `stats` key. Backward compatible: a lake with no `metrics:` anywhere renders an
  empty table, never an error, and a completed task missing its block is reported as a
  named gap rather than an error.
- **Elapsed time is the union of task windows, never their sum.** Summing per-task
  elapsed counts each overlap once per task sitting in it — five modules scanned
  concurrently over five hours would read as twenty-five, which on the CMS3 baseline was
  65h 53m against 21h 36m actual. Every aggregate carries two figures instead:
  `clock_ms`, the union and the time the run actually occupied, and `summed_ms`, the
  windows added separately. `stats` prints both, always, with the distinction stated —
  both are true and only the clock is elapsed time.
- **Batches are reported as batches.** Tasks sharing a `parallel_group` are collected
  into a batch with its own window — derived from its members, so nothing is written
  twice — and printed beside their summed windows, which is where the gap between the
  two time columns becomes attributable. `status --json` gains `stats.batches`. A batch
  whose members all carry one identical window is the batch's window stamped on each
  task rather than each task's own; no arithmetic downstream can undo that, so `stats`
  names the batches it finds in that state. The contract that prevents it is in
  `SNAPCT.md § State management` and the `state.yaml` header.
- **New `npx @snap/snapct selftest`** — the assertions for that arithmetic, run against
  the CLI on the machine it is installed on. Same idea as `snapct/tools/selftest.py`,
  for the half of the toolchain that is JavaScript.
- **The run log.** New `.snapct/run-log.jsonl`, written only by
  `snapct/tools/run_log.py` — an append-only record of what a build actually did.
  `state.yaml` says where a run is; nothing said what it did, and the CMS3 engagement
  recovered its most useful findings from prose after the fact. One build of one lake is
  a run; a `reset` opens a new `run_id` in the same file so discarded work stays in the
  record. Nine event kinds, closed and field-checked: `task`, `dispatch`, `gate`,
  `decision`, `fallback`, `skipped`, `script`, `phase`, `session`. What did NOT happen is
  first-class — a skip, a fallback and a gate carry as much diagnostic value as a
  completed task. Carter batches events and calls `append` at task boundaries, flushing
  anything exceptional immediately; the script validates the whole batch before opening
  the file, so a refused batch writes nothing. Client-safe by construction: identifiers,
  paths, counts and reasons, never file contents or conversation text.
- **The handover asks for the whole of `.snapct/`.** It named the run log and the answered
  questions individually and missed `write-back-register.md` — the one artifact that settles
  backlog 13. The directory is small, and asking for it whole means the next deferred item
  does not need the ask changed again.
- **Answers survive the run.** An applied question drops out of the next emit because it is
  settled, and its answer block went with it — while the lake keeps
  `[CONFIRMED — who, date, commit, strength]`, which records who answered and how they knew
  and never what they said. So the substance of every answer a client gave was gone by the end
  of a multi-phase build. Every question file is now kept in `.snapct/answered/` before it is
  replaced, and step-07 says to log each answer as a `decision` event as well: the archive
  holds the whole document, the log makes answers countable across runs.
- **An applied answer no longer blocks the next emit.** The overwrite guard added days earlier
  counted every answer in the file, not only the unapplied ones — and applying does not remove
  an answer from the file. So after the first apply, re-emitting was blocked for the rest of
  the run, and the guard's own advice ("apply them first, then re-emit") could not be
  followed. It now counts only answers whose marker is still open.
- **Open questions are surfaced at every phase boundary.** Nothing mentioned them. The phase
  banner listed files generated and offered continue / review / discuss; the completion banner
  listed verification, PII findings and tooling gaps. Neither said a word about the markers
  accumulating in the documents, so the entire resolution loop was invisible unless the
  operator already knew to say "resolve" — and a lake shipped full of claims nobody had been
  asked about. On the engagement this was written from that would have been sixty-seven of
  them. Both banners now carry a count when there are any, the phase banner offers working
  through them as a fourth option, and the wording says what they are: claims the code did not
  settle, answerable by a person, blocking nothing. Never presented as defects — a phase that
  produced none would be more suspicious than one that produced thirty.
- **Re-emitting no longer destroys answers nobody has applied.** `--emit-questions` rewrites
  the question file whole, and `--record` writes chat answers into that same file — so the
  natural move once a later phase opens new questions silently deleted them. Recorded and
  unapplied is the one state that cannot be reconstructed: the marker is still open, so the
  question comes back, and who answered it and how they knew is gone. It now refuses, says how
  many answers are at stake, and names the way out — apply first, then re-emit, since a
  settled question is never re-asked. `--force` overwrites deliberately. Re-emitting a file
  with no answers is unobstructed, because that is how a run picks up a later phase's
  questions.
- **step-07 says what the emitted question file is, and what it is not.** `--emit-questions`
  renders one block per raw marker in file order; none of Step 2's consolidation — the
  grouping, the ordering by reach, who to ask, what was checkable — survives into it. That is
  the right file for an engineer working down a list and the wrong one to put in front of a
  client architect. The step now says so, and says what to do instead: write the document
  yourself from the consolidation, lead with anything that is a finding rather than a
  question, keep the emitted file as the machine record, and record returning answers with
  `--record`. It also says to log the hand-work as a tooling gap, because it is one — see
  `tooling-backlog.md` 18, which designs the fix.
- **An answer that refutes its claim no longer stamps it CONFIRMED and walks away.**
  `resolve.py --apply` swaps the marker and leaves the sentence untouched — correct, because
  judging whether a sentence is still true is reading, not string replacement. But nothing
  said what to do when the answer disagrees with the claim, and the before/after diff hides
  it: both lines carry the same wrong sentence, differing only in the marker. So "no, it
  works the other way round" produced a false statement stamped
  `[CONFIRMED — <name>, measured]` — strictly worse than the `[NEEDS CONFIRMATION]` it
  replaced, which at least admitted doubt. `--plan` now prints the answer directly above the
  line it concerns, with a reminder that a contradicting answer means rewriting the sentence
  too. step-07b Step 3 covers the claim the question came from, not only the dependent sites
  a scan agent returned, and step-07's chat path says to flag a contradiction while the
  person who gave it is still there.
- **Resuming says what changed before it says what is next.** The staleness check — "this
  manifest was last updated N days ago" — ran *after* Carter had already recommended the next
  task. On a multi-day build, which is the normal shape, that is backwards: a recommendation
  made against a week-old picture of the codebase looks exactly as confident as a fresh one.
  It now runs first, with a stated default and a pointer at `refresh lake`.
- **The activation instructions describe what actually happens.** Both trigger files told the
  agent to "PRESENT the numbered menu" and wait. `SNAPCT.md` has no menu and has not had one
  for some time, so the first instruction the agent read on every activation named something
  that did not exist. They now describe the real sequence — determine state, greet in full or
  briefly depending on whether this is a resume, open with what is next — and say plainly
  that invoking the same command again is how you resume, because there is no other way and
  nothing said so.
- **Tooling gaps are recorded in every phase, not only the first two.** Only step-00 and
  step-01 told Carter to append to `state-manifest.md` § Tooling gaps. Phases 2, 3 and 4 run
  the most scripts and the most parallel dispatches — where a script most often comes up
  short, and where it costs most — and nothing asked them to write it down. `SNAPCT.md`
  § State management now carries the canonical rule: log a gap when a script declines or
  returns far less than the code plainly contains, when a sub-agent finds substantially more
  than a script predicted, when a step file's instruction did not fit the codebase, and — the
  one most often missed — whenever you work around a script by hand, because the workaround
  IS the finding. Steps 02, 03 and 04 carry a pointer where it is most likely to bite. A run
  that hit three gaps and logged none is indistinguishable from a run that hit none.
- **The handover names the two files to send back.** `snapct/state-manifest.md` and
  `.snapct/run-log.jsonl`. Both sit outside `snapct-output/` because they are about the run
  rather than about the system, which is also why they are easy to forget.
- **README says what lives where, and which files are yours.** The directory tree in the
  reference was stale — it listed six tools that no longer existed by those names, omitted
  seven that do, said nothing about `.snapct/`, and reduced the entire lake to "Generated
  artifacts". It also listed `selftest.py` and `fixtures/` as installed when `init`
  deliberately excludes them, because one stray fixture `abp.json` among a user's source is
  enough to make the scanners fingerprint their repo as ABP. The tree is now accurate and
  marks the three things worth knowing: the two files that are yours to edit
  (`config.yaml`, `writing-rules.md`), the one written for you to read
  (`state-manifest.md`), and what is worth committing. It also points at
  `docs/spec-workspace-model.md`, which designs the tool/lake/run separation the current
  layout does not have.
- **`snapct build` names the command the agent actually has.** It printed "Read
  snapct/SNAPCT.md and begin" — a sentence to type, when `init` had already installed
  `/snapct-build` for Claude Code or the `snapct-build` skill for Codex. It now detects which
  trigger is on disk and prints that, falling back to the sentence when neither is. The
  sentence is correct on either agent; it is just not the one-step start that already exists.
- **README gains "Handing this to someone who has not used it".** The three things Carter does
  not say himself: check `python3 --version` first because six scripts need it; if the run log
  will not open, say so, because that failure costs whoever asked for the run rather than the
  operator; and getting stuck is a finding worth sending back, not a failure to work around
  quietly. With a short version to paste into a message.
- **The coupling scan looks where the stack actually declares coupling.** Phase 2's SA-2 was
  told to "scan import/require/from statements in every source file" and to record an
  `imported_file` path. On .NET a `using` names a namespace, not a file; on Spring the
  coupling is `@Autowired`, on Django `INSTALLED_APPS`, on Laravel the service container. The
  scan would return an empty `cross_module_imports` while looking like it worked, the
  blast-radius map would carry no edges, and every consumer of it — Phase 3's batch order
  among them — would silently fall back to guessing by size. SA-2 now carries a table of
  where each stack states a cross-module dependency, records `evidence: declared` for edges
  that were read rather than parsed, and is told to say so explicitly when it genuinely finds
  no coupling, because an empty list is indistinguishable from a scan that looked in the
  wrong place.
- **step-05 traces ABP's declared module graph.** `[DependsOn(typeof(OtherModule))]` on an
  `AbpModule` and `<ProjectReference>` in the `.csproj` files are the team's own statement of
  their module dependencies — worth more than anything inferred from DI wiring, and cheaper.
  Where the declared graph and the DI trace disagree, that is recorded as a finding: a
  dependency that is real and undeclared is exactly what a migration needs to know.
- **The prompt's test-file globs match the tool's.** step-02 listed `*.spec.ts` through
  `*_spec.rb` — the same TS/JS/Go/Ruby-only set that left .NET and JVM repos with empty test
  globs, in the prompt's own copy of the list rather than the script's.
- **recon reports the stacks where edge resolution does not work.** It inferred blindness
  from one TypeScript-shaped signal — over fifty imports resolving through workspace package
  names with no root tsconfig — so every stack that resolution cannot read for a different
  reason came out being told `import resolution works here`. On .NET that is the opposite of
  the truth: `blast_radius_refresh.py` detects the `.csproj` files and declines the edge pass,
  while the gate that runs first has already recommended it. The same held for Rails, Spring,
  Django and Laravel. recon now asks the scanner via `check_unsupported_stack()` rather than
  inferring, reports `blast-radius-degraded` as a warning owned by snapct, and says what to do
  instead: `--discover` for boundaries and test globs, LLM edge tracing for the edges, before
  Phase 3 if you want the batch proposal ordered by dependency rather than by size.
- **.NET and JVM test files are recognised as tests.** `UNIT_TEST_SUFFIXES` covered TS, JS,
  Go, Ruby and Python. Degraded mode still refreshes test globs — it only skips the edge pass
  — so on a .NET repo it refreshed them to nothing and reported success. `Tests.cs`,
  `Test.java`, `Tests.kt` and their siblings are now recognised, along with the
  `*.IntegrationTests` directory convention.
- **Carter proposes the Phase 3 batches instead of listing every boundary.** New
  `snapct/tools/batch_plan.py` reads `blast-radius-map.json` and proposes an order:
  dependencies before the modules that use them, so a module cites documents that already
  exist rather than re-deriving them; the most depended-upon boundary first, because its
  document is the vocabulary the rest reuse; batches that never mix populations, reported by
  path and never labelled, because whether a tree is retired is the operator's knowledge and
  not the tool's; and dependency cycles surfaced as findings, kept in one batch since there
  is no order between them to get right. step-03 Step 1 now opens with the proposal and its
  reasoning, and falls back to the old list when the script or the map is unavailable.

  **It says when it has no dependency graph.** Import resolution works on TypeScript and
  JavaScript and not on ASP.NET, Spring, Django, Laravel or Rails, where
  `blast_radius_refresh.py` runs degraded by design. With no usable graph — no edges, or
  fewer than half the boundaries carrying one — the plan falls back to population and size
  and says so in the output and in every render. A size-ordered list presented as a
  dependency order carries authority it has not earned.

  Proposes only. Nothing is selected, and the reasoning is rendered so the operator has
  something to disagree with.
- **Phase 3 can be documented a batch at a time.** A large repo is meant to be built in
  batches, and the second batch had nowhere to go: phase routing entered Phase 3 only while
  its tasks were `pending`, so once it completed the router moved to Phase 4 and
  `document modules: X, Y` had no route. Routing now re-enters Phase 3 whenever more modules
  are named, at any point after it completes — including after Phase 4. Step 1 gains a
  re-entry branch that generates tasks for the named modules only and leaves existing work
  untouched, and Step 2's collaborative first-module pass is skipped whenever a module
  document already exists: its purpose is to establish conventions, and on a later batch
  those conventions are on disk, so re-deriving them costs a main-model pass to reach the
  format already in use.

  Two things are surfaced rather than decided. A batch added to an already-verified lake
  makes that verification partial, so the lake is marked `stale` and the operator is told —
  Phase 4 is not re-run unless they ask, because a lake honestly marked stale beats one
  claiming a verification it does not have. And a lake whose `source_commit` is behind the
  target is said once, pointing at `refresh lake` rather than building new drift machinery.

  A later batch continues the existing `run_id`. It is more work on one lake, not a second
  build of it, and sizing aggregates over the run to answer what the lake cost.
- **Scan agents are told what to leave out.** Business-rule capture now carries an explicit
  exclusion list — pipelines, storage layout, error shapes, framework validation, authorizer
  mechanics, persistence detail — at both points where rules are captured: `phase1-sa-b.md`
  and Module SA-A's dispatch in `step-03-modules.md`, with short forms in the business-rule
  and module templates. Measured on one engagement, 163 of 328 captured rules were rejected on
  review as mechanism: half the corpus, written once and discarded once. The instruction that
  had been tried instead — write so a business person could confirm it — helped only where
  there was a business domain to describe; on plumbing it produced mechanism in a business
  sentence, which costs a reader more than raw mechanism because they must read it before
  rejecting it. An empty list is now stated to be a correct answer, because the modules with no
  business domain were the ones producing most of the waste. Nothing is dropped: each excluded
  category is routed to the section that is its home, and an agent that finds something
  load-bearing fitting none of them says so rather than discarding it.
- **`resolve.py` says what did NOT become a question.** Two mechanisms drop markers, both
  deliberate and both silent: a backticked `` `[NEEDS CONFIRMATION]` `` is a reference rather
  than a use and is stripped, and consecutive bullets share one paragraph so they share one
  claim and one id. On one real batch they cost four questions the client was never asked, and
  the only symptom was a lower count. `--list`, `--status` and `--emit-questions` now print
  what was skipped and why; `--explain-skips` lists each with its file, line and remedy. The
  confidence legend is told from a reflexive backtick by shape — a legend entry is a table row
  whose first cell is the marker alone — so the report does not fire on every PRD index.
- **`graphql_sdl.py` and `recon.py` honour `.snapctignore`.** `repo_map.py` and
  `entry_points.py` always did; these two did not, so a target carrying a vendored or
  copied fixture tree had its contents read as its own. Found by pointing SnapCT at its own
  repository: `graphql_sdl.py` reported 28 GraphQL operations out of
  `snapct/tools/fixtures/`, and `recon.py` counted those as independent evidence against
  `entry_points.py`'s honest zero and raised a **blocking** entry-point undercount on data
  that was entirely fake. Both now take `--ignore`, defaulting to `<root>/.snapctignore`.
  Recon keeps its own fixtures guard as a second line — that guard compares resolved paths,
  so it only ever protected recon from its own fixtures, never from a copy in the target.
- **Telemetry records milliseconds.** `metrics.started_at` / `finished_at` may carry
  fractional seconds, and `stats` renders anything under a second in milliseconds rather
  than rounding it to `0s`. Whole-second stamps recorded a 233ms script call and a 151ms one
  as identical zeros, and a batch of three as having taken no time at all. A genuinely
  zero-length window still renders as `—`: that means "below the resolution recorded", which
  is not the same claim as "instant".
- **Onboarding on the first run.** `init` scaffolds files; it does not meet anybody.
  Step-00 gains Step A2: four questions — what to call you, what you want out of this
  lake, where output goes, how the documents should read — offered rather than imposed,
  skippable in one word, and skipped entirely in unattended mode. Writes
  `preferences.operator_name`, `preferences.goal`, `preferences.output_dir` and
  `preferences.writing_rules`. The goal answer usually settles the use case too, so
  Step B confirms rather than re-asks; asking the same question twice in the first two
  minutes is how setup starts feeling like paperwork.
- **The operator's name stays out of the documents.** It lives in `config.yaml` and in
  conversation. `check_lake.py` gains an `operator-name` check that warns when it finds
  the name in a lake document — these get forwarded, and a PRD saying "as Aashish
  requested" is one that cannot be. Whole-word and case-sensitive, and names under three
  characters are ignored: a check that fires on "mark the record as read" is a check
  people turn off.
- **`parse_simple_yaml` strips inline comments.** `config.yaml` is the first file read
  through it that carries any — the lake index and OKF frontmatter do not — so
  `include_assessment` read back as `'true          # SA-5 writes ...'` rather than
  `True`, and `refresh_full_rebuild_pct` as a string. Now stripped the way YAML defines a
  comment: only after whitespace, never inside quotes.
- **New `npx @snap/snapct next`** — "what's next?" as a first-class answer rather than a
  list of pending tasks. Derived from `state.yaml` plus the run log on every ask, never
  stored: the next task and why now (the work that gates on it, and what else that work
  waits on), what is blocked and on which dependency, whether each open item needs the
  operator or needs work, anything the resolve register has escalated and to whom, and
  when the last session ended. `--json` is what Carter reads; `--session <id>` scopes the
  session figures and arms a long-session nudge. Carter reports it and stops — starting
  the task is the operator's call, and it is the one thing they are there for.
- **`state-manifest.md § Audit log` stops restating events.** The run log is the record of
  what happened; a manifest entry is written only where there is judgement the log's
  fields cannot carry, and it cites the log rather than repeating its counts. Two records
  of the same facts drift — that engagement produced a `RESUME.md` claiming three verified
  write-back rounds where the log showed one.
- **Declaration-level entry-point extraction.** New `snapct/tools/entry_points.py` parses
  route and controller declarations — Rails `routes.rb`, Express/Nest, Next.js route files,
  Django `urls.py`, Flask (including Flask-RESTful `Resource` classes joined to their
  `add_resource` registrations), FastAPI, Spring `@*Mapping`, Laravel `Route::`, ASP.NET
  attributes, ABP application services, and Go routers — and writes
  `snapct-output/.cache/entry-points.json` with `method`, `path`, `file`, `line`, `symbol`
  and a per-entry confidence. step-00 runs it after `repo_map.py`; Phase 1's controller
  inventory starts from it instead of scanning from scratch, verifying each candidate at its
  cited location. Regex-level by design and explicit about it: routes built in loops or
  assembled from constants are missed, convention-derived entries (Rails `resources`, ABP
  `*AppService` methods) are marked `confidence: medium`, and an undetected framework yields
  `strategy: "unsupported"` with every caller falling back to today's scanning.
- **Pre-digest pass.** New Phase 2 Step 1.0.5 dispatches 1–3 scan-model sub-agents
  (`snapct/steps/agents/phase2-sa-0-digest.md`) to write 30–60 line per-directory digests to
  `snapct-output/.cache/digests/`, before the SA wave. Every later sub-agent reads the digest
  for a directory before opening files in it, so the cost of working out what a directory
  holds is paid once rather than once per sub-agent; the digests are reused by Phase 3 and by
  `refresh lake`. Digests are navigation, never evidence — the shared preamble forbids citing
  one, and every fact still cites a `file:line` the sub-agent opened itself.
- **The tool scripts no longer read their own fixtures as your codebase.** The self-test
  fixtures are whole fake projects — a `Gemfile`, a dozen `package.json` files, an `abp.json`
  — and one of them is enough to make `repo_map.py` and `entry_points.py` fingerprint any
  project scanned alongside them as ABP. `npx snapct init` therefore no longer copies
  `snapct/tools/fixtures/` or `selftest.py` into your project (run the self-tests from the
  installed package instead: `python node_modules/@snap/snapct/snapct/tools/selftest.py`), the
  shipped `.snapctignore` lists the fixtures, and all three scanning scripts now prune them by
  resolved absolute path — so the guard holds even with no ignore file present, while a
  directory you happen to call `fixtures/` is still scanned as the source it is.
  `blast_radius_refresh.py`'s .NET check gains the same treatment plus the `SKIP_DIRS` floor
  its neighbours already had: a vendored or built `.csproj` under `node_modules/` or `dist/`
  no longer drops a supported TypeScript project into degraded mode, where stale edges would
  have been preserved instead of rescanned.
- **Self-tests for the tool scripts.** New `snapct/tools/selftest.py` holds the assertions for
  all four scripts under `snapct/tools/`, plus the runner that executes them — stdlib only,
  no test runner to install, the same zero-dependency floor the scripts themselves hold to.
  They run against real fixture trees in `snapct/tools/fixtures/` (a tiny app per supported
  framework, a TypeScript workspace with module boundaries, a passing and a failing context
  lake), so a case exercises the whole path a real run takes — the directory walk and its
  pruning floor, the ignore rules, framework detection, the parse-target globs, and only then
  the parser — rather than a regex in isolation. `python snapct/tools/selftest.py` runs
  everything, `--tool <name>` runs one script, and `<script>.py --self-test` runs a script's
  own cases. These scripts fail quietly when they drift: nothing crashes, the JSON still
  arrives, a route or a line number is simply missing, and the gap surfaces much later as a
  hole in a generated document.
- **Per-sub-agent prompt files.** Every Phase 1 and Phase 2 sub-agent now lives in its own
  file under `snapct/steps/agents/` (`phase1-sa-a.md` … `phase2-sa-5.md`), alongside
  `_shared-preamble.md` — the role, evidence/confidence, confidential-data, reading-discipline,
  scan-budget, scratch and return-contract rules every dispatch carries. The step files keep
  routing, use-case gates, wave diagrams, sequencing and synthesis, and point at the agent
  files through a dispatch table. The orchestrator loads an agent file only to build that
  agent's dispatch prompt instead of holding the whole roster in context: step-01 drops from
  636 to 482 lines and step-02 from 735 to 400.
- **Cache-stable dispatch prompts.** `SNAPCT.md § Sub-agent dispatch model` gains a Dispatch
  prompt assembly contract fixing the order as shared preamble verbatim → agent file verbatim
  → volatile tail last (config slice, repo-map slice, shard scope, scratch path). The first
  two parts are byte-identical across dispatches and shards, so a platform with prompt-prefix
  caching pays for them once rather than once per sub-agent; on a platform without prefix
  caching the ordering costs nothing and changes no behavior.
- **Deterministic repository map.** New `snapct/tools/repo_map.py` walks the target once in
  step-00 and writes `snapct-output/.cache/repo-map.json`: file/LOC totals, per-extension
  language volumes, a directory tree with subtree counts, every dependency manifest, framework
  entry-point candidates, module-boundary candidates and the largest files worth reading. Stack
  detection, the scan-scope budget and every sub-agent's reading list now read that file instead
  of exploring the tree — one walk per run rather than one per sub-agent. Stdlib-only Python,
  seconds on a 100k-file tree, and every consumer states its own fallback to the previous
  LLM-driven behavior if the script cannot run.
- **Tooling-gap reporting.** `repo_map.py` emits a `diagnostics` array naming where its own
  convention tables came up short on this codebase — a framework fingerprinted but no
  entry-point glob matched, manifests present but no framework recognized, no module-boundary
  candidates across a large tree. Step-00 logs each warning to a new `## Tooling gaps` section
  in `state-manifest.md` (never archived, alongside the audit and decisions logs), step-01
  adds a row when the finished entry-point inventory turns out to be more than twice the
  candidate list, and the completion banner carries a `Tooling gaps: N` line when any were
  recorded. None of it blocks or fails a run — every consumer already has a fallback and the
  lake completes either way. The point is that a gap in SnapCT's tables stops being silent,
  so it can be reported upstream and the tool improves as it meets more real legacy
  codebases.
- **Ranked reading lists and grouped reads.** `SNAPCT.md § Sub-agent dispatch model` gains a
  Reading discipline paragraph every sub-agent inherits: each dispatch carries that agent's
  slice of the repo map as a ranked reading list (concern globs ∩ map, largest and most
  central first), small files are read in one batched set of calls rather than one per turn,
  targeted questions grep first and read only the matched region, and files in `largest_files`
  are read structure-first. Sharding boundaries are now chosen from the map's `dirs` tree
  instead of estimated per dispatch.
- **.NET and ABP Framework support in discovery.** Detection checks `Volo.Abp` before
  `Microsoft.AspNetCore` (an ABP `.csproj` frequently references neither ASP.NET nor a Web SDK
  by name, so an ASP.NET-first test mis-detects it), reads solution-wide manifests
  (`Directory.Build.props`, `global.json`, `abp.json`, `*.abpsln`), treats `bin/`+`obj/` as
  build output only inside directories that hold a project file, and knows that an ABP system's
  API surface is auto-exposed from `*AppService.cs` rather than declared on controllers — so
  the Phase 1 entry-point inventory sweeps application services too. `services/*`, `apps/*` and
  `gateways/*` are recognized as module-boundary candidates for microservice solutions, as are
  per-repo paths in a multi-repo workspace (`backend/src/modules/*`).
- **Model routing for scan-type sub-agents.** `config.yaml` gains `dispatch.scan_model`
  (default `"sonnet"`): on platforms with per-dispatch model selection, the fixed roster
  of scan-type sub-agents (Phase 1's A/B/C, Phase 2's SA-1–SA-4, Phase 3's per-module
  documenters after the first module) dispatch on that tier; orchestration, synthesis,
  SA-5, FR synthesis, journey mapping, and verification judgment always stay on the
  session's main model. A failed scan-type return is redispatched once on the main model
  before the task fails. Silently inert on platforms without per-dispatch model
  selection — one line at phase start, no per-sub-agent warnings.
- **The handover block is back, and leads with the registry step.** It was lost when the
  README was restructured: the send-back list survived into "Watching a run" and the
  getting-started summary did not. It now exists as one block to paste, and it starts where
  people actually fail — pointing npm at the group registry. Skipping that gives
  `404 Not Found ... or you do not have permission`, which reads like an access problem and is
  a missing config line; step 1a now shows that error verbatim so it is searchable.
- **The release date agrees with itself.** `snapct-version.md` said 2026-09-04 and the
  release notes said 2026-09-06, for a version that had not shipped on either day. Carter
  surfaces that string in every announcement and the completion banner, so a wrong one is
  visible to the operator. Both now read the day it ships.
- **A `TODO (merge)` note left the orchestrator prompt.** It sat at line 3 of `SNAPCT.md`,
  addressed to the team, about a SNAP integration nobody has scheduled. That file is a
  prompt — Carter reads every line of it on every activation — so the note was read on every
  run, and an agent that finds a TODO in its own instructions may reasonably try to act on
  it. Moved to `docs/snapct-alignment.md`, which is where the SNAP-alignment work is
  recorded.
- **`snapct/SKILL.md` removed.** A stale copy of the build skill, named `snap-context-lake`,
  carrying a description two revisions behind the real one and referenced by nothing but two
  historical specs. The skills that are actually loaded live in
  `ide/skills/snapct/skills/`, which is where `init` deploys them from. A second definition
  nothing reads is a definition that drifts, and the next person to update the description
  would reasonably have updated the wrong one.
- **Two more places read the whole changelog for a version string.** The fix that scoped
  `SNAPCT.md` § First action to the YAML block missed `context-lake-version.md` and
  step-06's handoff manifest, both of which said "read `snapct/snapct-version.md`" without
  qualification. All three are scoped now.
- **`.npmignore` removed.** `package.json`'s `files` field is an allowlist and takes
  precedence, so nothing ever reached `.npmignore` that `files` had not already admitted.
  Measured: 314 files and 1335 KB packed, identical with and without it. It described itself
  as a safety net and could not catch anything; what it could do is silently strip files from
  a directory someone adds to `files` later. One source of truth for what ships.
- **`examples/` removed.** Its sample lake used the pipe-table metadata block that 2.0.0
  replaced with OKF frontmatter, so it showed a shape SnapCT has not produced for two major
  versions. It also did not ship, while the README that links to it does — so every npm user
  followed that link to nothing. A wrong example is worse than none; the README now points at
  the document table, which is accurate, and at running recon on your own repository.
- **`context-lake-index.template.md` removed** — nothing referenced it, and the lake index it
  appeared to be for is `.cache/lake-index.yaml`, whose schema lives in `SNAPCT.md`.
- **The PII log template is named by filename**, not by description. "From the PII log
  template" cannot be checked by anything; `snapct/templates/pii-log.template.md` can.
- **Docs moved out of the shipped package.** `specs/`, `methodology.md` and the release
  notes now live in a single root `docs/` folder in the SnapCT repository; `snapct/`
  holds runtime content only (prompts, templates, tools, config/state, agents). Nothing
  under a docs path is in the tarball or lands in a user's project.
- `step-06-handoff.md` no longer cites the handoff contract at a path under `snapct/`,
  which never reached user machines. The layout mapping and its consumer table are
  inlined in the step itself; the full contract is cited as repository background.
- `init` no longer writes `snapct-readme.md` into the user's project — the outro prints
  the repository URL instead.
- **State split — breaking on-disk layout.** Machine state (tasks, statuses, timestamps,
  dependencies, `overall_status`) moves to `snapct/state.yaml`; `state-manifest.md` keeps
  only the audit log and the decisions log. The agent converts a 2.x manifest once, on
  first resume, preserving every status and timestamp (`SNAPCT.md` § State management).
- `bin/snapct.js` now parses `state.yaml` with `js-yaml` instead of running regexes over
  markdown. The comment-stripping pass and the block-splitting task counter are gone,
  along with the class of bug they worked around — `reset` walks real task objects, so it
  can no longer match a commented-out example or a neighbouring track.
- New CLI subcommands, so prompts stop doing clerical work in-context:
  `snapct status --json` (machine-readable state, `next_task` included),
  `snapct compact` (archive settled tracks to `.cache/manifest-archive.yaml`),
  `snapct check-lake` (the mechanical half of step-04).
- New `snapct/tools/check_lake.py` — walks the lake and the lake index and reports
  missing/orphaned files, frontmatter `type` mismatches, `[TODO]`/`[ASSUMED]` markers,
  source-commit drift, and orphan FR/BR/SC ids. Step-04 now calls it as Step 0 and keeps
  its sub-agents for the semantic checks a script cannot make. Python 3.8+, no deps.
- Optional Claude Code hooks in the `snapct` plugin (SessionStart status injection, Stop
  flush reminder). Explicitly not load-bearing — every other IDE keeps the prompt path.
- Adds `js-yaml` as a runtime dependency of the CLI (previously `@clack/prompts` only).

### 2.0.0 — 2026-07-30
- **OKF (Open Knowledge Format) migration — breaking output format change.** `snapct-output/` is
  now a directory-of-concepts layout instead of ~12 monolithic per-phase docs: `prd/`,
  `architecture/`, `data-model/`, `api/`, and `modules/` each hold an `index.md` plus one file
  per concept (`prd/roles/*.md`, `prd/journeys/*.md`, `data-model/entities/*.md`,
  `api/endpoints/*.md`); `modules/*.md` keeps its existing per-module granularity. Every
  generated `.md` file now carries YAML frontmatter (`type`, `title`, `description`, `resource`,
  `tags`, `timestamp`, plus a namespaced `snapct:` block for status/confidence/source-commit) in
  place of the old pipe-table metadata block. `blast-radius-map.json` is explicitly unchanged
  and out of OKF scope. See `docs/release-notes/release-notes-2.0.0.md` in the SnapCT repository for the full
  write-up and rationale.
- Rewrote `step-04-verification.md`'s cross-check model: checks are now keyed to concept-file
  existence + frontmatter `type` correctness + link resolution, driven primarily by
  `.cache/lake-index.yaml` (re-keyed to file paths), instead of `file.md §N` addressing.
- Retired `context-lake-version.md`'s fixed-row "document inventory" table (superseded by the
  lake index + per-file frontmatter `timestamp`); added `okf_schema_version` tracking.
- Updated the SnapCT → Snap handoff contract (`docs/snap-handoff-contract.md` in the
  SnapCT repository,
  `templates/context-lake-manifest.template.yaml`): `prd/index.md` and `architecture/index.md`
  are materialized as flat `prd.md`/`architecture.md` at the handoff destination, preserving the
  Snap-side `workspace-artifact-contract.md`'s guaranteed filenames with no change required on
  that side. Manifest gains `okf_schema_version` for graceful legacy-lake detection.
- All 12 output templates rewritten for the new frontmatter schema; new per-concept templates
  added (`data-entity`, `api-endpoint`, `user-role`, per-journey `user-journey`,
  `feature-requirement-group`, `business-rule-group`) alongside new phase index templates.

### 1.1.0 — 2026-06-04
- Added use-case branching: brownfield vs. full-rewrite workflows. Carter asks the goal before scanning anything. Rewrite mode runs Phase 1 (PRD full) + Phase 2 partial (SA-2 APIs + SA-3 data model + SA-5 assessment with "do not carry forward" framing) + Phase 4 verification; Phase 3 modules and blast-radius step are skipped.
- Added `step-00-discovery.md` — new pre-flight workflow: Carter greeting → goal prompt → sibling directory scan → tech stack detection → stack compatibility check → config write → state-manifest init.
- Added Carter greeting (fresh activation) and chat mode (pause-and-discuss at any point; proactively offered at 5 key checkpoints).
- Added use-case gate to `step-02-architecture.md` — rewrite mode SA-5 runs with rewrite framing ("What the new system must not repeat").
- Added `check_unsupported_stack()` to `blast_radius_refresh.py` — detects Rails, Laravel/Symfony, and .NET and exits with a clear warning pointing to LLM step-05.
- Added `## 0. Use cases` to `docs/methodology.md` in the SnapCT repository (v2.1 → v2.2) — brownfield, rewrite, and decision guide sections.
- Updated `config.yaml` with `use_case`, `target_root`, `language`, `language_version`, `framework_version`, `stack_hints` fields.
- Updated `state-manifest.md` with TRACK 0 (pre-flight discovery tasks disco-0 through disco-4) and `use_case`, `target_root`, `framework` manifest metadata.
- Added specs: `RewriteTrackSpecs.md`, `freshness-indicators-and-file-map.md` (draft).

### 1.0.10 — 2026-05-14
- Added standalone Python blast radius refresh script (`snapct/tools/blast_radius_refresh.py`) — rescans cross-module imports without an LLM; supports TypeScript/JS relative imports and tsconfig path aliases; Python 3.8+, zero external dependencies
- Added IDE setup documentation to README — Claude Code plugin vs. slash command distinction, per-IDE install table, global vs. per-project install clarification
- Updated README blast radius maintenance section with script usage, when-to-use table, and limitation note for non-JS codebases
- Updated README commands table and architecture diagram to include `snapct/tools/`

### 1.0.9 — 2026-05-14
- Aligned SnapCT with SNAP conventions (README and manifest audit)
- Added freshness indicators (`## Freshness`) and file map (`## File Map`) to module docs — `step-03-modules.md`, `module.template.md`
- Added NFR capture to step-01-prd workflow — new `## 8. Non-Functional Requirements` section in `prd.template.md`, Sub-agent C NFR signals, `[NEEDS HUMAN INPUT]` callout format
- Added freshness banners to `data-model.template.md` and `architecture.template.md`
- Added SnapCT tool version file (this file) and version surfacing in SNAPCT.md

### 1.0.8 — prior release
- Added user journeys deep-dive (`user-journeys.template.md`, Sub-agent D)
- Added blast radius map (`blast-radius-map.template.json`, step-05-blast-radius-refresh.md)
- Synced CLI VERSION constant

### 1.0.7 and earlier
- See git log for full history.

---

## Version policy

| Change type | Version bump | Example |
|------------|-------------|---------|
| Wording fix, typo correction in any step or template | Patch: `1.0.10 → 1.0.11` | Fixing a broken example in prd.template.md |
| New section, new template, new instruction block | Minor: `1.0.10 → 1.1.0` | Adding a new sub-agent or PRD section |
| Major workflow restructure, breaking output format change | Major: `1.0.10 → 2.0.0` | Renaming all output files or restructuring phases — e.g. the 2.0.0 OKF migration |

**This version is bumped manually by the SnapCT maintainer when shipping changes.**
Carter does NOT auto-increment this file.
