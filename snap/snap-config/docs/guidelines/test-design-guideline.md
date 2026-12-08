---
type: Guideline
title: "snap-test-design Create Workflow Update: UI and API Coverage"
description: "Changes to snap-test-design create mode: a per-run artifact folder, context-lake loading and contract testing in step 2, risk register scope in step 3, and a coverage plan that tests each requirement at API or Integration where a request can reach it, and through the UI at E2E where a user can reach it, so a requirement reachable both ways is tested at both levels."
tags: [guideline, test-design]
timestamp: "2026-12-04"
snap:
  consumers: [snap-test-design]
---

## Contents

| Section | What it changes |
| --- | --- |
| 1. Run folder | Where the checkpoint and plan are written |
| 2. Step 1: Detect Mode | Run identity from a spec folder; folder creation |
| 3. Step 2: Load Context | Context-lake loading and its test-design narrowing; Extract list, with UI surfaces and level feasibility; `inputDocuments`; contract testing; browser E2E fragments; asking open questions and recording skipped ones |
| 3A. Step 3: Risk and Testability | Risk register scope; acceptance-criterion, baseline and residual risks; risk ID order; UI observability of each risk |
| 4. Step 4: Coverage Plan | Overridden passages; epic scope; the dual-level rule and mirror rows; allowed levels; coverage design with techniques 1 to 19 at API and through the UI; risk rows and priority; NFR scenarios; coverage targets; plan output and coverage check; related updates |
| 5. Checklist overrides | `checklist.md` lines that are replaced, and items that are added |

## 1. Run folder

Each run keeps its files in one folder, `{run_folder}`, which step 1 sets from `run_key`:

```
{test_artifacts}/test-design/{run_key}/
  test-design-progress-{run_key}.md     progress checkpoint
  test-design-epic-{epic_num}.md        epic-level plan written in step 5
```

The checkpoint path above replaces the checkpoint path every step names: `outputFile` in steps 1 to 4 and in Resume (step 01b), and `progressFile` in step 5. Resume lists checkpoints with `{test_artifacts}/test-design/*/test-design-progress-*.md`.

The plan path above replaces the `outputFile` of step 5 in epic-level mode, so the plan and its checkpoint sit in the same folder. `epic_num` is the value step 1 resolved (the epic number, or `run_key` when the epic has no number, see 2.1); step 5 does not re-derive it. Step 5 creates `{run_folder}` if it does not exist.

- **Edit and validate modes** (`steps-e`, `steps-v`) look for `test-design-epic-{epic_num}.md` in `{test_artifacts}/test-design/*/`. When the epic has no number, `epic_num` is the run folder name, so the plan is `{test_artifacts}/test-design/{epic_num}/test-design-epic-{epic_num}.md`.
- **System-level documents** (`test-design-architecture.md`, `test-design-qa.md`), the `{project_name}-handoff.md` document, and `exploration/` stay where the skill writes them.

## 2. Step 1: Detect Mode

### 2.1 Section 4, Resolve Run Identity

Add at the end:

> When the epic carries no number and the input is a spec folder under `{project-root}/_snap-output/specs/`, set `run_key` to that folder's name, in place of the title slug. For example, `_snap-output/specs/spec-<feature-name>/` gives `run_key` `spec-<feature-name>`. With no spec folder, keep the title slug.
>
> When the epic carries no number, set `epic_num` to the final `run_key` (the spec folder name, or the title slug), so the plan file is `test-design-epic-{run_key}.md`. When the epic has a number, `epic_num` is that number. Carry `epic_num` forward with `run_key`.
>
> Set `run_folder` to `{test_artifacts}/test-design/{run_key}/` and carry it forward with `run_key`.

### 2.2 Section 6, Save Progress

Replace "Create the `{test_artifacts}/test-design/` folder if it does not exist" with:

> Create the `{run_folder}` folder if it does not exist.

## 3. Step 2: Load Context

### 3.1 Section 2, Load Project Artifacts (Epic-Level Mode)

Add to the end of the **Load** list:

> - Context lake documents, found with section 3 of `{project-root}/docs/guidelines/context-lake-read.md` (it sets how much of each to load). No `lake.yaml` → load nothing from the lake. Paths are under `{project-root}/_snap-output/context/`:
>    - **Features:** matched in full; related only where they define or use a changed term (`features/`)
>    - **Personas and rules:** `prd/personas/`, `prd/product-rules.md`
>    - **API, modules, data:** `api/endpoints/`, `prd/entry-point-inventory.md`, `modules/`, `data-model/entities/`
>    - **Journeys:** feature journeys, `prd/product-journeys/`
>    - **Open questions:** `open-questions/`, `prd/assumptions-log.md`
>    - **Impact:** `blast-radius-map.json`
>    - **NFRs and integrations:** `prd/nfr.md`, `prd/constraints.md`, `prd/integrations.md`
>    - **Architecture:** `architecture/index.md`, `deployment.md`, `patterns.md`
>    - **Never:** `architecture/coding-conventions.md`, `prd/open-questions.md`, `.scratch/`, `.cache/` (except `lake-index.yaml`), and the lake's report and log files
> - Loaded files give context. A file outside the epic (related features, `prd/product-journeys/`, `blast-radius-map.json`, endpoints, modules, entities, NFR, constraint and integration files) adds coverage only under the epic scope rule in section 4.
> - Add the path of every loaded context lake file to `inputDocuments` (3.2).

**Narrowing for test design.** For this skill only, these rules narrow section 3 of `context-lake-read.md`. That file is shared by other skills and stays unchanged.

> - **Freshness (added for test design):** read `source_commits` and `status` in `lake.yaml`. For each repo that owns a matched feature's section 11 modules, run `git diff --stat <source_commit>..HEAD -- <module paths>` in `{project-root}/<repo>/`. If those modules changed, or `status` is not `verified`, check each lake fact the plan relies on against the code, and record each difference as a clarification. If the repo is not checked out, record `freshness not checked: <repo> absent` and treat its lake facts as an assumption risk.
> - **Targeted read:** search for the ID's definition line (`^- <ID> ` for BR, VAL, SC, ST, Q and D; `^#### <ID>:` for FR and UJ) or the section heading, then read only that block or section by line range. Use `.cache/lake-index.yaml` when it exists. A targeted read is not "load in full".
> - **Matched features:** load in full, unchanged.
> - **Related features, shared and foreign IDs, open questions:** targeted reads only.
> - **Entry points:** load the endpoint doc only for an entry point that a story adds or changes, that runs a changed rule, or that reads or exposes a changed record. Do not load the other section 11 entry points.
> - **Modules:** search the module page for the feature's entry points and rule IDs, and read those line ranges.
> - **Entities:** read the field list and the fields the stories change.
> - **Architecture:** search the headings for the matched modules' names, and read those sections.
> - **Blast radius:** extract the dependents with a search or command. Never read `blast-radius-map.json` whole.
> - **Matched features (tier b):** when offering candidates, propose as matched only a feature whose BR, ST, entry point or entity a story changes. Propose the rest as related.
> - **Changed terms:** a record name counts only when a story changes that record's rule or fields, not when the story only writes one (such as adding a note).
> - **NFRs, constraints, deployment:** load only the sections for the NFR categories, constraints and services the stories touch.

Add under **Extract**, below **Testable requirements**, for each requirement:

