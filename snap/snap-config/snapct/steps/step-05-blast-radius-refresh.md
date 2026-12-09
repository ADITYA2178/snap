# Step 05 — Blast Radius Refresh: Refreshing the Cross-Module Import Map

## Purpose

Refresh the cross-module import sections of `{output_root}/blast-radius-map.json` without re-running the full workflow. Run this before a major PR, module extraction, or refactor that touches shared utilities.

**What this step refreshes:** `imports_from_shared` and `imports_from_modules` for every module.

**What this step does NOT change:** `owns_files` globs, `test_files` globs, `generated` metadata (only updated after this step completes). Module boundary definitions are stable — they require deliberate re-discovery via step-02 if the project structure changes significantly.

---

## When to run

| Trigger | Run? |
|---------|------|
| PR touches a shared utility file (`src/common/`, `src/shared/`, etc.) | Yes |
| PR moves or renames a file across module boundaries | Yes |
| PR adds a new cross-module dependency | Yes |
| PR makes changes within a single module only | No |
| Full step-02 was just run | No (already fresh) |

---

## Prerequisites

- `{output_root}/blast-radius-map.json` must exist (run step-02 first to generate it)
- Read access to the codebase

---

## Process

### Step 0: Stack check — choose the right approach

Before doing anything, read `config.yaml` for `framework` and `language`.

```
IF framework is Rails 6+ (Zeitwerk autoloading):
  Do NOT scan for require/require_relative statements — they are absent by convention.
  An import-statement scan will return a near-empty map that silently misrepresents all coupling.
  → Use the LLM approach: see § LLM scan approach by stack → Rails

IF framework is Laravel or Symfony (PHP, PSR-4 autoloading):
  Do NOT scan for require/use statements to determine module coupling.
  Coupling is in Eloquent relationships, service providers, and facade registrations.
  → Use the LLM approach: see § LLM scan approach by stack → Laravel / Symfony

IF framework is ASP.NET Core, ABP, or any other .NET stack:
  Do NOT scan using/import statements — a C# `using` names a namespace, not a file.
  Coupling is in DI container registrations, and on ABP it is declared outright.
  → Use the LLM approach: see § LLM scan approach by stack → ASP.NET Core

IF framework is TypeScript, JavaScript, NestJS, Next.js, Express, Fastify:
  PREFER the Python script — it is faster, cheaper, and deterministic:
    Run: python snapct/tools/blast_radius_refresh.py \
           --root [target_root] \
           --map {output_root}/blast-radius-map.json
    If it succeeds (exit code 0): done — skip Steps 1–5, report the script output.
    If it fails or is unavailable: fall back to LLM scan (Steps 1–5 below).

IF framework is Go, Django, FastAPI, Flask, Spring Boot (Java/Kotlin):
  Use LLM scan (Steps 1–5 below).
  Note in the final report: "Coverage is partial — import resolution is best-effort for this stack."
```

### Step 1: Load existing map

Read `{output_root}/blast-radius-map.json`. Extract:
- The module list (keys of `module_boundaries`)
- The `owns_files.glob` for each module — these are the boundaries used for scanning

Do not re-derive module boundaries. The globs in the existing map are authoritative for this run.

```
Output to user:
"Blast radius refresh starting.
 Loaded [N] modules from blast-radius-map.json.
 Module globs: [list module names and globs]
 Scanning for cross-boundary imports..."
```

### Step 2: Scan cross-boundary imports

For each module, scan all files matching its `owns_files.glob` for import/require/from statements that reference files **outside** that module's glob.

**What counts as cross-boundary:**
- Imports from `src/common/`, `src/shared/`, or any path matching another module's glob
- Relative imports that resolve to a path outside the module directory

**What to skip:**
- Imports from `node_modules` (third-party dependencies)
- Intra-module imports (file A in module X imports file B in module X)
- Type-only imports where the resolved file is a `.d.ts` declaration file in node_modules

**Language-specific import patterns to scan:**

| Language | Patterns |
|----------|---------|
| TypeScript/JavaScript | `import ... from '...'`, `require('...')`, `import('...')` |
| Python | `from ... import ...`, `import ...` |
| Go | `import "..."` |
| Java/Kotlin | `import ...` |
| Ruby | `require '...'`, `require_relative '...'` |

For each cross-boundary import found, record:
```json
{
  "file": "<resolved absolute path of the imported file>",
  "imported_by": ["<path of the file doing the importing>"]
}
```

