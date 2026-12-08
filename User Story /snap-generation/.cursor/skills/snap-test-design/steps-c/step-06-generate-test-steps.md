---
name: 'step-06-generate-test-steps'
description: 'Expand the finalized coverage matrix into a Zephyr-importable test-step CSV (epic-level only)'
outputFile: '{test_artifacts}/test-steps-epic-{epic_num}.csv'
progressFile: '{test_artifacts}/test-design-progress-{run_key}.md'
testDesignFile: '{test_artifacts}/test-design-epic-{epic_num}.md'
---

# Step 6: Generate Test Steps (Epic-Level Only)

## STEP GOAL

Expand every scenario in the now-finalized coverage matrix into one or more concrete,
Zephyr-importable test cases, each written as a **block of CSV rows — one row per step** —
without re-opening any of step 5's own priority, risk-link, or scoring decisions.

## MANDATORY EXECUTION RULES

- 📖 Read the entire step file before acting
- ✅ Speak in `{communication_language}`
- 🚫 This step is **epic-level only**. If `run_scope` is `system-level`, this step is never reached — step 5 is that run's terminal step. If you somehow arrive here on a system-level run, stop and report the inconsistency rather than proceeding.
- 🚫 Do not change any scenario's Test Level, Priority, or Risk Link. Those were finalized (and, where needed, corrected) by step 5's own checklist validation. This step only adds detail underneath them.
- ✅ Never invent a field name or value. Where a concrete field name, literal value, status code, or field path can't be confirmed from a loaded source, write it as `<fieldName>`/`<value>`/`<expectedValue>` with "(reviewer to validate/update)" appended — see the field mapping below.
- 🚫 **Expected Result is never a description of an outcome — it is the outcome, stated literally.** A status code, a field path with its value, or a literal return value. "Expected status/shape" and similar filler are a defect, not an acceptable placeholder — the `<expectedValue>` convention above exists precisely so a genuinely-unknown value doesn't get papered over with vague prose.

---

## EXECUTION PROTOCOLS:

- 🎯 Follow the MANDATORY SEQUENCE exactly
- 💾 Record outputs before proceeding
- 📖 This is the run's terminal step — there is no next step to load

## CONTEXT BOUNDARIES:

- Available context: `{testDesignFile}`, the epic/story source file, an optional spec file, and whatever architecture documents step 2 already loaded for this run
- Focus: this step's goal only — expanding scenarios into rows, not re-deriving risk or coverage
- Limits: do not re-score risk, do not re-prioritize, do not add or remove scenarios
- Dependencies: step 5 must have already saved `{testDesignFile}` with `workflowStatus: 'in-progress'` and `nextStep` pointing here

## MANDATORY SEQUENCE

**CRITICAL:** Follow this sequence exactly. Do not skip, reorder, or improvise.

## 1. Load Inputs

In this order:

1. **`{testDesignFile}`** — read the Coverage Matrix tables (P0/P1/P2/P3 sections). For each row, capture: Scenario ID (or requirement name if no ID scheme is in use), Test Level, Priority, Risk Link, Test Count.
2. **A spec file, if one exists** — check for `spec.md` or `SPEC.md` in the same folder the epic/story file (loaded by step 1/2 of this run) came from. If found, read it fully: it names companion files and flow diagrams to use as the source of concrete field names and flows. Prefer these over the fallback below.
3. **Architecture fallback, only if no spec file exists** — re-open whichever architecture/tech-spec documents this run's own step 2 already loaded (see that step's recorded `inputDocuments` in the progress checkpoint). Never hardcode a filename here; read whatever this run actually loaded.
4. **The epic/story source file** — for the exact acceptance-criterion (`Given`/`When`/`Then`) text each case traces back to, and for the epic short name / story IDs used in the `Folder` field (§3).
5. **UX/flow documentation, if this run's detected stack (from step 2) is `mobile`, `frontend`, or `fullstack`** — any UX design contract, flow diagram, or screen/navigation inventory named by the spec file (point 2) or already loaded by step 2 for this run. This is the source of concrete screen names, element identifiers, and navigation paths for §3's Mobile/E2E cases. If this run's detected stack is `backend`, skip this — there is no UI to navigate.
6. **`resources/knowledge/maestro-flows.md`, only if this run's Platform tag (§3, Labels) will be `Mobile`** — the same conditional-fragment convention step 2 already uses for other knowledge fragments.

