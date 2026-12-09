# Step 01 — PRD: Reverse-Engineering a Product Requirements Document

## Goal

Produce a **baseline PRD** that captures the current system's behavior: an OKF-compliant concept
directory (`{output_root}/prd/`) for the product as a whole, and **one page per feature**
(`{output_root}/features/{slug}.md`) for everything one feature does. Not a single monolithic file. This directory
will be used alongside technical specifications as context for planning future changes,
migrations, or refactors.

> **Descriptive, not prescriptive.** This PRD documents *what the system does today*, not what it should do. Do not suggest improvements, optimizations, or alternative approaches. Do not frame current behavior as "issues" or "limitations" unless they are documented bugs. If you observe something that seems suboptimal, document it neutrally as current behavior and let the human decide whether to change it.
>
> Technical constraints that impact user experience (e.g., "reports update daily" due to batch jobs) should be captured as facts, not problems.

---

## Critical constraints

1. **Never generate the whole PRD directory in one pass.** Fill it concept-file by concept-file, writing each to disk before moving to the next. **Never write a feature page before a person has confirmed the feature map** (Step 1.5).
2. **Use sub-agents for parallel exploration.** When analyzing independent areas of the codebase (e.g., auth, business logic, integrations), dispatch parallel sub-agents rather than exploring sequentially. Once the feature map is confirmed, write the feature pages with one sub-agent per feature, in parallel.
3. **Verify each concept file before proceeding.** After filling a concept file (or a batch of related ones — e.g., all roles), present a brief summary and your confidence level to the user. Pause for confirmation if anything is marked "Needs Confirmation" or "Assumed."
4. **Write to the concept files incrementally.** Each concept file is a working document. Update it in place as you complete it. The user should be able to read `{output_root}/prd/` at any point and see current progress.
5. **Document size:** Split further when a concept file serves different audiences or changes at a different rate — not based on line count. A large, thorough concept file is better than a small, incomplete one. Never split mid-concept to hit a target size.
6. **Never write confidential data into output.** When you encounter API keys, credentials, client names, PII, internal URLs, or other sensitive data in the codebase, log it in `{output_root}/pii-log.md` (describe what was found and where, but never reproduce the actual value). Replace sensitive values with placeholders (`[REDACTED]`, `<API_KEY>`, `${ENV_VAR}`) in all output documents. This directive applies to all sub-agents.
7. **Every concept file carries OKF frontmatter.** `type`, `title`, `description`, `resource`, `tags`, `timestamp`, plus the `snapct:` extension block (`status`, `confidence`, `source_commit`, `parent`). Feature, product-rules and product-journey pages use the flat contract frontmatter their templates show (`type`, `title`, `slug`, `status`, `source_commit`, `timestamp`). See `snapct/templates/` for the exact schema per concept type. Never write a concept file without valid frontmatter — `step-04-verification.md` treats a missing/invalid `type` field as a hard gap.

---

## Inputs

Before starting, confirm you have:

- [ ] Access to the codebase (local path or repository)
- [ ] The PRD templates in `snapct/templates/`: `prd-index.template.md`, `user-role.template.md`, `product-journey.template.md`, `feature.template.md`, `product-rules.template.md`
- [ ] A brief description of what the system does (1–2 sentences from the user, or read from README)

If the template files don't exist, ask the user — they should have been installed by SnapCT.

---

## Process

### Step 0: Orient (5 minutes)

Read the README, project structure, and any existing documentation. Produce a **one-paragraph system summary** and write it to `{output_root}/prd/index.md`'s executive summary section. Ask the user to confirm or correct before proceeding.

Do not deep-dive into code yet. The goal is to establish shared understanding of scope.

```
Output to user:
"Here's my initial understanding of the system: [summary].
Is this correct? Should I include or exclude any major areas?"
```

Wait for user response before proceeding.

Note: NFR human-input questions are asked at the Phase 1→2 transition (after sub-agents complete),
not here. See SNAPCT.md — Phase 1→2 transition. At that point, Sub-agent C's code-derived signals
are already visible, giving the user meaningful context to answer the questions.

---

### Step 0.5: Controller inventory (prerequisite for the feature map and the requirements)

Before dispatching sub-agents, build a complete inventory of ALL entry points in the codebase. This inventory becomes the checklist sub-agents use to ensure every endpoint maps to at least one functional requirement — preventing omissions in large or complex projects.

