# Step 03 — Modules: Deep-Dive Documentation

## Prerequisites

Step 02 (Architecture) must be complete. The following must exist:
- `{output_root}/architecture/index.md`
- `{output_root}/data-model/entities/*.md`
- `{output_root}/api/endpoints/*.md`
- `{output_root}/modules/index.md` (with discovered module list)
- `snapct/state.yaml` (modules section populated)

---

## Process

### Step 1: Confirm module selection

Read `state.yaml`'s `modules:` section.

**Propose the order first — do not open with a list.** On a handful of boundaries a list
is fine. On fifty it is not a choice anyone makes well: a flat list carries no ordering, no
grouping, and no signal that a whole directory tree is a retired generation nobody should
spend tokens on.

```bash
python3 snapct/tools/batch_plan.py --output-dir {output_root} --batch-size 5
```

It reads `blast-radius-map.json`, which Phase 2 has already written, and proposes batches in
dependency order — shared packages first, since everything depends on them and their
documents are the vocabulary the rest reuse. Render what it returns and **say its reasoning
out loud**, because that is what the operator is being asked to agree or disagree with:

- **Why this order** — each batch's dependencies are already documented, so a module cites
  them rather than re-deriving them into a description that disagrees.
- **Populations** — reported by path, never labelled. `batch_plan.py` says which top-level
  trees exist and how many boundaries each holds; whether one of them is retired is the
  operator's knowledge, not the tool's, so ask.
- **Cycles** — surfaced as findings. A cycle means the batch boundary is a judgement call.
- **`degraded: true`** — say so plainly and do not dress it up. Import resolution does not
  work on ASP.NET, Spring, Django, Laravel or Rails; on those stacks the order is population
  and size and carries no dependency information at all. Offer `refresh blast radius` (LLM
  edge tracing) if the order matters to them.

Then ask. The proposal is a starting point with its reasoning shown, never a selection:

```
Output to user:
"Phase 2 found [N] module boundaries. Here is the order I would take them in
 and why — [render batch_plan's summary].

Run batch 1, take a different order, name modules directly, or 'skip' to go
to verification? (default: batch 1 as proposed)"
```

**If `batch_plan.py` cannot run** — no Python, or no `blast-radius-map.json` — say so once
and fall back to listing the discovered modules as before:

```
Output to user:
"Step 02 discovered these modules:
  1. orders — Order management and lifecycle
  2. payments — Payment processing
  3. users — User accounts and auth
  ...

Which modules should I document in detail? (default: all)
You can say 'all', list specific ones (e.g., 'orders, payments'),
or 'skip' to go to verification."
```

Mark selected modules in the manifest. Generate tasks for selected modules only.

#### Re-entry: a later batch

A large repo is documented a batch at a time, so this step is not only an entry point — it
is a return point. When modules are already documented and the user names more
(`document modules: X, Y`, `add modules`, "deep-dive Y too"), do not re-ask from the full
discovered list. Take the names given, generate tasks for **those modules only**, and leave
every existing task exactly as it is. Nothing already documented is re-run.

Three things to say before starting, none of which block:

1. **If the lake has been verified, adding to it makes that verification partial.** `verify-1`
   checked consistency across the module set that existed then; new documents are outside it.
   Set `status: stale` with `python3 snapct/tools/lake_yaml.py write --status stale`, and say so plainly:

   ```
   Output to user:
   "This lake was verified over [N] modules. Adding [M] more means verification no longer
    covers the whole set, so I have marked the lake stale.

    I will not re-run Phase 4 unless you ask — say 'verify' when the batch is done.
    (default: leave it stale and carry on)"
   ```

   A lake that claims a verification it does not have is worse than one honestly marked
   stale. Mark it, say it, and let the operator decide when to clear it.

2. **If the lake's `source_commit` is behind the target**, the modules in this batch may have
   moved since Phase 2 mapped them. Say so once and offer `refresh lake` first (see
   [`step-09-refresh.md`](./step-09-refresh.md)). Do not build new drift machinery here —
   that step exists and `check_lake` already reports the drift. (default: carry on)

3. **This is the same run.** A later batch continues the existing `run_id` — it is more work
   on one lake, not a second build of it. Only `init` and `reset` open a new run. Log a
   `phase` event with `event: started` for the re-entry so a report can see the seam, and
   carry on with the session id this session already has.

---

