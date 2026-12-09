# Step 02 — Architecture: Reverse-Engineering Architecture Documentation

## Use-case gate

**Read `config.yaml` for `use_case` before running any sub-agents.**

```
IF use_case = "rewrite":

  Run these three sub-agents:
    SA-2 (APIs and flows)         → api/index.md + api/endpoints/*.md
    SA-3 (Data and entities)      → data-model/index.md + data-model/entities/*.md
    SA-5 (Assessment — rewrite framing) → assessment-report.md

  SA-5 rewrite framing:
    Title the report "What the new system must not repeat."
    Frame every finding as: "This existed in the old stack — decide whether to fix,
    carry forward, or deliberately drop in the rewrite."
    Skip infrastructure, deployment, and DevOps findings (irrelevant for a fresh stack).
    Focus on: auth gaps, missing validation, business logic bugs, data integrity issues,
    hardcoded values, PII exposure patterns, and incomplete features.

  PII scanning — ACTIVE for rewrite:
    All sub-agents (SA-2, SA-3, SA-5) must log every PII/secret finding to
    {output_root}/pii-log.md. The rewrite team must know what sensitive data
    existed in the old codebase so they do not repeat the pattern and can
    rotate any exposed credentials.

  Mark the following tasks as "skipped" in state.yaml and do NOT run them:
    arch-1a  (SA-1: Structure and stack)
    arch-1d  (SA-4: Security and infrastructure)
    arch-2a  (architecture/index.md tech stack + project structure)
    arch-2b  (architecture/index.md high-level flow + service connectivity)
    arch-2e  (architecture/index.md data flow + dependencies)
    arch-2f  (architecture/index.md security + design patterns)
    arch-2g  (architecture/deployment.md)
    arch-2h  (architecture/coding-conventions.md)
    arch-2i  (modules/index.md)
    arch-2j  (blast-radius-map.json)
    arch-2k  (SA-6: agents-candidates.md — a rewrite has no existing code for AGENTS.md to guard)

  Rationale: For a full rewrite, the new stack will have its own deployment
  topology, conventions, and module structure. What matters for functional parity
  is the data model (schema parity), the API contracts (interface to replicate),
  and an explicit list of issues in the old code so the rewrite team knows what
  not to reproduce.

IF use_case = "brownfield" (or not set):
  Run all sub-agents (SA-1 through SA-6), unchanged.
```

---

## Goal

Produce comprehensive architecture documentation, as OKF concept directories, in **two steps**:

**Step 1** produces `{output_root}/architecture/`, `{output_root}/data-model/`, and `{output_root}/api/` — the system-level architecture overview, one concept file per data entity and per API endpoint.
**Step 2** produces `{output_root}/modules/[module-name].md` — deep-dive implementation docs per module.

Execute Step 1 fully (with user verification) before beginning Step 2.

> **Descriptive, not prescriptive.** These documents capture *how the system is built today*, not how it should be built. Do not suggest improvements, refactoring opportunities, or alternative patterns. Document the current architecture neutrally. If you observe something that seems suboptimal (e.g., a missing index, a tight coupling), note it as a factual observation, not a recommendation. The human will decide what to change during migration planning.

---

## Critical constraints

1. **Never generate any concept file in one pass.** Fill it in place, section by section, writing to disk before moving on.
2. **Use sub-agents for parallel exploration.** Dispatch parallel sub-agents to scan independent areas (folder structure, APIs, database, integrations, security, assessment) simultaneously.
3. **Use Mermaid for all diagrams.** Every diagram must be in Mermaid syntax — machine-readable, versionable, and renderable by both humans and AI tools.
4. **Verify each concept file before proceeding.** After writing a file, briefly summarize findings and confidence to the user. Pause if there are unresolved questions.
5. **Describe architecture, not code.** Good: "Orders flow through a validation pipeline before persistence." Bad: "OrderService.validate() calls OrderRepository.save()."
6. **Keep concept directories focused and bounded.** The architecture is split across `architecture/`, `data-model/`, `api/`, and `modules/` — each directory serves a specific audience and changes at its own rate. Within `data-model/` and `api/`, each entity/endpoint is its own concept file.
7. **Document size:** Split further when a concept file serves different audiences or changes at a different rate — not based on line count. A large, thorough concept file is better than a small, incomplete one. Never split mid-concept to hit a target size. `data-model/entities/*.md` and `api/endpoints/*.md` are already split at the natural concept boundary — do not merge multiple entities/endpoints into one file.
8. **Never write confidential data into output.** When you encounter API keys, credentials, client names, PII, internal URLs, or other sensitive data, log it in `{output_root}/pii-log.md` (describe what was found and where, never reproduce the value). Replace sensitive values with placeholders in all output documents. This directive applies to all sub-agents.
9. **Every concept file carries OKF frontmatter.** See `snapct/templates/` for the exact schema per concept type (`Architecture Index`, `Data Model Index`, `Data Entity`, `API Index`, `API Endpoint`, `Module Index`, `Module`, `Design Pattern Set`, `Deployment Guide`, `Coding Convention`).