**Start from `entry-points.json`, then verify and fill the gaps.**
`{output_root}/.cache/entry-points.json` (written by `entry_points.py` in step-00) already
holds parsed route declarations with their locations: `method`, `path`, `file`, `line`,
`symbol` and a per-entry `confidence`. That is your candidate list. Go to those `file:line`
locations to confirm each one, rather than searching for endpoints from scratch.

Verify, do not transcribe. The script says plainly what it cannot see, and the inventory is
your responsibility, not the script's:

- `confidence: medium` entries are **convention-derived, not read** — a Rails `resources :x`
  that expands to seven routes at runtime, an ABP application-service method auto-exposed by
  naming convention, a Flask-RESTful class joined to its registration site. Expand and confirm
  each against the code before it enters the inventory.
- A `path` may contain an unresolved interpolation (`{VERSION_PREFIX}/auth/login`). The script
  reports what the source literally says rather than guessing; resolve the constant yourself.
- `strategy: "unsupported"`, an empty `entries` list, or a `diagnostics` array with a warning
  all mean the same thing for you: scan for the categories below from scratch, as this step
  did before the script existed. That is a clean fallback, not an error.
- Regex-level parsing misses routes built in loops, metaprogrammed controllers, and paths
  assembled at runtime — and it never covers the non-HTTP categories below at all.

`repo-map.json`'s `entry_point_candidates` remains useful as a *file-level* cross-check: a
file it flagged that produced no parsed entry is worth opening by hand.

Treat all of it as a head start on the scan below, never as the finished inventory. And do not
assume a framework's most obvious entry-point construct is its only one: several stacks
auto-expose service or repository classes as endpoints with no controller declaration
anywhere, so a `*Controller`-shaped sweep finds a fraction of the API surface. Trust
`config.yaml` `stack_hints.entry_points` and the candidate list over your own priors about the
framework — step-00 resolved this for the detected stack already.

(Fallback: if neither `entry-points.json` nor `repo-map.json` is available, say so once and
scan for all of the following from scratch — the rest of this step is unchanged.)

**Record the delta when the inventory is done.** Count how many of the entry points you
finished with were already in `entry-points.json` and how many you had to find yourself. A
large gap means the parsers do not know this project's layout — the same signal the scripts'
own `diagnostics` report, but measured against the finished inventory rather than against
zero. If the candidates covered less than half of the final inventory, append a row to
`state-manifest.md`'s `## Tooling gaps` section:
`source: "step-01 entry-point inventory"`, `code: "candidate-list-thin"`,
`severity: "warning"`, `detail: "inventory found N entry points; entry-points.json covered
M of them"`, `context: "prd-0.5"`. Then continue — this changes nothing about the inventory
you just built; it is a note for improving SnapCT against real codebases. Skip it entirely
when the map was unavailable (there was no candidate list to measure against).

Scan the codebase for ALL of the following (candidates first, then everything the globs cannot see):

- HTTP route definitions (Express routers, NestJS controllers, Django `urls.py`, Rails `routes.rb`, Spring `@RequestMapping`, FastAPI routers, Laravel routes, etc.)
- GraphQL resolvers (queries, mutations, subscriptions)
- CLI commands / scripts with user-facing behavior
- Scheduled jobs / cron tasks that produce visible output
- Event handlers that respond to external triggers (webhooks, message queues, SNS/SQS listeners)
- WebSocket handlers

For each entry point, record:

| Method / Type | Path / Name | Handler | Module / File | Auth required |
|---------------|-------------|---------|---------------|---------------|
| GET | /api/orders | OrderController.list | orders/ | yes |
| event | order.placed | NotificationListener | notifications/ | n/a |

Write this inventory to **`{output_root}/prd/entry-point-inventory.md`** — a standalone artifact under the `prd/` directory, not itself a PRD sub-concept file (no `type` frontmatter beyond a lightweight `type: Entry Point Inventory` for OKF conformance):

```
---
type: Entry Point Inventory
title: Entry Point Inventory
description: Every HTTP route, GraphQL resolver, CLI command, scheduled job, event handler, and WebSocket handler discovered in the codebase.
resource: [repo path or blob URL for the primary router/controller directory]
tags: [prd, inventory]
timestamp: [date]
snapct:
  status: in-progress
  source_commit: [hash]
  parent: ./index.md
---

# Entry Point Inventory — [Service Name]
Total: [N] entry points

| Method / Type | Path / Name | Handler | Module / File | Auth required |
|---------------|-------------|---------|---------------|---------------|
| GET           | /api/orders | OrderController.list | orders/ | yes |
| event         | order.placed | NotificationListener | notifications/ | n/a |
```