### Step 2: First module (collaborative — establishes template) `[model: main]`

**Skip this step entirely when any module document already exists.** Its whole purpose is to
establish the conventions that later dispatches follow, and on a second batch those
conventions are on disk — the previous batch set them. Re-establishing them costs a
main-model pass to arrive at the format already in use. Go straight to Step 3 and dispatch
the batch on `dispatch.scan_model`, pointing the agents at an existing module document as
the shape to match.

The test is whether a module document exists, not whether the user typed a re-entry command:
a run resumed mid-batch is in the same position as a second batch, and neither needs the
conventions re-derived.

Document the first selected module using `snapct/templates/module.template.md`.
This first module is done collaboratively to establish conventions for all subsequent modules —
dispatched on the session's main model, not `dispatch.scan_model`, since it's setting the format
the scan-type dispatches in Step 3 will follow.

For each module, dispatch **two sub-agents in parallel:**

| Sub-agent | Focus | Reads |
|-----------|-------|-------|
| Module SA-A: API and logic | All endpoints, sequence diagrams, business logic, service layer, module flow diagram | Controllers, services, DTOs, validators |
| Module SA-B: Data and config | Entities, DB queries, module config, design patterns, error handling, testing | Models, repositories, config, test files |

SA-A's `business_logic` is where a module deep-dive most often produces work that is
thrown away. Carry the following into its dispatch, verbatim.

## What is never a business rule — and where it goes instead

None of these belong in `business_logic`. All of them are real, and none of them should be
dropped: each has a section of the module document that is its actual home. Put it there.
Mechanism recorded in the wrong section is noise; mechanism deleted is a fact about the
system that nobody will find again.

| Not a business rule | Where it belongs |
|---|---|
| **Pipelines and orchestration** — retries, queues, batching, fan-out, scheduling | §8 Events, §7 Service layer design |
| **Storage layout** — collections, indexes, partition keys, S3 prefixes, file naming | §6 Entities owned, and `../data-model/entities/` |
| **Error shapes** — HTTP status codes, error envelopes, exception classes | §11 Error handling |
| **Framework validation** — required/format/length the framework declares. `@IsEmail()` is not a policy; "invoices must go to a verified address" may be | §3 API endpoints owned, and `../api/endpoints/` |
| **Authorizer mechanics** — token parsing, claim extraction, resolver context, guard wiring. *Who may do what* is a rule; how the check is plumbed is not | §3's `auth_required` / `roles_allowed`, and architecture §9 |
| **Persistence detail** — transactions, cascades, soft deletes, `$lookup`, ORM mapping | §7 Service layer design, §6 Entities owned |

If you find something load-bearing that fits none of these, say so in your return rather
than discarding it. A fact with no home is a gap in the template, and that is worth
knowing.

**A module with no business rules returns an empty list.** That is a correct and common
answer. Webhook handlers, sync endpoints and migration tooling have no business domain to
describe, and nothing is wrong when they yield nothing.

**Do not reach for a business-sounding sentence to fill the section.** This is the failure
that costs most. Measured on one engagement: 328 rules were captured across 17 module
deep-dives and 163 were rejected on review as mechanism — roughly half the corpus, written
once and thrown away once. The two modules with the least business domain produced 24 of
33 rejections in a single batch. A rule invented to fill a gap is worse than a blank,
because a reader has to read it before they can reject it, and it looks like the others
until they do.

The test is not "could a business person understand this sentence" — mechanism can be
dressed in a business sentence, and that is the version that wastes the most time. The
test is **"would the business notice if this changed?"** Nobody outside engineering
notices a partition key. They notice a refund window.

#### SA-A return format