---

## Inputs

Before starting, confirm you have:

- [ ] Access to the codebase (local path or repository)
- [ ] The architecture template files in `snapct/templates/`:
  - `architecture-index.template.md`
  - `data-model-index.template.md`
  - `data-entity.template.md`
  - `api-index.template.md`
  - `api-endpoint.template.md`
  - `deployment-guide.template.md`
  - `coding-conventions.template.md`
  - `design-patterns.template.md`
  - `modules-index.template.md`
  - `module.template.md`
  - `assessment-report.template.md`
  - `agents-candidates.template.md`

---

# STEP 1: System Architecture

## Step 1.0: Orient (5 minutes)

Read the README and any existing docs, and take the project structure from
`{output_root}/.cache/repo-map.json` — its `dirs` tree, `languages` and `manifests` are the
2-levels-deep view, already computed, so do not walk the tree again for it. Read the package
files the map's `manifests` array points at. Produce a **two-sentence system summary** and
write it to `architecture/index.md`'s overview section. (Fallback: if `repo-map.json` is
missing, say so once and read the project structure directly, 2 levels deep, as before.)

```
Output to user:
"Here's my initial read: [summary]. The codebase appears to be a [type]
built with [stack]. I can see [N] major modules/packages.
Does this sound right? Any areas I should focus on or skip?"
```

Wait for confirmation.

---

## Step 1.0.5: Pre-digest pass (before the SA wave)

Before dispatching SA-1…SA-5 (SA-6 comes later, in Step 1.2b), build the per-directory digests they will read. This is the one
place the cost of walking the tree is paid: every later sub-agent — in this phase, in Phase 3's
module deep-dives, and on a later `refresh lake` — reads a digest to decide which files it
needs, instead of opening files to find out what they are.

1. Take the top-level directories from `{output_root}/.cache/repo-map.json`'s `dirs` tree.
   Drop anything with no code, anything matching `project.module_exclusions`, and anything the
   use-case gate has already ruled out.
2. Shard them across **1–3 sub-agents** by the scan budget (`SNAPCT.md` → Scan-scope budget),
   using the `dirs` file counts. One agent for a small repo; three for a large multi-repo
   workspace. Do not dispatch more than three — past that, the digest pass costs more than the
   reads it saves.
3. Dispatch each on `dispatch.scan_model` using
   `snapct/steps/agents/phase2-sa-0-digest.md`, assembled per `SNAPCT.md` → Dispatch prompt
   assembly. Each instance's volatile tail names the directories it owns and their `dirs`
   subtrees.
4. On return, confirm each promised digest exists at `{output_root}/.cache/digests/<dir-slug>.md`
   before starting Step 1.1. A missing digest is not fatal — the SA that needed it reads source
   directly, as it did before this step existed — but it must be reported, not assumed.

```
Output to user:
"Digesting [K] top-level directories with [N] sub-agent(s) before the main scan.
 Each writes a 30–60 line map of what its directories hold, cached under
 {output_root}/.cache/digests/. The five scanning sub-agents read those instead of
 re-deriving the same structure five times."
```

**Reuse and staleness.** Digests live in `.cache/`, not `.scratch/` — they are reused by Phase
3 and by `refresh lake`, and survive past this phase. If digests already exist from an earlier
run, reuse them when `repo-map.json`'s `source_commit` still matches the target's HEAD;
regenerate the ones whose directories changed when it does not.