```
Output to user:
"Controller inventory complete: [N] entry points found across [M] modules.
 Breakdown: [X] REST/HTTP, [Y] GraphQL, [Z] other (events/jobs/CLI).
 Written to prd/entry-point-inventory.md (standalone artifact, not a PRD sub-concept).
 I'll use this as the checklist to ensure every endpoint gets an FR.
 Proceeding to sub-agents."
```

Sub-agents in Step 1 **must** read `prd/entry-point-inventory.md` directly — they map FRs to the
listed entry points rather than discovering them independently. **Do not relay the inventory
contents in-context when dispatching sub-agents.** Pass the file path; the sub-agent reads it.

Step 1.5 assigns every entry point in the inventory to exactly one feature, and that feature's page lists it in section 11 and realises it in at least one FR. At the end of Step 2, verify coverage: every entry point in the inventory must be owned once and covered by an FR. Flag any uncovered entry point on its owning page as `[MISSING FR — needs human review]`.

---

### Step 1: Structural scan (parallel sub-agents, wave 1)

Dispatch **parallel sub-agents** to scan independent areas of the codebase simultaneously. Each sub-agent explores one area and returns a structured summary. Wave 1 writes no feature page: it gathers what the feature pages are built from.

> **Reading discipline applies to every dispatch below.** Build each sub-agent's ranked
> reading list from its concern's globs ∩ `{output_root}/.cache/repo-map.json`, pass that
> slice (the relevant `dirs` subtrees plus any of `largest_files` inside them) in the dispatch
> prompt, and include the grouped-read / grep-first / structure-first rules — see `SNAPCT.md`
> → Sub-agent dispatch model → Reading discipline. Size and shard each agent from the map's
> `dirs` counts per `SNAPCT.md` → Scan-scope budget. If `repo-map.json` is unavailable, say so
> once, pass the concern's globs alone, and let each sub-agent order its own reading.

#### Sub-agent dispatch plan

```
┌─────────────────────────────────────────────────────────────────┐
│ ORCHESTRATOR (you)                                              │
│                                                                 │
│ Wave 1 — dispatch in parallel:                                  │
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Sub-agent A   │  │ Sub-agent B   │  │ Sub-agent C   │        │
│  │ Entry points  │  │ Business      │  │ Integrations  │        │
│  │ & Auth        │  │ Logic & Rules │  │ & Data        │        │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘          │
│         └────────────┬────┴─────────────────┘                   │
│                      ▼                                          │
│     Write prd/personas/*.md, prd/constraints.md,                │
│     prd/integrations.md, prd/nfr.md                             │
│                      ▼                                          │
│  ╔═══════════════════════════════════════════════════╗          │
│  ║ CHECKPOINT — Step 1.5: the feature map            ║          │
│  ║ Propose it. A person confirms or edits it.        ║          │
│  ║ Nothing below runs until they have.               ║          │
│  ╚═══════════════════════════════════════════════════╝          │
│                      ▼                                          │
│     Write prd/product-rules.md                                  │
│                      ▼                                          │
│ Wave 2 — one spec agent PER FEATURE, in parallel:               │
│                                                                 │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐                  │
│  │ features/   │ │ features/   │ │ features/   │  …             │
│  │ refunds.md  │ │ dispatch.md │ │ claims.md   │                │
│  └────────────┘ └────────────┘ └────────────┘                  │
│                      ▼                                          │
│     Route product-rule candidates, check ownership              │
│                      ▼                                          │
│ Wave 3 — after every feature page exists:                       │
│                                                                 │
│  ┌────────────────────────────────────┐                         │
│  │ Sub-agent D                        │                         │
│  │ Product journey mapper             │                         │
│  │ Input: feature map + feature pages │                         │
│  │ Output: prd/product-journeys/{slug}.md │                     │
│  │         + journey table in prd/index.md │                     │
│  └────────────────────────────────────┘                         │
└─────────────────────────────────────────────────────────────────┘
```

#### Dispatch table

Each sub-agent's full definition — objective, where to look, return format, output target,
scratch path — lives in its own file under `snapct/steps/agents/`. Load an agent file only
when you are building that agent's dispatch prompt; never hold them all in context at once.