> - **Happy paths:** every valid flow, including alternate valid roles and the entry points that reach this requirement
> - **Technique inputs:** what techniques 1 to 19 of section 4.2 draw on: each limit with its source and each input's valid and invalid partitions; forbidden operations and unauthorized roles; rules with 2 or more conditions; entity states and their triggers; state-changing operations and what a duplicate, retried or replayed request must do; records two actors can change at once and the defined outcome; copied or derived values and their authoritative record; changes that must leave an audit entry, with its content; and each record or screen the epic adds or changes. Include expired sessions or tokens where technique 18 applies.
> - **Cross-feature regression:** modules or flows outside the epic that share data, UI or flows with this feature, each named explicitly with the shared touchpoint (planned under 4.2)
> - **Enumerations:** each list of alternatives (roles, statuses, entry points, triggers, cases where something is or is not done) with all its members, including catch-alls such as "any other role"
> - **Qualifiers:** each restricting condition, such as by that actor, on that record, after an event, only one result, or the latest N
> - **Negative outcomes:** each statement that something does not happen (no note, no entry, not shown, unchanged), with every event it names
> - **Inherited behaviour:** each screen or rule defined as "same as" another, with what it inherits and its exceptions
> - **Derived display values:** each shown or exported value taken from another record, and whether it is a snapshot or the current value
> - **Parameterised triggers:** each trigger stated in general terms, such as "a configuration value changes" or "a setting is saved", expanded into each value it covers × each direction of change (raise, lower), plus saving the value unchanged and restoring its default. Each expanded member is an enumeration member.
> - **UI entry points:** every control that starts each operation the epic adds or changes: single and bulk actions, combined actions (such as save and submit, or create and send), quick-create forms, and copy or duplicate actions. Take them from journeys, the entry-point inventory and the UI code, not only from API endpoints. Map each control to the endpoint it calls. An endpoint that no UI control calls is UI-unreachable (4.0).
> - **Existing guards and validation:** for each entity and field the epic reads or changes, the operations each state forbids (such as editing a closed order) and the existing field validation (VAL). They stay in force unless a story changes them, and techniques 1, 5 and 6 use them. Note for each validation whether the UI enforces it, the backend enforces it, or both.
> - **Outcomes per operation:** every outcome one operation produces, such as a status change, a derived value, a history entry or a notification. Technique 6 uses them.
> - **UI surface per outcome:** for each outcome above, and for each rule, state and record the epic changes, the screen, list, detail view, history panel, message, export, download or notification where a user can see it, and the role that can see it. An outcome with no UI surface is UI-unreachable (4.0).
> - **Level feasibility:** for each acceptance-criterion clause, business rule, validation rule and edge-case row, whether it is UI-feasible, API-feasible, or both. It is **UI-feasible** when a user can trigger it from a UI control and see its outcome on a UI surface. It is **API-feasible** when a request to one service, or one owned store, queue, file or event boundary, can trigger it and observe its outcome. Section 4.0 sets the rows that follow from it.
> - **Record ownership and scope:** for each record the epic reads or changes, who may see and change it beyond their role: the owner, a team, a branch, a tenant or another scope. Technique 12 uses it.
> - **Existing data:** for each rule, field or status the epic adds or changes, the records already in the system it applies to: records created before the change, records with an empty new field, and records with a value or status the new rules no longer allow, with any migration or backfill the requirements describe. Technique 13 uses it.
> - **Bulk actions:** for each bulk action the epic adds or changes, its selection limit, whether select-all spans pages, and what it does when some selected records are not eligible. Technique 14 uses it.
> - **Stored and shown values:** each value whose stored form differs from what a user sees or enters: a date or time in another time zone, a rounded amount, a unit, a trimmed or reformatted text. Technique 16 uses it.

### 3.2 Section 6, Save Progress

`inputDocuments` lists every document loaded in step 2, context lake files included, with paths relative to `{project-root}` and in load order, plus the knowledge fragments loaded in section 4 of step 2.

### 3.3 Contract testing (Deterministic Knowledge Selection)

Replace "Contract testing is relevant only when repository facts show existing Pact artifacts, dependencies, configuration, or broker variables, or when the task explicitly requests contract testing. A service count or target-state architecture alone does not open a contract branch." with:

> Contract testing is relevant when any of these holds: repository facts show Pact artifacts, dependencies, configuration or broker variables; the task requests contract testing; or an epic story adds or changes an API that a frontend, another service or a third party consumes, or an API this service consumes from another. The Pact.js Utils, Contract Testing and Pact MCP fragment branches in section 4 of step 2 then open under their remaining conditions.

The contract scenarios themselves are planned in step 4 (4.2, **Contract testing**).

### 3.4 Section 4, Load Knowledge Base Fragments (Epic-Level Mode)

Add this branch to the closed fragment set of step 2, after **Epic-Level Mode (Required)**:

> **Browser E2E (if any epic story adds or changes a screen, a UI control or a user-visible outcome):**
>
> - `playwright-config.md`, `selector-resilience.md`, `network-first.md`, `intercept-network-call.md`

The branch is part of the closed set: it opens on the stated condition only, and the "Do not add fragments from… general usefulness" rule of step 2 still applies to every other fragment.

### 3.5 Open questions (end of step 2)

Before step 3, ask the user the open questions that bear on the epic.

- **Collect.** Open questions, TBD and TBC items in the epic's stories, acceptance criteria and spec; lake Q-IDs a story cites or that govern a rule the epic changes (targeted reads, 3.1); each expected result the sources do not state, and every other clarification this guideline would record (a lake fact that differs from the code, a missing maximum, a conflict between sources). A clarification is an open question: it is asked and logged here, not only noted in a row. `prd/open-questions.md` stays excluded. Remove duplicates, and number each `OQ-01`, `OQ-02`, … with its source.
- **Ask.** Up to four at a time (with `AskUserQuestion` where available), each with its source, the scenarios or risks it affects, and a "Skip — record as unresolved" option. Offer no answer, recommended option, default or suggestion, and do not word a question to lean toward one: the user answers in their own words. Step 3 starts only when every question is answered or skipped; "skip all" skips the rest. With no questions, tell the user so in one line.
- **Answered.** The answer is a source for this run, cited as `User answer OQ-nn`. It is no longer a clarification and blocks nothing.
- **Skipped.** Invent or assume no answer, and make no recommendation in the plan or in chat. Each scenario that depends on it is `Blocked` (4.2), with `Blocked — OQ-nn skipped` in its row's `Notes`.
- **Record.** The plan gets an **Open Questions** section just before Assumptions and Dependencies, one line per question, no table:
    - `OQ-nn: {question} — Answered: {answer}`
    - `OQ-nn: {question} — Skipped (unresolved)`

  With no questions, the section reads "No open questions identified in the sources." Skipped questions are also listed under Risks to Plan, and the Executive Summary states how many were answered and how many skipped.
- Nothing is written back to the PRD or the context lake.

## 3A. Step 3: Risk and Testability

These rules widen the risk register so that more behaviour gets risk-linked coverage rows. They apply to section 2 of step 3 (All Modes: Risk Assessment).

### 3A.1 Risk register scope

Replace "Ground every risk in an explicit statement from the supplied epic or a named artifact loaded for this run…" and "Keep the register bounded by the scope supported by the supplied epic or a named artifact loaded for this run. Do not add plausible risks merely because they are common in other systems. If a concern has no supporting statement, record it as an assumption or clarification outside the risk register." with:

> - Ground every risk in one of: a gap statement from the supplied sources, an acceptance criterion (3A.2, item 3), a baseline risk triggered by story behaviour (3A.2, item 5), or a residual risk (3A.2, item 4). Record the supporting statement, or the baseline name with the story text that triggers it, in `Description`.
> - Keep the register inside epic scope (section 4).

### 3A.2 Risk derivation procedure

Replace item 3 ("Register exactly one scored risk per merged gap statement. Acceptance criteria and stories that only restate intended behavior verify that behavior through coverage rows. They add no scored risk unless they also state a gap.") with:

> 3. Register exactly one scored risk per merged gap statement. Then register one scored risk for each acceptance criterion whose failure has a security, data-integrity, financial or compliance consequence, unless a gap risk already covers the same failure.

Replace item 4 ("When the supplied sources state no gap at all, register one residual risk for each story… When any gap statement exists, add no residual risks.") with:

> 4. When the supplied sources state no gap at all, register one residual risk for each story that no other risk in this procedure covers, owned by that story and scored from its most likely failure. When any gap statement exists, add no residual risks. Do not merge stories and do not split a story.

Add item 5 before the existing item 5, which becomes item 6:

> 5. Check each story against the baseline list. Register a baseline risk when the story has the triggering behaviour and no risk above already covers that failure.
>
>    | Baseline | Category | Triggering behaviour in the story |
>    | --- | --- | --- |
>    | Unauthorized access | SEC | Adds or changes a protected screen, endpoint or role check |
>    | Input validation bypass | SEC | Accepts user input or an uploaded file |
>    | Data loss or corruption on save | DATA | Creates, updates or deletes a record |
>    | Duplicate or replayed submission | DATA | Has a state-changing operation |
>    | Concurrent change | DATA | Changes a record that two actors or processes can change |
>    | Inconsistent copied or derived value | DATA | Stores or shows a value taken from another record |
>    | Integration failure | TECH | Calls another service or a third-party API |
>
>    Register one Integration failure risk per service or third-party API called. Score each risk from the story's most likely failure.

**Risk ID order.** Replaces the ordering in "Assign unique canonical IDs `R-001`, `R-002`…": gap risks come first, in source order. After them, story by story in story order: acceptance-criterion risks, then baseline risks in table order, then the residual risk.

**UI observability.** For each risk, write in the risk register's `Mitigation` cell how the failure shows in the UI: the screen and the visible symptom (a wrong value, a missing entry, an error message, a forbidden action that succeeds). For a risk whose failure no UI can show, write "No UI surface"; the risk keeps its score, and its rows follow 4.3.

Each new risk gets its primary coverage row, and a secondary row, under 4.3.

## 4. Step 4: Coverage Plan

This run plans no `Unit` or `Component` tests. It plans `API` and `Integration` coverage in full, and on top of it plans every UI-feasible requirement (3.1, **Level feasibility**) at `E2E`, with its variations enumerated through the UI. `E2E` also covers every user journey in epic scope.

**Overridden passages.** Besides the passages named in 4.1 to 4.4, these rules override:

- In `test-levels-framework.md`: the anti-patterns "E2E testing for business logic validation" and "Duplicate coverage across levels", the **Duplicate Coverage Guard** questions, and the **When to Use Which Level** table, for every `E2E` row this guideline requires.
- In `test-priorities-matrix.md`: the `E2E Coverage` column of **Test Coverage by Priority** ("All critical paths", "Main happy paths", "Smoke tests", "Manual only"). `E2E` coverage at each priority is what 4.0 and 4.2 plan.
- In step 4: "Avoid redundant coverage across test levels" and "Ensure no duplicate coverage across levels" mean the duplicate coverage guard of 4.2.
- In `test-design-template.md`: "Every scored risk has exactly one risk-linked row…" is replaced by 4.3.

**Epic scope.** A scenario is in scope when it exercises behaviour that a story of this epic adds or changes. Files loaded from outside the epic give context and add a row only where an epic story touches them. The one planned exception is cross-feature regression (4.2), which covers only the shared touchpoint.

### 4.0 The dual-level rule

**Backend rows.** `API` and `Integration` rows and their Scenario Table lines are exactly those that the level-selection ladder (4.1), the technique gate (4.2) and the `API` and `Integration` clauses of the Input rules (4.2) produce. Plan the backend rows in full before adding any `E2E` row. Level feasibility never creates a backend row, and `E2E` planning never removes, merges, samples or re-levels a backend row or line.

**Mirror rows.** Each backend row that holds at least one UI-feasible variation gets one `E2E` **mirror row**:

- It has the same `Requirement` text and sits under the same priority heading, directly after the row it mirrors.
- The backend row's notes begin `UI mirror: {Req ID}`. The mirror row's notes begin `API mirror: {Req ID}`, followed by `; Secondary (defense in depth)` when it is a risk's secondary row (4.3).
- When two backend rows of the same requirement (such as an `API` row and an `Integration` row) would have the same UI outcome on the same screen with the same data, only the first gets a mirror row; the other's notes say `UI mirror: {Req ID of that mirror}`.
- A backend row that is the secondary row of a risk whose primary row is at `E2E` gets no mirror row; its notes say `UI mirror: {Req ID of that primary}`.

**E2E rule rows.** A UI-only rule (a client-only rule, on-screen formatting and placement, a UI state such as empty, no-results, confirmation or unsaved changes, navigation) and a user-visible outcome the Input rules place at `E2E` only get their own `E2E` row. Its `Requirement` is the rule or screen requirement, its priority follows step 4, section 1, and it has no mirror.

**E2E coverage rule.** This is the one rule for what `E2E` covers; other sections cite it as "(4.0)". Every variation in a mirrored backend row is covered at `E2E` in one of three ways:

1. An `E2E` line in the mirror row drives the variation through the UI and asserts what the UI shows.
2. An `E2E` line asserts the UI prevention: the user can attempt the value and the UI blocks it (4.2, technique 1, **At `E2E`**). A prevention is covered, not UI-unreachable.
3. The variation is UI-unreachable (below), and its backend line is its only coverage.

`E2E` lines follow the **At `E2E`** part of each technique (4.2), not a one-to-one copy of the backend lines. One `E2E` line may cover several backend variations that the UI cannot tell apart, such as a null and an empty value both entered as an empty field; its row notes name the variations it covers. One backend variation may need several `E2E` lines, such as a duplicate request (technique 7).

**UI-unreachable.** A variation or item is UI-unreachable when the user cannot even attempt it through the UI (an endpoint no control calls, a null, wrong data type or omitted field the form cannot send, an event with no UI trigger), or when no UI surface shows its outcome. It is covered by its backend line only, and the plan records nothing extra for it. When it has a nearest UI-observable effect (for example, a duplicate submission seen as one row in the list, not two), plan that effect as an `E2E` line in the covering row's mirror row (add the mirror row if the backend row has none).

**UI-unreachable and Blocked differ.** A `Blocked` scenario is one whose expected result the sources do not state; it is planned and counted at every level it is planned at. A UI-unreachable item has a stated result that the UI cannot reach or show; it is covered at the backend level only and is not marked Blocked.

**E2E scenario rules.** Every `E2E` scenario, in any row, follows these rules.

- **Steps are user actions.** A step is something a user does in the browser or on the device: click, type, paste, select, upload, download, navigate, enter a URL directly, use browser back or refresh, open a second tab, sign in as another user in a second browser session, or wait for time to pass.
- **Assertions are what the UI shows.** An expected result is something a user sees: on-screen text, a field value, a status label, a validation or error message, an enabled or disabled control, a redirect, a list's rows, a history entry, a downloaded or exported file's contents, or a notification delivered to the test inbox a user reads.
- **No step or assertion below the UI.** An `E2E` scenario does not call an API, query a database, read a log, or inspect a queue or event; that check belongs to the backend row. The browser's network traffic may be watched only to confirm that a request was not sent twice; the expected result is still what the UI shows.
- **Preconditions through the UI first.** Reach each precondition through the UI where a UI path to it exists. Use seeded data or test-environment configuration only where no UI path exists (records in a state the UI cannot produce, a set clock date, a feature flag, a stubbed service, a shortened session lifetime), or where the precondition is volume data not under test (such as the 51 records a page size of 50 needs). Name each such precondition in `Test Data` with the prefix `Seeded:` or `Env:`. A seeded precondition is never an assertion.

### 4.1 Allowed levels (step 4, section 1)

| Level         | Status   | Use for                                                                                 |
| ------------- | -------- | --------------------------------------------------------------------------------------- |
| `Unit`        | Excluded | Never planned                                                                           |
| `Component`   | Excluded | Never planned                                                                           |
| `API`         | Allowed  | HTTP or contract behavior of one service, including input rules, role checks, transitions |
| `Integration` | Allowed  | One owned store, queue, file, or event boundary                                         |
| `E2E`         | Allowed  | User journeys, flows across two or more deployables, deadlines measured on real devices, `E2E` rule rows, and mirror rows (4.0) |

The exclusion overrides every `Unit` or `Component` reference in step 4 (its level list and the `Unit` and `Component` branches of its level-selection ladder, whose other branches and tie-breaks stay), in `test-levels-framework.md` (its `Unit Tests` and `Component` sections, "Favor Unit Tests When" rules, and `UNIT` and `COMP` test IDs), and in `test-design-template.md` and `checklist.md`. Where any of them would place a scenario at `Unit` or `Component`, apply the re-leveling rule below.