```yaml
module_api:
  endpoints:
    - method: "GET"
      path: "/api/recipes"
      handler: "RecipesController#index"
      auth_required: true
      roles_allowed: ["authenticated_user"]
      description: "List all recipes for the current user"
      confidence: verified  # verified | needs-confirmation | assumed
    - method: "POST"
      path: "/api/recipes"
      handler: "RecipesController#create"
      auth_required: true
      roles_allowed: ["authenticated_user"]
      description: "Create a new recipe with optional ingredient list"
      confidence: verified

  sequence_diagrams:
    - name: "Create recipe flow"
      participants: ["Client", "RecipesController", "RecipesService", "RecipeFood", "DB"]
      steps:
        - "Client → POST /api/recipes with recipe params"
        - "RecipesController → validates auth (CanCanCan)"
        - "RecipesController → Recipe.new(permitted_params)"
        - "Recipe → validates name presence"
        - "DB ← Recipe.save"
        - "RecipeFood records created for each ingredient"
        - "RecipesController → render JSON response"
      confidence: verified

  business_logic:
    - rule: "User can only manage their own recipes (cannot edit others')"
      source_file: "app/models/ability.rb:12"
      type: authorization  # authorization | validation | constraint | state-transition | computation
      confidence: verified
    - rule: "Recipe name must be present"
      source_file: "app/models/recipe.rb:3"
      type: validation
      confidence: verified

  service_layer:
    pattern: "ActiveRecord in controller (no separate service layer)"
    key_classes: ["RecipesController", "Recipe model", "RecipeFood model"]
    confidence: verified

  module_flow:
    description: "Request → Devise auth → CanCanCan authz → RecipesController → Recipe/RecipeFood AR models → PostgreSQL"
    confidence: verified

coverage_gaps:
  endpoints_not_covered: []  # list any entry-point-inventory entries for this module not mapped above
  assumptions: []            # anything marked needs-confirmation or assumed
```

#### SA-B return format

```yaml
module_data:
  entities:
    - name: "Recipe"
      table: "recipes"
      key_fields: ["id", "name", "description", "public", "user_id", "created_at", "updated_at"]
      validations:
        - "name: presence: true"
        - "user_id: presence: true"
      associations:
        - type: "belongs_to"
          target: "User"
          foreign_key: "user_id"
          confidence: verified
        - type: "has_many"
          target: "RecipeFood"
          dependent: "destroy"
          confidence: verified
        - type: "has_many"
          target: "Food"
          through: "RecipeFood"
          confidence: verified
      confidence: verified

    - name: "RecipeFood"
      table: "recipe_foods"
      key_fields: ["id", "recipe_id", "food_id", "created_at", "updated_at"]
      validations:
        - "food_id: uniqueness scoped to recipe_id"
      associations:
        - type: "belongs_to"
          target: "Recipe"
        - type: "belongs_to"
          target: "Food"
      confidence: verified

  db_queries:
    - pattern: "Recipe.where(user_id: current_user.id).includes(:foods)"
      location: "app/controllers/recipes_controller.rb:7"
      type: "scope filter with eager loading"
      confidence: verified

  design_patterns:
    - pattern: "has_many :through (join table)"
      usage: "Recipe ↔ Food via recipe_foods; prevents duplicate ingredients per recipe"
      source_file: "app/models/recipe_food.rb:4"
      confidence: verified

  error_handling:
    - scenario: "Duplicate ingredient in same recipe"
      behavior: "Validation fails: food_id has already been taken (scoped to recipe)"
      source_file: "app/models/recipe_food.rb:4"
      confidence: verified
    - scenario: "Recipe save failure"
      behavior: "render :new with validation errors, HTTP 422"
      source_file: "app/controllers/recipes_controller.rb:22"
      confidence: needs-confirmation

  testing:
    framework: "RSpec"
    coverage_files:
      - "spec/models/recipe_spec.rb"
      - "spec/controllers/recipes_controller_spec.rb"
    confidence: verified
```

---

> **Log tooling gaps as you go.** A deep-dive is where a thin entry-point map, a missing
> module boundary or an unresolvable import shows up as real missing content rather than as
> a number. Append each to `state-manifest.md` § Tooling gaps as it happens (see `SNAPCT.md`
> § State management), including anything you had to work around by hand.

### Step 2a: Completeness check (mandatory gate before filling the template)

After SA-A and SA-B return, run this check before filling any section of the module template:

```
1. Read modules/index.md — extract every endpoint listed for this module.
2. Compare against SA-A's endpoints list.
3. Every endpoint in modules/index.md for this module must appear in SA-A's return, AND must
   resolve to a real file under {output_root}/api/endpoints/*.md.
   - If gaps: re-read the controller file directly to fill them before proceeding.
   - If an endpoint has no corresponding api/endpoints/*.md file, flag it — Step 02 should have
     generated one; do not silently link to a non-existent file.
4. Every entity owned by this module must appear in SA-B's entities list, AND must resolve to a
   real file under {output_root}/data-model/entities/*.md.
   - If gaps: re-read the model files directly to fill them, and flag any missing entity file.
5. Report before filling:
   "Module [name] completeness check:
    Endpoints: [N] verified, [M] gaps resolved, [P] flagged [NEEDS CONFIRMATION]
    Entities: [N] verified, [M] gaps resolved
    Links resolved: [N] of [N] endpoint links, [N] of [N] entity links"

Do not start filling the template until this check passes (or gaps are explicitly flagged).
```