| Agent | Concern | Model | Wave | Agent file |
|---|---|---|---|---|
| Sub-agent A | Entry points and auth | `scan` | 1 | `snapct/steps/agents/phase1-sa-a.md` |
| Sub-agent B | Business logic and rules | `scan` | 1 | `snapct/steps/agents/phase1-sa-b.md` |
| Sub-agent C | Integrations, data, NFR signals | `scan` | 1 | `snapct/steps/agents/phase1-sa-c.md` |
| Feature spec agent (one per feature) | Everything one feature does, as `features/{slug}.md` | `main` | 2 | `snapct/steps/agents/phase1-sa-feature.md` |
| Sub-agent D | Product journey mapper | `main` | 3 | `snapct/steps/agents/phase1-sa-d.md` |

Assemble each dispatch prompt exactly as `SNAPCT.md` → Sub-agent dispatch model → Dispatch
prompt assembly specifies: shared preamble verbatim, then the agent file verbatim, then the
volatile tail last. For a feature spec agent the volatile tail carries that feature's slice
(see its agent file), so the preamble and agent file stay byte-identical across every feature.

Sub-agents A, B and C are dispatched in parallel as wave 1. Wave 2 starts only after the
feature map is confirmed (Step 1.5). Sub-agent D is dispatched only after **every** feature page
exists — it cites their rule IDs.

---

#### Adapting the sub-agent plan

The three wave-1 sub-agents are a starting point. Adapt based on what you find:

- **Monolith with clear modules:** One scan sub-agent per module may be more effective than the A/B/C split above.
- **Very large codebase:** Add a fourth scan sub-agent for "Tests and edge cases" that scans test files specifically; its findings go to the feature agents as scenarios.
- **Multiple repositories:** Add a scan sub-agent per repository, with the orchestrator synthesizing cross-repo dependencies. A feature may span repositories; its page lists entry points from each.

Tell the user your dispatch plan before executing.

---

### Step 1.5: Feature map checkpoint (halts until a person confirms)

**Goal:** decide what the features are before a single feature page is written. Everything that
follows — one page per feature, which rule lives where, which journeys cross features — depends
on the cuts being right, and a wrong cut is expensive to undo once forty pages exist.

A **feature is what a user would name**: "Refunds", "Dispatch", "Claims". It is not a module, a
controller or a service. Group by what a person does, not by how the code is split. Shared
plumbing that no user would name — authentication, audit, health checks — is either a product
rule (Step 1.5.3) or part of the feature that uses it.

#### 1. Propose the map

Group every entry point in `prd/entry-point-inventory.md` into features, using Sub-agent A's
roles and permissions, Sub-agent B's rules and state machines, and Sub-agent C's integrations
and entities. For each feature record:

- a name a user would use, and a **slug** (lower-case, hyphenated);
- its **entry points**, exactly as the inventory writes them;
- the **modules touched** — the directories its entry points and rules live in. Modules may
  appear under several features. Entry points may not.

#### 2. Check ownership before you show it

**Every entry point has exactly one owning feature.** Before presenting, compute and fix:

- entry points in the inventory that no feature owns;
- entry points that two or more features claim.

Both counts must be zero. Where an entry point is truly ambiguous, put it with the closer
feature and list it under "ownership notes" for the person to rule on. Never leave it unowned
or shared to be resolved later.

#### 3. Route what the scans found

- **Rules (Sub-agent B).** Match each rule's `source_file` against each feature's modules. A
  rule inside one feature's modules is routed to that feature. A rule that sits in shared code,
  or is one every feature obeys, is a **product-rule candidate**. A rule that matches nothing is
  **unrouted** — show it, so the person can place it.
- **State machines and hard-coded values (B), integrations and events (C):** route the same way.
- **Permission-model elements:** assign each to the feature that owns that resource (Step 1.6).

#### 4. Present it and stop

```
Output to user:
"Here is the feature map I propose. Nothing is written until you confirm it.

 | Feature | Slug | Entry points | Modules touched |
 |---------|------|--------------|-----------------|
 | [Feature name] | [slug] | [N entry points — the first two or three] | [modules] |

 Ownership check: [N] entry points — [N] owned once, 0 unowned, 0 owned twice.
 Ownership notes: [entry points I was unsure about and where I put them, or none]
 Rules every feature seems to obey (they will go in prd/product-rules.md): [list, or none]
 Rules I could not place: [list, or none]

 Confirm this map, or tell me what to change: merge, split, rename, or move an entry point.
 (default: confirm the map as proposed — used only in an unattended run)"
```

**Stop here and wait.** This is a decision about what the product *is*, and it belongs to a
person who knows the product. In an unattended run, take the default, log
`[NEEDS CONFIRMATION] feature map — assumed the proposed map, unattended run` to
`state-manifest.md` § User decisions log, and continue; the pages stay `status: proposed`.