**Fallback:** if `repo-map.json` is unavailable, skip this step entirely, say so once, and
dispatch Step 1.1 as it behaved before digests existed. Never build digests by walking the tree
by hand — the whole point is that the walk was already done.

---

## Step 1.1: Parallel structural scan

Dispatch **five parallel sub-agents** (three for `rewrite`, per the use-case gate above). SA-5 (Assessment) runs in parallel but produces a separate output file, not sections of the architecture docs.

> Before dispatching, apply the **scan-scope budget** (`SNAPCT.md` → Parallel task handling): take each agent's scan size from `{output_root}/.cache/repo-map.json`'s `dirs` counts, and if it exceeds `config.yaml` `dispatch.max_files_per_agent`, shard it by directory into same-role instances — cutting at `dirs`-tree boundaries — each writing its own namespaced scratch file. On a platform without a fork primitive, follow the sequential fallback in `SNAPCT.md` → Sub-agent dispatch model. If `repo-map.json` is unavailable, say so once and estimate the scan sizes yourself, as before.

```
┌────────────────────────────────────────────────────────────────────────────────────┐
│ ORCHESTRATOR                                                                        │
│                                                                                      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐                  │
│  │ SA-1     │ │ SA-2     │ │ SA-3     │ │ SA-4     │ │ SA-5     │                  │
│  │ Structure│ │ APIs &   │ │ Data &   │ │ Security │ │ Assess.  │                  │
│  │ & Stack  │ │ Flows    │ │ Entities │ │ & Infra  │ │ (sep.doc)│                  │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘                  │
│       └──────────┬──┴──────────┬─┴──────────┬──┴────────┬──┘                        │
│                  ▼             ▼            ▼           ▼                           │
│       Synthesize → Fill concept files → Verify                                      │
│       SA-5 output → {output_root}/assessment-report.md (separate)                   │
└────────────────────────────────────────────────────────────────────────────────────┘
```

### Step 1.1 preamble: Stack-aware sub-agent targeting

Before dispatching sub-agents, read `config.yaml` for `stack_hints` **and**
`{output_root}/.cache/repo-map.json`. `stack_hints` says *what kind of file* each sub-agent
starts from; the repo map says *which files actually exist and how big they are*. Each
dispatch gets both: the relevant `stack_hints` keys, plus the sub-agent's slice of the map,
turned into a ranked reading list per `SNAPCT.md` → Sub-agent dispatch model → Reading
discipline. Pass only the relevant keys:

```
SA-1 (Structure):
  Primary manifest: infer from stack_hints.entry_points (e.g., if entry_points is
                    config/routes.rb → language is Ruby → primary manifest is Gemfile)
  Schema location:  stack_hints.schema
  Autoloading:      stack_hints.autoloading

SA-2 (APIs):
  Entry points:     stack_hints.entry_points
  Auth layer:       stack_hints.auth
  Authz layer:      stack_hints.authz

SA-3 (Data):
  Schema file:      stack_hints.schema
  Migration dir:    stack_hints.migrations
  Entity pattern:   infer from framework (*.entity.ts for NestJS, app/models/*.rb for Rails,
                    models.py for Django, *Entity.java for Spring Boot, app/Models/*.php for Laravel)

SA-4 (Security):
  Auth files:       stack_hints.auth
  Authz files:      stack_hints.authz

Repo-map slice per sub-agent (from {output_root}/.cache/repo-map.json):
  SA-1 (Structure): the whole `dirs` tree, `languages`, `totals`, `manifests`,
                    `module_pattern_candidates` — SA-1's job IS the structure, and the map
                    already holds most of the answer; it verifies and interprets rather
                    than re-walking.
  SA-2 (APIs):      `entry_point_candidates` (strategy + matched files) and the `dirs`
                    subtrees holding them.
  SA-3 (Data):      the `dirs` subtrees under stack_hints.schema / stack_hints.migrations,
                    plus any of `largest_files` inside them (schema dumps rank high — read
                    their structure first).
  SA-4 (Security):  the `dirs` subtrees for auth/authz/infra paths, plus `manifests`
                    (Dockerfiles and compose files are listed there).
  SA-5 (Assessment): `totals`, `languages` and `largest_files` — the size and hotspot
                    picture the assessment reasons about.

Rules:
  - Pass only the relevant stack_hints fields to each sub-agent.
  - If a value is "[auto-detected]" or missing, fall back to the generic "where to look" list.
  - Do not pass all stack_hints keys to every sub-agent.
  - Likewise for the map: pass each sub-agent its slice, never the whole repo-map.json.
  - If repo-map.json is unavailable, say so once and dispatch on stack_hints alone, as
    before — each sub-agent then orders its own reading.
```

