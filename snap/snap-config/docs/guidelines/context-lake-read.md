---
type: Guideline
title: "Context Lake Read Guideline"
description: "How a Snap skill finds and reads the snapct context lake for a spec or set of stories, and records what it loaded"
tags: [guideline, context-lake]
timestamp: "2026-11-20"
snap:
  consumers: [snap-test-design]
  loaded_by: each consumer's _snap/custom/<skill>.toml (persistent_facts)
---

## 1. Lake layout

The lake is `{project-root}/_snap-output/context/`. It is present when that folder holds `lake.yaml`.
All paths below are relative to the lake folder.

```
lake.yaml                      contract, generated, source_commits (one commit per source repo), status, last_verified
blast-radius-map.json          module ownership and import edges between modules
features/
  <slug>.md                    small feature: every section in one file
  <slug>/                      large feature, split into:
    index.md                     hub: 1 purpose and scope, 2 personas, 3 journey table, 4 FRs,
                                 11 entry points and modules, 12 assumptions/dependencies/Q-n/D-n, Retired
    rules.md                     5 business rules (BR), 6 validations (VAL), 10 notifications and integrations
    edge-cases.md                7 critical scenarios (SC), 9 exceptions and error handling
    states.md                    8 states and transitions (ST); may be absent
    journeys.md  or  journeys/<journey>.md    feature journeys (UJ, scope: feature)
prd/
  personas/<persona>.md
  product-journeys/<journey>.md  cross-feature journeys (UJ, scope: product); swimlane names the persona and feature per step
  product-rules.md             shared BR IDs, with a Retired heading
  entry-point-inventory.md     every entry point with handler, file and auth (no callers)
  integrations.md  nfr.md  constraints.md  glossary.md  index.md
  assumptions-log.md           every [ASSUMED] claim, by page
  open-questions.md            full question dump; very large, never load it whole
open-questions/<nn>-<owner>.md questions grouped by owner; answers are written under each question
api/index.md                   endpoint inventory
api/endpoints/<method>-<path-slug>.md
modules/index.md, modules/<module>.md
data-model/index.md, data-model/entities/<service>-<entity>.md
architecture/*.md              index.md is the entry
.cache/lake-index.yaml         machine index (git-ignored; may be absent)
```

Never load: `.scratch/`, `.cache/` (except `lake-index.yaml`), `assessment-report.md`, `verification-report.md`, `pii-log.md`, `agents-candidates.md`.

## 2. Definitions

- **Feature file.** `features/<slug>.md`, or for a split feature the folder `features/<slug>/`. "Load the feature" means load every file of that folder.
- **Load in full.** Read every line of the file, through the `Retired` heading. When a file is too long for one read, read it in consecutive parts until the end. Reading up to a given ID, or skimming by search, is not loading.
- **Matched feature.** A feature found by the tiers in step 2 of section 3. It is loaded in full: every file, not only `rules.md`.
- **Related feature.** A feature that is not matched and that either defines, cites or reads a changed term, or is named in a matched feature's section 1 "Out of scope", section 12 "Assumptions and dependencies", or a product-journey swimlane. Only the parts listed in the Related features row of section 3, step 3 are loaded.
- **Changed terms.** The IDs (BR, ST, entry point, entity) the stories add, change or replace, and the names of the records, tags, events and states they change. These are the search terms for related features and journeys.
- **Feature journey.** A UJ with scope `feature`. A single-file feature keeps its journeys in section 3. A split feature lists them in the section 3 table of `index.md` and writes them in `journeys.md` or `journeys/<journey>.md`.
- **Module name.** Section 11 writes modules as `<repo>:<module>`, for example `api:tag`. `blast-radius-map.json` uses only the part after the colon, for example `tag`.
- **Stories file.** `stories-functional.md` in the spec folder, or `stories.md` when that file is absent.
- **ID definitions.** Each ID is defined on its own line: `#### FR-n:`, `#### UJ-n:`, and `- BR-n`, `- VAL-n`, `- SC-n`, `- ST-n`, `- Q-n`, `- D-n`. Q-n and D-n are defined in section 12 of the feature hub.
- **Shared rule.** A BR ID cited but not defined in the feature is shared and lives in `prd/product-rules.md`.

## 3. Context resolution

Do this when the skill loads its project context, before it builds its output.

