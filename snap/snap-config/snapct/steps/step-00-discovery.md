# Step 00 — Pre-flight Discovery

## Goal

Before any analysis begins, Carter needs to know five things:
1. **Who** — who is running this, and how do they want the documents? (setup, offered)
2. **Which mode** — brownfield, rewrite or greenfield? (use case)
3. **Where** — which project should be analyzed? (target)
4. **How big** — what is actually in that tree? (repository map)
5. **What** — what tech stack is it built on? (stack + compatibility)

For `greenfield` (no code yet) questions 3 to 5 do not apply. Step B2 asks **where the planning documents are** instead.

Only the first is optional. It is asked first because an operator who has been asked their
name is in a conversation rather than a wizard.

This step runs on every first activation (when `config.yaml` is missing, `target_root` is unset, or `use_case` is unset; for `greenfield`, when `planning_root` is unset). It always asks the mode first, then detects the project, maps it with a script, and reads the stack out of that map, so the compatibility report can be framed in the right context.

The repository map (Step C.5) is what makes the rest of this step — and every sub-agent
dispatch in every later phase — cheap: one deterministic walk establishes file counts, LOC,
directory shape, manifests, entry-point candidates and module-boundary candidates, so no
model ever spends tokens re-deriving them by exploring the tree.

---

## Step A: Carter greeting

The greeting is defined in `snapct/agents/carter.md § Greeting` — display it now.

---

## Step A2: Setup — offered, never imposed

`init` scaffolds files. It does not meet anybody. Ask this once, on the first run in a
directory (`config.yaml` missing, or `preferences.operator_name` unset), and never again.

**Skip the whole thing in unattended mode** (`preferences.mode: unattended`) — take every
default below, write them, and say in one line that you did.

Output to user:
```
First run here. Two minutes of setup, or skip it and I'll use defaults?

  - What should I call you?
  - Where should the lake go? (default: ../_snap-output/context — next to your code, where Snap reads it in place)
  - How should the documents read? I default to plain English for a non-native
    reader, one idea per sentence, no marketing language. (snapct/writing-rules.md)

Say "skip" and I'll take the defaults for all three.
```

**Defaults, taken on "skip" and in unattended mode:** no name (address them as "you"),
`output_root: ../_snap-output/context`, `writing_rules: snapct/writing-rules.md`.
None of the three blocks a run. An operator who wants to start now should be able to.

Write what you get to `config.yaml`:

| Answer | Key |
|---|---|
| name | `preferences.operator_name` |
| output location | `preferences.output_root` |
| how documents should read | `preferences.writing_rules` |

Take them one at a time in conversation, not as a form. If they answer two and ignore the
third, write the two and move on.

The mode is not a setup question. Step B asks it, once, with the three modes spelled out.

**The name is for conversation and `config.yaml`. Nowhere else.** Use it when you talk to
them. It never appears in a generated concept file, in `state-manifest.md`, in the run log,
or in a run report. A PRD that says "as Aashish requested" is a document that cannot be
forwarded to a client, and forwarding these documents is the point of building them.
`check_lake.py` warns when it finds the name in a lake document, so this is not a matter
of remembering. It warns rather than blocks because plenty of names are also ordinary
words, and a check that fires on "mark the record as read" is a check people turn off.

**`preferences.goal` is context you carry, not a phase switch.** Step B asks for it as an optional follow-up. `use_case` decides which
documents get produced. The goal decides what you emphasise inside them and what you say
at a phase boundary — an assessment for a proposal wants the assessment report early and
in the operator's hands; an onboarding lake wants journeys and conventions to read well.
It never silently changes which documents are produced; that is `use_case`'s job, and it
is confirmed out loud.

---

## Step B: Mode — ask FIRST, before any scanning