Tell the user your plan before executing:

```
Output to user:
"I'll scan the codebase in parallel with 5 sub-agents:
  SA-1: Project structure, tech stack, and dependencies
  SA-2: API endpoints, sequence flows, and module interactions
  SA-3: Database schema, entities, and relationships
  SA-4: Security model, infrastructure, and deployment topology
  SA-5: Codebase assessment (tech debt, anti-patterns, risks) — separate doc
This will take a few minutes."
```

---

### Dispatch table

Each sub-agent's full definition — objective, where to look, return format, output target,
scratch path, and its own use-case gate — lives in its own file under `snapct/steps/agents/`.
Load an agent file only when you are building that agent's dispatch prompt; never hold all
five in context at once.

| Agent | Concern | Model | Runs under | Agent file |
|---|---|---|---|---|
| SA-0 | Directory digests (pre-wave, 1–3 instances) | `scan` | both | `snapct/steps/agents/phase2-sa-0-digest.md` |
| SA-1 | Structure and stack | `scan` | brownfield | `snapct/steps/agents/phase2-sa-1.md` |
| SA-2 | APIs and flows | `scan` | both | `snapct/steps/agents/phase2-sa-2.md` |
| SA-3 | Data and entities | `scan` | both | `snapct/steps/agents/phase2-sa-3.md` |
| SA-4 | Security, infrastructure, deployment | `scan` | brownfield | `snapct/steps/agents/phase2-sa-4.md` |
| SA-5 | Codebase assessment | `main` | both (rewrite framing) | `snapct/steps/agents/phase2-sa-5.md` |
| SA-6 | AGENTS.md candidates (after Step 1.2, not in the wave) | `main` | brownfield | `snapct/steps/agents/phase2-sa-6-agents.md` |

The "Runs under" column restates the use-case gate at the top of this file; the gate remains
authoritative, and each agent file repeats its own gate so a dispatch is self-contained.

Assemble each dispatch prompt exactly as `SNAPCT.md` → Sub-agent dispatch model → Dispatch
prompt assembly specifies: shared preamble verbatim, then the agent file verbatim, then the
volatile tail last (the `stack_hints` keys and repo-map slice from the targeting preamble
above, plus shard scope and scratch path).

SA-1 through SA-4 fill sections of the architecture concept files. SA-5 runs in parallel with
them but writes its own separate document, `{output_root}/assessment-report.md` — it is the
one prescriptive document in the lake, and the one agent exempt from the shared preamble's
"descriptive, not prescriptive" rule.

SA-6 is not part of the wave. It distils the finished concept files and the assessment report, so
it is dispatched once, in Step 1.2b below, after the blast-radius map is written.

---


## Step 1.2: Synthesize and fill concept files

After all sub-agents return, fill the architecture concept directories. The output is **three directories plus one JSON artifact**:

| Directory / file | Templates | Source |
|------|----------|--------|
| `architecture/` (`index.md`, `patterns.md`, `deployment.md`, `coding-conventions.md`) | `architecture-index.template.md`, `design-patterns.template.md`, `deployment-guide.template.md`, `coding-conventions.template.md` | SA-1, SA-2, SA-3, SA-4 |
| `data-model/` (`index.md` + `entities/*.md`) | `data-model-index.template.md`, `data-entity.template.md` | SA-3 |
| `api/` (`index.md` + `endpoints/*.md`) | `api-index.template.md`, `api-endpoint.template.md` | SA-2 |
| `modules/index.md` | `modules-index.template.md` | SA-2 + SA-3 |

**Fill order** (fill one concept file at a time, write to disk after each):