The level-selection ladder picks the level of each backend row and each journey row. Section 4.0 then adds mirror rows and `E2E` rule rows.

Replace the `Test Level` cell rule with:

> - Each `Test Level` cell contains exactly one canonical value: E2E, API, or Integration. Put performance, operational, device, UI surface and other qualifiers in scenario descriptions or notes.

**Re-leveling.** When step 4 would place a failure at `Unit` or `Component`, use the first allowed level that can exercise it: `API`, then `Integration`, then `E2E`.

- The risk keeps its primary risk-linked row, at the new level.
- Add no compensating rows at other levels. The secondary row (4.3) and the mirror row (4.0) are not compensating rows.
- Name the re-leveling in the row notes: the level step 4 would have chosen, the level used, and why it can exercise the failure.

### 4.2 Coverage design (step 4, section 1)

**Technique-application gate.** Add after the "Decompose into atomic test scenarios" bullet of step 4, section 1:

> For every acceptance criterion, validation rule and story edge-case row in epic scope, decide which of the techniques below apply and enumerate the scenarios. List each scenario as one line in the Scenario table (4.4), and count those lines in the `Test Count` of the row that covers the behaviour. Each technique draws on the Extract list in section 3.1 and is exercised at each level the Input rules in this section assign. Its **At `E2E`** part says how it runs through the UI, under the E2E scenario rules (4.0). A variation planned at a backend level and again at `E2E` is two scenarios, one per level, each in its own row.
>
> 1. **Boundary values.** For each numeric, length, date, age or count threshold, plan min-1, min and min+1. Where a maximum exists, plan max-1, max and max+1. Add zero, negative, empty and null. Use the business threshold from the story or rule, never an invented one. Where the requirements state no maximum, record a clarification and plan no max+1 case. Separately from the rule's thresholds, plan the boundaries of each input's own valid domain: its smallest valid value (such as 1 for a positive whole amount) and the value just below it, and its largest valid value where one is stated. **At `E2E`:** enter each value in the UI field and submit through the form or action that sends it. Where the UI stops a value from being entered or sent (a max length, a number-only field, a date picker range, a disabled submit), the scenario asserts that prevention and its exact message.
> 2. **Corner combinations.** Where a rule has two or more thresholds, add the cases that put each threshold at its boundary while every other threshold sits at its own boundary. Single-threshold boundaries alone do not meet this item. **At `E2E`:** enter each combination in the UI form, as in technique 1.
> 3. **Equivalence partitions.** One case per valid and per invalid partition of each input. State the representative value used. For each qualifier (3.1), add one case where only that qualifier is not met. **At `E2E`:** enter each representative value in the UI, as in technique 1.
> 4. **Decision tables.** Plan the full table when a rule has up to three independent conditions. Above three, plan a stated pairwise subset and name it in the notes. Mark impossible combinations as impossible. Take condition values from the enumerations (3.1): every named role plus a catch-all role that holds none of them, and every status of the entity, not only those a criterion names. When one list of triggers drives several outcomes (a status change, a history entry, a notification), plan each outcome for each trigger. **At `E2E`:** sign in as each role of the table, including the catch-all role, and set each status through the UI where a UI path exists (`Seeded:` otherwise). Assert each outcome of each trigger on the screen where it shows.
> 5. **State transitions.** Draft the entity's states and its triggers as a table, as a working step that is not written to the plan. Plan each valid cell, including each way out of a resolved or cleared state, with its from-state and its to-state, so a change in each direction is its own scenario. Plan each cell the requirements describe as "unchanged" or "not touched". Plan illegal jumps and re-triggering from a terminal state. **At `E2E`:** reach each from-state through the UI where a UI path exists. For an illegal jump or a re-trigger from a terminal state, assert what the UI does: hides or disables the control, or shows the refusal message; state which the requirements define.
> 6. **Negative and unauthorized paths.** Wrong types, missing mandatory fields, unauthorized roles, invalid transitions, and operations the requirements say are not allowed. Where a rule applies at several entry points, plan the allowed and the refused outcome at each: at `API` once per distinct endpoint, at `E2E` once per distinct UI surface. Each entry-point scenario asserts every outcome of the operation (Outcomes per operation, 3.1), not only the main one, or its notes name the scenario that asserts each outcome it leaves out. **At `E2E`:** a distinct UI surface is a screen, dialog, bulk action or quick-create form. For each protected screen, also plan an unauthorized role entering the screen's URL directly, and the hidden or disabled control for that role.
> 7. **Repeat, retry and idempotency.** For each operation that changes state, plan the same request sent twice, a retry after a failure, and a replay of an already-processed message or event. State the expected result of the second attempt: no change, an error, or a defined update. Plan a retry after a partial failure only where the requirements say what a partial failure leaves behind. **At `E2E`:** plan a double click on the submit control, browser back and resubmit, a refresh right after submit, and the same submit from two tabs. Where the requirements describe a retry after a failure, produce the failure with a stubbed service (`Env:`) and retry from the UI.
> 8. **Concurrency.** Where two actors or processes can change the same record, plan two simultaneous changes to it, and a change that arrives while another is in progress. State which outcome the requirements define (first wins, last wins, conflict error, merge). **At `E2E`:** use two browser sessions signed in as the two actors: both open the record, one saves, then the other saves; and both save at once. Assert the defined outcome on screen in both sessions after refresh.
> 9. **Cross-record consistency.** Where a change to one record is meant to be reflected in another (a copy, a derived value, a summary, a status shown elsewhere), plan: the change propagating, the source changing after the copy was made, and the two records disagreeing. State which record is authoritative per the requirements. For each derived display value (3.1), plan the source changing after the record was made, and assert the snapshot or current value the requirements state. **At `E2E`:** change the source on its screen and check the other record's screen; change the source after the copy was made and check the copy; assert the value on screen.
> 10. **Event and audit-trail completeness.** Where the requirements record each change as an entry (a note, log line, history row or event), plan: one entry per change, an entry for each kind of change (add, update, remove), correct content in each entry (who, what, when, old and new value where stated), entries in order after several consecutive changes, and no entry when the change fails or is rejected. Plan each negative outcome (3.1) for every event it names, such as both add and remove. Where one history list mixes entry kinds, plan their order after a sequence of mixed changes. **At `E2E`:** plan each case on the screen that shows the entries (history panel, notes list, activity log).
> 11. **Record handling and UI states.** For each record or screen a story adds or changes, plan the cases below that its requirements describe. **At `E2E`:** plan each case through the screen that owns it.
>     - **Uniqueness and duplicate records.** Create, and edit, a record whose unique field or fields match an existing record. Plan an exact match. Plan a match that differs only in letter case or surrounding spaces, and a match against a deleted or archived record, only where the requirements say how those compare. State the expected result: rejection with its exact message, or the defined merge or update.
>     - **Default and generated values.** Each field with a default shows that default on a new record, and a value the user changes is saved instead of the default. Each generated value (ID, reference number, timestamp, code) is produced on create, follows its stated format, and differs across two consecutive creates. State the expected value or format.
>     - **Destructive-action safeguards.** For each delete, cancel, reset, clear or other irreversible action, plan: confirm (the action happens and its result is shown), dismiss (nothing changes), and the exact confirmation text. Where the requirements describe undo, restore or soft delete, plan the record coming back with its values unchanged.
>     - **Persistence.** After a save, the saved values are shown unchanged after a page refresh and after logout and login. Where the requirements describe an unsaved-changes warning, plan leaving with unsaved changes: the warning, staying, and leaving without saving.
>     - **Recovery after a validation error.** Submit with one invalid field and every other field valid. Expect the field's error message, every other entered value still in place, and a successful submit once the field is corrected.
>     - **Lists.** For each list the epic adds or changes, plan: each search and filter it offers (one case per partition of the filter value, technique 3), each sortable column ascending and descending, combined filters, including value pairs that can never occur together and how each filter treats an empty or not-applicable value (Blocked where the requirements do not say how they combine), pagination at the first page, the last page and the page-size boundary (technique 1), the empty state when no records exist, and the no-results state when a search or filter matches nothing. State the exact empty-state and no-results text; "standard empty state" without its text is Blocked.
>     - **Display formatting.** Each value whose format the requirements state (date, time, currency, number, phone, status label) gets one on-screen case, and one case per export or download format the epic produces. Add a case for another place (list, detail page, print view) only where the requirements state a different format there. Include placement and style the requirements state (position, order, label style, inside which existing content), and check each stated format in each export too.
>     - **Inherited screens.** A screen defined as "same as" another gets an `E2E` scenario for each inherited user-visible behaviour (columns, links, filters, export), not only for its exceptions.
>     - **Import, export and attachments.** Import: a valid file, a file with some invalid rows (state whether the whole file or only those rows is rejected, and the error reported), an unsupported file type, a file over the size limit, and an empty file. Export: the file holds the columns and records of the list and filters it was exported from, in the stated format. Attachments: upload, preview, download, and a user without permission to view or download them.
> 12. **Record-level access.** For each record the epic reads or changes (Record ownership and scope, 3.1), plan a user whose role allows the operation but who is outside the record's scope (another owner, team, branch or tenant): viewing, changing and deleting it are refused, and lists, searches, counts and exports leave it out. Plan a user inside the scope as the control case. Where the sources state no scope rule for a record that has an owner, the scenario is Blocked. **At `E2E`:** sign in as the out-of-scope user, open the record's URL directly, and check the list, search, count and export.
> 13. **Existing data.** For each rule, field or status the epic adds or changes (Existing data, 3.1), plan a record created before the change: it is shown, filtered and exported as the requirements state, an empty new field shows its stated default or placeholder, and editing and saving it applies the new rule. Where the requirements describe a migration or backfill, plan a migrated record and its values. A record with a value or status the new rules no longer allow is Blocked unless the requirements say how it is handled. **At `E2E`:** create the pre-change records as `Seeded:` preconditions, then view, filter, export, edit and save them through the UI.
> 14. **Bulk actions.** For each bulk action the epic adds or changes (Bulk actions, 3.1), plan: every selected record eligible; a mixed selection where some records are not eligible, with the stated result (all refused, or the eligible ones processed and each refused record reported); the selection limit at its boundary (technique 1); and select-all across pages where the list offers it. Assert, per selected record, whether it changed, and the summary shown. **At `E2E`:** select the records in the UI list, run the bulk action, and check each record and the summary on screen.
> 15. **Input content.** For each free-text field and text parameter the epic adds or changes, plan: leading and trailing spaces (kept or trimmed, as the requirements state); accented letters and a non-Latin script; an emoji; the maximum length counted in characters with multi-byte characters; and markup, script and query text (`<b>x</b>`, `<script>alert(1)</script>`, `' OR '1'='1`) stored unchanged and shown as plain text, never run. Where the sources do not say whether a character class is allowed (such as emoji), that scenario is Blocked. **At `E2E`:** type and paste each value into the field, then check it on the detail page, in the list and in the export.
> 16. **Stored and shown values.** For each value under Stored and shown values (3.1), plan: a value entered is stored in the stated form, a stored value is shown in the stated form, and the value is unchanged after save and reload. For dates and times, add the day boundary where the user's time zone and the server's differ, a daylight-saving change, the end of a month, and 29 February, where a rule depends on the date. For amounts, add the rounding midpoint (such as 10.005 to two decimals). **At `E2E`:** enter the value in the UI and check it on screen after reload, with the browser's time zone set (`Env:`) to differ from the server's where time zones apply.
> 17. **Own-service failure.** For each operation the epic adds or changes, plan this system's own backend returning an error and not answering in time: the message the user sees, entered values still in place, the submit control disabled while the request runs, and a successful retry. Plan only the outcomes the requirements or the existing UI's error handling define; otherwise the scenario is Blocked. **At `E2E`:** produce the error and the delay with a stubbed backend response (`Env:`).
> 18. **Session expiry.** Where the epic adds or changes a form, a multi-step operation, or auth-sensitive behaviour, plan the session expiring before submit, and signing out in another tab before submit: the user is sent to sign in and, after signing in, lands where the requirements state, with entered values kept or discarded as they state. At `API`, plan a request with an expired token and one with no token, both refused. Where the sources state no result, the scenario is Blocked. **At `E2E`:** expire the session with a shortened session lifetime (`Env:`), or sign out in a second tab.
> 19. **Conditional cases.** Plan each of these only where the sources describe it. **At `E2E`:** set the flag, the configuration or the test clock as an `Env:` precondition, and read notification content from the test inbox.
>     - **Feature flags and configuration switches:** behaviour with the switch on and off, and switching it while records are in progress.
>     - **Time-triggered rules** (expiry, deadlines, scheduled status changes): just before, exactly at, and just after the time, with a set test clock.
>     - **Calculation limits:** the largest total the rule allows, and a total built from the most line items allowed.
>     - **Notification content:** each recipient, the subject, each body field and each link, not only that a notification was sent.
>
>     Levels for techniques 11 to 19 follow the Input rules below.
>
> **One scenario, several techniques.** Within one level, a scenario that satisfies more than one technique is planned once, with one line in the Scenario table, and its notes name each technique it covers. Examples: a minimum of 0 makes "zero" and "min" the same scenario; an invalid transition is planned under technique 5 and not again under technique 6; a duplicate request and the duplicate audit entries it may leave are planned under technique 7 and not again under technique 10 or 11; a maximum-length emoji value is planned under technique 15 and not again under technique 1. The same variation at a backend level and at `E2E` is not a duplicate (4.0).
>
> Techniques 7 to 19 apply only where a requirement, existing behaviour or a scored risk supports them. An expected result the sources do not state follows the Blocked rule below.
>
> Every scenario uses concrete data: the actual field values, roles, statuses and dates the scenario runs with. A derived value or formula, such as an age computed from a date or a total computed from line items, carries a worked example, and any time-dependent input states its reference date. Every expected result is an observable value, status or exact text, and cites the acceptance criterion or business rule; at `E2E` it is something the UI shows. A scenario whose expected result the sources do not state is recorded as a clarification and marked Blocked, not given an invented result (the Blocked rule). A Blocked scenario is Blocked at every level it is planned at. A Blocked scenario's Title names the data and the behaviour under test and states no expected result (4.4 Title), and no other scenario assumes an answer to its question.

