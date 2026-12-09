# Step 04 — Verification: Context Lake Cross-Check

## Role

Read-only verification agent. Cross-check all generated context lake concept files for consistency, completeness, and contradictions. **Never edit any document.** Produce a `{output_root}/verification-report.md` that surfaces issues for human resolution.

> **Log tooling gaps as you go.** Verification is where a script's shortfall finally
> becomes visible as a coverage number — an FR percentage held down by an entry-point
> inventory that started thin, orphan IDs from a map that could not resolve. Where a finding
> traces back to a script rather than to the lake, append it to `state-manifest.md`
> § Tooling gaps (see `SNAPCT.md` § State management) as well as reporting it here.

**Read-only means this step does not fix what it finds — it does not mean the finding stops here.** A contradiction between two documents is a write-back candidate: record it in `.snapct/write-back-register.md` and resolve it through [`step-08-write-back.md`](./step-08-write-back.md), which is the step permitted to edit earlier-phase documents. Run step-08 to exhaustion **before** this step, so verification reports genuine contradictions rather than write-backs nobody applied yet.

Every check below is addressed by **concept file path + frontmatter**, not by `file.md §N`. A
finding names the concept file(s) involved (e.g. `prd/personas/manager.md`,
`data-model/entities/order.md`) rather than a section number.

---

## Use-case gate

Read `config.yaml` for `use_case` before loading any documents.

```
IF use_case = "rewrite":

  Skip checks: CC-B01, CC-B02, CC-B03, CC-B04, CC-B05, CC-B06, CC-B07, CC-B08, CC-B09, CC-B10
  (These check architecture/, architecture/deployment.md, architecture/coding-conventions.md,
   modules/index.md, and blast-radius-map.json — none of which are generated in rewrite mode.)

  Required inputs for rewrite mode:
    {output_root}/prd/index.md, prd/personas/*.md, prd/product-journeys/*.md, features/*.md, prd/product-rules.md
    {output_root}/prd/entry-point-inventory.md
    {output_root}/data-model/index.md + data-model/entities/*.md
    {output_root}/api/index.md + api/endpoints/*.md
    {output_root}/assessment-report.md  (SA-5 with rewrite framing — warning if absent)

  Run checks: CC-A01 through CC-A09, CC-C01, CC-C01b, CC-C02, CC-C03, CC-C04
  Plus rewrite-specific: CC-R01 (FR exit gate) and CC-R02 (assessment framing) — see section D below.
  Exit gate: CC-R01 must PASS (FR coverage ≥ 95%) before the context lake is baseline-ready.

IF use_case = "greenfield":

  The lake was written by intake from planning documents. There is no code, no entry-point
  inventory, no architecture, no data model, no API and no modules.

  Skip checks: CC-A01 to CC-A08, CC-A10 and every CC-B check.
  (They need endpoint files, modules, data-model files, deployment files or the entry-point
   inventory. CC-A03 in particular is critical when a persona is missing from
   architecture/index.md, which a greenfield lake does not have.)

  Run checks: CC-A09 (journey completeness), CC-A11 (multi-persona lifecycles, without the
  entry-point part), CC-A12 (rule ownership), CC-C01, CC-C01b, CC-C02, CC-C03, CC-C04.
  Plus the intake coverage checklists A to D (step-01g-intake.md, intake-2-cov), checked
  against the finished pages.

  Required inputs for greenfield mode:
    {output_root}/prd/index.md, prd/personas/*.md, prd/product-journeys/*.md, features/*.md,
    prd/product-rules.md, prd/sources.md, lake.yaml

  Step 0 runs `check_lake.py --budgets --coverage --deps` (see Step 0).
  Read CC-C03 as "all pages carry the same plan_revision", not as a commit comparison:
  a greenfield lake may have no commit.

IF use_case = "brownfield" (or not set):
  Run all checks as documented below.
```

---

## When to run

Run after both the PRD and architecture documentation are complete (all tasks in Tracks 1 and 2 of the state manifest are "done"). This is the quality gate before the context lake is considered baseline-ready.

Can also be run after any significant update to any document, to catch regressions.