| Order | Target | Source |
|-------|--------|--------|
| 1 | `architecture/index.md` — system overview | Step 1.0 |
| 2 | `architecture/index.md` — tech stack | SA-1 |
| 3 | `architecture/index.md` — project structure | SA-1 |
| 4 | `architecture/index.md` — high-level flow | SA-2 |
| 5 | `architecture/index.md` — service connectivity | SA-2 + SA-4 |
| 6 | `data-model/entities/*.md` + `data-model/index.md` ER diagram | SA-3 |
| 7 | `api/endpoints/*.md` | SA-2 |
| 8 | `api/index.md` — endpoint inventory + cross-endpoint sequence diagrams | SA-2 |
| 9 | `architecture/index.md` — system + user data flow | SA-2 |
| 10 | `architecture/index.md` — third-party dependencies | SA-1 |
| 11 | `architecture/index.md` — security & auth | SA-4 |
| 12 | `architecture/deployment.md` | SA-1, SA-4 |
| 13 | `architecture/patterns.md` — design patterns (`design-patterns.template.md`); `index.md` §10 summarises and links to it | SA-3 |
| 14 | `architecture/coding-conventions.md` | SA-1 + SA-3 |
| 15 | `modules/index.md` — module list, flow diagrams, dependency matrix | SA-2 + SA-3 |
| 16 | `blast-radius-map.json` (full map — ownership + cross-module imports + test globs) | SA-1 `module_file_ownership` + SA-2 `cross_module_imports` |
| 17 | `.cache/lake-index.yaml` — the `architecture:` section | Every concept file written above |

**Final item — write the lake index.** `.cache/lake-index.yaml` is not optional bookkeeping:
`check_lake.py`'s disk-orphan check treats *every* concept file with no index entry as a
**critical** finding, so a phase that fills concept files without indexing them fails
verification by exactly the number of files it just wrote. `SNAPCT.md` → Lake index carries the
schema and says which section each phase appends. Two things the schema does not spell out and
that catch people:

- `index.md` at any level is exempt by name, and so is every path in `check_lake.py`'s
  `COMPANION_DOCS`. Everything else under `prd/`, `architecture/`, `data-model/`, `api/` and
  `modules/` needs an entry.
- A file's frontmatter `type:` must match the type its index category implies
  (`entity_names` → `Data Entity`, `api_endpoints` → `API Endpoint`, and so on, per
  `CATEGORY_TYPES`). A mismatch is a critical `index-orphan`, not a warning.

Write the index in the **indented** block-sequence style the rest of the file uses — list items
indented under their key. `check_lake.py`'s reader does not accept a sequence sitting at its
key's own indentation, which is what `yaml.safe_dump` emits by default.

**Filling `api/` on a GraphQL stack (items 7-8):**

A GraphQL operation's request and response contract is already written down, in SDL, at a citable
`file:line` — so do not have a sub-agent paraphrase it from a resolver. Run:

```bash
python snapct/tools/graphql_sdl.py --root {target_root} \
  --output {output_root}/.cache/graphql-sdl.json
```

It returns every root `Query`/`Mutation`/`Subscription` field with its verbatim argument list,
return type and `file:line`, plus every named `type`/`input`/`enum` definition in the schema — so
each endpoint file's request and response shape is *read*, not inferred, and `resolve_shape()`
gives you the input type's own fields for the request-body section. What a sub-agent still has to
establish is the part SDL does not state: what the operation does, its auth path, and its
resolver/handler file.

The script reads `.graphql` files on disk only. A schema assembled at runtime (code-first
builders, string concatenation) is invisible to it — in that case it returns zero operations and
says so, and the endpoint inventory falls back to sub-agent reads as before.

> **Log tooling gaps as you go.** This phase runs the most scripts and the most parallel
> dispatches, so it is where they most often come up short — a blast-radius refresh
> declining on this stack, a GraphQL extractor finding nothing on a GraphQL API, an
> entry-point map thinner than what SA-2 actually reads. Append each to
> `state-manifest.md` § Tooling gaps as it happens (see `SNAPCT.md` § State management).
> If you work around a script by hand, that workaround is the finding.

**Generating blast-radius-map.json (item 16):**

`blast-radius-map.json` is explicitly out of OKF scope — it remains a single JSON analysis artifact, not a markdown concept file, and its schema is unchanged by this migration.