#### 5. Apply the person's edits

Apply merges, splits, renames and moves; re-run the ownership check; show the changed rows
again. Repeat until they confirm.

#### 6. On confirmation

1. Write the map into `prd/index.md` §4 (the table, then `Feature map confirmed on [date]`).
   Do not name the person who confirmed it: the operator's name never goes in a lake document.
   Mark the checkpoint done in `state.yaml` (`prd-1e`, `verified_by_user: true`).
2. Write `prd/product-rules.md` from the product-rule candidates, using
   `snapct/templates/product-rules.template.md`. Take each `BR-` number from `ids.py allocate BR`.
   Do this **before** wave 2: the feature agents cite these IDs in their `Rules:` lines.

---

### Step 1.6: Coverage checklists (mandatory gate before the feature agents)

> **This step is not optional.** Writing requirements from memory or product intuition will miss things. The only safe method is bottom-up: derive requirements from the two authoritative source lists below, then verify every item is covered.

Produce **two checklists**, now that the map says which feature owns what.

#### Checklist A — entry point groups (from prd/entry-point-inventory.md)

Group the entries in `{output_root}/prd/entry-point-inventory.md` by top-level route prefix or logical module. Each group belongs to one feature (Step 1.5) and must be realised by at least one FR on that feature's page. Example:

| Group | Representative endpoints | Feature | FR(s) |
|-------|------------------------|---------|-------|
| `/orders` | GET/POST/PUT/DELETE /orders | orders | FR-[N] |
| `order.placed` event | event handler | orders | FR-[N] |

Leave the FR column empty now. It is filled after wave 2, from what the feature agents return.

#### Checklist B — permission model elements

Extract every permission scope, resource, or capability defined in the codebase's authorization layer, and assign each to the feature that owns that resource. Each must be realised by at least one FR. Examples of what this looks like per framework:

| Framework | What to extract |
|-----------|----------------|
| Custom Resource enum (`Resource.USER`, `Resource.CAMPAIGN`…) | Every enum value |
| OAuth scopes | Every scope string |
| Policy classes (Laravel, Pundit, etc.) | Every policy class |
| Permission strings (`can :manage, Order`) | Every permission |
| Casbin rules / RBAC definitions | Every resource type |

Each feature agent receives the Checklist B elements assigned to it.

#### Coverage rule

**Every row in Checklist A and Checklist B must be checked off, against the returned pages, before the PRD is finished.** Any unchecked row is a gap: have the feature agent write the FR, or add a stub FR to the owning page tagged `[MISSING FR — needs human review]` if the intended behaviour cannot be read from code.

Take every FR number from `python3 snapct/tools/ids.py allocate FR --count N`; never number them yourself. The feature agents do this as they write.

```
Output to user (after the checklists are built, before dispatching the feature agents):
"Coverage checklists built:
  - Checklist A: [N] endpoint groups, assigned to [F] features
  - Checklist B: [M] permission model elements
  - Pre-identified gaps: [list any rows you already know are uncovered]
Dispatching [F] feature spec agents now, in parallel."
```

---

### Step 2: Write the pages (incremental)

Write into `{output_root}/` **one file at a time**, each to disk before the next. Wave 1 results become the personas, constraints, integrations and NFRs; the confirmed map becomes the feature pages.

For each concept file you write yourself:

1. **Write** the content, including its frontmatter.
2. **Tag** every finding with its confidence level. On a feature page the four line fields carry confidence (`verified`, `confirmed`); elsewhere use the markers defined in `prd/index.md`.
3. **Present** a brief summary to the user: what you found, what you are confident about, what needs confirmation.
4. **Pause** if a concept file carries more than 3 `[NEEDS CONFIRMATION]` or `[ASSUMED]` markers or open `Q-` questions — ask the user to confirm or correct before going on. (A rule line with `confirmed: needs-confirmation` is not a reason to pause: every rule starts that way until a person answers it in the resolve step.)

Order:

| Order | Target | Primary source |
|-------|--------|----------------|
| 1 | `prd/index.md` — executive summary + scope | Step 0 + README |
| 2 | `prd/personas/*.md` | Sub-agent A |
| 3 | `prd/constraints.md` | Sub-agents B + C |
| 4 | `prd/nfr.md` | Sub-agent C NFR signals (code-derived rows) + [NEEDS HUMAN INPUT] callouts for all human-input categories — see guidance below |
| 5 | `prd/integrations.md` | Sub-agent C |
| — | **Step 1.5 checkpoint — the feature map is confirmed here** | A person |
| 6 | `prd/index.md` §4 (feature map) and `prd/product-rules.md` | Step 1.5 |
| 7 | `features/{slug}.md`, one per feature | **Wave 2 — one feature spec agent each, in parallel** |
| 8 | `prd/product-journeys/*.md` + `prd/index.md` journey table | **Sub-agent D (wave 3)** |
| 9 | `prd/glossary.md` | The terms the feature pages use, defined once |
| 10 | `prd/assumptions-log.md` | All items tagged `[ASSUMED]` |
| 11 | `.cache/lake-index.yaml` — the `prd:` section | Every concept file written above |