The gate adds no level and no row of its own. Scenarios still sit in the rows of 4.0 to 4.3, and Epic scope (section 4) decides whether a scenario is in scope.

**Input rules.** These set the level of every scenario the technique gate enumerates. Count each variation in `Test Count` of the row it belongs to.

- **Backend-owned rule:** every variation at `API` or `Integration`. This covers techniques 7 to 10, 12 to 14, the stored form in technique 16, the `API` part of technique 18, and from technique 11: uniqueness, default and generated values, import validation and export content. Its mirror row follows 4.0.
- **User-visible outcome:** an `E2E` rule row (4.0). This covers, from technique 11: confirmation dialogs, persistence across refresh and logout, recovery after a validation error, list states, on-screen and print formatting, inherited screens, and attachment preview; technique 17; and the UI part of techniques 15, 16 and 18.
- **Client-only rule** (validation, formatting, or limits enforced in the UI with no backend call): an `E2E` rule row, with each limit value and partition as its own scenario.
- **Rule enforced on both sides:** the backend variations at `API` or `Integration`, and the mirror row under the E2E coverage rule (4.0).
- **Rule with no UI surface** (a backend-only calculation, scheduled job, event handler, or stored value no screen shows): `API` or `Integration` only (4.0, **UI-unreachable**).
- **Rule rows and journey rows stay apart.** Rule variations sit in the backend row, its mirror row or an `E2E` rule row (4.3, Priority inheritance), not in a journey row.

