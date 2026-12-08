---
name: snap-spec
description: 'Condense any input — an idea, brief, PRD, transcript, or mixed notes — into a short spec: SPEC.md plus supporting files that downstream skills build from. Also updates and validates existing specs, can render an epic view for a product owner, and can break a spec into stories. Use when the user says "create a spec", "distill this into a spec", "validate this spec", "update the spec", "make an epic view", or "break this into stories"'
---

# Snap Spec
## Overview

Canonical transformer for the Snap spec-kernel ecosystem. Takes any intent input — vague idea, brain dump, PRD, GDD, RFC, brief, Slack thread, customer email, meeting transcript, mockups, mixed multi-source — and produces **SPEC.md** carrying the five-field kernel (Why, Capabilities, Constraints, Non-goals, Success signal) plus companion files for load-bearing content that does not fit or would bloat the kernel with expansive line-item detail. Together they are the machine contract every downstream Snap skill consumes.

Multiple skills may call to update the same spec over time.

## Conventions

- Bare paths (e.g. `assets/spec-template.md`) resolve from the skill root.
- `{skill-root}` is this skill's install dir; `{project-root}` is the working dir.
- `{workflow.<name>}` resolves to fields in `customize.toml`.

## On Activation

1. Resolve customization: `uv run {project-root}/_snap/scripts/resolve_customization.py --skill {skill-root} --project-root {project-root} --key workflow`. On failure, read `{skill-root}/customize.toml` directly.
2. Run `{workflow.activation_steps_prepend}`. Treat `{workflow.persistent_facts}` as foundational context (`file:` entries are loaded).
3. Resolve config: `uv run {project-root}/_snap/scripts/resolve_config.py --project-root {project-root}` (merges `_snap/config.toml`, `_snap/config.user.toml`, and the `_snap/custom/` overrides). From the merged JSON resolve `{user_name}`, `{communication_language}`, `{document_output_language}`, `{project_name}`, `{output_folder}` (under `core`), and `{date}`.
4. Detect mode. **Headless** when any of: no TTY, programmatic caller (another skill or non-interactive runner), or the first message pre-supplies all inputs and asks for an artifact path back. **Interactive** otherwise. In interactive mode, greet by `{user_name}` in `{communication_language}`, stay in that language, and mention that `snap-party-mode` and `snap-advanced-elicitation` are available for deeper exploration on any field.
5. Jira epic. Find out which Jira epic this spec's stories will go under, so `snap-jira-story-sync` can use it later. It is a pointer, not spec content.
   - The person's first message already gives one (`epic=<KEY>`, `epic:<KEY>` or `--epic <KEY>`): take it and do not ask.
   - The message points at an existing spec folder (or its `SPEC.md`) whose `.memlog.md` already holds a `Jira epic:` entry: use the latest one, name it in one line, and do not ask. Ask only if the person says it changed.
   - Headless: never ask. Use an epic only if the caller supplied one; otherwise there is none.
   - Otherwise, interactive: ask once, before reading any input: "Which Jira epic will these stories go under? Give the key (for example TRAVEL-12), or say none."
     - A key is letters, a dash, then digits (project prefix and number). Upper-case it. Do not look it up in Jira.
     - A bare number or a malformed key: ask once for the full key. If it is still unusable, treat it as none and say so.
     - "none", "skip" or "not yet": no epic. Do not ask again this run.

   Keep the result for the run. Once the memlog exists (right after `memlog.py init` on a create, at once on an update), append it as `--type direction --text "Jira epic: <KEY>"`, or `Jira epic: none` when the person declined. Skip the append when the latest `Jira epic:` entry already says the same. A new answer supersedes an older entry: the later entry wins.

Run `{workflow.activation_steps_append}`.

Activation is complete. If `activation_steps_prepend` or `activation_steps_append` were non-empty, confirm every entry was executed in order before proceeding. Do not begin the main workflow until all activation steps have been completed.

## Workspace

The spec is **always a folder** named `{workflow.spec_output_path}/{workflow.run_folder_pattern}`, resolving by default to `{output_folder}/specs/spec-{slug}/`.

`{slug}` describes the thing being specced, not the input shape:

- Source artifact already carries a slug (e.g., `prd-foo-bar-2026-05-23/`): inherit (`foo-bar`).
- Sparse, in-chat, or multi-source input: interactive asks; headless caller provides it as part of the input. If absent and underivable, headless blocks with `error_code: "missing_slug"`.
- Same slug = same folder. A second invocation with the same `{slug}` lands at the existing spec folder and updates in place, preserving capability IDs.