If neither a spec file nor any architecture document is available, proceed anyway — every field that would have come from one becomes a `<fieldName>` placeholder (§3), and this is reported as a count in the completion summary, not treated as a blocker.

---

## 2. Decompose Each Scenario Into Cases

A coverage-matrix scenario can bundle more than one concrete case under a single `Test Count` (e.g. a scenario verifying three named sub-conditions of the same behavior has `Test Count: 3`). Expand each into its own case using the scenario's own acceptance-criterion text as the source of what differs between cases.

**Total case count across the whole epic must equal the sum of `Test Count` across every row of the coverage matrix.** This is checked in §5 — do not merge cases to save space and do not split a single case into two. A "case" is one test case in Zephyr; §3 turns each case into a *block* of CSV rows, one per step, so total CSV row count will be larger than total case count — that's expected, not an error.

---

## 3. Map Each Case to a Block of Zephyr CSV Rows (One Row Per Step)

Each case becomes **one block of consecutive rows**: the first row carries every case-level field plus its first step; every following row in the block is a continuation that carries *only* that next step, with every case-level field left blank.

| Zephyr field | First row of the block | Continuation rows | Notes |
|---|---|---|---|
| Name | A one-line **objective summary** of what this case verifies, starting with `Verify` or `To Test` — e.g. "Verify price calculation uses NC's regulated pricing rules for a same-state move." Not a mechanical `{requirement} — {case label}` concatenation; write it as a real sentence stating what the case confirms | *(blank)* | Single line, required on the first row of each case. **This exact string is also what gets recorded in the progress file (§6) — generate it once, reuse it in both places, never regenerate independently** |
| Precondition | The case's `Given`, plus any fixture/data prerequisite named in `{testDesignFile}`'s "Prerequisites" section | *(blank)* | Multi-line allowed |
| Objective | Two parts, in this order: (1) a `Scenario under test:` line naming the source coverage-matrix Scenario ID and its full requirement text verbatim from `{testDesignFile}` — e.g. `Scenario under test: TS1.5a — Price formula correctness: regulated/unregulated/interstate scenarios`; (2) the fuller version of what Name summarizes — the scenario's own description reworded to state *why*, pulling in the Risk Link's description when one exists | *(blank)* | Multi-line, required. The `Scenario under test:` line is what carries full context into Jira after import — a reader should never have to go back to `{testDesignFile}` to know which TD scenario a case came from. Name and Objective's second part describe the same thing at two lengths — keep them consistent, don't let them drift into describing different things |
| Test Script (Steps) - Step Text | This step's action, expanding part of the case's `When`, using the **exact request shape from the contract** when one is available: real HTTP method and path, real field names, and **literal values** for whatever this case's condition depends on — not a description of the value. Write `state: "NC"`, not `a regulated state`. For a Mobile/E2E case, this means the real screen and element being acted on, not a generic description. **When a needed field name, literal value, screen, or element can't be confirmed, write `<fieldName>`/`<value>`/`<screenName>`/`<elementId>` (reviewer to validate/update)** rather than guessing or writing around it in prose | Same rule — one step's action, not the whole sequence | One step's text per row, not multi-line. See "API Contract Details" and "Mobile/E2E Navigation and Assertion Details" below |
| Test Script (Steps) - Expected Result | This step's expected result, stated as a **literal, checkable assertion** — never a description of one. For an API/Integration case: the exact HTTP status code (`200`, `400`, `404`, …) and the exact response field path(s), each with either its exact expected value (when the test-design document, a business rule, or the contract fixes it) or a precise structural assertion (e.g. `response.body.total is a number > 0, per BR-COMP-3`). For a Unit-level case: the literal return value or thrown error, not a paraphrase of it. For a Mobile/E2E case: the real resulting screen and the specific visible element/text that confirms it, not a vague outcome. Phrases like "expected status/shape", "correct result", or "user sees confirmation" are never acceptable here — if the concrete value genuinely can't be determined from any loaded source, say so as `<expectedValue>`/`<screenName>`/`<elementId>` (reviewer to validate/update) instead of writing vague prose. A pure setup step may leave this blank | Same rule | One step's result per row, aligned to the same row's Step Text. See "API Contract Details" and "Mobile/E2E Navigation and Assertion Details" below |
| Folder | `{epic-short-name}/{story-id}` | *(blank)* | Derive `epic-short-name` with the same slugging rule step 1 uses for an un-numbered epic (lowercase, collapse whitespace to `-`, strip non-alphanumeric, trim, truncate to 64 chars) — reuse it, don't invent a second rule |
| Status | `Draft` | *(blank)* | |
| Priority | The scenario's own P0/P1/P2/P3 value, verbatim | *(blank)* | Do not remap to a different vocabulary. If a target Zephyr project's Priority field needs different literal values, that is a reviewer decision at import time, not something this step guesses at |
| Labels | `{Test Level},{Platform tag}`, or `{Test Level},{Risk ID},{Platform tag}` when the scenario has a Risk Link | *(blank)* | Test Level and Risk ID (when present) come straight from the coverage-matrix row. Platform tag is whatever this run's own stack detection (step 2) determined — `API`, `Mobile`, or `E2E` — never assumed independently here. **When there is no Risk Link, omit that position entirely — do not write a placeholder like `—` in its place** |