Show the three modes in plain words. Do not use the old free-text question ("migration,
rewrite, onboarding, an assessment for a proposal"). Those are goals, and each fits inside
one of the modes.

```
Which kind of context lake do you need?

  A) Brownfield: you have code, and you will keep and change it.
     I read the code and write down what it does: features, rules,
     architecture, modules, and what else breaks when you change a part.
     Use it to add features, fix, onboard people, or migrate step by step.

  B) Rewrite: you have code, and you will build it again.
     I read the code and write down what the new system must still do:
     features, rules, journeys, APIs and data. It is your checklist for
     the new build. I skip modules and blast radius.

  C) Greenfield: there is no code yet.
     I read your Product Brief and FSDs and turn them into the same lake,
     so Snap has a page per feature before the first line of code.
     Snap keeps it up to date as code is built.

Not sure? Tell me what you want to do, and I will suggest one.
```

- **A → write `use_case: brownfield` to config.yaml**
- **B → write `use_case: rewrite` to config.yaml**
- **C → write `use_case: greenfield` to config.yaml**, then go to Step B2. Skip Steps C to E.
- **Not sure, or a goal in their own words → enter chat mode** (see carter.md `## Chat mode`). Suggest one mode, say why in one sentence, and write it only after the user confirms. "We need to break up the monolith" is A. "We're rewriting this in Go" is B. "We only have the specs so far" is C. "An assessment for a proposal" is A, unless they will rebuild, then B.

Then ask one optional follow-up: "Anything specific you will use it for? For example onboarding, or an assessment for a proposal." Write the answer to `preferences.goal`. Skip it on "no", on a blank answer, and in unattended mode.

A workspace with no code (none of the Step C indicator files, and no sibling project) is a hint toward C (greenfield). Offer it; do not pick it. `snapct init` in such a directory succeeds and changes nothing about this question.

Note: tool-backed security and supply-chain scanning (secrets, CVEs, SBOM, SAST, IaC) is
not a SnapCT use case and SnapCT never runs one. SA-5's assessment report covers migration
risk from reading the code, which is a different question from a scanner's.

---

## Step B2: Planning folder — greenfield only

Ask:

```
Where are your planning documents?
Give me a folder path, or point me to the folder.
```

The user can paste a path or name a folder in the conversation. A relative path is taken from the `snapct/` folder, like `output_root`; an absolute path also works.

Check that the folder exists and has files. List what is there, by file name and size, and ask the user to confirm it is the right folder. Do not read the documents yet. Reading starts at intake-0.

- **Folder missing or empty.** Say so and ask again. Do not create it unless the user chooses that.
- **No folder yet.** Ask where the user wants one and create it there. Pasted text is saved into it as notes, as step-01g-intake.md says.
- **`planning_root` already set** (a later run). Say what it is and ask "same folder as before?" (default: yes). The user can change it.

Write the confirmed value to `config.yaml` as `preferences.planning_root` (uncomment the key) straight away. There is no default and no fixed folder name.

**Unattended runs do not guess it.** With `planning_root` unset, stop. Write `[NEEDS HUMAN INPUT]` with the question to `state-manifest.md`, then say: "Where are your planning documents?" and the exact command to resume (set `preferences.planning_root` in `snapct/config.yaml`, then run the same prompt again). See `SNAPCT.md` § Unattended mode.

Greenfield runs also ask Step A2's setup questions. They do not run Steps C, C.5, C.6, D or E, and `target_root` stays unset.

---

## Step C: Target project discovery

Skip this step, and Steps C.5 to E, when `use_case = greenfield`.

Scan for the project to analyze.

**Check 1 — Are we already inside the target project?**

Look in the current directory for any of these project indicator files:
`Gemfile`, `package.json`, `requirements.txt`, `pyproject.toml`, `go.mod`, `pom.xml`, `build.gradle`, `composer.json`, `*.csproj`, `*.sln`, `Cargo.toml`

If found → we're inside the target project. Set `target_root: "."`.

**Check 2 — Scan sibling directories**

If no indicators found here, scan one level up: list all sibling directories and check each for the same indicator files. Present candidates:

```
I found these projects in nearby directories:

  1. ../recipe_app  (Gemfile — Ruby project)
  2. ../api-server  (package.json — Node.js project)
  3. ../mobile-app  (package.json — Node.js project)

Which project should I analyze? (Enter a number, or type a path):
```

Confirm with user, then write the confirmed path to `config.yaml` as `target_root`.

**Check 3 — Manual entry**

If nothing found or user wants a custom path: "Please provide the path to the project you'd like me to analyze:"

---

## Step C.5: Build the repository map (script)

With `target_root` confirmed, run `repo_map.py` once. Everything after this point in
discovery — and the scan-scope budget and reading lists in every later phase — reads its
output instead of exploring the tree.

```bash
python3 snapct/tools/repo_map.py \
  --root "<target_root>" \
  --output {output_root}/.cache/repo-map.json
```

- Where the platform supports background shell commands, start it in the background and
  continue with Step D's manifest reads while it finishes; otherwise run it in the
  foreground. It takes seconds even on a 100k-file tree, so either is fine.
- Add `--ignore <path>` if `.snapctignore` does not sit at `target_root`. Add
  `--module-patterns "<globs>"` when `config.yaml` already carries `project.module_patterns`
  and you want them validated against the real tree.
- Then read `{output_root}/.cache/repo-map.json`. The schema is documented in the script's
  docstring; the keys discovery uses are `totals`, `languages`, `dirs`, `manifests`,
  `entry_point_candidates`, `module_pattern_candidates` and `diagnostics`.

Then, once the map exists and the stack is known, extract the entry points themselves:

```bash
python3 snapct/tools/entry_points.py \
  --root "<target_root>" \
  --output {output_root}/.cache/entry-points.json
```

`repo_map.py` answers *which files probably declare entry points*; `entry_points.py` reads
those declarations and answers *which entry points, at which file and line*. It reuses the
framework the map already fingerprinted, so run it after the map, not before. Phase 1's
controller inventory starts from its output.

What comes back is **candidates with locations**, not an inventory, and the script is explicit
about why: the parsing is regex-level, so routes built in a loop, metaprogrammed controllers,
and paths assembled from constants are missed; convention-derived entries (Rails `resources`,
ABP application-service methods) are inferences from a naming convention, marked
`confidence: medium`. An unsupported or undetected framework returns `strategy: "unsupported"`
with an empty `entries` list — that is a clean result, not a failure. Its `diagnostics` array
follows the same rules as the map's, below.

**Fallback:** if `entry_points.py` cannot run, say so once and continue — Phase 1 builds its
inventory by scanning, exactly as it did before this script existed.

**Check `diagnostics` before anything else.** The script reports where its own convention
tables came up short on this codebase — a framework fingerprinted but no entry-point glob
matched, manifests present but no framework recognized, no module-boundary candidates across
a large tree. These are never errors and never stop the run; the map is valid and every
consumer has a fallback. They exist so a gap in SnapCT's tables is visible instead of silent:
an empty `entry_point_candidates.files` looks identical whether the repo genuinely has no
entry points or the glob table simply does not know this project's layout, and only the
second is worth reporting.

For each entry with `severity: warning` — from **either** script — append a row to
`state-manifest.md`'s **`## Tooling gaps`** section (`source: repo_map.py` or
`source: entry_points.py`, plus the entry's `code`, `severity`, `detail`, and
`context: disco-1b`). Then keep going — a warning changes nothing about how
discovery proceeds, it just gets recorded. `severity: info` entries are context for you, not
worth a row.