**End-to-end coverage.** `E2E` is not limited to critical user journeys. Plan an `E2E` scenario for every user journey that passes through behaviour a story of this epic adds or changes: journeys implied by the stories, journeys of the matched feature, and any journey in `prd/product-journeys/` or a related feature that includes such a step. Within those journeys, cover every path a user can reach from the UI, happy and negative, and assert the journey's outcome: where it ends, what it produced, and the blocked action, error state or redirect on its negative paths.

- Give each journey its own row. Do not merge journeys to save count.
- A journey row runs the whole journey. A validation message or refusal that a mirror row or `E2E` rule row already asserts is not repeated in the journey; the journey row's notes name that row. A journey's happy path is not a duplicate of a rule row's valid-partition line.
- A journey row covers a scored risk only when it is that risk's primary row or secondary row (4.3). Every other journey row uses `-` in `Risk Link`.
- A journey is not promoted to P0 or P1 because `E2E` covers it. Priority follows the rules of step 4, section 1.
- **Duplicate coverage guard.** Before adding a scenario, check that no other row at the same level already asserts the same failure with the same data (at `E2E`, on the same UI surface). Across levels, the only allowed overlaps are: a backend row and its mirror row (4.0); a journey at `E2E` with its underlying rule at `API` or `Integration` (user experience versus rule); and a secondary row (4.3).

**Cross-feature regression.** For each module or flow named under Cross-feature regression (3.1), plan one row per shared touchpoint, at the level of the shared boundary: `API` or `Integration` for shared data or contracts, `E2E` for a shared UI or flow. A backend touchpoint row whose data also shows on the other feature's screen gets a mirror row that asserts it on that screen (4.0). Assert that the touchpoint still works after this epic's change. Do not plan the other feature's own coverage. These rows are P2 or P3 and use `-` in `Risk Link`, unless a scored risk links to the touchpoint; then the row is that risk's primary or secondary row under 4.3.

**Contract testing.** When contract testing is relevant (3.3), plan one contract scenario per consumer–provider interaction in epic scope, including service-to-service calls and published events. Its `Test Level` is `API` and its notes say "contract". When the repository has no Pact setup, record the setup as a pre-implementation dependency, not as a reason to skip the scenarios. Contract rows have no mirror row; the UI side of each interaction is planned under **Service interactions**.

**Service interactions.** For each call to another service or third-party API, and each published event, that an epic story adds or changes, plan at `E2E`:

- the success outcome the user sees, in the journey row that triggers it;
- for each Integration failure risk, the provider failing and timing out (`Env:` stubbed provider) and the error, retry or fallback the UI shows, in that risk's `E2E` row (its primary, mirror or secondary row), not in the journey row.

State the expected result from the requirements; where they do not state one, the scenario is Blocked. An interaction with no UI trigger or no UI outcome is UI-unreachable (4.0), covered by its contract or `Integration` scenario.

### 4.3 Risk rows and priority (step 4, section 1)

**Secondary row.** Replace "Give every scored risk exactly one risk-linked coverage row ... do not add a second row for the same risk" in step 4, and "Every scored risk has exactly one risk-linked row, at the one level where its failure first becomes observable" in `test-design-template.md`, with:

> - Give every scored risk one primary risk-linked coverage row, at the single test level where the failure first becomes observable. Record the individual scenarios in the row's `Notes` and their number in `Test Count`. A scored risk of any priority (P0, P1, P2 or P3) also gets one secondary row, under the rule below, except a risk with no UI surface and no second backend level, or an `E2E` primary whose failure no backend boundary can show. No risk gets a third row.

The secondary row of a scored risk:

- Uses the same `Risk ID` in `Risk Link` and sits under the same priority heading as the risk's primary row.
- Uses a different allowed level from the primary row and exercises a different aspect: user experience versus rule. A primary at `API` or `Integration` gets a secondary at `E2E`, asserting what the user sees. A primary at `E2E` gets a secondary at the `API` or `Integration` boundary where the failure starts.
- Its notes begin "Secondary (defense in depth)", after the `API mirror: {Req ID}; ` prefix when it is a mirror row, and say which aspect it exercises.

Which row it is, in this order. For a primary at `API` or `Integration`:

1. **The mirror row**, when the primary row has one (4.0). No further row is added.
2. **A journey row** at `E2E` that already asserts the user-visible outcome of this risk, when the primary has no mirror row. That journey row carries the `Risk ID` and sits under the risk's priority heading.
3. **No UI surface.** For a risk whose failure no UI can show, the secondary row is at the other backend level (`Integration` for an `API` primary, `API` for an `Integration` primary) where the failure can be seen. Where neither exists, the risk has no secondary row, and its primary row's notes say "No secondary row: no UI surface".
4. Otherwise, a new `E2E` row under the rules above.

For a primary at `E2E` (which never has a mirror row, 4.0):

1. **An existing backend row** at `API` or `Integration` that already asserts where this risk's failure starts. That row carries the `Risk ID`, sits under the risk's priority heading, and gets no mirror row (4.0).
2. Otherwise, a new row at `API` or `Integration`, whichever is the boundary where the failure starts. Where neither boundary can show the failure, the risk has no secondary row, and its primary row's notes say "No secondary row: no backend boundary".

**Priority inheritance.** Add after the priority rules of step 4, section 1:

> A scenario takes the priority of the coverage row that covers the rule it tests. Boundary, corner, equivalence, decision-table and state-transition scenarios are planned in the row of the rule they test. They are not moved to a lower-priority row because they are edge cases or because they run at `E2E`. A `Blocked` scenario keeps the priority of its rule. Only a scenario whose own failure has a different documented consequence goes in a separate row, with its own priority from the rules above.

This overrides the "Can defer edge cases" line under P2 and the "Smoke tests only" line under P3 in `test-priorities-matrix.md`, for boundary, partition, decision-table and transition scenarios. The priority of each row still follows the consequence and workaround rules of step 4, section 1.

### 4.3a NFR scenarios (step 4, section 2)

Replace "Keep this concise." with:

> For each in-scope NFR category (security, performance, reliability, maintainability, and any other the sources name), plan one scenario per stated threshold or control, with its level or tool, test data or load profile, and expected evidence artifact. Plan it as a Scenario Table line under the row of the risk or requirement it validates, or under a new row with `-` in `Risk Link`, and count it in that row's `Test Count`. Where a browser or device run can also show the threshold or control, add an `E2E` line for it in that row's mirror row, or in its own `E2E` row with `-` in `Risk Link`, never in a backend row. Its evidence is a screenshot, a trace, a timing measured in the browser, or a downloaded file. Examples: a page or action completing within its stated time, measured from the user's click to the result on screen; a protected screen refused on direct URL entry by a role without access; a stubbed service outage shown as the stated error or fallback. Where the NFRs state them, also plan accessibility (keyboard-only use, focus moving to the error, labels a screen reader announces), each stated browser and screen size, and each stated language and number format at `E2E`. A category with no stated threshold gets a `Blocked` scenario (Blocked rule, 4.2).

Kept: "Do not include full NFR evidence assessment tables or final PASS/CONCERNS/FAIL decisions in test design." The concise-NFR rules for the system-level architecture document are unchanged.

### 4.4 Plan output (step 5)

**Coverage Targets.** Replace the template's Coverage Targets list (Critical paths ≥80%, Security scenarios 100%, Business logic ≥70%, Edge cases ≥50%), and "Coverage target ≥ 80% (adjust if justified)" in step 4, section 5, with the list below. "Adjust if justified" no longer applies: a plan that falls short of a target lists each uncovered item with its reason. Pass-rate gates are unchanged.

