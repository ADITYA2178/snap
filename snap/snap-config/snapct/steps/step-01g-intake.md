# Step 01g — Intake: Planning Documents to Context Lake (greenfield, merge, update)

## Goal

Turn a Product Brief, FSDs and supporting text into the same lake shape a brownfield build
writes: `prd/`, one feature page per feature, and the companion documents. This step replaces
`step-01-prd.md` when `use_case` is `greenfield`. Nothing is built yet, so every line it writes
is **planned**, not verified against code.

The same step also takes planning documents into a lake that **already exists**: a project made from
the starter kit, or any brownfield team that starts writing FSDs for new work. That is **merge mode**
(below). It does not build a lake; it merges a plan into one that describes code. Nothing in it is
specific to the starter kit.

The spec is `docs/greenfield-intake-spec.md` (Part S is merge mode). This file is the procedure.

> **Planned, not built.** A planned line says what the planners want. It is never proof of what
> the system does. Every line this step writes says so in its `verified` field.

---

## Critical constraints

1. **Read documents, never code.** The planning folder is read-only for every tool. Never edit a planning document.
2. **Never write a feature page before a person has confirmed the feature map** (intake-1e).
3. **Two person checkpoints halt the run:** the classification checkpoint (intake-0) and the feature map checkpoint (intake-1e). Merge mode and update mode on built lines add a third: the decision checkpoint (intake-2f).
4. **Never settle a conflict silently.** The precedence rank picks the working value. Each conflict becomes a `Q-` line (Conflicts, below).
5. **Never fetch an external link.** Keep it as written and record it (External links, below).
6. **Never copy a person's name, and never record a person or a role as an owner or assignee.** Write `needs-confirmation` where one would go (Names and PII, below).
7. **Take every new ID from `python3 snapct/tools/ids.py allocate <PREFIX> --count N`,** one batch per prefix. The planner's own IDs (`F-01`, `F-01.4`, `MQ-12`) are references, not lake IDs. Never mint or reuse them as lake IDs.
8. **Deterministic work is a script.** Hashing, diffing, ID allocation and checks never go in a prompt. The scripts are listed in Tools.
9. **Never write confidential data into a lake page.** Log it in `{output_root}/pii-log.md`.
10. **Every concept file carries valid frontmatter,** as in `step-01-prd.md`. A feature page also carries `ref`, `release` and `origin: snapct-intake`.

---

## Tools

| Script | Use |
|---|---|
| `python3 snapct/tools/planning_scan.py <planning_root> > .scratch/intake/scan.json` | JSON: every file with `file_hash`, sections with `section_hash`, planner IDs found in headings, external links, stated version and date. Non-Markdown files report `sections: not-available`. Read-only. |
| `python3 snapct/tools/source_register.py read\|write --scan <scan.json> --input <intake.json>\|diff <doc>\|diff --all --root <planning_root>\|bump\|ids-for <ref>\|ref-for <IDs>\|covering-specs <IDs> --specs <dir>` (every subcommand takes `--lake <lake>`) | The source register, `prd/sources.md`. It is the only way to read or write that file. |
| `python3 snapct/tools/ids.py allocate\|verify\|release` | Lake IDs. |
| `python3 snapct/tools/check_lake.py --budgets --coverage --deps` | Budgets, per-feature line counts, dependency checks. |
| `python3 snapct/tools/lake_yaml.py write` | `lake.yaml`. |
| `python3 snapct/tools/lake_yaml.py baseline [--repo NAME=PATH]` | Merge mode: are the lake's `source_commits` in this repo? Exit 0 yes, 1 no, 2 none recorded. |
| `python3 snapct/tools/source_register.py changes --lake <lake> [--run run.json] [--specs <dir>]` | Writes `prd/intake-changes.md` from this run's decisions plus every line or page that has `plan:`. |
| `python3 snapct/tools/resolve.py --output-dir <lake> --decisions decisions.json` | Applies the decision checkpoint's answers: stamps the person, writes `plan:`. Prints the change-list entries the answers produce. |
| `python3 snapct/tools/resolve.py` | Open questions. Used by step-07, not here. |

---

## Inputs

Before starting, confirm:

- [ ] `config.yaml` has `use_case: greenfield`.
- [ ] `preferences.planning_root` is set and the folder exists. If it is not set, ask in intake-0. An unattended run does not guess it: stop with the question and the exact command to resume, and write `[NEEDS HUMAN INPUT]` to `state-manifest.md` first.
- [ ] The templates in `snapct/templates/`: `prd-index`, `user-role`, `product-journey`, `feature`, `product-rules`, `nfr-set`, `system-constraint-set`, `integration-point-set`, `assumptions-log`, `pii-log`, `source-register`.

**Precedence.** The order that picks the working value in a conflict is `preferences.intake_precedence`. Its default is `fsd > fsd-overview > brief > supporting > note`. Use the configured value, and write it into the classification table.

**Mode.** Intake picks its mode from the lake. It never asks which.