**No input.** Interactive: ask the user to share a file path, paste content, explain the idea in detail, or point to a source. Headless: respond with JSON containing `error_code: "insufficient_intent"`.

Inside the spec folder:

```
<spec-folder>/
  SPEC.md                  ← uppercase, the kernel — DERIVED from .memlog.md, never hand-edited
  <companion-1>.md         ← optional, content-typed (e.g. glossary.md); spec-authored ones are derived too
  <companion-2>.md
  stories.yaml             ← optional, written only by Story Breakdown — fixed name, never in companions:
  stories-functional.md    ← optional, written only by Story Breakdown, 1-1 with stories.yaml by id — fixed name, never in companions:
  epic.md                  ← optional, written only by Epic View, DERIVED from .memlog.md — a spec-authored companion, listed in companions: once written
  .memlog.md               ← canonical, append-only memory; what SPEC.md is distilled from
```

## Scope and split

Runs after activation and before the Operation, on **every new input**. Two exceptions, which follow the Operation exactly as today: an update to an existing spec (the input is a spec folder, or the slug already has a `.memlog.md`), and a headless run.

1. **Find the units** the input asks for (below).
2. **Size check** against `{workflow.split_signals}`. If no signal fires, write **one spec** as today. Say nothing about splitting, except for a whole lake feature: then say in one line why no split was needed.
3. If a signal fires, run the **split flow**.

### Find the units

| Input | Detected by | Units |
|---|---|---|
| **Whole lake feature** | a feature slug, a PM feature ref (`F-01`), or words like "all of F-01" | the page's sub-features (F-nn.m) and FRs |
| **Lake sub-feature or FRs** | a sub-feature ref (`F-01.4`), a list of `FR-` IDs, or a sub-feature name | One spec scoped to those lines. No size check, no split table. |
| **Anything else** | none of the above: free text, a file, a PRD, several features at once, or no lake | requirement items taken from the input itself |