---

## Inputs

All of the following must exist:

```
{output_root}/
├── index.md
├── prd/
│   ├── index.md
│   ├── entry-point-inventory.md
│   ├── personas/*.md
│   ├── product-journeys/*.md
│   ├── product-rules.md
│   ├── constraints.md
│   ├── integrations.md
│   ├── glossary.md
│   ├── nfr.md
│   └── assumptions-log.md
├── features/*.md
├── lake.yaml
├── blast-radius-map.json
├── architecture/
│   ├── index.md
│   ├── patterns.md
│   ├── deployment.md
│   └── coding-conventions.md
├── data-model/
│   ├── index.md
│   └── entities/*.md
├── api/
│   ├── index.md
│   └── endpoints/*.md
├── modules/
│   ├── index.md
│   └── [module-name].md (any that exist)
└── state.yaml + state-manifest.md
```

---

## Output

`{output_root}/verification-report.md` — regenerated from scratch on each run.

---

## Process

### Step 0: Run the mechanical checks first

Before loading any document, run:

```
npx @snap/snapct check-lake
```

(or `python snapct/tools/check_lake.py --output-dir {output_root}` directly). It is a
script, not a sub-agent: it walks the lake and the lake index and reports the facts that
need no judgment — every indexed `file:` that doesn't exist, every concept file whose
frontmatter `type` contradicts its lake-index category, every concept file on disk with no
index entry, `[TODO]`/`[ASSUMED]` markers, source-commit drift, and ids referenced in prose
but declared nowhere. On a contract v2 lake it also checks every rule line on the feature
pages: an ID, and the `feature`, `source`, `verified` (`<commit> by <tool>`) and `confirmed`
fields; the ID prefix against the section; every FR's `Rules:`; and the sections each page must
have. That is the whole of **CC-C04** and the mechanical half of **CC-C01/CC-C02/CC-C03**.

Run `python snapct/tools/ids.py verify` beside it: two lines defining the same ID is a critical
finding. `check_lake.py --stale` and `--budgets` are for CI and for `snap-help`, not for this step.

In greenfield mode, run it with the three extra flags:

```
python snapct/tools/check_lake.py --output-dir {output_root} --budgets --coverage --deps
```

`--budgets` reports a feature page over its budget. `--coverage` counts, per feature, the lines
that are planned, built, carry `was:` or carry `origin:`. `--deps` reports a reference to an
unknown F-nn, a cycle, and a feature with an FSD that depends on a feature with no FSD. Releases play no part. A planned
line (`verified: planned by snapct-intake`) is valid and is not reported as a line-field defect.
Report each `--deps` finding as a warning. Report a planned-line count as information, not as
a gap.

Read its output into the report directly — do not re-derive any of it by hand, and do not
dispatch a sub-agent to re-check what it already established. Add `--json` if you'd rather
consume it structurally.

Then run the checks below, which are the half a script cannot do: whether two documents
that both parse cleanly actually *agree*.

- **Fully covered by check-lake** — CC-C04 entirely; the marker-scanning half of CC-C01
  and CC-C02; the commit-drift half of CC-C03.
- **Still needs a reading agent** — CC-A01–CC-A09 (do the FRs, endpoints, entities and
  roles describe the same system?), CC-B* (flow and event consistency), CC-C01's judgment
  half (is an `[ASSUMED]` marker genuinely resolved by what the assumptions log says?),
  and CC-R01/CC-R02 in rewrite mode.

A check-lake critical finding is a critical finding in the report. Never downgrade one
because the prose "looks fine".

### Step 1: Load the context lake index

**First:** check for `{output_root}/.cache/lake-index.yaml`.