| Intake finds | Mode |
|---|---|
| No lake (no `features/` pages) | Greenfield: run the flow below |
| A lake with `prd/sources.md` | **Update mode**, at the end of this file |
| A lake with feature pages and **no** `prd/sources.md` | **Merge mode**, below. It runs once per lake: it writes `prd/sources.md`, so every later FSD change is update mode |

`use_case` stays `brownfield` in merge mode. Step 00 asks nothing new: intake-0 asks for the planning folder as it does for greenfield.

---

## Task flow

| Task | What | Gate |
|---|---|---|
| `intake-0` | `planning_scan.py`; classify; **classification checkpoint** | person |
| `intake-1a` | Shared docs agent: personas, roles, glossary | |
| `intake-1b` | Shared docs agent: product rules, constraints, integrations, NFR, assumptions | |
| `intake-1c` | Feature inventory agent: feature map, "Depends on / Used by", release plan | |
| `intake-1e` | **Feature map checkpoint** | person |
| `intake-2-cov` | Coverage checklists A to D | mandatory gate before `intake-2c` |
| `intake-2c` | One feature page agent per FSD, in parallel | `intake-2-cov` |
| `intake-2f` | **Decision checkpoint** (merge mode; update mode when built lines are affected). Skipped for greenfield | person |
| `intake-2d` | Product journey agent | every page exists |
| `intake-2e` | Dependency table and `prd/sources.md` | `intake-2f` |
| `intake-3` | Review: gap analysis, conflicts report, consistency check | |
| `intake-4` | Finalize: promotion, lake index, `lake.yaml`, open questions | person |

Wave 1 is `intake-1a`, `1b` and `1c`, dispatched in parallel. Wave 2 is `intake-2c`, one agent per FSD. Wave 3 is `intake-2d`. Log every task to `state.yaml` and the run log as every other step does, with the `metrics:` block.

Agent files, all under `snapct/steps/agents/`:

| Agent | Task | Model | Agent file |
|---|---|---|---|
| Shared docs agent | `intake-1a`, `intake-1b` | `scan` | `snapct/steps/agents/intake-sa-shared.md` |
| Feature inventory agent | `intake-1c` | `scan` | `snapct/steps/agents/intake-sa-features.md` |
| Feature page agent (one per FSD) | `intake-2c` | `main` | `snapct/steps/agents/intake-sa-feature.md` |
| Product journey agent | `intake-2d` | `main` | `snapct/steps/agents/intake-sa-journeys.md` |
| Shared merge agent (merge mode) | `intake-1a`, `intake-1b` | `scan` | `snapct/steps/agents/intake-sa-merge-shared.md` |
| Feature merge agent (merge mode, one per paired feature) | `intake-2c` | `main` | `snapct/steps/agents/intake-sa-merge-feature.md` |

Assemble each dispatch prompt as `SNAPCT.md` → Sub-agent dispatch model → Dispatch prompt assembly says: `_shared-preamble.md` verbatim, then the agent file verbatim, then the volatile tail. The agents read documents and write to `{output_root}/.scratch/intake/{scope}/{agent}.<ext>`. They return a summary in the shape their file gives. Where the preamble speaks of code, `file:line` and a commit, the intake agent file overrides it: the evidence is the planning reference, and the commit is `planned by snapct-intake`.

The volatile tail of every intake dispatch carries: the classification table, the `planning_root`, the `plan_revision`, and the file list for that agent. It does not carry a repo map. There is no reading list built from code.

---

### intake-0: Scan, classify, checkpoint

1. If `preferences.planning_root` is unset, ask:

   ```
   Output to user:
   "Where are your planning documents? Give me a folder path, or point me to the folder.
    If you have no folder yet, say so. I will create one where you choose and save pasted text into it.
    (default: stop and wait — an unattended run never guesses this)"
   ```

   Check that the folder exists and has files, and show what was found. Save the answer to `config.yaml` as `preferences.planning_root`. On a later run, say what the saved value is and ask whether it is the same folder (default: yes).
2. Raw text the user pastes into chat is saved first as `<planning_root>/notes/<date>-<slug>.md` with type `note`, so it is in git and is hashed.
3. Run `python3 snapct/tools/planning_scan.py <planning_root>`. Any format is accepted. For a `.pdf`, `.docx`, `.html` or image, the script gives `file_hash` and `sections: not-available`. Do not stop and do not ask for a conversion: read the file as it is when an agent needs it.
4. Propose, for each file: `doc_id`, `type` (`brief`, `fsd-overview`, `fsd`, `supporting`, `note`), the version and date as the document states them, and `rank` from the precedence order. Show external links and the count of planner IDs found.
5. **Checkpoint.**

   ```
   Output to user:
   "Here is how I read your planning folder. Nothing is written to the lake yet.

    | Doc | File | Type | Version | Rank |
    |-----|------|------|---------|------|
    | [doc_id] | [file] | [type] | [version] | [rank] |

    Precedence when documents disagree: [order from preferences.intake_precedence].
    External links found: [N]. They are kept as written and not read.
    Files I cannot split into sections: [list, or none]. Update runs will re-read them whole.

    Confirm this table, or tell me what to change: a type, a rank, a file to leave out.
    (default: confirm as proposed — used only in an unattended run)"
   ```

   **Stop and wait.** In an unattended run, take the proposal and log `[NEEDS CONFIRMATION] classification — assumed the proposed table, unattended run` to `state-manifest.md` § User decisions log.