#### After wave 2: pull the feature pages together

When the feature agents have returned, before dispatching Sub-agent D:

1. **Product-rule candidates.** Merge every agent's `product_rule_candidates`. Drop any that
   duplicates a line already in `prd/product-rules.md` (compare the sentence, not the wording of
   the return). Append the rest to `prd/product-rules.md` with `ids.py allocate BR` and the four
   fields. Then add the new ID to the `Rules:` line of every FR that depends on it.
2. **Ownership.** Read each agent's `ownership_questions` and `entry_points_without_fr`. Rule on
   them, edit the pages, and re-run the ownership check from Step 1.5. If you cannot rule, carry
   the entry point into Step 3 as a question for the person.
3. **IDs.** Run `python3 snapct/tools/ids.py release` and then
   `python3 snapct/tools/ids.py verify`. A duplicate here is a defect in an agent's return, not
   something to leave for verification.
4. **Coverage.** Check off Checklist A (every endpoint group has an FR) and Checklist B (every
   permission element has an FR) against the pages. Anything unchecked goes to Step 3.

**Announce before dispatching Sub-agent D:**

```
Output to user:
"[F] feature pages written. Dispatching Sub-agent D to map the journeys that cross features.
 Inputs: [F] features, [P] personas, [S] state machines touched by more than one persona.
 Output will be written to prd/product-journeys/*.md and summarised in prd/index.md."
```

**Final item — write the lake index.** `.cache/lake-index.yaml` is not optional bookkeeping:
`check_lake.py`'s disk-orphan check treats *every* concept file with no index entry as a
**critical** finding, so a phase that fills concept files without indexing them fails
verification by exactly the number of files it just wrote. `SNAPCT.md` → Lake index carries the
schema and says which section each phase appends. Two things the schema does not spell out and
that catch people:

- `index.md` at any level is exempt by name, and so is every path in `check_lake.py`'s
  `COMPANION_DOCS`. Everything else under `prd/`, `features/`, `architecture/`, `data-model/`,
  `api/` and `modules/` needs an entry.
- A file's frontmatter `type:` must match the type its index category implies
  (`features` → `Feature`, `entity_names` → `Data Entity`, `api_endpoints` → `API Endpoint`, and
  so on, per `CATEGORY_TYPES`). A mismatch is a critical `index-orphan`, not a warning.

Write the index in the **indented** block-sequence style the rest of the file uses — list items
indented under their key. `check_lake.py`'s reader does not accept a sequence sitting at its
key's own indentation, which is what `yaml.safe_dump` emits by default.

Note: `prd/nfr.md` is filled after `prd/constraints.md` using Sub-agent C's NFR signals. The product journeys are written last because Sub-agent D needs the feature pages' rule and state IDs as inputs.

#### Filling `prd/nfr.md` — Non-Functional Requirements

**Code-derived NFRs — populate as `[VERIFIED]` table rows:**

| Category | What to look for | Where to look |
|----------|-----------------|---------------|
| Performance | HTTP client timeout values, DB connection pool size, cache TTL, response compression | HTTP client config, ORM config, Redis config |
| Availability | Retry count + backoff strategy, health-check endpoints, graceful-shutdown hooks | HTTP clients, health controller, app bootstrap |
| Security | Password hashing algorithm + cost factor, JWT/session TTL, HTTPS enforcement (HSTS), CORS policy | Auth service, security middleware, app config |
| Scalability | Stateless session storage (Redis vs. in-process), queue worker concurrency, sticky-session config | Session config, queue config |
| Observability | Logging framework + production log level, APM/metrics integration presence, distributed tracing setup | Logger config, monitoring init files |
| Data retention | Soft-delete patterns, scheduled cleanup jobs, archival/anonymization logic | Entity models, cron jobs |

**Human-input NFRs — always emit a callout; never reduce to a table row:**

The following categories can **never** be reliably determined from code. For each category where the user did not provide an answer in Step 0, emit a [NEEDS HUMAN INPUT] callout using the format below:

| Category | Required questions |
|----------|--------------------|
| Performance targets | p95 latency target, peak throughput (req/s), peak concurrent users |
| Availability SLA | Uptime % commitment, RTO, RPO, hot-standby / multi-AZ requirement |
| Compliance | SOC 2 / ISO 27001 / HIPAA / PCI-DSS / GDPR in scope? Data residency constraints? |
| Security obligations | Pen-test cadence, audit log retention period, encryption key rotation policy |
| Scalability targets | 12-month traffic growth projection, multi-region requirement, auto-scaling contract requirement |
| Observability | SLI/SLO definitions, alerting escalation policy, log retention period |
| Data retention | Retention period per data type (PII, financial, audit logs, session data), right-to-erasure SLA |
| Accessibility | WCAG compliance level required (A / AA / AAA)? |

**Callout format (use verbatim — do not summarise into a table row):**

```
> **⚠ NEEDS HUMAN INPUT — [Category]**
> Carter found no [specific thing] configured in code. A [role] must answer:
> - **Q1:** [Specific question with example acceptable values]
> - **Q2:** [Specific question with example acceptable values]
> Assign to: [product owner / solution architect / infrastructure lead / legal/compliance / CISO]
```

If the user answered the question in Step 0, write a `[VERIFIED]` table row instead of emitting a callout.

---

### Step 3: Review cycle

After all pages are written, do a **self-review pass**. The review has two parts: a **coverage audit** (hard output) and a **consistency check**.

#### Part A — Coverage audit (hard output, written into `prd/index.md` as a "Gap analysis" section)

Produce a formal coverage matrix and write it into `prd/index.md` as a section named `## Gap analysis`. The matrix must include:

1. **Resource coverage matrix** — every item from Checklist B (Step 1.6) vs every FR across `features/*.md`. Mark each as: ✓ Covered / ~ Partial / ✗ Gap.
2. **Endpoint group coverage matrix** — every group from Checklist A (Step 1.6) vs every FR. Same marking.
3. **Ownership check** — every entry point in `prd/entry-point-inventory.md` appears in section 11 of exactly one feature page. List any that appear in none, or in more than one.
4. **Module inventory check** — list every discovered module directory that had no endpoints in `prd/entry-point-inventory.md` and appears in no feature's "modules touched". Flag for human review.

For any ✗ Gap found:
- Add a stub FR with `[MISSING FR — needs human review]` tag to the owning feature page, OR
- Document why the gap is intentional (e.g., internal service, not user-facing).

Do not mark prd-3 as done until every gap row is resolved (stubbed or intentionally excluded).

#### Part B — Consistency check