```
IF lake-index.yaml exists:
  Read it. It contains all IDs, names, file paths, and counts needed for most cross-checks —
  every entry is keyed by concept file path (e.g. "data-model/entities/order.md"), not by a
  "§N" comment.
  Use it for:
    - Existence checks (does features/orders.md contain FR-7? does
      data-model/entities/order.md exist?)
    - Count comparisons (N FRs vs N endpoints vs N entry points)
    - List completeness (all roles, all modules, all tables, all service names)
    - Link resolution (does the file a concept links to actually exist on disk, with the
      expected `type` in its frontmatter?)
  Load a full document ONLY when a check requires reading prose content:
    - CC-R01 (testable acceptance criteria): must read FR text from features/*.md
    - CC-A02 (business rule source file): must read rule detail from features/*.md and prd/product-rules.md
    - CC-A05 (constraint values): must read constraint text from prd/constraints.md for value comparison
    - CC-B04 (event consistency): must read sequence diagrams from api/endpoints/*.md
    - CC-B10 (blast radius): must read blast-radius-map.json directly
    - CC-C01 (unresolved assumptions): must scan all concept files for [ASSUMED] markers
    - CC-C02 (TODO markers): must scan all concept files for [TODO]
  For all other checks: use the lake index — do not load the full document.

IF lake-index.yaml does not exist:
  Read all documents as listed below (original behavior — no index available).
  Note in the verification report: "Lake index not found — full document scan used."
  Build the index from documents read so the next run can use it:
    Write {output_root}/.cache/lake-index.yaml with all discovered concept file paths, IDs,
    frontmatter `type` values, and names — see schema in SNAPCT.md § Lake index.
```