6. On confirmation, write the register: `source_register.py write --lake <lake> --scan .scratch/intake/scan.json --input .scratch/intake/intake.json` with the document rows, the sections, the external links and `plan_revision: 1`. Mark `intake-0` done (`verified_by_user: true`).

---

### intake-1a, 1b, 1c: Wave 1

Dispatch the three agents in parallel. They read the brief, the FSD overview and any supporting documents. They do not read the individual FSDs, except `intake-1c`, which reads each FSD's "Depends on / Used by" block.

| Task | Returns | Written by the orchestrator |
|---|---|---|
| `intake-1a` | personas, actor roles, glossary terms | `prd/personas/*.md`, `prd/glossary.md` |
| `intake-1b` | product rules, constraints, integrations, NFR rows by feature, assumptions | `prd/constraints.md`, `prd/integrations.md`, `prd/nfr.md`, `prd/assumptions-log.md` |
| `intake-1c` | feature inventory: every feature in the brief's feature map, its FSD state, release, `Depends on` and `Used by` | nothing yet; feeds intake-1e |

Rules for what the orchestrator writes:

- **Personas** use `snapct/templates/user-role.template.md`. Product personas and the actor roles an FSD defines stay. A name of a real person does not (Names and PII).
- **`prd/product-rules.md`** is written at the feature map checkpoint, not here.
- **`prd/nfr.md`** uses `snapct/templates/nfr-set.template.md`. A feature's own NFR table goes here, grouped under one heading per feature, so a reader of the overview profile sees it. An NFR category the documents do not answer uses the `⚠ NEEDS HUMAN INPUT` callout from `step-01-prd.md`, **without** the `Assign to:` line.
- **`prd/constraints.md`, `prd/integrations.md`, `prd/assumptions-log.md`** use their templates. The `source` of a row is the planning reference, not `file:line`. The notification channel an FSD names goes in `prd/integrations.md`.
- Take every `NFR-` ID from `ids.py allocate NFR`. Write the page straight after allocating.
- Write one concept file at a time, to disk, before the next.

After the pages are written, present a short summary with the count of `Q-` lines and `[NEEDS CONFIRMATION]` markers. Do not pause for them. The checkpoints below are the pauses.

---

### intake-1e: Feature map checkpoint (halts until a person confirms)

The unit is the planner's **feature (F-nn)**. One feature is one page. A sub-feature (F-nn.m) is a section group inside that page, never a page of its own.

1. Propose the map from the brief's feature map and the FSD files. For each feature: name, slug (lower-case, hyphenated), `ref`, release, FSD state (`has-fsd` or `no-fsd`), and the sub-features its FSD lists.
2. Check before showing it. All three counts must be zero:
   - sub-features (F-nn.m) in any FSD that belong to no page, or to more than one page;
   - brief features that are neither a page nor a row marked `no-fsd`;
   - features with `no-fsd` that were given a page.

   A feature the brief lists and no FSD covers gets **no page**. It gets a row in the dependency table only.
3. Route what wave 1 found. A rule that every feature obeys is a product-rule candidate. A rule that matches no feature is **unrouted**: show it.
4. Cost warning. Count the FSDs, and give the number of wave 2 agents. Read the dispatch counts and token totals that `intake-1a` to `intake-1c` recorded (`state.yaml` `metrics:` or `python3 snapct/tools/run_log.py read --json`). Multiply the average per dispatch by the number of wave 2 agents plus one for the journey agent. This is a warning only. It never blocks.
5. **Checkpoint.**

   ```
   Output to user:
   "Here is the feature map I propose. Nothing is written until you confirm it.

    | Feature | Ref | Slug | Release | FSD | Sub-features |
    |---------|-----|------|---------|-----|--------------|
    | [Feature name] | F-[nn] | [slug] | [release] | [has-fsd / no-fsd] | [F-nn.1 … F-nn.m] |

    Check: [N] sub-features — [N] on exactly one page, 0 on none, 0 on two.
    Brief features with no FSD: [list]. They get a table row and no page.
    Rules every feature seems to obey (they go to prd/product-rules.md): [list, or none]
    Rules I could not place: [list, or none]
    Conflicts between documents so far: [N] (each becomes a Q- line).
    Cost: wave 2 will run about [M] agents ([N] FSDs + 1 journey agent). From the run log, about [X] tokens each, [T] in total. This is a warning, not a limit.

    Confirm this map, or tell me what to change: merge, split, rename, or move a sub-feature.
    (default: confirm the map as proposed — used only in an unattended run)"
   ```

   **Stop and wait.** In an unattended run, take the default, log `[NEEDS CONFIRMATION] feature map — assumed the proposed map, unattended run` to `state-manifest.md`, and continue. The pages stay `status: proposed`.