1. **Check for a lake.** If `lake.yaml` does not exist, record `no context lake` and skip the rest of this section.
2. **Find the feature(s).** Try the tiers in order and stop at the first that matches. Do not skip a tier whose source exists.
   - a. `SPEC.md` companions that point into `features/`.
   - b. Match story titles and the SPEC problem statement against each feature's title and section 1. Ask the user to confirm before loading. If the user declines to choose, load every candidate.

   If nothing matches, ask the user which feature applies. Do not guess.

   Then find the related features: search `features/` for each changed term, and read the section 1 "Out of scope", section 12 and product-journey swimlanes of each matched feature.
3. **Follow the links.** Load every row below. Paths are relative to the lake folder.

   | Link | Load from | What to load | When missing |
   |------|-----------|--------------|--------------|
   | Matched features | `features/<slug>.md` or every file in `features/<slug>/` | In full, including sections 7, 8 and 9 | - |
   | Related features | `features/<slug>.md` or `features/<slug>/` | Sections 1 and 11 of `index.md`; the BR, VAL, SC and ST definitions that contain a changed term or that a matched feature cites; `states.md` in full when it defines a changed state. Never whole rules or edge-case files. | - |
   | Personas | `prd/personas/<persona>.md` | Personas linked in section 2 of a matched feature that the stories touch, and every persona the stories or SPEC name, allow or deny. A group such as "carriers and dealers" means every persona in it: list `prd/personas/` and load each one that fits. Skip personas the task will not use. | - |
   | Shared and foreign IDs | `prd/product-rules.md`, else search `features/` for `- <ID> ` | Each BR ID cited but not defined in the feature | Defined nowhere, or only under a Retired heading: a dangling ID. Flag it as a gap and never invent its meaning. |
   | Entry points | `api/endpoints/<method>-<path-slug>.md` | Each section 11 entry point of a matched feature, known as `METHOD /path` | Take method, path, handler and auth from section 11 and `prd/entry-point-inventory.md`; record `no endpoint doc` |
   | Modules | `modules/<module>.md` | Only the parts about the feature's entry points, rules and data | Record `no module page` |
   | Entities | `data-model/entities/<service>-<entity>.md`, found through `data-model/index.md` (or `architecture.entity_names`) | Only the entities whose fields the task will create, read or check, by the record types the stories change. Use them for field names and data shape. | - |
   | Feature journeys | `journeys.md` or `journeys/*.md` of matched and related features | Every journey of a matched feature; each journey of a related feature that contains a changed term. Read from the first step to the last alternate and error path. | - |
   | Product journeys | `prd/product-journeys/*.md`, searched for each matched slug and changed term | A journey whose swimlane step belongs to a matched feature and cites a changed BR, state, entry point or record. Read from the first step to the last alternate and error path. | A journey that only passes through the feature: record it as not loaded, with the reason |
   | Open questions | `open-questions/*.md` (search by ID); `prd/assumptions-log.md` | Each Q-n in section 12 of a matched feature, recorded as answered (with the answer) or open; the row of each `[ASSUMED]` item | - |
   | Blast radius | `blast-radius-map.json` | Strip `<repo>:` from each section 11 module. Dependents are the modules whose `imports_from_modules[].module` is one of them, plus the handler module of each section 11 event (`event X — core, Handler` adds `core`). | Record `blast-radius-map.json absent` |
   | NFRs and constraints | `prd/nfr.md`, `prd/constraints.md` | Always | - |
   | Integrations | `prd/integrations.md` | When the stories touch an outbound channel: email, partner listing, external API | - |
   | Architecture | `architecture/index.md` | Only the sections about the matched features' section 11 modules and their event or messaging setup | - |
   | Deployment | `architecture/deployment.md` | The environment and service parts | - |
   | Patterns | `architecture/patterns.md` | When the stories add or change an event, background job or scheduled job | - |

   Load nothing that no link reaches. Record every loaded path, use the loaded files as the PRD and architecture inputs, and show the list of loaded paths to the user.

4. **No link is skipped.** Every row in step 3 is followed, or recorded as not loaded with its reason (the **When missing** column). A document that exists in the lake is never deferred as a "follow-up".

## 4. Secrets (applies to every run)

Never copy secrets, keys, tokens, passwords, connection strings, credentials or cloud resource names found in code or context docs into any output of the skill: the plan or document it writes, its progress checkpoint, the Context Manifest, `Test Data` cells or chat. Refer to each by its environment variable or config key name, for example `Env: PAYMENT_API_KEY`.