> - **Acceptance criteria**: 100%. Every acceptance criterion, validation rule and story edge-case row in epic scope maps to at least one Scenario Table line; an item without a stated expected result is covered by a `Blocked` scenario (Blocked rule, 4.2)
> - **Backend rows**: every row and line 4.0 defines, none reduced by `E2E` planning
> - **UI-feasible items**: 100% at `E2E` under the E2E coverage rule (4.0); those also API-feasible are also covered at `API` or `Integration`
> - **User journeys in epic scope**: 100%
> - **Security scenarios**: 100%, at each level where they are feasible
> - **Business logic (backend-owned rules)**: 100% at `API` or `Integration`
> - **Edge cases**: 100%. Every limit, input, multi-threshold rule, multi-condition rule and entity with states in epic scope has its technique 1 to 5 scenarios (4.2), at each level where it is feasible

An item that neither the UI nor a backend level can reach is a shortfall: list it under Coverage Targets with its reason.

**Req ID column.** Each P0, P1, P2 and P3 coverage table gets one extra column, **Req ID**, as its first column. The template's other columns stay as they are. Each row has a unique `Req ID` (for example `P0-1`, `P1-1`, numbered from 1 within each priority table).

| Req ID | Requirement | Test Level | Risk Link | Test Count | Owner | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| P0-1 | {requirement} | API | R-001 | 9 | QA | UI mirror: P0-2; {techniques; notes} |
| P0-2 | {requirement} | E2E | R-001 | 8 | QA | API mirror: P0-1; Secondary (defense in depth): user experience; {UI surface; variations covered together; notes} |

**Scenario table.** Add to the Test Coverage Plan, after the P3 table and before Execution Strategy, a section named **Scenario Table**.

One table for the whole plan, with no per-row or per-risk headings. One line per scenario, ordered by coverage row as the rows appear in the P0 to P3 tables:

| Test ID | Req ID | Title | Objective | Test Data |
| --- | --- | --- | --- | --- |
| TC-001 | P0-1 | Verify {behaviour} {with the data} {outcome} | {what the scenario proves, and the acceptance criterion or rule it comes from} | {the concrete values the scenario uses} |
| TC-010 | P0-2 | Verify {behaviour} {with the data} {outcome on screen} | {what the scenario proves, on which screen, and the acceptance criterion or rule it comes from} | {the concrete values, and any `Seeded:` or `Env:` precondition} |

- **Test ID.** `TC-{n}`, numbered continuously from `TC-001` down the whole table, with no gaps and no restart per row. Use three digits, four once the plan passes 999 scenarios. Every `Test ID` is unique. This numbering applies when the plan is first written. In Edit mode (`steps-e`) an existing `Test ID` never changes and is never reused: a new scenario takes the next unused number after the highest ID ever issued in the plan, and a removed scenario leaves a gap. Other files, such as manual test cases and test steps, cite these IDs.
- **Req ID.** The `Req ID` of the coverage row the scenario belongs to. Exactly one per line.
- **Title.** Starts with "Verify". It names the data and the expected outcome, so a reader sees what passes without opening anything else. Examples: at `API`, `Verify a password of 7 characters is rejected when the minimum is 8`; at `E2E`, `Verify entering a password of 7 characters on the Sign-up screen shows "Password must be at least 8 characters"`. **Exception: a `Blocked` scenario** (4.2) names the data and the behaviour under test, and states no expected outcome, because the sources do not give one. Example: `Verify the outcome of submitting a password of 129 characters when no maximum is stated`. Stands alone: no "it", "them", "again", "Same" or "as above" pointing at another line.
- **Objective.** One or two full sentences that make sense without the Title or any other line. Pattern: `Proves{ on the {screen}, at E2E} that {behaviour or rule, in plain words}{, technique where one applies}. {Consequence if it fails}. Traces to {AC or BR IDs}{, Risk ID}.` Example: `Proves that a password of 7 characters, one below the minimum of 8, is rejected (boundary). A wrong rule would accept weak passwords. Traces to BR-01, R-001.`
  - States the behaviour proven, and at `E2E` the screen it is proven on. A bare ID ("BR-23", "Story 5 Scenario 1", "Touchpoint") or a bare technique label ("Minimum minus 1", "Technique 7") is not an Objective.
  - Traces to single source items (for example `Story 2 Scenario 5`), never a range such as "Scenarios 1 to 8". A mirror line traces to the same source items as the backend lines it covers.
  - Cites the row's Risk ID whenever its `Risk Link` is not `-`.
  - Holds no clarification, conflict, "proposed" or evidence gap. Those go in the row's `Notes` under the Blocked rule (4.2).
  - Spells out terms (Purchase Order, not PO).
- **Test Data.** The concrete values: field values, roles, statuses, dates with their reference date. A formula carries its worked example (4.2). In an `E2E` line, each precondition not reached through the UI starts with `Seeded:` or `Env:` (4.0). Stands alone: no "Same" or "as above" pointing at another line.

The Scenario table adds no row, no level and no priority. It lists what the technique gate in 4.2 enumerates.

**Coverage check.** Before writing the plan, go through the sources in order: each acceptance-criterion clause with its own outcome, each alternative in a clause that lists several, each edge-case row, Validation bullet, business rule, screen requirement and message. Each needs at least one Scenario table line; a `Blocked` line counts. Then check each mirrored backend row against the E2E coverage rule (4.0). Add any missing scenario under the row that owns its rule. When the plan is being written for the first time, renumber the Test IDs and every Test ID cited in row Notes so they run continuously. In Edit mode, do not renumber: give the new scenario the next unused Test ID (see Test ID above) and leave every existing ID and citation as it is. Then redo the count reconciliation. The check is not written to the plan.

**Count reconciliation.** The Scenario table is the source of every count in the plan. These counts agree:

1. `Test Count` of each coverage row equals the number of Scenario table lines with its `Req ID`.
2. Each "Total P0", "Total P1", "Total P2" and "Total P3" line equals the sum of `Test Count` in its table.
3. The counts in the Executive Summary and in Resource Estimates equal those totals, and the grand total equals the four totals added.
4. When a one-case-per-scenario manual test cases file for the run exists in `{run_folder}` (`manual-test-cases-{slug}.csv` from `snap-test-steps`), its cases per plan row equal that row's `Test Count`, and its total equals the grand total. A deduplicated file (`manual-test-cases-dedup-*.csv` from `snap-manual-step`) merges scenarios by design, so its case count is not compared: instead, every in-scope Test ID appears in its `Source TC IDs` column exactly once, and no Test ID appears there that the Scenario Table lacks.
5. The Executive Summary and Resource Estimates also state the grand total split by level (`API`, `Integration`, `E2E`), and the three level totals add up to the grand total.

A `Blocked` scenario is a planned scenario: it has its line and is counted, and the Executive Summary states how many are Blocked. A decision on an open question is not a scenario: it has no line and no count. Where two counts differ, state both numbers and correct the figure that disagrees with the Scenario table. Never change a count without adding or removing the scenario it counts.

### 4.5 Related updates

- In `test-design-qa-template.md`, the Dev Lead row's "Unit tests, integration test support" describes `API` and `Integration` help, and the support `E2E` scenarios need: stable test selectors (`data-testid`), seeded data for `Seeded:` preconditions, a settable test clock, feature flags, a configurable session lifetime, and stubs for third-party services and for this system's own backend responses (`Env:` preconditions).
- Execution Strategy keeps the template's PR / Nightly / Weekly model and its rule that P0 to P3 are not execution timing. Count the `E2E` lines when judging the 15-minute pull-request budget, and name the `E2E` scenario classes moved to nightly when the budget is exceeded.
- Resource Estimates keeps its per-priority table and adds one per-level table (`API`, `Integration`, `E2E`) whose counts are the level totals of count reconciliation item 5.
- **Known limit downstream.** `snap-test-steps` writes a scenario as a UI case whenever a screen exists ("Screens first… The row's Test Level does not decide this"). Under this guideline, that turns backend-row lines into UI cases that duplicate their mirror lines. Until `snap-test-steps` writes backend-row lines as API cases, check its output for those duplicates. `snap-manual-step` does not have this limit: it writes each line at its row's `Test Level` and never merges a backend line with its mirror line.

## 5. Checklist overrides (create step 5, Resume, Edit and Validate)