Group by destination (shared files go into `imports_from_shared`, files in another module's glob go into `imports_from_modules`).

### Step 3: Classify imports

For each discovered cross-boundary import, determine where the imported file belongs:

- **Shared/utility** (not owned by any specific module) → `imports_from_shared`
- **Owned by another module** → `imports_from_modules` with `"module"` field set to that module's name and `"via"` set to the imported file path

If an imported file does not match any module's glob and is not in a shared directory, flag it as `"module": "[unknown — needs review]"`.

### Step 4: Rewrite the map

Update `blast-radius-map.json` in place:
- Replace `imports_from_shared` for each module with the freshly scanned values
- Replace `imports_from_modules` for each module with the freshly scanned values
- Update `generated` to today's date
- Update `source_commit` to the current HEAD commit hash (if accessible via git)
- Do NOT modify `owns_files`, `test_files`, or `scope_note`

### Step 5: Report

```
Output to user:
"Blast radius map refreshed.

 Changes detected:
   - [N] new cross-module imports added
   - [N] stale imports removed
   - [N] modules had no changes

 Modules with the most shared dependencies:
   1. [module-name]: [N] shared imports
   2. [module-name]: [N] shared imports
   ...

 Unknown import destinations (needs review):
   [list any imports that could not be classified, or 'none']

 Updated: {output_root}/blast-radius-map.json"
```

---

## Output

- `{output_root}/blast-radius-map.json` — updated in place (only `imports_from_shared`, `imports_from_modules`, `generated`, `source_commit` fields change)
- Run `python3 snapct/tools/lake_yaml.py write` afterwards so `lake.yaml` carries the new commit (see `SNAPCT.md` § The lake file)

---

## State management

This step does not update `snapct/state.yaml` — it is a utility operation, not a context lake generation step. It can be run any number of times.

---

## LLM scan approach by stack

Used when the Python script is not applicable. For each autoloading stack, Carter traces coupling
through the mechanisms the framework actually uses rather than through import statements.

### Rails (Zeitwerk)

Zeitwerk autoloads by file-path convention — no `require` calls exist. Trace coupling through:

| Mechanism | Where to scan | What to record |
|-----------|--------------|----------------|
| AR associations | `app/models/*.rb` — `has_many`, `belongs_to`, `has_one`, `habtm`, `has_many :through` | `model → associated_model` (+ join table if `:through`) |
| Concern inclusions | All `*.rb` — `include`, `extend`, `prepend ModuleName` | `including_class → concern_module` |
| Delegate chains | All `*.rb` — `delegate :method, to: :assoc` | `delegating_class → target_association` |
| Controller inheritance | `app/controllers/*` — `before_action`, `helper_method`, `rescue_from` | `controller → base_class + shared behavior` |
| Service dependencies | `app/services/`, `app/queries/` — direct AR class refs (`Model.where`, `Model.find`) | `service_class → model_class` |

Map to `imports_from_modules` (association targets) and `imports_from_shared` (concerns, base classes).
Add to map: `"source": "LLM-Rails-scan"`.

### Laravel / Symfony (PHP)

Eloquent and service-provider patterns replace import statements. Trace coupling through:

| Mechanism | Where to scan | What to record |
|-----------|--------------|----------------|
| Eloquent relationships | `app/Models/*.php` — `hasMany`, `belongsTo`, `hasOne`, `belongsToMany`, `hasManyThrough`, `morphTo`, `morphMany` | `model → related_model` |
| Service Provider bindings | `app/Providers/` — `bind(I::class, C::class)`, `singleton(...)` | `interface → implementation` |
| Facade usage | All `*.php` — `DB::`, `Cache::`, `Mail::`, `Queue::`, `Storage::` | `class → facade` |
| Symfony services | `config/services.yaml`, `config/packages/` | service bindings and package wiring |

Add to map: `"source": "LLM-Laravel-scan"`.

### ASP.NET Core (.NET)

DI container registrations define coupling — not `using` statements. Trace coupling through:

**Look for the declared graph first.** On ABP and on any solution built from project
references, the team has already stated its module dependencies and you are reading them
rather than inferring them. Those edges are worth more than anything traced out of DI
wiring, and they are cheap — two file patterns, no reasoning about container lifetimes.

| Mechanism | Where to scan | What to record |
|-----------|--------------|----------------|
| **ABP module dependencies** | `*Module.cs` classes deriving from `AbpModule` — `[DependsOn(typeof(OtherModule))]` | `module → module`, one edge per type named. Record `evidence: declared` |
| **Project references** | `*.csproj` — `<ProjectReference Include="..\Other\Other.csproj" />` | `project → project`. Record `evidence: declared`. Broader than the module graph and a useful cross-check against it |
| DI registrations | `Program.cs`, `Startup.cs`, `*Module.cs` `ConfigureServices` — `AddScoped<I,C>()`, `AddSingleton<...>()`, `AddTransient<...>()` | `interface → implementation` |
| Constructor injection | All class constructors — injected interface parameters | `consumer_class → injected_interface → resolved_implementation` |
| Direct instantiation | All `*.cs` — `new ServiceName(...)` bypassing DI | `caller → class` — flag as tight coupling |

If the declared graph and the DI trace disagree — a module injecting a type from a module it
does not declare a dependency on — **that is a finding, not a discrepancy to reconcile.** It
means the dependency is real and undeclared, which is exactly what a migration needs to know.
Record both edges and say so.

Add to map: `"source": "LLM-DotNet-scan"`.

---

## If blast-radius-map.json does not exist

```
Output to user:
"blast-radius-map.json not found in {output_root}/.
 This file is generated during step-02 (Architecture).
 Please run step-02 first, then re-run this step."
```

---

# End of Step 05 — Blast Radius Refresh