A one-step case is still a block — it just happens to be a block of one row, with every field on that single row.

### API Contract Details (when the case's Test Level implies an API/Integration call)

When a documented request/response contract exists for the endpoint under test — an API-endpoint
document with a request-body schema, a success-response shape, and an error-responses table,
found via the spec file or the architecture fallback (§1) — **cite it, don't describe it**:

- Step Text uses the contract's literal HTTP method and path (`POST /orders`, not "the create
  endpoint"), and the contract's real request field names with literal values for this case.
- Expected Result uses the contract's literal HTTP status code(s) for this outcome, and the
  contract's literal response field paths (`response.body.data.id`, not "the response").
- If the contract documents a specific error message or error code for this case's failure
  condition, quote it verbatim — don't paraphrase it.
- If no contract exists for this endpoint (neither the spec file nor the architecture fallback
  covers it), say so explicitly in Objective's second part rather than inventing a
  plausible-looking one, and fall back to the `<fieldName>`/`<value>`/`<expectedValue>`
  placeholder convention for anything that would otherwise have come from the contract.

This is what separates "the response should be correct" from a test case someone can actually
execute and grade pass/fail without guessing what "correct" means.

### Mobile/E2E Navigation and Assertion Details (when the case's Platform tag is Mobile or E2E)

When UX/flow documentation exists for the flow under test (§1, point 5) — a screen/navigation
inventory, a UX design contract, or a flow diagram — **cite it, don't describe it**, the same
discipline as the API subsection above:

- Step Text names the real starting screen and the real element being acted on — its visible
  label, accessibility id, or test id as the documentation names it (`tap the "Confirm Order"
  button on the Checkout screen`, not `tap the confirm button`) — and the navigation path in
  order (`Checkout screen → Order Confirmation screen`), not just the end state.
- Expected Result names the real resulting screen and the specific visible element/text/state
  that confirms the navigation succeeded (`the Order Confirmation screen is displayed, showing
  the order id in the "orderId" text element`), not a vague outcome like "user sees
  confirmation" or "navigation succeeds."
- If a case's flow crosses multiple screens, each screen transition is its own step row — one
  step "navigates," the next step "asserts what's now visible," rather than collapsing a
  multi-screen flow into one step.
- **If no UX/flow documentation is available for this flow, say so explicitly** in Objective's
  second part — "Navigation reference not found in loaded documents" — rather than inventing a
  plausible-looking screen/element name, and use `<screenName>`/`<elementId>` placeholders
  (reviewer to validate/update) for anything that would otherwise have come from one.

### Illustrative block — Unit level (literal return value, not a description of one)

For scenario `TS-EX-1` (Test Level=Unit, Priority=P0, Risk Link=R-003, requirement text
"Discount calculation caps at total cost"), the case "declared discount exceeds total cost":

| Name | Precondition | Objective | Step Text | Expected Result | Folder | Status | Priority | Labels |
|---|---|---|---|---|---|---|---|---|
| Verify the discount calculation caps the applied discount at the job's total cost | The calculation function is available and takes a total cost and a discount amount as arguments | *see below* | Call the discount-calculation function with `totalCost: 100.00` and `requestedDiscount: 150.00` | *(blank — setup step)* | `{epic-short-name}/{story-id}` | Draft | P0 | Unit,R-003 |
| | | | Read the function's return value | Return value equals `100.00`, not `150.00` — the discount is capped at total cost, per BR-DOM-16 | | | | |