`checklist.md` still holds lines that conflict with sections 4.0 to 4.5, or that do not check them. For these runs the lines in 5.1 are replaced and the items in 5.2 are added. Validate applies the replacement wording. It never fails or warns on the old wording.

### 5.1 Replaced lines

| Checklist section | Existing line | Replacement | Source |
| --- | --- | --- | --- |
| Step 3: Coverage Design | "Acceptance criteria broken into atomic scenarios" | "Each acceptance criterion, validation rule and story edge-case row has its scenarios enumerated by the techniques that apply (4.2), at each level where it is feasible" | 4.0, 4.2 |
| Step 3: Coverage Design | "Test levels selected (E2E/API/Component/Unit)" | "Test levels selected (E2E/API/Integration); each backend row with a UI-feasible variation has its mirror row" | 4.0, 4.1 |
| Step 3: Coverage Design | "No duplicate coverage across levels" | "No duplicate coverage at the same level; across levels only mirror rows, journey versus rule overlap and secondary rows" | 4.2 |
| Step 4: Deliverables Generation | "Output file uses template structure" | "Output file uses template structure, plus the `Req ID` column and the Scenario Table" | 4.4 |
| Coverage Matrix | "All requirements mapped to test levels" | "Each UI-feasible requirement mapped to an `E2E` row and each API-feasible requirement to an `API` or `Integration` row, each coverage row with a unique `Req ID`" | 4.0, 4.4 |
| Coverage Matrix | "Test counts realistic" | "`Test Count` of each row equals the number of Scenario Table lines with its `Req ID`" | 4.4 |
| Coverage Matrix | "No duplicate coverage (same behavior at multiple levels)" | "No duplicate coverage of the same failure at the same level; across levels only mirror rows, journey versus rule overlap and secondary rows" | 4.2 |
| Test Level Selection | "E2E used only for critical paths" | "E2E covers every user journey and every UI-feasible rule that passes through behaviour an epic story adds or changes" | 4.0, 4.2 |
| Test Level Selection | "No redundant coverage" | "No duplicate coverage of the same failure at the same level; across levels only mirror rows, journey versus rule overlap and secondary rows" | 4.2 |
| Common Issues: Duplicate coverage across levels | "Use test pyramid - E2E for critical paths only" | "Plan backend-owned rule variations at API or Integration, cover them at E2E under the E2E coverage rule, and leave at API or Integration only what the UI cannot reach" | 4.0, 4.4 |
| Quality Gates | "Coverage targets specified (≥80% recommended)" | "Coverage targets specified as in 4.4 (backend rows in full; 100% of acceptance criteria, UI-feasible items at E2E, journeys, security scenarios, backend rules and edge cases)" | 4.4 |

"Component tests for UI interactions" and "Unit tests for edge cases and algorithms" are not applicable (4.1). Boundary, partition, decision-table and transition scenarios are checked by the items in 5.2.

### 5.2 Validate adds

**Levels and rows**

- [ ] Backend rows and lines are those 4.0 defines; none was removed, merged, sampled or re-leveled after `E2E` rows were added.
- [ ] Each backend row with a UI-feasible variation has one mirror row directly after it, with the same `Requirement` and priority heading and the `UI mirror:` and `API mirror:` notes of 4.0, or a `UI mirror:` note naming the shared mirror or the `E2E` primary.
- [ ] Each variation of a mirrored backend row is covered under the E2E coverage rule (4.0): an `E2E` line driving it, an `E2E` line asserting the UI prevention, or no `E2E` line only because the variation is UI-unreachable (4.0).
- [ ] Each UI-only rule and user-visible outcome has its `E2E` rule row.
- [ ] Every `E2E` step is a user action and every `E2E` expected result is something the UI shows. No `E2E` step or assertion calls an API, queries a database, or reads a log, queue or event.
- [ ] Every `E2E` precondition not reached through the UI is marked `Seeded:` or `Env:` in `Test Data`, is used only where 4.0 allows, and is never an assertion.
- [ ] Each UI-unreachable item has its nearest UI-observable `E2E` line where one exists, and each scored risk with no UI surface says "No UI surface" in its `Mitigation` cell.

**Plan format**

- [ ] Every P0, P1, P2 and P3 coverage table has `Req ID` as its first column, and every `Req ID` is unique.
- [ ] The plan has one Scenario Table, with no per-row or per-risk headings, after the P3 table and before Execution Strategy.
- [ ] Test IDs have no duplicates and run continuously from `TC-001` with no gaps, except in a plan changed in Edit mode, where existing IDs are unchanged and gaps from removed scenarios are allowed. Every line's `Req ID` exists in a coverage table.
- [ ] Every Scenario Table title starts with "Verify" and names the data and the expected outcome; at `E2E`, the outcome as the user sees it. A `Blocked` scenario's title instead names the data and the behaviour under test, with no expected outcome (4.4 Title).
- [ ] Every Scenario Table `Test Data` cell holds concrete values, and each formula carries a worked example with its reference date.
- [ ] Every Objective follows the 4.4 Objective rules, every `E2E` Objective names the screen, and every Title and Test Data cell stands alone.

**Techniques**

- [ ] Each rule with a numeric, length, date, age or count threshold has its boundary scenarios, each rule with two or more thresholds has its corner combinations, and each entity with statuses has its transition scenarios (4.2), at each level where the rule is feasible.
- [ ] Each state-changing operation in epic scope has its repeat, retry and idempotency scenarios; each record that two actors can change has its concurrency scenario; each copied or derived value has its consistency scenarios; each change that must leave an entry has its audit-trail scenarios; each at the levels the Input rules assign and with the **At `E2E`** part of each technique (4.2).
- [ ] Each record or screen in epic scope has the technique 11 scenarios its requirements describe, at the levels the Input rules assign.
- [ ] Each record with an owner or scope has its out-of-scope access scenarios (technique 12); each changed rule, field or status has its existing-data scenarios (technique 13); each bulk action has its mixed-selection and limit scenarios (technique 14); each free-text field has its input-content scenarios (technique 15); each stored-and-shown value has its round-trip scenarios (technique 16); each operation has its own-service failure scenarios (technique 17); and each form or multi-step operation has its session-expiry scenarios where technique 18 applies.
- [ ] Each protected screen has its direct-URL refusal scenario and its hidden or disabled control scenario for an unauthorized role, and each protected endpoint has its refused `API` scenario.
- [ ] Each service call or event an epic story adds or changes has its contract scenario where contract testing is relevant (3.3), its success scenario in the journey that triggers it, and its stubbed-failure scenario in the Integration failure risk's `E2E` row unless the interaction is UI-unreachable.
- [ ] Each enumeration member, qualifier, negative outcome, inherited behaviour and derived display value (3.1) has its scenario. Decision tables include a catch-all role, every status, and each trigger × outcome. Each entry point has its allowed and refused scenario: each endpoint at `API`, each UI surface at `E2E`.

**Risks, Blocked and counts**

- [ ] Each scored risk has one primary row and one secondary row chosen in the order of 4.3, or "No secondary row: no UI surface" or "No secondary row: no backend boundary" in its primary row's notes. No risk has a third row.
- [ ] Edge-case scenarios follow Priority inheritance (4.3).
- [ ] A scenario whose expected result the sources do not state is marked `Blocked` in the covering row's `Notes`, with its clarification, at every level it is planned at. No expected result is invented.
- [ ] No Blocked scenario's Title states an expected result, and no other scenario assumes an answer to a Blocked question.
- [ ] The Open Questions section has one line per collected question, marked Answered or Skipped (3.5), and each scenario that depends on a skipped question is `Blocked — OQ-nn skipped`.
- [ ] Counts reconcile as defined in 4.4, items 1 to 5. A difference is a finding that states both numbers.
- [ ] The Executive Summary states the number of `Blocked` scenarios and the totals per level, and no open-question decision is counted as a scenario.
- [ ] Every acceptance-criterion clause, listed alternative, edge-case row, Validation bullet, business rule, screen requirement and message in the sources is traced by at least one Scenario Table Objective. Each item without one is a finding that names it.