Say so plainly rather than hiding it:

```
Output to user:
"One thing to flag: the repo map's [framework] entry-point patterns matched nothing in
 this codebase, so I'll build the entry-point inventory from scratch rather than from a
 candidate list — no impact on the result, it just costs a bit more scanning. I've logged
 it under Tooling gaps in state-manifest.md; it's the kind of thing worth sending back to
 the SnapCT maintainers so the patterns learn this layout."
```

**Interpret, do not just relay.** The map is facts plus *candidates*. `manifests` and
`languages` are facts. `entry_point_candidates` and `module_pattern_candidates` are guesses
from a convention table and must be confirmed against the codebase before they reach
`config.yaml` — the script never claims completeness and neither should you.

**Fallback (state this once if it happens):** if `repo_map.py` cannot run — no Python
interpreter, an unreadable tree, a non-zero exit — say so in one line, then do Steps D and
onward the pre-map way: read the indicator files directly and explore the directory tree by
hand. Discovery still completes; it just costs more. Do not retry the script more than once.

Report the shape to the user before moving on:

```
Output to user:
"Mapped [target_root]: [N] files, [M] LOC across [K] top-level directories.
 Dominant languages: [.ts 2,725 files | .rb 890 | …].
 Manifests found: [package.json, Gemfile, …].
 Map cached at {output_root}/.cache/repo-map.json — every later phase reads it
 instead of re-walking the tree."
```

---

## Step C.6: Recon gate — can SnapCT actually handle this repo? (script)

**This gate is mandatory on a fresh build and it blocks.** Everything before this
point is reversible: the target has been identified and the tree has been walked,
but no config.yaml, no state.yaml and no lake exist yet. This is the last moment
where stopping costs nothing.

```bash
python snapct/tools/recon.py --root [target_root]
```

Zero dependencies, seconds to run, writes nothing anywhere. It re-runs the
mapping tools and then asks the two questions the rest of step-00 assumes the
answer to:

- **Will SnapCT's tools understand this stack?** A tool that finds *nothing*
  says so loudly. A tool that finds *a little* says nothing at all — two Express
  routes in a GraphQL monorepo come back as `confidence: high` with an empty
  diagnostics array. recon counts entry points a second way, from evidence the
  parsers do not use, and reports the gap.
- **How should this build be run?** One sitting or phase by phase, all module
  boundaries or a chosen subset, the blast-radius script or Carter's LLM edge
  tracing.

### Acting on the result

| Exit | Meaning | What to do |
|---|---|---|
| 0 | go | Continue to Step D. Carry the recon strategy into Step F's summary. |
| 1 | **blocking findings** | **Stop. Do not continue to Step D.** |
| 2 | could not run | Not a blocker. Say so once, note it in `state-manifest.md` § Tooling gaps, and continue — this is the same fallback every script in `snapct/tools/` has. |

On exit 1, present the findings and the recommended strategy, then ask:

```
Output to user:
"Recon found [N] blocking issue(s) that would make this build worse than it
 needs to be:

   [code]: [detail]
   → [hint]

 [If any finding has an owner of `snapct`:]
 Some of these are gaps in SnapCT itself, not in your codebase. They will recur
 on every repo of this shape until they are fixed upstream:
   - [snapct_change]

 I can:
   1. Stop here so these get fixed first (recommended)
   2. Proceed anyway — the lake will be built on known-incomplete input, and I
      will record that decision and its reason in state-manifest.md

 Which?"
```

**Never choose option 2 on the user's behalf.** Proceeding past a blocking
finding requires the human to say so explicitly in this conversation. If they do:
write the approval, the finding codes it covers, and the stated reason to
`state-manifest.md` § Tooling gaps before continuing, so the lake carries a
record of what it was built on top of.

Every `snapct_change` in the report belongs in § Tooling gaps whether the build
proceeds or not — that section exists so a gap in SnapCT's tables stops being
silent and can be reported upstream.

**Resuming an existing build skips this gate.** It answers a question about
starting, and the answer was already given.

---

## Step D: Tech stack detection

Detect the stack from the repository map, not by globbing the tree: `manifests` already
lists every indicator file with its path, and `languages` already ranks the extensions by
volume. Read only the manifests the table below actually needs, and stop at the first match.

If the map is unavailable (Step C.5 fallback), find the indicator files yourself from
`target_root` and continue with the same table.

A note on what `languages` settles for free: it tells you the real primary language by
volume, which catches the case where a repo has a `package.json` at the root but is 90 %
Python, and it tells you when a "single-stack" repo is actually polyglot — both worth
confirming with the user before the compatibility report in Step E.

### Detection rules

Locate each indicator file by its entry in the map's `manifests` array (which carries the
real path, so a manifest nested in a multi-repo workspace is found without a search).

| Indicator File | What to read | Stack → Framework |
|---------------|--------------|-------------------|
| `Gemfile` | Grep for `gem ['"]rails['"]` | Ruby → Rails |
| `Gemfile` | Grep for `gem ['"]sinatra['"]` | Ruby → Sinatra |
| `Gemfile` | No rails/sinatra | Ruby → Rack (generic) |
| `package.json` | `dependencies["next"]` | TypeScript/JS → Next.js |
| `package.json` | `dependencies["@nestjs/core"]` | TypeScript/JS → NestJS |
| `package.json` | `dependencies["express"]` | JavaScript → Express |
| `package.json` | `dependencies["fastify"]` | JavaScript → Fastify |
| `package.json` | No known framework | JavaScript → Node.js (generic) |
| `requirements.txt` / `pyproject.toml` | Contains `django` | Python → Django |
| `requirements.txt` / `pyproject.toml` | Contains `fastapi` | Python → FastAPI |
| `requirements.txt` / `pyproject.toml` | Contains `flask` | Python → Flask |
| `requirements.txt` / `pyproject.toml` | Contains `web.py` or `webpy` | Python → Web.py |
| `requirements.txt` / `pyproject.toml` | No known framework | Python → generic |
| `go.mod` | Present | Go → Go (net/http or detected) |
| `pom.xml` / `build.gradle` | Contains `spring-boot` | Java → Spring Boot |
| `pom.xml` / `build.gradle` | No Spring | Java → generic Maven/Gradle |
| `composer.json` | Contains `laravel/framework` | PHP → Laravel |
| `composer.json` | Contains `symfony/symfony` | PHP → Symfony |
| `composer.json` | No known framework | PHP → generic |
| `*.csproj` / `*.sln` | Contains `Volo.Abp` (or an `abp.json` / `*.abpsln` is in `manifests`) | .NET → ABP Framework |
| `*.csproj` / `*.sln` | Contains `Microsoft.AspNetCore` or `Microsoft.NET.Sdk.Web` | .NET → ASP.NET Core |
| `Cargo.toml` | Present | Rust |
| `serverless.yml` / `serverless.yaml` | Present, `plugins:` contains `serverless-appsync-plugin` | Node/Python → **Serverless Framework + AWS AppSync (GraphQL)** |
| `serverless.yml` / `serverless.yaml` | Present, no AppSync plugin | Node/Python → **Serverless Framework (AWS Lambda)** |