The first row's Objective cell, in full:

```
Scenario under test: TS-EX-1 — Discount calculation caps at total cost

Verifies the discount-calculation function never returns a discount larger than the job's total
cost, even when a larger discount is requested. R-003: financial-calculation correctness across
state-specific formulas — a subtle bug here directly changes what a customer is charged.
```

### Illustrative block — API/Integration level (literal status code and field paths, from the contract)

For scenario `TS-EX-2` (Test Level=Integration, Priority=P0, Risk Link=R-006, requirement text
"Endpoint rejects a request missing a required field"), citing the endpoint's documented
contract (found via the spec file or architecture fallback, §1):

| Name | Precondition | Objective | Step Text | Expected Result | Folder | Status | Priority | Labels |
|---|---|---|---|---|---|---|---|---|
| Verify the endpoint rejects a request that omits a required field | Caller holds valid credentials for this endpoint | *see below* | Send `POST /example/resource` with the `requiredField` key omitted from the JSON body; every other field set to a valid value per the contract | *(blank — setup step)* | `{epic-short-name}/{story-id}` | Draft | P0 | Integration,R-006,API |
| | | | Inspect the response | HTTP `400`. `response.body.success` equals `false`. `response.body.message` equals `<exact error message from the contract's error-responses table>` (reviewer to validate/update if the contract's exact wording wasn't confirmed) | | | | |

The first row's Objective cell, in full:

```
Scenario under test: TS-EX-2 — Endpoint rejects a request missing a required field

Verifies the endpoint returns HTTP 400 with the contract's documented error shape when a
required field is missing, rather than a 500 or a silently accepted request. R-006: no shared
request-validation layer — this behavior is currently hand-rolled per endpoint, so this case
guards against one endpoint's validation silently regressing.
```

### Illustrative block — Mobile/E2E level (real screens/elements when documented; explicit gap when not)