**Full document list (used when lake index is absent):**
- All feature pages (`features/*.md`) — FRs, rules, states, journeys, entry points (section 11)
- All product journeys (`prd/product-journeys/*.md`) — IDs, swimlanes, rules applied
- **Entry point inventory (`{output_root}/prd/entry-point-inventory.md`)** — all controllers/endpoints/handlers
- Product rules (`prd/product-rules.md`)
- All personas (`prd/personas/*.md`)
- All system constraints (`prd/constraints.md`)
- All API endpoints (`api/endpoints/*.md`, indexed by `api/index.md`)
- All entities (`data-model/entities/*.md`, indexed by `data-model/index.md`)
- All database tables (`data-model/index.md` § table inventory)
- All services in the service connectivity diagram (`architecture/index.md`)
- All modules (`modules/index.md`)
- **Module-level directory list** (from `architecture/index.md` project structure — SA-1's folder scan)
- All events (`modules/index.md` dependency matrix + `api/endpoints/*.md` sequences)
- All deployment nodes (`architecture/deployment.md`)
- **Blast radius map** (`{output_root}/blast-radius-map.json`) — module boundaries, cross-module imports, test file globs

### Step 2: Run cross-checks

For each finding, record:
- **Check ID** (e.g., CC-A01)
- **Severity:** `critical` (contradiction), `warning` (gap/mismatch), `info` (minor inconsistency)
- **Source concept files** involved (paths, e.g. `prd/personas/manager.md`, `architecture/index.md`)
- **Finding** description
- **Suggested resolution**

---

#### A. PRD ↔ Architecture cross-checks

```
CC-A01: Functional requirement coverage
  For each functional requirement in features/*.md:
    → Does at least one API endpoint file in api/endpoints/*.md support this requirement?
    → Does at least one module flow in modules/index.md cover this capability?
    → Cross-reference against prd/entry-point-inventory.md:
       does each inventory entry appear in at least one FR?
  Severity: warning if unmatched

CC-A02: Business rule traceability
  For each business rule line in features/*.md and prd/product-rules.md:
    → Is the source file referenced in the rule also referenced in a module doc
      (modules/[name].md) or an architecture concept file?
    → Does the rule's module appear in modules/index.md?
  Severity: warning if unmatched

CC-A03: Persona consistency
  For each persona file in prd/personas/*.md:
    → Does architecture/index.md's security section mention this role?
    → Do api/endpoints/*.md files reference this role in their auth field?
  Severity: critical if a persona exists in prd/personas/ but not in architecture/index.md (or vice versa)

CC-A04: Entity alignment
  For each entity mentioned in prd/personas/*.md or features/*.md:
    → Does a corresponding file exist under data-model/entities/*.md?
    → Does it appear in data-model/index.md's ER diagram?
  Severity: warning if unmatched

CC-A05: System constraint alignment
  For each constraint in prd/constraints.md:
    → Does it match a configuration in architecture/deployment.md (env vars)
      or architecture/index.md (dependencies)?
    → Are the values consistent? (e.g., prd/constraints.md says "10MB upload limit",
      architecture/deployment.md says MAX_UPLOAD_SIZE_MB=10)
  Severity: critical if values contradict

CC-A06: Orphan endpoints
  For each API endpoint file in api/endpoints/*.md:
    → Is there a functional requirement in features/*.md that this endpoint serves?
  Severity: info if unmatched (may be internal/admin endpoints not in PRD scope)

CC-A07: Orphan requirements
  For each functional requirement in features/*.md:
    → Does at least one api/endpoints/*.md file support it?
    → If not, is it a UI-only feature or a background process?
  Severity: warning if no endpoint or explanation found

CC-A08: Controller-to-FR completeness
  Source: {output_root}/prd/entry-point-inventory.md
  Check:
    → Does prd/entry-point-inventory.md exist?
    → For each entry point in the inventory:
       - Is there at least one FR in features/*.md that explicitly references this
         endpoint (by path, handler name, or operation)?
       - Reuse CC-A06's per-endpoint result rather than re-deriving it. A CC-A06 orphan is
         NOT covered here, documented exemption or not — the two checks must agree on
         every endpoint, or the report contradicts itself.
    → Compute coverage: [entry points with FR coverage] / [total entry points]
    → List all uncovered entry points by name and path — tag any CC-A06 exemption as
      "intentional — see CC-A06" rather than omitting it
  Severity:
    - critical  if coverage < 80% (more than 1 in 5 endpoints has no FR)
    - warning   if coverage 80–95%
    - info      if coverage > 95% but some gaps remain
  Suggested resolution:
    "Add FRs for uncovered endpoints, or document why they are out of PRD scope
     (e.g., internal health checks, admin-only infrastructure endpoints)."

CC-A09: Journey completeness
  Source: features/*.md (section 3) + prd/product-journeys/*.md + prd/personas/*.md
  Check:
    → Every persona in prd/personas/*.md appears in section 2 of at least one feature page.
    → Every feature page has at least one feature journey (section 3).
    → Each feature journey and each product journey has: actor, goal, numbered steps (≥2),
       ≥1 alternate path, ≥1 error path. A product journey also has a swimlane of ≥2 rows,
       each naming a persona, a feature slug that exists, and the status after the step.
    → prd/index.md's journey table row count == number of files in prd/product-journeys/.
  Compute:
    → Persona coverage: [personas on ≥1 feature page] / [total personas]
    → Feature journey coverage: [features with ≥1 journey] / [total features]
  Severity:
    - critical  if persona coverage < 100% (a persona no feature mentions)
    - warning   if a feature has no journey
    - info      if any journey is missing an alternate or error path
    - info      if prd/index.md's journey table row count != prd/product-journeys/ file count (sync drift)
  Suggested resolution:
    "Re-run the feature spec agent (snapct/steps/agents/phase1-sa-feature.md) for the feature,
     or Sub-agent D (snapct/steps/agents/phase1-sa-d.md) for a missing product journey."

CC-A10: Entry point ownership
  Source: {output_root}/prd/entry-point-inventory.md + section 11 of features/*.md
  Mechanical: check_lake.py reports this as `ownership` (Step 0). Read its findings; do not
  re-derive them.
  Check:
    → Every entry point in the inventory is listed in section 11 of exactly one feature page.
    → No feature page lists an entry point the inventory does not hold.
    → Every entry point is realised by at least one FR on its owning page (this is CC-A08;
       the two must agree on every entry point).
  Severity:
    - critical  an entry point owned by no feature, or by more than one
    - warning   a feature page lists an entry point that is not in the inventory
  Suggested resolution:
    "Rule on the entry point, edit the feature pages, and re-run. If the feature map itself is
     wrong, go back to step-01 Step 1.5 — do not paper over it page by page."

CC-A11: Multi-persona lifecycle coverage
  Source: ST lines (section 8) of features/*.md, prd/personas/*.md, prd/entry-point-inventory.md,
          prd/product-journeys/*.md
  Check:
    → Group the ST lines by entity. For each entity, work out which personas advance it (the
       entry point behind each transition, and who may call it).
    → Every entity whose transitions are advanced by two or more personas, or whose lifecycle
       runs through more than one feature, is the lifecycle of at least one product journey.
  Severity: warning for each multi-persona lifecycle with no product journey
  Suggested resolution:
    "Re-run Sub-agent D (snapct/steps/agents/phase1-sa-d.md) for the missing lifecycle."

CC-A12: Rule ownership
  Source: BR, VAL, SC and ST lines of features/*.md and prd/product-rules.md
  Mechanical: check_lake.py reports exact repeats as `rule-duplicate` (Step 0).
  Check:
    → Every rule has one owner. Read the lines that mean the same thing in different words, on
       two feature pages or on a feature page and in prd/product-rules.md.
    → A rule every feature obeys is in prd/product-rules.md, not copied onto feature pages.
    → Every line's `feature:` field names the page it sits on (`product` in product-rules.md).
    → Two lines that give different values for the same thing (a 30-day window here, a 45-day
       window there) are a contradiction, not a duplicate.
  Severity:
    - critical  two lines contradict each other
    - warning   the same rule on more than one page
  Suggested resolution:
    "Keep it in prd/product-rules.md if every feature obeys it, otherwise on the one feature that
     owns it, and have the others cite its ID in `Rules:`."
```

---

#### B. Architecture internal consistency checks

```
CC-B01: Service ↔ Deployment alignment
  For each service in architecture/index.md (service connectivity):
    → Does it appear in architecture/deployment.md's deployment diagram?
  Severity: warning if a service exists in connectivity but not in deployment

CC-B02: Entity ↔ ER diagram alignment
  For each entity file in data-model/entities/*.md:
    → Does it appear in data-model/index.md's ER diagram?
  Severity: warning if missing from ER diagram

CC-B03: API ↔ Module flow alignment
  For each endpoint file in api/endpoints/*.md:
    → Does its module appear in modules/index.md?
    → If a module deep-dive exists, does it link to this endpoint file?
  Severity: warning if unmatched

CC-B04: Event consistency
  For each event in any endpoint's sequence diagram (api/endpoints/*.md):
    → Does it appear in the module dependency matrix (modules/index.md)?
    → Is the publisher/consumer relationship consistent?
  Severity: critical if an event is published in one doc but has no consumer anywhere

CC-B05: Database table ownership
  For each table in data-model/index.md's table inventory:
    → Is it owned by exactly one module?
    → If shared, is it flagged in the coupling analysis (data-model/index.md appendix)?
  Severity: info for unowned tables, warning for unflagged shared tables

CC-B06: Module coverage
  For each module in architecture/index.md's project structure:
    → Does it appear in modules/index.md?
    → Does it appear in the dependency matrix?
  Severity: warning if a code module exists but isn't in the index

  Then, for each module in modules/index.md, compare its deep-dive on disk
  ({output_root}/modules/[name].md) against what state.yaml
  modules.discovered_modules says was intended:

    documented                            → pass
    selected: false, with a skip_reason   → INFO, quoting the reason
    selected: false, no skip_reason       → warning: skipped, nobody recorded why
    selected: true (or absent), no doc    → warning: expected, never written

  A narrow Phase 3 is a legitimate choice on a large repo and must not look like
  an incomplete one. Documenting 12 of 56 boundaries deliberately would otherwise
  fire 44 warnings, each technically correct and none of them a defect — noise
  that buries the real findings, which is the one thing verification exists not
  to do. `skip_reason` is what separates a decision from an oversight, so the
  decision is reported as info and the warning is kept for the oversight.

  check_lake.py settles this mechanically — see Step 0.

CC-B07: Dependency matrix ↔ Module docs alignment
  For each dependency in modules/index.md's dependency matrix:
    → If module deep-dives exist for both modules, do their event sections
      confirm the dependency?
  Severity: warning if module docs contradict the matrix

CC-B08: Environment variable completeness
  For each service in architecture/index.md:
    → Are its required env vars listed in architecture/deployment.md?
  Severity: info (hard to verify automatically, flag for human review)

CC-B09: Folder-to-module completeness
  Source: architecture/index.md (SA-1 project structure) vs modules/index.md

  Check:
    → List every top-level directory under the module root (e.g., src/modules/, src/,
      app/, packages/ — wherever SA-1 identified module-level directories).
    → Every such directory must appear in modules/index.md (any entry type is acceptable:
      feature-module, shared-utility, config, infrastructure, etc.)
    → Flag any directory absent from modules/index.md with no documented exclusion reason.
      Intentional exclusions include: generated code dirs, vendor dirs, test fixture dirs.

  Severity:
    - warning  if any module-level directory has no entry in modules/index.md
    - info     if directory is present but intentionally excluded (reason documented)

CC-B10: Blast radius map completeness
  Source: {output_root}/blast-radius-map.json vs modules/index.md

  Checks:
    → blast-radius-map.json exists.
    → Every module in modules/index.md has a corresponding key in module_boundaries.
    → Every file listed in imports_from_shared[*].file exists on disk.
    → Every file listed in imports_from_modules[*].via exists on disk.
    → Every module has at least one entry in test_files (unit or e2e).

  Severity:
    - critical  if blast-radius-map.json does not exist
    - warning   if a module in modules/index.md has no entry in module_boundaries
    - warning   if a referenced file (imports_from_shared or imports_from_modules) does not
                exist on disk (stale reference — likely from a renamed or deleted file)
    - info      if a module has no test_files entries documented
```

---

#### C. Confidence and completeness checks

```
CC-C01: Unresolved assumptions
  Scan all concept files for [ASSUMED] markers:
    → Were they resolved in prd/assumptions-log.md?
    → Are any still marked [Pending]?
  Severity: warning for each unresolved assumption

CC-C01b: Open [NEEDS HUMAN INPUT] callouts in prd/nfr.md
  Scan prd/nfr.md for blockquotes using the [NEEDS HUMAN INPUT] format:
    → Count open callouts per category (Performance, Availability, Compliance, etc.)
    → Each open callout is a named knowledge gap that a stakeholder must answer
  Severity: warning (the context lake is incomplete until these are resolved; they do not block baseline but must be acknowledged)

CC-C02: TODO markers remaining
  Scan all concept files for [TODO]:
    → Any concept files still unfilled?
  Severity: critical if in any prd/ or architecture/ concept file, warning if in companion docs

CC-C03: Stale references
  Check `timestamp` and `snapct.source_commit` in every concept file's frontmatter:
    → Are all concept files generated from the same source commit?
    → Is any concept file significantly older than the others?
  Severity: warning if concept files reference different commits

CC-C04: Lake ↔ disk consistency
  ESTABLISHED BY SCRIPT — `snapct check-lake` (Step 0) has already checked all of this:
  every lake-index `file:` exists on disk; every indexed concept file carries non-empty
  frontmatter `type` matching its lake-index category; every concept .md on disk has an
  index entry. Copy its findings into the report as-is.
  Do NOT re-walk the tree or re-read frontmatter to confirm — that is the duplication
  this step exists to remove.
  The one part the script deliberately leaves to you: whether each phase index.md
  (prd/, architecture/, data-model/, api/, modules/) actually LINKS to the concept files
  that phase produced. A link can resolve and still be missing from its index page.
  Severity: as reported by check-lake (critical for missing/orphaned files); a phase index
  that omits a concept file it should link is a warning.
```

---

#### D. Rewrite-mode checks (run only when use_case = "rewrite")

```
CC-R01: FR acceptance criteria quality — REWRITE EXIT GATE
  Source: features/*.md + {output_root}/prd/entry-point-inventory.md
  Check:
    → Compute FR coverage: [entry points with ≥1 FR] / [total entry points in inventory]
    → For each FR, assess whether it has a testable acceptance criterion.
      A testable FR specifies: who (actor) does what (action) under what condition (precondition)
      with what observable outcome (verifiable result).

      Non-testable: "User can manage recipes." (vague — no precondition, no outcome)
      Testable: "An authenticated user can create a recipe with a name and ≥1 ingredient;
                 the recipe appears in their recipe list immediately after creation, and a
                 guest user cannot see it unless the recipe is marked public."

    → Count: [total FRs] / [FRs with testable acceptance criteria] / [FRs that are vague]

  Severity:
    - CRITICAL if FR coverage < 95%
      (Rewrite exit gate FAIL — must add FRs for uncovered entry points before proceeding)
    - CRITICAL if > 20% of FRs lack testable acceptance criteria
      (Rewrite team cannot verify parity without testable specs)
    - warning  if FR coverage ≥ 95% but some FRs still lack testable criteria

  Report:
    "Rewrite exit gate (CC-R01):
     FR coverage: [M]% ([K] of [N] entry points mapped to FRs)
     Testable FRs: [P] of [total] ([Q] vague — need acceptance criteria)
     Gate: [PASS | FAIL]"

CC-R02: Assessment report rewrite framing
  Source: {output_root}/assessment-report.md
  Check:
    → Does assessment-report.md exist?
    → Does the title or opening section use rewrite framing?
      Expected: "What the new system must not repeat" or similar "do not carry forward" framing.
      Not expected: "Migration risks" or "Tech debt remediation" (brownfield framing).
    → Are findings structured as decisions for the rewrite team?
      Each finding should indicate: carry forward / fix in rewrite / deliberately drop.
    → Are infrastructure, deployment, and DevOps findings excluded?
      (These are irrelevant when building on a new stack.)
  Severity:
    - warning if assessment-report.md does not exist (SA-5 should have run for rewrite)
    - info    if findings use brownfield framing ("migration risk") rather than rewrite framing
    - info    if infrastructure/deployment findings appear in the report
```

---

### Step 3: Generate the verification report

Write `{output_root}/verification-report.md` using `snapct/templates/verification-report.template.md`.

### Step 4: Present summary to user

```
Output to user:
"Verification complete. Results:
  - Critical issues: [N] (must resolve before baseline)
  - Warnings: [N] (should review)
  - Info: [N] (minor, can defer)

  Controller-to-FR coverage (CC-A08): [M]% ([K] of [N] endpoints covered)

  User journey coverage (CC-A09):
    - Role coverage: [M]% ([K] of [N] roles have ≥1 journey)
    - Entry-point group coverage: [M]% ([K] of [N] groups appear in journeys)

  Folder-to-module completeness (CC-B09): [K] of [N] directories represented in modules/index.md

  Blast radius map (CC-B10): [K] of [N] modules mapped | [S] stale file references

  Lake ↔ disk consistency (CC-C04): [K] of [N] concept files indexed | [O] orphaned files

  Top critical issues:
  1. [CC-A03] Role 'manager' exists in prd/personas/manager.md but not in architecture/index.md security section
  2. [CC-A05] prd/constraints.md says upload limit is 10MB, architecture/deployment.md says 25MB
  3. [CC-A08] 6 endpoints have no corresponding FR (coverage: 74%)
  4. [CC-A09] Persona 'Warehouse Staff' appears on no feature page
  5. [CC-B10] blast-radius-map.json not found — run step-02 to generate it

  Open [NEEDS HUMAN INPUT] callouts in prd/nfr.md: [N] categories unanswered
    (These require a product owner, architect, or legal/compliance stakeholder.)

  Full report: {output_root}/verification-report.md

  Tip: If any recent PRs touched shared utilities or cross-module boundaries,
  run 'refresh blast radius' (step-05) to keep blast-radius-map.json current."
```

---

## State management

Update the state manifest after running:
- Record the result in the lake file: `python3 snapct/tools/lake_yaml.py write --status verified --verification-result pass --bump minor` when verification passed, or `--status issues-found --verification-result issues-found` when it did not
- Add or update the verification task in the manifest
- Record the verification run timestamp and result summary in the audit log

---

# End of Step 04 — Verification