**Lake units.** Resolve with `uv run {project-root}/_snap/scripts/resolve_artifacts.py --project-root {project-root} --profile feature=<slug>` (whole feature), `--ref <F-nn or F-nn.m>` (reference), or `--spec <folder>` (existing spec). Read the page. `--list-features` finds a slug from a name. Planned lines (`planned_count`, `verified: planned by …`) are **intent, never proof of existing behaviour**. Only `--ref` returns `fr_ids` and `line_ids`: for a whole feature run `--ref <page ref>` (the page's `ref:`, e.g. `F-01`) for the full FR list, and `--ref <F-nn.m>` per sub-feature to map FRs to sub-features. For a sub-feature or FRs, take `covers` from `fr_ids` and `refs` from the ref, and write one spec through the normal create path.

**Product journeys (lake feature or sub-feature).** Also read the journeys that name the feature. Find them by slug and page `ref`, without loading the overview profile: search `{lake}/prd/product-journeys/*.md` for swimlane rows whose `Feature` cell holds the slug or ref, and the rows of the journey table in `{lake}/prd/index.md` (including "waiting for FSDs" rows) whose `Features` cell lists it. Read only the matching files. Use them to:

- name the hand-offs to and from other features: who passes what to whom, and the status after;
- order the split so a spec that ends a hand-off is not built before the spec that starts it (set `depends_on_specs` to match), except in a one-spec-per-sub-feature split;
- fill each spec's `user_journeys` with the IDs of the journeys its items build or change;
- list a hand-off whose other side has no FSD under the split table as an open dependency, not as work for this feature.

Journeys are read-only. Never copy one into a spec: each spec whose items touch a journey lists the journey file as an adopted companion in `companions:`. With no matching journey, skip this silently.

**Input units.** Read the whole input and list what it asks for as numbered items `R-1`, `R-2`, …, each one line in the input's own words:

- Use the input's own structure first: headings, numbered or bulleted requirements, user stories.
- Otherwise cut at each separate thing a user can do, each separate actor or journey, and each separate rule set.
- Group items as the input groups them (a section, a feature, a story). A group plays the role a sub-feature plays for a lake feature.
- An input that holds several features (a whole PRD) is **not** split by feature first. Its items all go into one split table.
- `R-` numbers live only in the split table. They are not lake IDs and are never written to `covers` or `refs`.

### Update path

If `{lake}/prd/intake-changes.md` (`lake` from the resolver JSON) exists with entries for the feature, offer this before anything else. Find covering specs by scanning `{workflow.spec_output_path}` for `covers:` that match the entry's FR IDs.

| Change list entry | Spec status | Action |
|---|---|---|
| `updated` / `change-needed` | spec **not built** | Add memlog entries to the covering specs, re-derive them. Show the diff. |
| `change-needed` | spec **built** (`status: done`) | Do **not** reopen it. Propose a new small **change spec** for the delta, with the next `order` for the feature. |
| `added` | none | Propose an existing spec to take it, or a new spec with the next `order`. |
| `retired` / `removed-from-plan` | any | Remove the FR from `covers` and note it in the memlog. For a built line, ask the user. |
| `not-in-plan` | none | Informational: show it, change nothing. |

### Split flow

1. **Say the size out loud first.** Before the table, say in one or two lines how big the input is (items, groups, rough tokens) and how many specs it makes. When it makes many specs (more than `{workflow.split_signals.many_specs}`), say so plainly: it is a large input, here is why, and the user can merge rows or take only some specs now.
2. **Propose.** Show one table, then the lines under it.
   - **Lake feature with sub-features** (the page has F-nn.m sub-features and `--ref <F-nn.m>` maps FRs to them): **one spec per sub-feature**, nothing else. Do not group, merge or cut them, and do not apply the split criteria. `order` follows the sub-feature numbers (F-01.1 is 1); `depends_on_specs` stays empty. An FR on the page that is under no sub-feature goes under `Not covered yet` with the reason "not under a sub-feature"; the user can move it into a spec.
   - **Anything else** (a lake feature with no sub-features, or sub-features that cannot be found or mapped, and every non-lake input): group the units into epic-sized specs by the criteria below.

   Lake feature:

   ```text
   Split for F-01 <Feature> (N sub-features, M FRs)

   #  Spec (proposed slug)   Sub-features   FRs   Journeys   Depends on   Why this group
   1  spec-…                 F-01.1         …     UJ-2       —            sub-feature F-01.1

   Needs other features first: F-02, F-03 — not specced here.
   Hand-offs (UJ-2 Member books a room): spec 1 hands a Published room to F-03 (no FSD) — open dependency.
   Not covered yet: FR-9 (waits on Q-14).
   Open questions that touch a spec: Q-14 (spec 1).

   Confirm, or tell me what to change: merge, split, move an item, reorder, or take only some specs.
   ```

   Any other input: the same table with `Groups` and `Items` (`R-` numbers) in place of `Sub-features` and `FRs`, under the heading `Split for <what the input is> (N groups, M items)`. List every `R-` item with its one line under the table, so the user can see what each spec gets.
3. **Wait.** The user confirms or edits; re-show only the changed rows. Never write before confirmation. If the user asks for one spec, write one spec as today.
4. **Coverage rule.** Before writing, check the confirmed table: every FR (lake) or `R-` item (input) is in exactly one spec, or under `Not covered yet` with a reason. State the count in the table. If an item is left out or covered twice, write nothing and fix the split. Items the user chose to leave for later go under `Not covered yet` with that reason.
5. **Write** after confirmation: **every spec in the table**, one folder each, through the normal create path (`memlog.py init`, memlog entries, derive `SPEC.md`). Nothing else is written: there is no plan file. Use one subagent per spec when the platform has them, sequential otherwise. Keep each memlog separate.
   - Every spec: `order` and `depends_on_specs` in its frontmatter, and `user_journeys` when known (see Frontmatter conventions).
   - Lake feature: also `feature`, `refs`, `covers`; each covered FR becomes a `CAP-n` that "realizes FR-n". The page is an adopted companion, and so is each product journey the spec's items touch.
   - Any other input: each spec's memlog gets only that spec's items, and the original input is listed in `sources`. Set `feature` when a lake exists, as today.

No stories at split time. Story Breakdown stays a separate step per spec.

### Split criteria (in order)

Used only when the split is not one spec per sub-feature (see Split flow step 2). The unit is a sub-feature (lake) or an input group (anything else). Stop when the groups are reasonable.

1. **Unit boundaries.** Do not cut inside one unless it alone fires a size signal.
2. **Shared state or rules.** Units sharing a state machine (`ST-`, or the same statuses in the input) or rule set stay together.
3. **One journey or actor path.** Group along a journey (a lake product journey, or one in the input): a vertical slice that works end to end.
4. **Dependency order.** Use the dependency table and journey hand-offs (lake) and data dependencies in the input. Prerequisites outside the input are shown under the table, not specced here.
5. **Data ownership.** A spec owns creation of the entities its items need. Two specs never create the same entity.
6. **Risk and unknowns.** A group that depends on an open question or an external system gets its own spec, or is flagged.
7. **Size signals** from `{workflow.split_signals}`: decide whether to split at all, and cut a group that is too big. A spec's token estimate must fit the `feature` profile budget with room for the spec.

Epic-sized is a rough guide; small specs are fine. Do not split by technical layer, by file count, so small a spec cannot be tested alone, or inside a state machine.

## Context scan

Runs at the start of **every Operation**, after Scope and split and before distilling, so the spec is written knowing what already exists. It is read-only. It never changes a sibling spec or any code.

**1. Related specs (frontmatter first).** List the other spec folders under `{workflow.spec_output_path}` and read only their frontmatter: `feature`, `refs`, `covers`, `user_journeys`, `rules_touched`, `depends_on_specs`, plus each spec's title. A spec **overlaps** when it shares a feature, ref, journey or rule with this work, or its title or capability intents name an entity or actor this input names. Read the full `SPEC.md` of overlapping specs only, up to `{workflow.context_scan.sibling_read_cap}`; if more overlap, read the closest and list the rest by name. Never read all specs. Siblings are finalized but unbuilt: planned state, never live behaviour. Use them to:

- avoid duplicating or contradicting a capability (name each overlap, and which spec owns it);
- set `depends_on_specs` and respect the data-ownership rule against specs that already exist, not only those in the same split;
- log each overlap or conflict to the memlog (`--type note`), and surface an unresolved conflict to the user.

**2. Current state (only when something already exists).** When a context lake or an existing codebase is present, find what exists today for the entities, actors and journeys the input names. Use the lake feature page (planned lines are intent, never proof) and a targeted code search, through a subagent when the platform has them, sequentially otherwise. The question is: what exists today, what is reusable, and what will this change. Code is reference, not constraint: the spec defines the intended end state. Headless runs read the lake as above but search code only when the caller asks.

- Log findings to the memlog (`--type note`).
- When the findings are load-bearing and more than a few lines (a catalog of affected modules, roles, integrations, data, reports), write them to a spec-authored `current-state.md` companion and cite it from the kernel. Otherwise they go straight into **Impact on existing**. Nothing exists yet (no code or lake): skip this part silently.

**3. Update path.** On an update, scan only what the change touches. Do not re-read siblings or code the memlog already records unless the change moves scope.

## Memory and derivation

`.memlog.md` is canonical — an append-only, chronological record of every decision, constraint, capability (with its stable `CAP-N`), assumption, open question, and bit of user direction, one line each in the order it happened, never edited or reordered. `SPEC.md` and every spec-authored companion are **derived on each run** from the memlog (the decision-of-record) plus the sources it cites for raw content — never hand-patched.

Deriving the contract from a living log instead of editing the contract in place is what lets the steps around the spec (PRD, UX, architecture, epics) run in any order and feed the same spec without merge drift: the log only accumulates, the artifact is re-rendered. So the spec is updated *only* by re-deriving it here — snap-spec is its single writer; a hand-edit to `SPEC.md` from outside is unsupported and is overwritten on the next derive.

Writes go through the shared script — `{project-root}/_snap/scripts/memlog.py`, the same location as `resolve_customization.py` (atomic; never read it back except to resume):

- `uv run {project-root}/_snap/scripts/memlog.py init --workspace {spec-folder} --field topic="<what is being specced>"` — once, at create.
- `uv run {project-root}/_snap/scripts/memlog.py append --workspace {spec-folder} --type <decision|constraint|capability|assumption|question|direction|note|event> --text "<one-line gist, reason included>"` — as each lands.
- Terminal moments (a validation verdict, "spec finalized") are `--type event` entries; the memlog carries no status field.

## The Operation

Run **Scope and split** first (it skips updates and headless runs). Read the input and its ancillary linked materials. If there is no input, follow the no-input branch in **Workspace** (ask or block). If a prior `.memlog.md` exists at the target folder, read it — the operation becomes an update, and the memlog (not the rendered `SPEC.md`) is the authority on what was decided and on capability IDs. Preserve those IDs; new capabilities get the next unused `CAP-N`; never reuse retired IDs. Otherwise this is a create, and the first move is `memlog.py init`. Then run the **Context scan**, before distilling.

When the input is structured and pre-sorted (a PRD with an addendum, a GDD, a brief produced by an upstream Snap skill), trust the authored separation: lift kernel-fitting content into SPEC.md, lift overflow into appropriately-named companions. When the input is mixed (a brain dump, a transcript, an RFC, a customer email), do the sorting yourself: walk each claim, apply the three-lens load-bearing test (Spec Law rule 7), and route to the kernel field or a companion.

Distill the input into the five-field kernel using `{workflow.spec_template}` as the skeleton. When input is rich, extract directly — no elicitation. When input is sparse, choose: **express** (best-effort distill, every gap becomes an `open_questions[]` entry) or **guided** (walk the five fields with the user one at a time). Headless defaults to express and logs the choice. Interactive asks.

A recognized domain implication the input leaves unaddressed *is* such a gap — name it as an `open_questions[]` entry (healthcare input silent on PHI/HIPAA, payments silent on PCI, control systems silent on fail-safe) and move on. Flag it; never invent the answer or coach toward it. If these dominate, the input is too thin — suggest `snap-prd`.

**Epic lens.** After the kernel is distilled, run the checklist in `{workflow.epic_lens_instruction}` (default `assets/epic-lens.md`). It marks each epic-shaped item (business impact, success baseline and target, scope boundaries and reasons, business rules, impact on existing features, external dependencies, glossary) as found, inferred or missing, and turns every missing one into an Open Question. Interactive runs put the missing items to the user in one batched round before Self-Validate. Headless runs never probe. It flags gaps and never fills them.

Write lean from the first pass: every sentence must earn its place. Decoration costs tokens and dilutes downstream readers.

Log each decision, capability, constraint, and accepted change to `.memlog.md` as it is made — that running record is what the render reads. Because the log is append-only, a later entry supersedes an earlier one on the same point while the history stays intact. When two currently-live sources or companions disagree on the same field, or an either/or never got resolved, surface it to the user rather than silently choosing — the resolution is itself a new memlog entry.

If the input is genuinely too thin to distill (e.g. "an app for hikers" with no surrounding context), stop and suggest `snap-prd` (or sibling ceremony skill). This skill distills; it does not coach.

## Load-bearing

A claim is **load-bearing** if any consumer (downstream skill, implementing agent, verification pass) would change a decision without it.

## Companions

When load-bearing content does not fit the five-field kernel, it lives in a companion. The kernel cites it; the companion holds it. Companions are part of the contract; every consumer reads `companions:` in SPEC.md frontmatter to discover them. Companions follow the same lean discipline as SPEC.md (Spec Law rule 8).

**Spawn a companion when the content needs more than one kernel-shape line:** multi-item catalogs (per-entity matrices like archetypes, drinks, modes, routes), tables, diagrams (always), editorial voice rules, long-form reference material the kernel cites by name (glossary, current-state notes, project conventions). Single-line decision-benders stay in Constraints; intent+success pairs stay in Capabilities. If a kernel field is starting to bullet into sub-bullets, the content has outgrown the kernel and wants a companion.

Companions are either:

- **Spec-authored** companions are written by snap-spec and live as **siblings of SPEC.md** (e.g., `glossary.md`, `patron-archetypes.md`). snap-spec owns them and may edit them on update operations.
- **Adopted** companions are load-bearing artifacts written by an upstream skill that downstream still needs to read. snap-spec references them into `companions:` by relative path but does NOT edit them (e.g., a `DESIGN.md` or `EXPERIENCE.md` from a UX run, an integration partner's API spec). The originating skill owns them.

Two rules govern companions:

1. **Name spec-authored companions for the content type they hold.** `glossary.md`, `<entity-class>.md` (e.g. `patron-archetypes.md`, `medication-routes.md`, `flight-modes.md`), `stack.md`, `conventions.md`, `architecture-diagrams.md`, `state-machines.md`, `failure-modes.md`, `compliance-references.md`, `business-rules.md` (numbered `SBR-nn` rules a story must follow that do not bend design; design-bending ones stay in Constraints. `SBR-` is spec-local and never shares a namespace with lake `BR-` IDs), `current-state.md` (what exists today, from the Context scan). The principle: "a reader should know what is inside before opening it." Adopted companions keep whatever name their originating skill gave them.
2. **Diagrams always land in a companion**, regardless of size. SPEC.md kernel holds prose only. Mermaid blocks, ASCII diagrams, and image references all live in a companion (e.g. `architecture-diagrams.md`), with sibling image files referenced from there.

Pre-existing project-wide docs (e.g. `project-context.md`) that downstream needs are listed as **adopted companions**, never duplicated into SPEC.md or a spec-authored companion.

`stories.yaml` and `stories-functional.md`, when produced, are spec-authored but deliberately **not** companions — see Story Breakdown below.

## Spec Law

Every spec must satisfy these eight rules. The operation aims for them; the self-validate sweep enforces them.

1. **Each capability has both `intent` and `success`.** Missing either = not a capability.
2. **Intents describe WHAT, not HOW.** Implementation prescription belongs in a companion (stack, conventions).
3. **Constraints actually bend design decisions.** A "constraint" that rules nothing out is decoration.
4. **Non-goals are explicit.** At least one. Absence means downstream skills fill the vacuum.
5. **Success signal is concrete enough to test or demonstrate against.** "Users love it" doesn't qualify.
6. **Capability IDs are stable and unique.** Never reused, never renumbered.
7. **Preservation.** Every load-bearing source claim lands in SPEC.md or a companion. Wrapper ceremony does not.
8. **Lean prose.** Every sentence carries load-bearing content. Cut decoration, hedges, backstory, throat-clearing. Applies to SPEC.md, companions, and `.memlog.md`.

## Self-Validate

After every create or update, sweep the resulting artifact in **two passes** before presenting.

**Pass 1 — Coherence.** Judge the spec against Spec Law rules 1–6 and 8. For anything that fails or feels weak, attempt to fix it without inventing content the input did not support. Calls made without direct confirmation become `assumptions[]`; gaps that could not be filled become `open_questions[]`.

**Pass 2 — Preservation.** Walk the source claim by claim. Confirm each load-bearing claim landed in SPEC.md or a companion. Wrapper-ceremony drops are logged under "Wrapper-only content" so the drop is on the record, not silent.

**Epic coverage.** Also state, in one line, how the spec stands against the epic-lens checklist: counts of found, inferred and missing items, and which missing ones are Open Questions. It reports; it does not block.

Record the verdict for each pass to `.memlog.md` (`append --type event`). In interactive mode, review it with the user. In headless mode, `.memlog.md` is one of the files returned, so the caller (or its downstream LLM) reads the verdict there.

## Spec with no change signal

When the user points the skill at an existing spec folder (or its SPEC.md) with no change signal, offer to review assumptions or open questions, or determine what they want to do.

## Epic View (optional, interactive-only)

Runs after Self-Validate and **before** Story Breakdown. Requires `SPEC.md` on disk. Headless runs never do this, even when the invocation text asks for it. Offer it at most once per run; a decline ends the offer for this run, not forever. Also run it on direct request ("make an epic view").

The epic view is the spec restated in the product owner's epic template, so they get their own format without changing SPEC.md. It is **derived** from `.memlog.md` and `SPEC.md` using `{workflow.epic_view_template}` (default `assets/epic-view-template.md`) and written to `{workflow.epic_view_filename}` (default `epic.md`), a sibling of `SPEC.md`.

1. **Render.** Fill each section from the memlog and SPEC.md. Omit a section with no content. Section 02's "Business need / problems today" states the problem only, in problem wording, with no solution in it; the solution belongs in section 03. Do not invent: no owner, increment, sprint, status, version or story list is written; those belong to the PM's tracking tool.
2. **Walk it with the user** and wait for changes. For each change:
   - a new fact or decision: append it to the memlog first, then re-derive `epic.md`, and `SPEC.md` too when the fact belongs there;
   - a wording or layout change for the epic view only: re-derive `epic.md` alone.
   Never hand-edit `epic.md`. Repeat until the user is satisfied.
3. **List it as a companion.** Once `epic.md` is written, append `--type note --text "Companion: epic.md (epic view, derived)"` to the memlog and re-derive `SPEC.md` so `companions:` lists it. Every consumer then reads it with the rest of the contract. It is derived from the memlog, `SPEC.md` and the other companions, never from itself, and it must not add a claim they do not hold: a new fact goes to the memlog first (step 2). If the user declines the epic view, nothing is listed.

**On a later run.** When `epic.md` already exists in the spec folder, every create-or-update run re-derives it as its last derive step, after `SPEC.md` and the other companions, so it never goes stale against the contract. No offer is needed. Say in one line that it was refreshed. Do not create it when it is absent; the offer above is the only way it comes into being. Headless runs refresh it too, since this is a derive and involves no conversation.

## Story Breakdown (optional, interactive-only)

Requires `SPEC.md` on disk — run the normal Operation first if it doesn't exist yet. Headless runs never do this, even when the invocation text asks for it: if mode detection (On Activation, step 4) resolved headless, skip this section entirely and proceed with the normal headless response. In interactive mode, offer it at most once per run when the input reads as multiple independently shippable slices; a decline ends the offer for this run, not forever. Also run it on direct request ("break this into stories") whenever `SPEC.md` exists. When a spec update runs and `stories.yaml` exists, check the story descriptions and functional shape (in `stories-functional.md`) against the updated spec; if any no longer matches, say so and offer to re-run Story Breakdown. The update itself never rewrites either file.

Either way, this is a conversation, not a silent render — but the analysis behind it runs in a **story-analyst subagent**, so the spec run's context does not crowd out the story work. The main agent owns the conversation, the dispatch fields, the memlog and the rendering; the subagent owns slicing and drafting.

**1. Analyse (subagent).** Launch one subagent with the text of `{workflow.story_analyst_instruction}` (default `assets/story-analyst.md`), the spec folder path, and a draft path inside the spec folder (`.stories-draft.md`). Do not load that file's content into this run's context beyond what the launch needs. Pass the Context scan's list of overlapping sibling specs as an optional hint in the launch prompt; the subagent still reads siblings and code itself as its brief says, and the hint only saves it the search. `current-state.md`, when it exists, is a companion and is read like any other. The brief makes the subagent read `SPEC.md`, every companion, the memlog, sibling specs (finalized but unbuilt, never assumed live) and, when the product already exists, the existing code and lake. It applies the full **INVEST** criteria and the team's story principles (vertical full-stack slices rather than layer splits, one sprint per story, about 3–5 acceptance criteria covering positive, negative, permission, validation, error and boundary behaviour, the 9-section template), runs the scenario inventory, and returns the draft, a coverage matrix and a **Needs your input** list. If the platform has no subagents, run the brief's method yourself, sequentially, with the same outputs. Where the platform has subagents, also launch a second, fresh reviewer subagent that gets only the draft path, `SPEC.md` and its companions (not the first subagent's reasoning) and is asked to find missing scenarios, INVEST violations and overlaps. Fold its findings into the draft before step 2.

**2. Walk it with the user.** Present the story map (one line per story, the `CAP-N` ids, dependencies) and the coverage matrix, then put the **Needs your input** questions to the user, each with the subagent's recommended answer. A `[proposed]` scenario is never written into a story as fact until the user confirms it, and an unanswered one becomes an Open Question or Assumption. Send the answers back to the same subagent (by the name or id its launch returned) to revise the draft, and repeat until the user is satisfied. Never write before the user confirms the slicing.

**3. Capture, with the user, neither defaulted silently:**

1. **Dispatch fields** — `spec_checkpoint`, `done_checkpoint`, and any `invoke_dev_with` note. Capturing that human judgment is what the fields are for.
2. **Functional shape** — the confirmed stories in the template's 9 sections (User Story, Context, Acceptance Criteria, Validations, Edge Cases, Out of Scope, Assumptions, References & Dependencies, Open Questions), populated per `assets/stories-schema.md`. The spec's own `assumptions[]` and `open_questions[]` go to the stories they apply to. Do not fabricate an assumption or edge case that has no basis in the spec.

Then delete the draft file. If the conversation surfaces load-bearing detail beyond dispatch notes and this functional shape (a new constraint, a design decision that should live in the spec itself), route it into SPEC.md or a companion — `invoke_dev_with` carries dispatch notes only, and the functional-shape fields describe testable behavior and known unknowns for this story only (Spec Law rule 7 still applies).

The output is two files, always produced and updated together, both siblings of `SPEC.md` inside the spec folder, discovered by fixed name — same convention as `SPEC.md` and `.memlog.md`:

- `stories.yaml` — dispatch fields (id, title, description, checkpoints, invoke_dev_with).
- `stories-functional.md` — functional shape (the 9-section story template), rendered from `{workflow.functional_stories_template}`.

They map 1-1 by `id`, same order — every `stories.yaml` entry has exactly one matching entry in `stories-functional.md` and vice versa. Never list either in `companions:` and never point a frontmatter key at them: companions carry the what-to-build contract every consumer reads; these two are input for whichever tool dispatches the stories.

Field definitions, validity rules, the 1-1 mapping rule, and worked examples for both files live in `assets/stories-schema.md`. Before writing or re-writing either file, check every entry against those rules — including that every `stories-functional.md` entry has an AC block and its required sections (User Story, Out of Scope, References & Dependencies), that every capability is covered by a story, that each story passes the story-analyst quality check, and that every id lines up across both files; fix violations rather than presenting files that fail them. Record the check's verdict to `.memlog.md` (`append --type event`), the same discipline as Self-Validate.

Derive both files from `.memlog.md` exactly like any other spec-authored artifact: log each proposed story's dispatch fields and functional shape (`--type decision`) as the user agrees to them, then render both files from the same log entries. On a later run against the same spec folder, re-derive both the same way, handling ids per the schema's update semantics — a story's id moves in lockstep across both files.

A `**Jira:** [KEY](url)` line directly under a story's heading in `stories-functional.md` is written by `snap-jira-story-sync` after it creates that story in Jira; it is not part of the functional shape and not yours. When you re-derive `stories-functional.md`, carry each story's existing `**Jira:**` line over by id, as it is, right under the heading. Never write, change or invent one; it goes away only with its story.

## Output

**Interactive** — share the spec folder path conversationally. Name the capability count, the companions produced, and the verdict in one or two sentences. Name the story count too if `stories.yaml`/`stories-functional.md` were written this run, and say `epic.md` was written if it was. If `assumptions[]` or `open_questions[]` are non-empty, list them (short — one line each) and invite the user to walk through them. Make clear that addressing them can update the source input (if it was a file), the spec, or both — whichever combination the user prefers. Do not dump JSON or present a wall of output.

**Headless** — return JSON per `assets/headless-schemas.md`.

Run `{workflow.on_complete}` if set.

## After Spec is Output

Any update to the spec — resolved assumptions, answered open questions, other changes — is appended to `.memlog.md` as it happens. When a change overrides something that came from a source input, offer to update that source too, so upstream and the spec don't silently diverge.

## Frontmatter conventions

- `companions:` array of `.md` files downstream MUST read alongside SPEC.md to have the full contract. Paths may point inside the spec folder (spec-authored companions like `glossary.md`) or outside it (adopted companions like `../planning-artifacts/ux-designs/ux-foo-bar-2026-05-23/DESIGN.md`). The split between spec-authored and adopted is implicit by path; downstream treats both the same.
- `sources:` array of paths to files that were **fully absorbed** into the SPEC, with no remaining downstream value (e.g., a PRD whose every load-bearing claim is now in the kernel). Listed for audit and for snap-spec to re-read on update. Downstream does NOT read these. Files that downstream still needs to read belong in `companions:`, not here.
- `feature:` the context-lake feature slug this spec changes. Required whenever a context lake exists (`resolve_artifacts.py` returned a lake); omit it when there is none. Downstream skills use it to load the same feature page and to write the build back to it.
- `epic:` the Jira epic key the spec's stories go under (e.g. `TRAVEL-12`), taken from the latest `Jira epic:` memlog entry. Omit the key when that entry says none or there is none. Never invent a key, and never put it in the spec body or a companion. `snap-jira-story-sync` reads it as the default epic.
- `refs:` array of PM sub-feature refs the spec covers (e.g. `[F-01.4, F-01.5]`). Optional; greenfield only.
- `covers:` array of FR IDs the spec covers, taken from the resolver. Optional; greenfield only. With `refs`, it links the FSD to the spec and lets intake update mode find affected specs.
- `order:` build position among the specs split from the same input; `depends_on_specs:` spec slugs to build first. Both are set only on split specs.
- `user_journeys:` array of journey IDs (e.g. `[UJ-2]`) that this spec builds or changes. Take them only from a source that states them: a lake product journey whose swimlane names the spec's feature or sub-features (its `UJ-n` title or the `prd/index.md` journey table), or IDs written in the input. Never invent an ID or number a journey yourself. Omit the key when none is known.
- `rules_touched:` array of lake rule IDs (`BR-`, `VAL-`, `ST-`) the spec bends or changes. Every Constraint that bends one cites its ID. Empty when none.
- **Do not list** `stories.yaml`, `stories-functional.md`, the memlog, README files, organizational artifacts, or any operational record of how upstream skills produced their artifacts. Those are not source content; they are process metadata that downstream consumers don't need.