**A serverless repo often has no root framework manifest at all.** Entry points are
declared per service in `serverless_config/functions.yml` (`events:` blocks) and, for
AppSync, in `resolvers.yml` / `appsync.yml`. A monorepo may carry dozens of
`serverless.yml` files and no single one at the root — look for them at any depth before
concluding the stack is unrecognised. The repo that prompted this row had 44.

Check ABP before plain ASP.NET Core: an ABP project routinely references only `Volo.Abp.*`
packages and never names `Microsoft.AspNetCore` in its `.csproj`, so an ASP.NET-first test
mis-detects it. `repo_map.py` applies the same precedence — its
`entry_point_candidates.framework` will already say `abp` when it applies, and that is a
candidate for you to confirm, not a verdict.

### Version extraction

| Framework | Where to find version |
|-----------|----------------------|
| Rails | `Gemfile.lock` — line starting `rails (` |
| Ruby | `.ruby-version` file, or `Gemfile` `ruby '...'` directive |
| Node.js | `package.json` → `engines.node`, or `package.json` → framework dep version |
| Python | `pyproject.toml` → `python_requires`, or `.python-version` |
| Java | `pom.xml` → `<java.version>`, or `build.gradle` → `sourceCompatibility` |
| .NET | `*.csproj` → `<TargetFramework>`; solution-wide values often live in `Directory.Build.props` / `common.props` (both in `manifests`) |
| ABP | any `.csproj` → the `Volo.Abp.*` `PackageReference` version; `abp.json` → `version` |
| Go | `go.mod` → `go` directive |

### Write to config.yaml

```yaml
project:
  language: "[detected]"
  language_version: "[detected or 'unknown']"
  framework: "[detected]"
  framework_version: "[detected or 'unknown']"
  target_root: "[confirmed path]"
```

Also write `stack_hints` appropriate for the detected framework using the table below.

### Auto-detect module boundary patterns (`project.module_patterns`)

Used by `blast_radius_refresh.py --discover` (step-02 item 16, step-05) to make boundary coverage complete by construction instead of curated-only.

**Start from the map.** `repo-map.json`'s `module_pattern_candidates` already holds the globs
whose parent directory actually contains several code-bearing subdirectories, matched at any
depth — so a multi-repo workspace (`backend/src/modules/*`, `frontend/src/features/*`) and a
.NET/ABP microservice solution (`services/*`, `apps/*`, `gateways/*`) come back as readily as
a single-repo `src/modules/*`. The list is ordered shallowest-first and is *candidates*: open
two or three of the matched directories and confirm each really is a bounded feature area
before writing it to `config.yaml`. Drop the ones that turn out to be layer folders
(`src/utils/*`, `src/types/*`) rather than boundaries.

Only if `module_pattern_candidates` is empty (or the map is unavailable) fall back to looking
for these conventions by hand, and to the existing `blast_radius_refresh.py --discover` flow
for expansion:

| Convention found | `module_patterns` entry |
|---|---|
| `src/modules/*` (NestJS, Express-with-modules) | `"src/modules/*"` |
| `src/bg-modules/*`, `src/background/*`, `src/jobs/*` (background/worker modules alongside a main module tree) | add as an additional pattern |
| `app/*` where each subdir is a bounded feature (Rails engines, some Go layouts) | `"app/*"` (still useful for boundary discovery even if the script runs in degraded mode for edges — see step-02 item 16) |
| `src/features/*` (Next.js/React feature-folder convention) | `"src/features/*"` |
| `services/*`, `apps/*`, `gateways/*` (ABP / .NET microservice solution templates) | add each that holds several service directories |
| `src/*` where each subdir is a solution project (.NET layered solution: `*.Domain`, `*.Application`, `*.HttpApi`) | `"src/*"` — layers, not features, but still the boundary set worth documenting for a .NET solution |
| No clear per-module directory convention (monolithic `src/` with flat files) | leave `module_patterns: []` — discovery has nothing to expand |