Merge SA-1's `module_file_ownership` and SA-2's `cross_module_imports` into the JSON structure defined in `snapct/templates/blast-radius-map.template.json`. For `test_files`, scan each module's glob for files matching `*.spec.ts`, `*.test.ts`, `*.spec.js`, `*.test.js`, `*_test.go`, `*_spec.rb`, `*_test.py`, `*Tests.cs`, `*Test.cs`, `*Test.java`, `*Tests.java`, `*Test.kt` (unit tests) and any `e2e/`, `test/`, `tests/`, `*.Tests/` or `*.IntegrationTests/` subdirectory matching the module name (e2e tests). Ecosystems name test files after the class under test rather than after the framework — a .NET or JVM repo scanned with only the first six patterns yields empty test globs and reports success. These are best-effort at this stage and will be refined during Step 2 module deep-dives.

For each import in `cross_module_imports`:
- If the `imported_file` path matches another module's `owns_files.glob` → add to `imports_from_modules` for the importing module
- Otherwise → add to `imports_from_shared` for the importing module

Write the completed JSON to `{output_root}/blast-radius-map.json`.

**Mandatory final action — run the refresher (never ship LLM-guessed edges):**

The edges written above are the LLM's best-effort read of `module.ts` / import declarations — they are a starting point, not the deliverable. Division of labor: the LLM proposes boundaries and annotations (types, notes); the script computes every edge deterministically. Before this item is considered done, run:

```bash
python snapct/tools/blast_radius_refresh.py \
  --map {output_root}/blast-radius-map.json \
  --root {target_root} \
  --config snapct/config.yaml \
  --discover
```

(`{target_root}` is `project.target_root` from `snapct/config.yaml`.) `--discover` expands `project.module_patterns`/`project.module_exclusions` into boundary entries first, so coverage is complete before edges are computed — see `steps/step-00-discovery.md` for how those patterns get auto-detected.

Read the script's output:
- **Normal completion:** `imports_from_shared`/`imports_from_modules` are now fully script-computed and every edge carries `"evidence": "import"`; `analysis.edge_strategy` reads `"import-resolution"`. This is the expected outcome for TypeScript/JavaScript (and partially Go/Ruby) stacks.
- **Degraded-mode fallback (unsupported stack — Rails/Laravel/Symfony/.NET):** the script prints a "degraded mode" warning to stderr and exits 0. It still refreshes `test_files` and runs boundary discovery, but leaves `imports_from_shared`/`imports_from_modules` exactly as the LLM wrote them (tagged `"evidence": "declared"`), and sets `analysis.edge_strategy` to `"declared"`. In this case keep the LLM-traced edges as-is — do not re-run or "fix" them — and confirm during self-review (Step 1.3) that `analysis.edge_strategy` is indeed `"declared"` so consumers know the map is not import-verified. Recommend Carter's LLM edge tracing (`steps/step-05-blast-radius-refresh.md` § LLM scan approach by stack) if deeper coupling detail is needed for that stack.

After every 4–5 items, present a checkpoint to the user.

---

## Step 1.2b: AGENTS.md candidates (brownfield only)

Skip under `use_case: rewrite` (task `arch-2k` is `skipped`). Otherwise, once
`assessment-report.md` carries its completion marker and `modules/index.md` and
`blast-radius-map.json` are written, dispatch **one** sub-agent, SA-6, with
`snapct/steps/agents/phase2-sa-6-agents.md`. It writes `{output_root}/agents-candidates.md`:
under 40 short lines in the shape Snap's `snap-project-context` reads — cross-component rules,
frozen areas, runtime quirks, pitfalls — each citing its source.

- The file is a companion document, not a concept file: it is not indexed in `lake-index.yaml`.
- Show the user the returned summary. Do not ask them to review 40 lines here; `snap-project-context`
  puts each one in front of an engineer with its source.
- Lines marked `[NEEDS HUMAN INPUT]` are not questions for this phase. Leave them in the file.
- If the file ends with 40 or more items, send SA-6 back once to cut it. Do not trim it by hand.

---

## Step 1.3: Self-review

After all concept files are filled:

1. Read each file end-to-end.
2. Verify all Mermaid diagrams are syntactically valid.
3. Cross-reference checks (file/link existence, not `§N` addressing):
   - Brownfield: `agents-candidates.md` exists and has fewer than 40 items, and none of its lines is an overview or a stack list.
   - Every module referenced in `architecture/index.md`'s project structure has an entry in `modules/index.md`.
   - Every endpoint file under `api/endpoints/` is linked from the relevant module's flow in `modules/index.md`.
   - Every entity file under `data-model/entities/` appears in `data-model/index.md`'s ER diagram.
   - Every service in `architecture/index.md`'s service connectivity section appears in `architecture/deployment.md`'s deployment diagram.
   - **Folder completeness check:** Compare SA-1's `module_file_ownership` list against `modules/index.md`. Any directory in `module_file_ownership` that is absent from `modules/index.md` must be either: (a) added to `modules/index.md` with a `type` designation (`shared-utility`, `config`, `infrastructure`, etc.), or (b) explicitly excluded with a documented reason (e.g., `generated/` — auto-generated code, `vendor/` — vendored dependencies, `__mocks__/` — test fixtures). This catches pure utility/shared modules that have no HTTP endpoints and no database entities and would otherwise be silently omitted.
4. Present review summary with any gaps found.

---

# STEP 2: Module Deep-Dives

Only begin after Step 1 is verified by the user.

## Step 2.0: Plan the modules

List all modules identified in Step 1. Present to the user:

```
Output to user:
"I identified [N] modules for deep-dive documentation:
  1. orders — [brief description]
  2. payments — [brief description]
  ...

Which should I start with? Or should I do all of them? (default: all, most
complex first)
I recommend starting with the most complex one to establish the template,
then parallelizing the rest."
```

## Step 2.1: First module (collaborative)

Document the first module using `snapct/templates/module.template.md`. Dispatch **two sub-agents in parallel**:

| Sub-agent | Focus | Reads |
|-----------|-------|-------|
| Module SA-A | All endpoints, sequence diagrams, business logic, service layer, module flow | Controllers, services, DTOs, validators |
| Module SA-B | Entities, DB queries, module config, design patterns, error handling, testing | Models, repositories, config, test files |

Fill the module template section by section. This module's endpoints and entities are **links** to the already-generated `api/endpoints/*.md` and `data-model/entities/*.md` files, not re-embedded tables — see `snapct/templates/module.template.md`. Verify with user.

## Step 2.2: Remaining modules (parallel)

After the first module is verified, generate the rest. Dispatch up to 4–5 modules in parallel. Each sub-agent uses the first module's output as a format reference.

After each batch, present a checkpoint summary.

---

## Adapting for different project types

| Project type | Adjustments |
|-------------|-------------|
| **Monolith (no clear modules)** | Use top-level folders or functional areas as "modules." Organize by feature (auth, orders, reports) not by layer. |
| **Microservices** | One `architecture/index.md` for the system, one module doc per service. SA-2 must trace cross-service calls. |
| **Frontend app** | Replace "API list" with "Pages/Routes list" in `api/`. Replace "Database" with "State management" in `data-model/`. Add "Component hierarchy" to `architecture/index.md`. |
| **Multi-repo** | One `architecture/index.md` for the system. Module docs per repo. Sub-agents need filesystem access to all repos. |

---

## State management

See `SNAPCT.md — State management (canonical)` for the full instructions that apply to all phases.

---

## Output

When the phase finishes, run `python3 snapct/tools/lake_yaml.py write` (see `SNAPCT.md` § The lake file).

**Step 1 (architecture docs):**
- `{output_root}/architecture/index.md`, `architecture/patterns.md`, `architecture/deployment.md`, `architecture/coding-conventions.md`
- `{output_root}/data-model/index.md` + `data-model/entities/*.md`
- `{output_root}/api/index.md` + `api/endpoints/*.md`
- `{output_root}/modules/index.md`
- `{output_root}/blast-radius-map.json` (module ownership + cross-module imports + test globs — unchanged JSON schema)
- `{output_root}/assessment-report.md` (SA-5)
- `{output_root}/agents-candidates.md` (SA-6, brownfield only)
- `{output_root}/pii-log.md`

**Step 2 (module deep-dives):**
- `{output_root}/modules/[module-name].md` (one per selected module)

**State tracking:** Update `snapct/state.yaml` after every task; narrative goes to `state-manifest.md`'s audit log.

---

# End of Step 02 — Architecture