For scenario `TS-EX-3` (Test Level=E2E, Priority=P1, requirement text "Checkout flow reaches
order confirmation"), with a UX/flow document available (§1, point 5):

| Name | Precondition | Objective | Step Text | Expected Result | Folder | Status | Priority | Labels |
|---|---|---|---|---|---|---|---|---|
| Verify completing checkout navigates to the order confirmation screen | Cart contains at least one item; user is on the Cart screen | *see below* | On the Cart screen, tap the "Checkout" button | The Checkout screen is displayed, showing the "Confirm Order" button | `{epic-short-name}/{story-id}` | Draft | P1 | E2E |
| | | | On the Checkout screen, tap the "Confirm Order" button | The Order Confirmation screen is displayed, with the order id visible in the "orderId" text element | | | | |

The same case **without** a UX/flow document available for this flow — every screen/element name
becomes a placeholder instead of an invented one, and the gap is stated in Objective:

| Name | ... | Step Text | Expected Result |
|---|---|---|---|
| Verify completing checkout navigates to the order confirmation screen | ... | On the `<screenName>` (reviewer to validate/update) screen, tap `<elementId>` (reviewer to validate/update) | The `<screenName>` (reviewer to validate/update) screen is displayed, showing `<elementId>` (reviewer to validate/update) |

That case's Objective, in full:

```
Scenario under test: TS-EX-3 — Checkout flow reaches order confirmation

Verifies that completing checkout navigates the user to order confirmation. Navigation reference
not found in loaded documents — screen and element names below are placeholders pending review.
```

In all three examples, condition/case variants of the same scenario are separate blocks of their
own rows, each starting fresh with its own Name/Precondition/Objective on its first row — every
block's `Scenario under test:` line names the same source Scenario ID when they share one.

---

## 4. Internal Parallelism (Optional)

Once the coverage matrix is loaded (§1) it does not change for the rest of this step, so — unlike step 4's still-moving draft — every scenario's case expansion is independent of every other scenario's. Reuse the same execution-mode resolution step 5 already performs (explicit user request this run → `tea_execution_mode` config → capability-probe fallback to `agent-team` → `subagent` → `sequential`) to decide whether to fan this work out one worker per scenario or per story, reconciled into the single output CSV at the end. This is a performance choice, not a correctness one — sequential execution produces the identical output, just slower on a large matrix.

---

## 5. Validate Before Saving

- **Block count** (one block per case, identified by a non-blank Name) equals the coverage matrix's summed `Test Count` (§2's rule). Total **row count** will be larger than this — one row per step, so a 3-step case is 3 rows in 1 block — and that difference is expected, not a defect.
- Every block has exactly one row with Name/Precondition/Objective/Folder/Status/Priority/Labels populated (the block's first row), and every other row in that block has those same fields blank. A block with two non-blank Name rows, or a continuation row with a stray Folder/Priority value, is a defect.
- Every block has at least one row with non-blank Step Text — a block with a populated Name but no steps is a defect.
- Count and report how many `<fieldName>` placeholders remain — a non-zero count is not a failure, but it must be visible in the completion summary so a reviewer knows what to check before import.
- Every scenario in the coverage matrix — at any priority, not only P0 — has at least one block. No scenario is silently dropped during expansion; a gap at P0 is the most severe, but a gap at any priority is still a gap.
- No block's Priority or Labels contradicts the source scenario's own values in `{testDesignFile}`.
- Every case's Name starts with `Verify` or `To Test` and reads as an objective statement (what the case confirms), not a mechanical label.
- Every case's Name is character-for-character identical between the CSV and the case-name table this step writes into the progress file (§6) — no rewording between the two.
- Every case's Objective opens with a `Scenario under test:` line naming the correct source Scenario ID and its full requirement text verbatim from `{testDesignFile}` — not paraphrased, not abbreviated.
- **No Expected Result cell contains vague filler** — scan for and reject phrases like "expected status/shape", "correct result", "as expected", "appropriate error", or any Expected Result with no literal value, status code, or field path in it. Every non-blank Expected Result names a concrete, checkable thing: a status code, a field path with its value or a precise structural assertion, or a literal return value/error.
- For every case whose Test Level is API or Integration and a contract was loaded for that endpoint (§1), at least one row's Expected Result cites that contract's literal status code and field path(s) — count and report how many such cases had **no** contract available (§1's "neither... available" fallback), separately from the `<fieldName>` placeholder count, so a reviewer knows which cases most need a second pass once a contract exists.
- For every case whose Platform tag (Labels) is `Mobile` or `E2E`, Step Text/Expected Result name real screens and elements when UX/flow documentation was loaded (§1, point 5), or the case's Objective explicitly states "Navigation reference not found in loaded documents" when none was — count and report how many Mobile/E2E cases fell into each bucket, the same way the API contract count above is reported. A Mobile/E2E case with vague navigation language ("user proceeds," "confirmation appears") and no stated documentation gap is a defect — it must be either sourced or explicitly flagged, never left vague.

If any check fails, fix it before saving — do not save a CSV that fails its own validation and report the failure as complete.

---

## 6. Save the CSV and Progress

Write `{outputFile}` as a standard CSV (UTF-8, comma-delimited, quoted fields containing commas or line breaks) with a header row matching the Zephyr field names in §3, in that column order. Rows are emitted one per step, grouped into consecutive blocks per case, in the same order the cases appear in §2.

**Save progress to `{progressFile}`** — this run's terminal write:

```yaml
---
runScope: '{run_scope}'
runKey: '{run_key}'
workflowStatus: 'completed'
totalSteps: 6
stepsCompleted: ['step-06-generate-test-steps']
lastStep: 'step-06-generate-test-steps'
nextStep: ''
lastSaved: '{date}'
---
```

(Add `'step-06-generate-test-steps'` to the existing `stepsCompleted` array — do not overwrite the entries steps 1–5 already wrote.) Below the frontmatter, write this step's output the same way steps 1–5 write theirs: **not just aggregate counts, but the actual content** — specifically, a table listing every case generated, one row per case:

| Scenario ID | Case | Name |
|---|---|---|
| TS1.5a | condition A | Verify price calculation uses the condition-A pricing rules for the described move |
| TS1.5a | condition B | Verify price calculation uses the condition-B pricing rules for the described move |
| ... | ... | ... |

**The `Name` column here must be character-for-character identical to the Name written into the CSV's first row of that case's block** — write the name once when you generate a case, and use that same string in both the CSV and this table. Never write a differently-worded summary in one place and a different one in the other. Also record: total blocks (cases) and total rows written, placeholder count from §5, and which input source was used (spec file vs. architecture fallback vs. neither).

---

## 7. Completion Report

Summarize:

- Output file path (`{outputFile}`)
- Total cases (blocks) written, and confirmation it equals the coverage matrix's summed Test Count
- Total CSV rows written (cases × their step counts — expected to be larger than the case count)
- Placeholder count (`<fieldName>`/`<value>`/`<expectedValue>` occurrences) needing reviewer attention, if any
- Which input source supplied field names (spec file / architecture fallback / neither)
- Count of API/Integration cases with no contract available to cite (§5's separate tally) — these are the cases most likely to still need a status code or field path filled in by hand
- Count of Mobile/E2E cases with no navigation/UX documentation available (§5's separate tally) — these are the cases most likely to still need real screen/element names filled in by hand
- Point to the case-name table just saved in the progress file (§6) rather than repeating the full list in this summary

---

## On Complete

**This is where the epic-level "On Complete" hook actually fires** — step 5 defers to here for epic-level runs.

Run: `uv run {project-root}/_snap/scripts/resolve_customization.py --skill {skill-root} --project-root {project-root} --key workflow.on_complete`

If the resolver succeeds and returns a non-empty `workflow.on_complete`, execute that value as the final terminal instruction before exiting.

If the resolver fails, returns no output, or resolves an empty value, skip the hook and exit normally.

## 🚨 SYSTEM SUCCESS/FAILURE METRICS:

### ✅ SUCCESS:

- Every coverage-matrix scenario expanded into at least one case (block), at the scenario's own Test Count, each block written as one row per step
- Case-level fields (Name, Precondition, Objective, Folder, Status, Priority, Labels) appear exactly once per block, on its first row, and are blank on every continuation row
- No scenario's Priority, Test Level, or Risk Link was altered from what step 5 finalized
- No field name was silently invented — unconfirmed names are visible `<fieldName>` placeholders
- CSV is valid (parses cleanly, header matches field order, every block's continuation rows correctly blank on case-level fields)
- Every case Name is an objective-style sentence starting with `Verify` or `To Test`, and is recorded identically in both the CSV and the progress file's case-name table
- Every case's Objective opens with a `Scenario under test:` line naming its source Scenario ID and verbatim requirement text, so the case's full context survives a Jira import without anyone needing to reopen `{testDesignFile}`
- Every non-blank Expected Result names a concrete, checkable thing — a literal status code, a literal field path with its value or a precise structural assertion, or a literal return value/error — never a description like "expected status/shape"
- Every API/Integration case with a contract available cites that contract's literal status code and field path(s), not a paraphrase of the contract
- Every Mobile/E2E case with UX/flow documentation available cites real screen and element names for navigation and assertion; every Mobile/E2E case without one explicitly says "Navigation reference not found in loaded documents" rather than using vague or invented screen/element names
- Progress checkpoint shows `workflowStatus: 'completed'`, `stepsCompleted` includes all six steps, and its own body — not just this step's aggregate counts — lists every case's Name, matching the pattern steps 1–5 already use of writing real content into the checkpoint

### ❌ SYSTEM FAILURE:

- Block (case) count does not match the coverage matrix's summed Test Count
- Any scenario, at any priority, has zero blocks
- A case-level field is populated on a continuation row, or repeated on more than one row of the same block
- A block has a populated Name but no step rows
- A field name was guessed instead of placeholdered
- A case's Name does not start with `Verify` or `To Test`, or differs between the CSV and the progress file
- An Objective is missing its `Scenario under test:` line, or that line's Scenario ID/requirement text doesn't match `{testDesignFile}` verbatim
- An Expected Result is vague filler ("expected status/shape", "correct result", "as expected") instead of a literal status code, field path, or value
- An API/Integration case had a contract available but its Expected Result doesn't cite the contract's literal status code or field paths
- A Mobile/E2E case uses vague navigation/assertion language ("user proceeds," "confirmation appears") with no `<screenName>`/`<elementId>` placeholders and no stated documentation gap
- The progress file's step-6 section records only counts, with no per-case Name list
- Running on a system-level run (this step does not apply there)

**Master Rule:** This step adds detail under step 5's decisions — it never revises them.