For multi-repo setups (§ Multi-Repo Setup in README), list one pattern per repo, e.g. `["backend/src/modules/*", "frontend/src/features/*"]`.

Write to config.yaml:

```yaml
project:
  module_patterns:
    - "src/modules/*"
    - "src/bg-modules/*"
  module_exclusions: []   # ask the user during Step F if any discovered dirs are generated/vendored/fixtures
```

`module_exclusions` starts empty — populate it later (or during the Step F confirmation) with `{pattern, reason}` entries for any directory that matches a pattern but should not become a boundary (generated code, mocks, vendored dependencies).

### stack_hints by framework

| Framework | `entry_points` | `schema` | `auth` | `autoloading` | `frontend` |
|-----------|---------------|---------|--------|--------------|-----------|
| Rails 6+ | `config/routes.rb` | `db/schema.rb` | `app/models/user.rb` (Devise) | `zeitwerk` | `app/views/`, Hotwire/Turbo |
| Rails < 6 | `config/routes.rb` | `db/schema.rb` | `app/models/user.rb` | `classic` | `app/views/` |
| Sinatra | `app.rb` / `config.ru` | `db/schema.rb` | inline middleware | `none` | `views/` |
| NestJS | `*.controller.ts` | `*.entity.ts` | `*.guard.ts` / `*.strategy.ts` | `none` | `—` |
| Next.js | `pages/api/**` / `app/api/**` | `prisma/schema.prisma` or ORM | `middleware.ts` / NextAuth | `none` | `pages/` / `app/` |
| Express | `routes/*.ts` / `router.ts` | ORM entity files | `middleware/auth.ts` | `none` | `—` |
| Django | `*/urls.py` | `*/models.py` | `settings.AUTH_USER_MODEL` | `none` | `templates/` |
| FastAPI | `main.py` / `routers/*.py` | `models.py` / `schemas.py` | `dependencies.py` / `security.py` | `none` | `—` |
| Flask | `app.py` / `routes/*.py` | `models.py` | `flask_login` / decorators | `none` | `templates/` |
| Spring Boot | `*Controller.java` | `*Entity.java` / `*.hbm.xml` | `SecurityConfig.java` | `Spring DI (@Autowired)` | `—` |
| Laravel | `routes/web.php` + `routes/api.php` | `database/migrations/` | `app/Models/User.php` | `composer PSR-4` | `resources/views/` |
| Symfony | `src/Controller/` | `src/Entity/` | `config/packages/security.yaml` | `composer PSR-4` | `templates/` |
| ASP.NET Core | `Controllers/` | `Data/*.cs` / migrations | `Program.cs` DI registrations | `.NET DI container` | `wwwroot/` / Razor |
| ABP Framework | `*AppService.cs` + `*Controller.cs` | `*.EntityFrameworkCore/` + `Migrations/` | `*.HttpApi.Host/Program.cs`, `IdentityService` | ABP modules — `*Module.cs` + `[DependsOn]` | `*.Blazor/` / `*.Web/` / Razor |
| Go (net/http) | `main.go` / `router*.go` | `*.go` struct types | `middleware/*.go` | `none` | `—` |
| Serverless + AppSync | `**/*.graphql` schema + `serverless_config/functions.yml` | ORM schemas in a shared package (e.g. `packages/schema/`) | AppSync `authentication:` block; Lambda authorizers | `none` | `—` |

---

## Step E: Stack compatibility check — framed by use case

Run AFTER goal is confirmed (Step B), so you can suppress irrelevant warnings.

### Compatibility matrix