6. Apply edits, re-run the check, show the changed rows again. Repeat until confirmed.
7. On confirmation:
   - write the map into `prd/index.md` §4 and write `Feature map confirmed on [date]`. Do not name the person;
   - write `prd/product-rules.md` from the candidates, using `snapct/templates/product-rules.template.md`, with `ids.py allocate BR`. Do this **before** wave 2: the page agents cite these IDs in `Rules:`;
   - mark `intake-1e` done (`verified_by_user: true`).

---

### intake-2-cov: Coverage checklists (mandatory gate)

Writing requirements from memory misses things. Build the checklists from the documents, then check them off against the pages after wave 2.

| Checklist | Rule |
|---|---|
| A | Every sub-feature (F-nn.m) is realised by at least one FR. |
| B | Every row of an FSD's "Actors and permissions" table is realised by at least one FR. |
| C | Every brief journey maps to a product journey or a feature journey. A product journey may be a "waiting for FSDs" row in `prd/index.md` §5 (intake-2d). Releases play no part: the brief may have none. |
| D | Every acceptance expectation in an FSD is covered by an FR consequence. |

Leave the FR column empty now. Fill it after wave 2 from what the page agents return. Each page agent receives the rows of A, B and D that belong to its feature. The journey agent receives C.

An unchecked row is a gap. Have the page agent write the FR, or add a stub FR tagged `[MISSING FR — needs human review]` when the document does not give enough to write one.

```
Output to user:
"Coverage checklists built:
  - A: [N] sub-features across [F] features
  - B: [M] actor-permission rows
  - C: [J] brief journeys
  - D: [K] acceptance expectations
 Dispatching [F] feature page agents now, in parallel."
```

---

### intake-2c: Wave 2 — one feature page agent per FSD

Dispatch one agent per page in the confirmed map, all in parallel, each with `snapct/steps/agents/intake-sa-feature.md`. A feature with `no-fsd` gets no agent.

The volatile tail carries, for one feature only: its row from the map, its FSD path and `plan:` prefix, the product rules (ID and sentence), the personas, the glossary terms, its checklist rows, the conflicts already known, and the `plan_revision`.

Each agent writes `{output_root}/features/{slug}.md` with `ref`, `release` and `origin: snapct-intake` in the frontmatter, and `owner: needs-confirmation`.

Every line in sections 4 to 10 carries the four fields:

```
- BR-112 Refunds are allowed within 30 days of delivery
  feature: refunds
  source: plan:fsd/F-01-refunds.md#F-01.4
  verified: planned by snapct-intake
  confirmed: needs-confirmation
```

`source` is `plan:<file relative to planning_root>#<ref>`. `<ref>` is the sub-feature (`F-01.4`), the question (`MQ-12`), or a heading slug when the document has no planner ID. No machine path enters the lake.

**After wave 2, pull the pages together.**

1. **Product-rule candidates.** Merge every agent's `product_rule_candidates`. Drop a candidate that repeats a line in `prd/product-rules.md`. Append the rest with `ids.py allocate BR`, then add the ID to the `Rules:` line of every FR that depends on it.
2. **Repeated rules.** Read every `repeated_rules_merged`. Each merge lists both source refs. Keep `confirmed: needs-confirmation`. Show the list in the review (intake-3).
3. **IDs.** Run `python3 snapct/tools/ids.py release`, then `python3 snapct/tools/ids.py verify`. A duplicate is a defect in an agent's return.
4. **Register.** Collect each agent's ID-to-ref list from its scratch file. Write it with `source_register.py write --lake <lake> --scan .scratch/intake/scan.json --input .scratch/intake/intake.json` (the `id_map` key holds the list).
5. **Coverage.** Check off A, B and D against the pages. An unchecked row goes to the review.

---

### intake-2d: Wave 3 — product journeys

Dispatch `snapct/steps/agents/intake-sa-journeys.md` only after every page exists. It writes `prd/product-journeys/{slug}.md` (`scope: product`) from the brief's journeys that cross features and the FSDs' cross-feature journeys, and fills the journey table in `prd/index.md` §5. It cites rule IDs from the pages. Check off Checklist C.

**When a journey gets a page.** Only when at least two of its steps belong to features with an FSD (`has-fsd` in the dependency table). A journey with fewer is a row in the `prd/index.md` §5 table: its Detail cell reads `waiting for FSDs: F-05, F-06` and links to nothing. The row still maps the brief journey for Checklist C. Without this rule, a journey that mostly runs through features with no FSD becomes a page that only repeats the brief.

Announce first:

```
Output to user:
"[F] feature pages written. Dispatching the journey agent.
 Inputs: [F] features, [P] personas, [J] brief journeys.
 Output goes to prd/product-journeys/*.md and the journey table in prd/index.md."
```

---