---

### Step 2b: Fill the module template section by section

Fill `snapct/templates/module.template.md` for this module. Use SA-A and SA-B output as sources.
Per the OKF module template, do not re-embed full endpoint/entity detail inline — write a link to
the corresponding `{output_root}/api/endpoints/{slug}.md` or `{output_root}/data-model/entities/{slug}.md`
file instead, with a one-line summary. The module doc's job is to say *which* endpoints/entities
belong to it and how they compose into this module's flow, not to duplicate their full detail.

#### Populating `## Freshness`

After generating each module doc, populate the `## Freshness` section:

- **Last full scan:** today's date (`YYYY-MM-DD`) + current git commit hash from `git rev-parse HEAD`
- **Last verified by Snap** and **Last modified by Snap:** initialize to `[not yet — populated by snap-dev-story]`
- **Stale risk:** assess based on the module's characteristics:
  - **High** — module has JSONB/spillover fields, frequent migrations, or complex cross-module dependencies
  - **Medium** — active module with moderate change frequency
  - **Low** — stable utility module with infrequent changes
- **Re-verify list:** populate with the most volatile sections for this specific module (entity fields, endpoints, business rules), referencing actual paths from the `## File Map`

#### Populating `## File Map`

Populate `## File Map` from the directory scan performed during the module deep-dive:

- Resolve real file paths for each role (controller, service, repository, entity, DTOs, enums, subscriber, tests, migrations).
- Omit any row for a role that does not exist in this module (e.g., no subscriber → omit that row).
- Use the actual filename if the module uses non-standard names (e.g., `lead-core.service.ts`).
- For DTOs and test directories, use the directory path (trailing `/`).
- For migrations, use the project-standard shared migrations directory with the module-specific filename pattern.
- **No placeholder paths.** Every path in the File Map must be a real, verified file or directory.

---

### Step 2c: Per-module self-review (before marking the module task "done")

After the template is filled, do a self-review pass before marking this module complete:

```
1. Read the completed module doc end-to-end.
2. Check:
   ✓ Every endpoint from the completeness check (Step 2a) has a link to a real api/endpoints/*.md file
   ✓ Every entity from SA-B has a link to a real data-model/entities/*.md file
   ✓ Every sequence diagram has ≥ 2 named participants and ≥ 3 steps
   ✓ File Map contains no placeholder paths — every path was verified on disk
   ✓ Freshness section is fully populated (no placeholder values remain)
   ✓ Frontmatter is present and valid (type: Module, title, description, resource, tags,
     timestamp, snapct.status/confidence/source_commit/parent)
   ✓ No [TODO] markers remain in the module doc
3. Fix any issues found before marking done.
4. Output: "Module [name] self-review: [N issues fixed | clean — ready to mark done]."
```

Verify with user, then mark the module task "done" in state.yaml.

After self-review passes, write `{output_root}/.scratch/modules/_/module-reference-card.md` containing:
actual SA-A output from module 1, actual SA-B output, template sections in order filled,
any omitted sections with reason, and confidence notation used. Modules 2-N receive:
`"Format reference: .scratch/modules/_/module-reference-card.md — read before scanning. Do not re-use the YAML schemas."`

---

### Step 3: Remaining modules (parallel) `[model: scan]`

After the first module is verified, generate the rest. Dispatch up to 4–5 modules in parallel
if the user selected many. Every SA-A/SA-B dispatch in this step is scan-type — dispatch on
`config.yaml` `dispatch.scan_model` (see SNAPCT.md § Sub-agent dispatch model → Model routing).

Each dispatch also carries the module's slice of `{output_root}/.cache/repo-map.json` — the
`dirs` subtree for the module's own directory (file count, LOC, children) and any of
`largest_files` inside it — turned into a ranked reading list, with the grouped-read,
grep-first and structure-first rules from SNAPCT.md § Sub-agent dispatch model → Reading
discipline. A module whose `dirs` count exceeds `dispatch.max_files_per_agent` is sharded by
subdirectory the same way Phase 2 shards, not scanned whole. If `repo-map.json` is
unavailable, say so once and dispatch with the module's globs alone, as before.