1. Read `prd/index.md` and every linked concept file, including every feature page.
2. Check for internal contradictions (e.g., a persona in `prd/personas/` that appears in no feature's section 2 and in no journey).
3. Check for orphaned items (e.g., a constraint in `prd/constraints.md` that no feature requirement references).
4. Check that every rule has **one owner**: the same sentence on two feature pages, or on a feature page and in `prd/product-rules.md`, is a defect. Keep it in `product-rules.md` if every feature obeys it, otherwise on the one feature that owns it, and have the others cite its ID in `Rules:`.
5. Check that every `[ASSUMED]` item has a corresponding row in `prd/assumptions-log.md`.

Present a **review summary** to the user:

```
Output to user:
"The PRD is complete. Here's what I'd like you to verify:

Coverage audit (prd/index.md § Gap analysis):
  - Resource model elements: [M] total — [A] covered, [B] partial, [C] gaps
  - Endpoint groups: [N] total — [X] covered, [Y] partial, [Z] gaps
  - All gaps have been stubbed with [MISSING FR] or documented as intentional.
  - Ownership: [N] entry points, each owned by exactly one feature.

Confidence breakdown:
  - Verified: [N] items
  - Needs confirmation: [N] items (listed below)
  - Assumed: [N] items (listed below)
  - Needs human input (prd/nfr.md): [N] open callouts (listed below)

[NEEDS HUMAN INPUT] items in prd/nfr.md:
  These cannot be inferred from code. Each callout names the role who should answer it.
  - Performance targets — [first question from callout]
  - Availability SLA — [first question from callout]
  - Compliance obligations — [first question from callout]
  - Scalability targets — [first question from callout]
  - Observability SLOs — [first question from callout]
  - Data retention policy — [first question from callout]
  (Omit any category where the user already answered in Step 0.)

Items needing your input ([NEEDS CONFIRMATION] and [ASSUMED]):
  1. [features/exports.md] Is the 5000-record export limit a business rule or a technical default?
  2. [prd/personas/] I found 3 personas (Admin, Manager, User). Are there others?
  ...

Potential gaps still open:
  - [list any gaps that could not be resolved from code alone]"
```

Wait for the user's responses. Apply corrections to the affected concept files.

---

### Step 4: Finalize

After the user confirms, update `prd/index.md`'s frontmatter and every concept file's `snapct:` block (a feature page's flat `status` is never set by hand: `lake_yaml.py write` runs `page_status.py apply`, which works it out from the lines):

- Set `snapct.status:` to `verified` (on concept files that carry a `snapct:` block)
- Set `timestamp:` to today's date where the file changed
- Remove any remaining `[TODO]` markers
- Ensure all `[ASSUMED]` items have the user's confirmation or a documented rationale
- Record the phase in the lake file: `python3 snapct/tools/lake_yaml.py write` (see `SNAPCT.md` § The lake file)

---

## Handling large or multi-repo codebases

For systems spanning multiple repositories:

1. **Create one lake per service/repository** if they are independently deployable.
2. **Create one `prd/` directory for the monolith** if it's a single deployment unit, even if code lives in multiple repos.
3. **Use a sub-agent per repository** to scan in parallel, then synthesize in the orchestrator.
4. **Cross-reference:** After individual scans, dispatch a final sub-agent to identify cross-repo dependencies (shared events, shared database tables, API calls between repos). A feature that spans repositories is one feature with entry points from each; its map row names the repositories.

For very large codebases with many modules or controllers, the Step 0.5 entry-point inventory is especially important — it prevents sub-agents from each discovering a subset of routes and missing the rest.

---

## If the user says "skip questions"

Proceed directly to filling the concept files, but:
- Mark all `[NEEDS CONFIRMATION]` items as `[ASSUMED - user skipped review]`
- Add a prominent note at the top of `prd/index.md`: "This PRD was generated without human review. All items should be independently verified."
- Still fill the directory incrementally (don't generate in one shot).
- Still stop at the feature-map checkpoint in an interactive run — it is a decision about what the product is, not a review question.
- Still run the Step 0.5 controller inventory — it's not a question, it's a prerequisite.

---

## State management

See `SNAPCT.md — State management (canonical)` for the full instructions that apply to all phases.

---

## Output

`{output_root}/prd/` — a directory of OKF concept files:

| Artifact | Template | Notes |
|----------|----------|-------|
| `prd/index.md` | `snapct/templates/prd-index.template.md` | `type: PRD Index`. Executive summary, scope, feature map, journey summary table, gap analysis. Links every file below. |
| `prd/personas/{slug}.md` | `snapct/templates/user-role.template.md` | `type: User Role`. One per persona (the actors the code distinguishes: roles, user types, system actors). |
| `prd/product-journeys/{slug}.md` | `snapct/templates/product-journey.template.md` | `type: Product Journey`. One per journey that crosses more than one persona and feature. Written by Sub-agent D. |
| `features/{slug}.md` | `snapct/templates/feature.template.md` | `type: Feature`. One per feature in the confirmed feature map. Holds the feature's requirements, rules, validations, scenarios, states and edge cases. Written by the feature spec agents (`phase1-sa-feature.md`). |
| `prd/product-rules.md` | `snapct/templates/product-rules.template.md` | `type: Product Rules`. Rules every feature obeys. Written at the Step 1.5 checkpoint and extended after wave 2. |
| `prd/glossary.md` | inline within `prd-index` conventions | `type: Glossary`. The product's own terms, defined once. |
| `prd/constraints.md` | inline within `prd-index` conventions | `type: System Constraint Set`. |
| `prd/integrations.md` | inline within `prd-index` conventions | `type: Integration Point Set`. |
| `prd/nfr.md` | inline within `prd-index` conventions | `type: NFR Set`. |
| `prd/assumptions-log.md` | inline within `prd-index` conventions | `type: Assumptions Log`. |
| `prd/entry-point-inventory.md` | *(inline format — see Step 0.5)* | `type: Entry Point Inventory`. Working scaffold. Used by sub-agents and verification. |

- **Working method:** Copy each concept template, fill it in place. Copy the product-journey template once per journey when Sub-agent D runs. The feature spec agents copy the feature template, one page each.
- **State tracking:** Update `snapct/state.yaml` after every task; narrative goes to `state-manifest.md`'s audit log.

---

# End of Step 01 — PRD