### intake-2e: Dependency table and source register

1. Write **Feature dependencies** into `prd/index.md`, from `intake-1c`'s inventory, as `snapct/templates/prd-index.template.md` shows. Every brief feature is a row. A feature with no FSD has FSD `no-fsd` and no page.
2. Complete `prd/sources.md` through `source_register.py write`: documents, sections, the ID-to-ref map for every ID minted, external links with `status: not-ingested`, and the feature map status. `source_register.py bump` runs once per intake run, not here: `plan_revision` is already 1 from intake-0.
3. Run `python3 snapct/tools/check_lake.py --deps`. Keep its warnings for the review.

---

### intake-3: Review

Two parts, as in `step-01-prd.md` Step 3.

**Part A: gap analysis.** Write `## Gap analysis` into `prd/index.md`. Include Checklist A, B, C and D with each row marked covered, partial or gap. For each gap, add a `[MISSING FR — needs human review]` stub to the owning page, or write why it is intended.

**Part B: consistency.**

1. Every rule has one owner. The same sentence on two pages, or on a page and in `prd/product-rules.md`, is a defect.
2. Every `BR-` and `VAL-` is named by an FR. Every FR names its rules in `Rules:`.
3. Every persona appears on a page or in a journey.
4. Every `[ASSUMED]` item has a row in `prd/assumptions-log.md`.
5. No person name appears in any page (Names and PII).

**Conflicts report.** List every conflict with both sources and the chosen value, and the count of `Q-` lines written.

---

### intake-4: Finalize

1. **Promote over-budget pages.** Run `python3 snapct/tools/check_lake.py --budgets`. For every page it reports over the feature budget, promote it to `features/{slug}/index.md` plus `journeys/*.md`, `rules.md`, `states.md` and `edge-cases.md`, exactly as `snapct/templates/feature.template.md` says. The budget is 10,000 tokens. A large FSD often passes it. Run `--budgets` again. It must report no critical finding.
2. **Run the checks.** `python3 snapct/tools/check_lake.py --budgets --coverage --deps`, and `python3 snapct/tools/ids.py verify`. Fix every critical finding.
3. **Write the lake index.** `.cache/lake-index.yaml`, as `SNAPCT.md` → Lake index says. A feature with no FSD is not in `features:`. `prd/sources.md` and `prd/intake-changes.md` are companion documents and are not indexed.
4. **Write `lake.yaml`.** `python3 snapct/tools/lake_yaml.py write`. It carries `use_case: greenfield`, `plan_revision` and `planning.root`. It is valid with no commits.
5. **Present the open questions and stop.**

   ```
   Output to user:
   "Intake is done. [F] feature pages, [P] personas, [J] product journeys.
    check_lake: [N] critical, [W] warnings. Planned lines: [L].
    Open questions: [Q] Q- lines, of which [C] are conflicts between documents and [U] are inline unknowns.
    Dependency warnings: [D].
    Run 'resolve' to answer them. Nothing in the lake is confirmed until a person answers.
    Run the resolve step now? (default: no — answer later with 'resolve')"
   ```
6. Mark `intake-4` done. Do not set `status` by hand. `lake_yaml.py write` (step 4 above) runs `page_status.py apply`, which sets `proposed` on every page because every line is planned.

---

## Conflicts

The precedence rank (`preferences.intake_precedence`) picks the working value. A conflict is never settled silently.

- Write one `Q-` line in section 12 of the page that owns the fact. Name both sources, give the chosen value, and tag it:

  ```
  - Q-210 [NEEDS CONFIRMATION] The brief says Super Admin approves catalogue changes. The FSD says an Admin with the Approver type does. Working value: the FSD.
    feature: product-master
  ```
- A conflict about the whole product goes in `prd/assumptions-log.md` with a `Q-` line.
- The page agent returns every conflict in `conflicts`. The review lists them with the count.
- The existing resolve step handles them (`step-07-resolve.md`). It groups many markers into a few questions.

## Inline unknowns

Text that says "to be confirmed", "defined later" or "set by Engineering" becomes a `Q-` line written `- Q-N [NEEDS HUMAN INPUT] <the question>`. Resolve finds it by that marker. List each one in `inline_unknowns`.

## Dangling references

An `MQ-nn` that points to an empty list, or a dependency on a feature in no document, becomes a `Q-` line with `source: plan:<file>#<ref>`. A planner reference never becomes an ID of its own.

## External links

- A link in FSD text stays in the sentence as written. It is never fetched and never rewritten.
- Every unique link goes into the register with `status: not-ingested`.
- If the text calls the linked document the authority for something, write **one** `Q-` line: `[NEEDS HUMAN INPUT]` the item is held in an external document and was not read. Example: the permission matrix is in an external sheet.
- A document that is not a brief or an FSD is classified in intake-0 and read for facts. Facts from it carry its own path as `source` and rank lower than FSDs.

## Names and PII