| Stack | PRD | Arch (LLM) | Modules | Blast Radius (script) | Notes |
|-------|-----|------------|---------|----------------------|-------|
| Rails 6+ | ✅ Full | ✅ Full | ✅ Full | ❌ Script N/A | Zeitwerk autoloading — use LLM step-05 |
| Rails < 6 | ✅ Full | ✅ Full | ✅ Full | ⚠️ Partial | `require` used but coverage limited |
| Express / NestJS | ✅ Full | ✅ Full | ✅ Full | ✅ Full | TS path aliases via tsconfig |
| Next.js | ✅ Full | ✅ Full | ✅ Full | ✅ Full | |
| Django | ✅ Full | ✅ Full | ✅ Full | ❌ Script N/A | Use LLM step-05 |
| FastAPI | ✅ Full | ✅ Full | ✅ Full | ❌ Script N/A | Use LLM step-05 |
| Flask | ✅ Full | ✅ Full | ✅ Full | ❌ Script N/A | Use LLM step-05 |
| Web.py | ✅ Full | ✅ Full | ⚠️ Limited | ❌ Script N/A | Minimal framework; few conventions to extract |
| Spring Boot (Java) | ✅ Full | ✅ Full | ✅ Full | ❌ Script N/A | Annotation-driven wiring; use LLM step-05 |
| Spring Boot (Kotlin) | ✅ Full | ✅ Full | ✅ Full | ❌ Script N/A | Same as Java |
| Laravel (PHP) | ✅ Full | ✅ Full | ✅ Full | ❌ Script N/A | Eloquent ORM similar to AR; use LLM step-05 |
| Symfony (PHP) | ✅ Full | ✅ Full | ✅ Full | ❌ Script N/A | Use LLM step-05 |
| ASP.NET Core (.NET) | ✅ Full | ✅ Full | ✅ Full | ❌ Script N/A | DI container wiring not in imports; use LLM step-05 |
| ABP Framework (.NET) | ✅ Full | ✅ Full | ✅ Full | ❌ Script N/A | Endpoints are auto-exposed from `*AppService.cs`, not only controllers — say so when presenting PRD coverage. Module wiring lives in `[DependsOn]` attributes, not imports; use LLM step-05 |
| Go (net/http) | ✅ Full | ✅ Full | ✅ Full | ⚠️ Partial | Import detection only; no path resolution |
| Serverless + AppSync (TS/JS) | ✅ Full | ✅ Full | ✅ Full | ✅ Full | Entry points come from three surfaces at once — GraphQL schema, `functions.yml` `events:` blocks, and any framework routes. `entry_points.py` reads all three and reconciles a Lambda that implements a resolver into the operation it backs. Blast radius works via workspace package-name resolution, not tsconfig path aliases |

### How to present the report

**If `use_case = rewrite`:** Suppress blast-radius warnings entirely — they're irrelevant.

```
Stack compatibility: [Framework] [Version] on [Language] [Version]

  ✅ PRD extraction — fully supported
  ✅ Architecture (data model + API contracts) — fully supported
  ✅ Verification (FR coverage check) — fully supported

  [Only show blast-radius note if use_case = brownfield]
```

**If `use_case = brownfield`:** Surface all limitations.

```
Stack compatibility: Rails 7.0.6 on Ruby 3.1.2

  ✅ PRD extraction — fully supported
  ✅ Architecture documentation — fully supported
  ✅ Module deep-dives — fully supported
  ⚠️  Blast-radius Python script — NOT supported for Rails 6+
      Reason: Zeitwerk autoloading means classes are wired by file-path
      convention, not require statements. The script finds almost nothing.
      Mitigation: Use Carter (LLM step-05) for blast-radius analysis.
                  Tell me: "refresh blast radius" and I'll handle it.
```

---

## Step F: Config confirmation + pre-flight summary

After writing config.yaml, show the user a summary and ask to proceed:

```
Pre-flight complete. Here's what I found:

  Project:    [ProjectName]
  Location:   [target_root]
  Stack:      [Framework] [Version] on [Language] [Version]
  Size:       [N] files, [M] LOC  (from repo-map.json; "not mapped" if Step C.5 fell back)
  Goal:       [Brownfield / incremental migration | Full rewrite]

  Config written to: snapct/config.yaml
  Repo map:          {output_root}/.cache/repo-map.json
  Entry points:      {output_root}/.cache/entry-points.json  ([N] candidates, or "unsupported")

  Phases I'll run:
  [For brownfield:]
    ✓ Phase 1: PRD (full)
    ✓ Phase 2: Architecture (full — 7 documents + assessment)
    ✓ Phase 3: Modules (you'll select which ones after Phase 2)
    ✓ Phase 4: Verification
    ○ Phase 5: Guides (optional — I'll ask after verification; default: skip)
    ✓ Step 5: Blast radius (on demand)

  [For greenfield (no Project, Location, Stack or Size lines; show "Planning folder: [planning_root]" and "[N] files found" instead):]
    ✓ Intake: planning documents to PRD set and feature pages
    — Phase 2: Architecture (skipped — no code)
    — Phase 3: Modules (skipped — no code)
    ✓ Phase 4: Verification (partial — checks that need no code)
    — Phase 5: Guides (skipped)
    — Step 5: Blast radius (skipped)

  [For rewrite:]
    ✓ Phase 1: PRD (full — FRs + user journeys)
    ✓ Phase 2: Architecture (partial — data model + API contracts only)
    — Phase 3: Modules (skipped — not needed for rewrite)
    ✓ Phase 4: Verification (FR coverage % is your exit gate)
    ○ Phase 5: Guides (optional — thinner without module docs; default: skip)
    — Step 5: Blast radius (skipped)

Before I start Phase 1 (greenfield: intake), would you like to:
  1) Proceed — I'll begin the PRD extraction now (greenfield: the intake scan)
  2) Review or correct the config
  3) Discuss the approach first

Your call (or just say 'go'):
```