For each module in each batch:
1. Dispatch SA-A and SA-B in parallel (with reference card path)
2. Run completeness check (Step 2a)
3. Fill template
4. Run self-review (Step 2c)
5. Mark done in manifest

After each batch completes, present a checkpoint summary.

---

### Step 4: Post-completion coverage check

After all selected modules are documented, run a final coverage check:

```
1. Read modules/index.md — list all modules with their types.
2. For each module in the index, determine its status:
   ✓ Selected and documented — complete
   - Explicitly skipped by user — write `selected: false` AND a `skip_reason` onto that
     module's entry in state.yaml `modules.discovered_modules`, and note the decision in
     state-manifest.md § User decisions log
   ? No status — flag as gap: "Module [name] in modules/index.md has no module doc and was not
     explicitly skipped. Ask user: document it, or mark as out of scope?"

3. Shared/utility module check — for each module with type: shared-utility, config, or infrastructure:
   ✓ Has a reduced-format doc (see § Shared and utility modules below) — complete
   ? Has a full feature-module doc — acceptable but may have empty sections
   ✗ Has no doc — flag as gap

4. Report:
   "Module documentation complete:
    ✓ [N] feature modules documented
    ✓ [M] utility/shared modules documented
    - [P] modules skipped by user: [names]
    ✗ [Q] gaps: [names] — no doc, not skipped"
```

Resolve any gaps before proceeding to Phase 4 verification.

**Why `skip_reason` is not optional.** A deliberately narrow Phase 3 and an
incomplete one look identical from the outside — both leave modules in
`modules/index.md` with no deep-dive. `skip_reason` is the only thing that tells
them apart, and step-04's CC-B06 reads it: a module skipped with a reason is
reported as info (the lake's scope was a decision), one skipped without a reason
is reported as a warning (nobody decided anything). On a large repo where a
subset was documented on purpose, writing the reasons is the difference between
a verification report that reads clean and one carrying dozens of warnings that
are each technically correct and none of them defects.

---

## Shared and utility modules

Modules with no HTTP endpoints and no domain entities (type: `shared-utility`, `config`,
`infrastructure`) do not fit the full feature-module template. Forcing the full template on them
produces empty sections that reduce signal-to-noise.

For these modules, produce a **reduced doc** with only these sections:

```markdown
## Overview
[Purpose and what this module exports. Who depends on it.]

## Freshness
[Standard freshness section]

## File Map
[All files in the module with their roles]

## Exported utilities
[Table: function/class name | signature | one-line description]

## Used by
[List of feature modules that import from this module — from blast-radius-map.json imports_from_shared]

## Known coupling risks
[Any patterns that make this module expensive to change — e.g., imported by 8 of 10 modules]
```

Do not generate empty API endpoints, sequence diagrams, or entity sections for utility modules.

---

## Cross-cutting directives

- **PII scanning:** Log any confidential data found to `{output_root}/pii-log.md`.
- **Document size:** Split a module doc when it serves different audiences or when API details are extensive enough to warrant their own file (e.g., `{output_root}/modules/[name]/api-details.md`). Split along logical seams, not line counts.
- **Descriptive, not prescriptive:** Document current behavior, not recommendations.
- **Findings that belong to an earlier phase:** a deep-dive routinely discovers a business rule the
  PRD does not carry, or contradicts a claim in the architecture or the assessment report. Do **not**
  edit those documents from here, and do not drop the finding into the module doc alone. Record it in
  `.snapct/write-back-register.md` and apply it through
  [`step-08-write-back.md`](./step-08-write-back.md) — accumulated, then applied in one batch,
  finding-first. Phase 3 produces these by construction: it reads module internals, which is exactly
  the coverage debt Phase 1 records against itself.
- **State management:** See `SNAPCT.md — State management (canonical)`.

---

## Output

- `{output_root}/modules/[module-name].md` — one file per selected feature module
- `{output_root}/modules/[module-name].md` (reduced format) — one file per selected utility module
- Update `snapct/state.yaml` after every module task completes
- When the last selected module is done, run `python3 snapct/tools/lake_yaml.py write` (see `SNAPCT.md` § The lake file)

---

# End of Step 03 — Modules