- Never copy the name of a client contact, PM, stakeholder or document author into any lake page.
- Never record a person or a role as an owner or assignee. Write `needs-confirmation` in `owner:` and omit the `Assign to:` line from an NFR callout.
- Product personas and the actor roles an FSD defines (for example Catalogue Manager) are product content and stay.
- `pii-log.md` is always generated, from `snapct/templates/pii-log.template.md`. Intake scans for client or customer names that should not be in a page, contact details, credentials and internal URLs. Log what and where, never the value.
- A later sign-off through resolve writes the confirming person into `confirmed:`. That is resolve, not intake.

---

## Merge mode: a plan for a lake that already describes code

Entered when the lake has feature pages and no `prd/sources.md`. Greenfield intake (above) assumes an
empty lake and writes only planned lines. Here the lake is full: its lines are **built** (a code `source:`,
`verified: <commit> by ...`). Merge mode runs the same `intake` track with the differences below, and
follows one rule.

> **A person picks the source of truth.** The planning documents are the *proposed* truth. Wherever they
> disagree with a **built** line, intake never decides. It shows both sides and a person picks code or
> plan. Intake never writes a name itself: the answers go through `resolve.py --decisions`, which
> stamps the person into `confirmed:`.

### Before anything: the git baseline check (intake-0)

Run `python3 snapct/tools/lake_yaml.py baseline --lake <lake>`. Exit 0: the lake's commits are in this
repo (the project was cloned or forked). Exit 1: they are not (the starter was copied without its
history), so `refresh` would stop and `check_lake.py --stale` would warn on every line. Ask:

```
Output to user:
"This lake was built from commits that are not in this repo. Is the code still the same as when the
 lake was built? (yes / no / not sure)
 (default: stop and wait — an unattended run never guesses this)"
```

- **Yes:** run `lake_yaml.py write` so `source_commits` is the current commit and `refresh` has a baseline. Line-level `verified` hashes stay as they are; `--stale` keeps warning on them until `refresh` or `snap-build` touches the line. Those are warnings.
- **No, or not sure:** say to run a brownfield build (`snapct`) first, and stop.
- **Unattended:** stop with the question and the exact command to resume, as for `planning_root`.

### Task differences

| Task | Merge mode |
|---|---|
| `intake-0` | As greenfield, plus the git baseline check above. |
| `intake-1a`, `intake-1b` | **Shared merge agents** (`intake-sa-merge-shared.md`). Input: the documents plus the lake's personas, roles, glossary, product rules, NFRs and integrations. They list each item `matched`, `differs` (a rename counts), `not-in-plan` or `added`, with both versions. They decide nothing. `prd/index.md`'s summary is replaced by the brief's (the starter's describes the starter). |
| `intake-1c` | Feature inventory as greenfield, plus the list of existing feature pages. |
| `intake-1e` | **Feature pairing checkpoint** (below). |
| `intake-2c` | Per paired feature: a **feature merge agent** (`intake-sa-merge-feature.md`). Per new feature: the normal page agent (`intake-sa-feature.md`). Nothing is written to an existing page. |
| `intake-2f` | **Decision checkpoint** (below). Nothing is written to existing pages before it. |
| `intake-2e` | Dependency table and `prd/sources.md`. The ID-to-ref map also holds the built lines the merge paired (`pairs` from the merge agents). |
| `intake-3`, `intake-4` | As greenfield. The first `prd/intake-changes.md` is written here (below). |

### Feature pairing checkpoint (`intake-1e`)

One table pairs the plan with the lake:

```
Output to user:
"Here is how I pair the plan with your lake. Nothing is written until you confirm.

 | FSD feature | Existing page | Relation |
 |-------------|---------------|----------|
 | F-01 User accounts | authentication | extends |
 | F-02 Room setup | — | new |
 | — | notifications | not in plan |

 Confirm the pairs, or tell me what to change.
 (default: confirm as proposed — used only in an unattended run)"
```

- One FSD feature pairs with at most one page. A page that covers two FSD features pairs with the larger one, and the other FSD feature becomes `new`.
- A paired page **keeps its slug** (code paths, specs and `refresh` use it) and gains `ref:` and `release:` in its frontmatter.
- A page **not in the plan** goes to the decision checkpoint as one item.
- The dependency table lists paired and new features by F-nn. Pages kept outside the plan are rows with Ref `—`.

### Decision checkpoint (`intake-2f`)