---

## Step G: Configure state.yaml

Once the user confirms, update `snapct/state.yaml`:
- Set `use_case`, `target_root`, `framework` in manifest metadata
- Mark disco-0, disco-1, disco-1b, disco-2 and disco-3 as `done` (disco-1b is `skipped` with
  a note if Step C.5 fell back — discovery still completed, just without the map)
- Mark `disco-4` as `done` after phase plan is configured
- For `use_case = rewrite`: mark arch-1a, arch-1d, arch-2a, arch-2b, arch-2e, arch-2f, arch-2g, arch-2h, arch-2i, arch-2j, arch-2k as `skipped`; mark all module tasks as `skipped`
  Note: arch-1b (SA-2), arch-1c (SA-3), and arch-1e (SA-5) are NOT skipped — SA-5 runs with rewrite framing ("do not carry forward" checklist)
- For `use_case = brownfield`: no arch-* tasks skipped — every phase runs.
- For `use_case = greenfield`: set `use_case` and leave `target_root` unset. Mark disco-0 `done`. Mark disco-1, disco-1b, disco-2 and disco-3 `skipped` with the note "greenfield". Mark every prd-*, arch-*, mod-* and how-* task `skipped`. Leave the intake-* tasks `pending`.
- For `use_case = brownfield` or `rewrite`: mark every intake-* task `skipped`. A brownfield user who has planning documents and later says `intake` gets no new question here beyond the planning folder (asked in intake-0, as for greenfield): intake sees a lake with feature pages and no `prd/sources.md` and runs in merge mode (`step-01g-intake.md` → Merge mode). Set the intake-* tasks to `pending` for that run.
- Proceed to Phase 1 (greenfield: step-01g-intake.md).

Also update `snapct/config.yaml`'s `phases:` block to match (this drives `SNAPCT.md`'s own
phase-active checks, independent of the state.yaml task list above — both must agree):
- For `use_case = rewrite`: `prd: true`, `architecture: true` (partial — step-02 handles its
  own skip logic), `modules.selected: []`, `verification: true`, `blast_radius: false`
  (unchanged from today's behavior).
- For `use_case = brownfield` (or not set): `prd: true`, `architecture: true`,
  `verification: true`, `blast_radius: true`.
- For `use_case = greenfield`: `prd: false`, `architecture: false`, `modules.selected: []`,
  `verification: true`, `blast_radius: false`.

---

## Critical rules for this step

0. **Greenfield has no target.** Never scan for a project, run `repo_map.py` or `recon.py`, or check a stack for `use_case = greenfield`. Ask for the planning folder (Step B2) instead.
1. **Always ask goal (Step B) before scanning (Steps C–E).** The compatibility report (Step E) must be framed by the confirmed use case.
2. **Never start scanning without user confirmation.** Always confirm `target_root` before reading the project — including before running `repo_map.py`, which reads the whole tree.
3. **Write config.yaml incrementally.** Write `use_case` after Step B, `target_root` after Step C, stack fields after Step D. Never batch it all at the end.
4. **Map once, read many.** `repo_map.py` and `entry_points.py` each run exactly once per run, in Step C.5. Later phases read `{output_root}/.cache/repo-map.json`; they never re-run the script and never re-walk the tree to re-derive what it already contains.
5. **Candidates are not conclusions.** `entry_point_candidates` and `module_pattern_candidates` go into `config.yaml` only after you have opened enough of the matched files to confirm them.
6. **Chat mode is always available.** If the user says "let's discuss" or "not sure" at any point, pause and enter discussion mode before proceeding.