1. Read the return of every merge agent (`.scratch/intake/*/isa-*.yaml`). Allocate IDs for every `added` line now (`ids.py allocate`, one batch per prefix; the numbering continues from the lake's highest ID). Do **not** write them yet.
2. Show one list, grouped by feature, counts first. A starter is generic, so expect many differences. Use the `resolve` grouping (`step-07-resolve.md`) so a long list reads as a few questions.

   ```
   Output to user:
   "Here is what the plan and your lake say differently. Nothing is written yet.

    authentication (F-01):  [N] match · [N] differ · [N] not in plan · [N] added
      BR-31  code: at least 8 characters      plan (F-01.2): at least 12    → proposed: plan
      BR-40  code: lock after 5 failed tries  plan: not mentioned           → proposed: code
    shared: persona "Admin"  plan (F-01): "Catalogue Manager"               → proposed: plan
    notifications: not in plan                                              → proposed: keep

    Accept every proposal, or change single items (code / plan / keep / remove).
    (default: stop and wait — an unattended run never guesses these; they create work for the build team)"
   ```

   **Proposed answers.** A **difference** (value, rule, rename, shared item): the plan. Something the plan **does not mention** (a line, or a whole page): the code, "keep". Silence in a document is not a decision to remove. **Matched** items are confirmed with one "yes, these match" per feature, not one question per line.
3. **Stop and wait.** An unattended run stops here with the question and the exact command to resume, and writes nothing to existing pages.
4. Apply the answers. Build `decisions.json` and run `resolve.py --decisions`:

   | The person picks | `pick` | Result |
   |---|---|---|
   | Matched items confirmed | `match` | `confirmed: <person>, <date>`; entry `matched` |
   | A difference: **the plan** | `plan` with `plan:` text | line unchanged; `confirmed:` names the person; `plan:` written (change / `rename to X` / `remove (not in <ref>, plan rev N)`, each ending `(<ref>, plan rev N)`) |
   | A difference: **the code** | `code` with the plan's text | line unchanged and confirmed by the person; entry `kept-as-built` |
   | Plan silent: **the code** (keep) | `code`, no plan text | line unchanged and confirmed by the person; entry `not-in-plan` |
   | Plan silent: **remove** | `plan` with `remove (not in ...)` | `plan: remove ...` on the line, or in the page frontmatter for a whole page (`id` empty). The page and lines stay until the code is gone |
   | A rename | `plan` on the persona page (`id` empty) | `plan: rename to <new name> (<ref>, plan rev N)` in the persona page's frontmatter. Other lines that use the old name are **not** marked: the spec finds the uses in code |
   | The plan adds something | none | planned lines are written as in greenfield: `source: plan:...`, `verified: planned by snapct-intake`, `needs-confirmation` |

   Never rewrite a built line's sentence, `source` or `verified`. The lake keeps describing the code until the code changes.
5. Write the added lines and the feature merge's new pages, then the change list (below).

### The change list in merge mode

`source_register.py changes --lake <lake> --run run.json`, where `run.json` holds this run's entries (`matched`, `added`, `kept-as-built`, `not-in-plan`, from `resolve.py --decisions` and the merge agents). The tool adds every line or page that has `plan:` itself: `change-needed`, or `removed-from-plan` for `plan: remove`. Those entries stay on every later run until the code matches.

---

## Update mode (B7): the planners changed a document

Entered when `prd/sources.md` exists. The user says `re-intake`, "I changed the FSD", or runs `intake` again. A new version of the same document is possible but rare.

### Steps

1. **Same folder?** Say the saved `planning_root` and ask whether it is the same (default: yes).
2. **Find what changed.** Run `python3 snapct/tools/planning_scan.py <planning_root>`, then `python3 snapct/tools/source_register.py diff --lake <lake> --all --root <planning_root>`. It reports changed, added and removed sections by `ref`. For a file with `sections: not-available`, the diff is at file level and the whole document is re-read.
3. **Nothing changed?** Say "nothing changed", write nothing, and stop. Do not bump `plan_revision`.
4. **New documents.** Run the classification checkpoint (intake-0) for any new or removed file only.
5. **Re-read only what changed.** Dispatch one `snapct/steps/agents/intake-sa-feature.md` agent per changed feature, in update mode: the volatile tail adds the changed `ref` list and, for each, the lines whose ID maps to that ref (`source_register.py ids-for --lake <lake> <ref> --children`). The agent compares and returns one outcome per line (table below). It does not write built lines.
5b. **Built lines go to the decision checkpoint (intake-2f).** The agent's differences on **built** lines are not applied on their own: show them as in merge mode (Decision checkpoint, above) and let a person pick code or plan. The same applies to a built line the document no longer has (proposed: keep; `plan: remove` and `removed-from-plan` only if the person picks remove) and to a line `snap-build` created that the document does not have (proposed: keep, `not-in-plan`). Where `plan:` is already on a line and the plan changed again, show the new difference and decide again. Unattended: stop, as in merge mode.
6. **Apply the outcomes.** Planned lines first, as the table below says. Built lines: apply the checkpoint's answers with `resolve.py --decisions`. Then write the change list with `source_register.py changes`.
6b. **Revisit journeys.** If a feature gained an FSD (a new document, or `no-fsd` became `has-fsd`), or a changed section is a journey, dispatch `snapct/steps/agents/intake-sa-journeys.md` for the journeys that name those features: the "waiting for FSDs" rows and the journey pages. A row that now has two steps in features with an FSD becomes a page with a new `UJ-` ID. A page keeps its ID. Each change is an `updated` or `added` entry in the change list.
7. **Bump.** `source_register.py bump`, then `lake_yaml.py write`.
8. **Find covering specs.** For each affected ID, run `source_register.py covering-specs --lake <lake> <IDs> --specs {output_folder}/specs`. It scans `spec-*/SPEC.md` for `covers:`. With no specs folder the list is empty.
9. **Write `prd/intake-changes.md`,** replacing the previous one (below).
10. **Run the checks.** `check_lake.py --budgets --coverage --deps`, then `ids.py verify`.
11. **Tell the user** how many entries each outcome has, and that the next step is `snap-spec` in update mode on the affected specs.

### Outcomes per line

| Situation | Lake action | Change list entry |
|---|---|---|
| Section unchanged | none | none |
| Changed, line is **planned** | rewrite the line in place, keep its ID, keep `planned`, keep `confirmed` reset to `needs-confirmation` | `updated` |
| Changed, line is **built** | **do not rewrite.** A person picks at the decision checkpoint: code (line confirmed, no `plan:`) or plan (`plan:` written) | `kept-as-built`, or `change-needed`: old, new, line ID, covering specs |
| New in the document | add planned lines with new IDs (`ids.py allocate`, one batch per prefix) | `added` |
| Removed from the document, line is planned | move to `## Retired`, "retired by intake rev N" | `retired` |
| Removed from the document, line is built | proposed: keep it. A person may pick remove: `plan: remove (not in <ref>, plan rev N)` | `not-in-plan`, or `removed-from-plan` when the person picks remove |
| In the lake, **not** in the document (`origin: snap-build`) | proposed: keep it. A person may pick remove | `not-in-plan`, or `removed-from-plan` when the person picks remove |

A line with `plan:` is a built line whose plan is not built yet. It stays a `change-needed` or `removed-from-plan` entry on every run, even when its FSD section does not change, until `snap-build` makes the code match and removes `plan:`.

A line is **built** when its `verified` is not `planned by snapct-intake`. A line is **planned** when it is. Intake never rewrites a built line: the lake describes what exists.

Changed text on a planned line also resets any `@plan-` confirmation, because the confirmed sentence is gone. Write `confirmed: needs-confirmation`.

### The change list

`{output_root}/prd/intake-changes.md`, `type: Intake Change List`, from `snapct/templates/intake-changes.template.md`. It is replaced on each update run. It is a companion document and is not indexed.

It is built from this run's decisions plus every line or page that has `plan:` (`source_register.py changes`). Outcomes also include `matched` (merge mode) and `kept-as-built`. Each entry has: the outcome, the line ID, the feature slug, the planner `ref`, the old text, the new text (for `updated` and `change-needed`), and the covering specs from `covering-specs`. Header: the `plan_revision` it was written at, and the date.

### Which steps are scripts

| Step | Done by |
|---|---|
| Hash files and sections, find planner IDs and links | `planning_scan.py` |
| Diff against the register, list changed refs | `source_register.py diff` |
| Which IDs map to a ref | `source_register.py ids-for` |
| Which specs cover an ID | `source_register.py covering-specs` |
| Bump the revision | `source_register.py bump` |
| New IDs | `ids.py allocate` |
| Duplicate and budget checks | `ids.py verify`, `check_lake.py` |
| Compare old and new meaning of a changed sub-feature | the page agent (judgment) |
| Write the change list | `source_register.py changes` |
| Apply the decision answers | `resolve.py --decisions` |
| Check the lake's commits are in this repo | `lake_yaml.py baseline` |

---

## Unattended mode

Every checkpoint states its default. An unattended run takes it and logs one line per decision to `state-manifest.md` § User decisions log. It stops, in both modes, when `preferences.planning_root` is unset.

## State management

See `SNAPCT.md` → State management. The tasks are the `intake` track in `state.yaml`. A state file with no `intake` track means the track does not apply to the lake.

## Output

| Artifact | Template | Notes |
|---|---|---|
| `prd/index.md` | `snapct/templates/prd-index.template.md` | Summary, scope, feature map, Feature dependencies, journey table, gap analysis, success metrics (`SM-`). |
| `prd/personas/{slug}.md` | `snapct/templates/user-role.template.md` | Product personas and FSD actor roles. |
| `prd/product-journeys/{slug}.md` | `snapct/templates/product-journey.template.md` | `scope: product`. |
| `features/{slug}.md` | `snapct/templates/feature.template.md` | One per feature with an FSD. Promoted to a folder when over budget. |
| `prd/product-rules.md` | `snapct/templates/product-rules.template.md` | Rules every feature obeys. |
| `prd/constraints.md`, `integrations.md`, `nfr.md`, `assumptions-log.md`, `glossary.md` | their templates | `source` is the planning reference. |
| `prd/sources.md` | `snapct/templates/source-register.template.md` | Written by `source_register.py`. |
| `prd/intake-changes.md` | `snapct/templates/intake-changes.template.md` | Merge mode and update mode. |
| `pii-log.md` | `snapct/templates/pii-log.template.md` | Always generated. |

---

# End of Step 01g — Intake
