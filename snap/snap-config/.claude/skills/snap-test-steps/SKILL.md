---
name: snap-test-steps
description: 'Convert a test design plan written by /snap-test-design (a test-design-*.md file) into step-by-step manual test cases in a CSV file. Use whenever the user asks for manual test cases, a test case sheet, spreadsheet or CSV, "test cases from the test design" or "from the test plan", or wants a test design expanded into cases a tester can execute, even if they do not say "CSV" or name the plan file.'
---

# Manual Test Cases from a Test Design

**Goal:** turn the coverage rows of a test design plan into manual test cases a tester can run
without reading the spec, and deliver them as one CSV that opens cleanly in Excel or Google Sheets.

**Input:** a plan produced by `snap-test-design`,
usually `_snap-output/test-artifacts/test-design-<slug>.md`.
**Output:** `manual-test-cases-<slug>.csv` in the same folder as the plan.

## What the team has already decided

These choices were agreed when the skill was set up, so apply them without asking again. Change one only
when the user asks for something different in the current request.

| Decision | Rule |
|---|---|
| Scope | Rows owned by QA become manual cases. Rows owned by DEV (normally Unit and Component) are skipped and named in the summary. |
| Granularity | One manual case per variation in a row, so the number of cases for a row equals its **Test Count**. |
| Layout | One CSV row per step. The case-level columns are filled on the step 1 row only and left blank on the case's later step rows. Preconditions and Test Data stay multi-line cells on the first row. |
| Sources | The plan plus the spec bundle it lists decide what is tested and what the result must be. The context lake and the application source code are looked up only for how to perform a step. |
| Open items | A case that waits on an unanswered clarification or open question is still written, with Status `Blocked`. |
| Step style | Through the screens when a screen exists for the action; otherwise API-client steps. |

## Workflow

`<skill>` below is this skill's folder. Run the scripts with `python` (or `py` / `python3`).

### 1. Find the plan

- If the user gave a path, use it.
- Otherwise list `_snap-output/test-artifacts/test-design-*.md` and leave out `test-design-progress-*`
  files (those are checkpoints, not plans). One match: use it and say which. Several: ask which one.
- If the plan's front matter does not say `workflowStatus: 'completed'`, tell the user the plan looks
  unfinished and ask whether to continue. Cases built from a half-written plan would need redoing.

`<slug>` is the plan's file name without the `test-design-` prefix and the `.md` ending
(`test-design-epic-checkout.md` gives `epic-checkout`).

### 2. Extract the coverage rows

```
python <skill>/scripts/extract_plan.py <plan.md> --out <plan folder>/.manual-test-cases-<slug>/plan.json
```

The script reads every coverage table, applies the scope rule, and prints the row and case totals,
the skipped rows, and the rows whose notes mention an open item. `plan.json` is your checklist: each
row has `test_id`, `priority`, `requirement`, `test_level`, `risks`, `test_count`, `trace`,
`scenario_ref`, `notes`, `in_scope`, and `lookup` holds the plan's clarification and task tables by ID.

Options, only when the user asks for them:
- `--only P0,HVT-API-004` limits the run to those priorities and/or Test IDs.
- `--all` includes DEV-owned rows as well.

If the working folder already holds a `cases/` folder from an interrupted run, keep the files that
are there and continue with the rows that have none.

### 3. Read the sources

1. Read the whole plan. The row table is a summary; the test-level definitions, endpoint legend,
   delta table, "Not in Scope", System Integration Tests environment, and clarifications all shape the cases.
2. Read the markdown files of the spec folder named in `input_documents`: the stories (Given/When/Then
   scenarios, edge cases, exact values and wording), the business rules, the SPEC, and the traceability
   and diagrams files when present. These supply the concrete detail the one-line plan rows leave out.
   Skip `.yaml` copies of the stories, config files and lake folders in that list.
3. Do not read the context lake wholesale; it is far larger than the cases need. Use it for targeted
   lookups: when a case needs a route, a field, or the text of a rule the row's Trace cites, search
   the lake for that ID or route and read only the matching passage. The plan's endpoint legend maps
   its abbreviations to endpoint doc names.
4. Use the application source code the same way, when it is available. The repos are the folders
   named under `source_commits` in the lake's `lake.yaml`, normally at the project root. Check which
   of them exist before you start writing; if none do, carry on without them.

If a listed spec file is missing, carry on with what exists and say so in the final summary.

#### What the source code may and may not supply

The code shows how the system works today. The spec says how it must work once the epic is delivered.
A case that took its expected result from the code would confirm today's behaviour instead of testing
the spec, so the two kinds of source have separate jobs:

| Take from the code (how to do a step) | Never take from the code (what must happen) |
|---|---|
| Screen and page names, menu paths | Expected results of any kind |
| Button, field, column and filter labels | Which tag, status, value or message is correct |
| Routes, request fields, query parameter names | Limits, boundary values, business rules |
| Permission and role names, service and process names | Whether a behaviour is in scope |

- Look in the lake first; it is shorter and already summarised. Go to the code when the lake lacks the
  detail, which is usual for on-screen wording and request fields.
- Search for the specific thing (a route, a DTO name, a label, a permission) and read only the
  matching passage. Do not browse the repos or read them to "understand the feature"; the plan has
  already done that work.
- Behaviour the epic adds may not be in the code yet, or may be half-built. When a screen or route
  the case needs does not exist, keep the step in words and record the gap in `notes`.
- When the code does something different from what the spec requires, the spec's result goes in the
  case. Mention the difference in `notes` only when it would confuse the tester.
- Never copy secrets, connection strings or token values out of configuration files.
- Only read the code. Do not build, run or change it.

### 4. Write the cases

Write one JSON file per in-scope row to `<working folder>/cases/<Test ID>.json`, working through the
plan in order. Writing JSON rather than CSV keeps you clear of quoting mistakes in multi-line cells;
the build script produces the CSV and fills in TC ID, Priority, Test Level and Risk from the plan.

```json
{
  "plan_test_id": "ORD-API-004",
  "cases": [
    {
      "title": "Staff cancel of a Paid order refunds the full amount",
      "story_scenario": "S3-AC2",
      "requirement": "CAP-2; BR-07",
      "preconditions": [
        "Signed in to the back office as a Staff user with the Orders permission",
        "A Paid order with one item exists"
      ],
      "test_data": ["Order total: $120.00"],
      "steps": [
        {"do": "Open the order from the Orders list"},
        {"do": "Select Cancel order and confirm", "expect": "Order status changes to Cancelled"},
        {"do": "Open the Payments tab of the order", "expect": "A refund of $120.00 is listed against the original payment"}
      ],
      "execution_mode": "UI",
      "status": "Ready",
      "notes": ""
    },
    {
      "title": "Partner API cancel of a Paid order refunds the full amount",
      "story_scenario": "S3-AC2",
      "requirement": "CAP-2; BR-07",
      "preconditions": ["A Paid order created through the partner API exists", "API client with a partner service token"],
      "test_data": ["Order total: $120.00"],
      "steps": [
        {"do": "Send the cancel request for the order with the partner token (route not yet confirmed)", "expect": "Response is successful and the order status is Cancelled"},
        {"do": "GET the order's payments as a Staff user", "expect": "A refund of $120.00 is listed"}
      ],
      "execution_mode": "API",
      "status": "Blocked",
      "notes": "Blocked by C-03: which route does the partner system use to cancel an order?"
    }
  ]
}
```

Each step becomes its own CSV row, and its `expect` goes in the Expected Result cell of that same row,
so write each `expect` for the step it sits on. Do not number the text yourself; the build script
fills the Step # column. Not every step needs an `expect` (its Expected Result cell stays blank);
every case needs at least one.

#### How to write a good case

**Write for a tester who has not read the spec.** Each step is one action that names the role, the
screen or route, and what to do. Each expected result is something they can observe and that can
clearly pass or fail: a status, a label, a value, a message, a response code. For "must not be shown"
checks, list exactly what must be absent and where to look, since "nothing unexpected appears" cannot
be judged. Phrases such as "works correctly", "properly" or "as expected" tell the tester nothing;
say what they will see. When the sources allow more than one acceptable outcome, name each one and
say that anything else is a failure.

**One variation per case, matching Test Count.** A row's Requirement usually lists its variations:
boundary values, routes, roles, statuses, causes. Give each its own case with its own title. A
variation earns a separate case when the role, status, rule, kind of input or outcome changes, so
that the case could fail on its own; two cases that differ only in wording or in an example value are one case.

- A "Negative:" in the row's Notes is usually the other side of a listed variation. Give it its own
  case when its steps or outcome differ from every listed variation; otherwise add it to the matching
  case as an extra expected result and say so in `notes`.
- When the listed variations fall short of the Test Count, take the rest from what the row itself
  points to: the scenarios and edge cases it traces to, the routes in the plan's legend, the plan's
  risk and delta rows. Say in `notes` where such a variation came from.
- When the listed variations exceed the Test Count, combine the two that share the most steps.
- When you cannot reach the count without repeating a case or inventing behaviour, write the cases
  that are real and let the summary report the difference. A padded case wastes a tester's time and
  hides the fact that the plan's count was an estimate.

**Take every concrete detail from the sources.** Limits, boundary values, statuses and note wording
come from the stories, business rules and SPEC. Screen names, labels, routes and request fields come
from those too, or from the lake or the source code as set out above. When none of them gives a
detail, write the step with what is known and record the gap in `notes` (for example "Route not
built yet; confirm with Engineering"). An invented screen name or route looks authoritative in a
spreadsheet and sends the tester looking for something that does not exist.

**Screens first, API when there is no screen.** The row's Test Level does not decide this; what the
tester has to do does. Write the case through the screens, with `execution_mode` `UI`, when the
sources show the role doing the action under test on a screen (a staff member unposting a shipment,
filtering a list). Write API-client steps, with `execution_mode` `API`, when there is no such screen
or when the variation under test is itself a route, a token or a response body (each of several
posting routes, what a carrier's API response contains). API steps give the method, the route, the
role whose token is used, the fields that matter and the response to check. The mode describes how
the action under test is performed, so an API case may still check a result on a screen when that is
the only place it shows. Cases that need a stopped service, a second instance, a stand-in for an
external system or a controllable clock state that in the preconditions, or as an explicit step when
the tester performs it mid-test.

**Preconditions and test data.** Preconditions are what must be true before step 1: who is signed
in, what records exist and in which status, which environment is needed. Name a pre-implementation
task from the plan (T-02 and the like) only when a manual run depends on it, such as a test
environment, a stand-in or a clock trigger. Automation tooling like a test-framework config or a CI
job is not a precondition for a tester working by hand, even when the row says it "needs" it. Test
data holds the concrete values the case uses, one per line. When a value depends on today's date,
such as an age or a model year, give the rule next to the value ("model year 2022: current year
minus 4") so the case still works next year.

**Fields that carry the trace.**
- `story_scenario`: the scenario or scenarios this one case verifies, picked from the row's Trace
  (`scenario_ref` in plan.json), not the whole list, separated by `, `. Keep `REGRESSION` for regression rows.
- `requirement`: the SPEC capability and business-rule IDs this case verifies, separated by `; `.
  Use SPEC IDs only. The context lake numbers its own rules with the same prefixes (a lake BR-232
  beside a SPEC BR-23), and mixing them sends a reader to the wrong rule.
- `risk`: leave it out to inherit the row's risks; set it only when the case covers a subset.
- `title`: unique within the file; say the variation and the outcome, not the Test ID.

**Blocked cases.** Set `status` to `Blocked` when an unanswered clarification, open question or
pending decision would change the steps or the pass/fail result of this case, whether or not the
row's notes cite it. When the open item only leaves a detail loose (an undefined acceptable delay, an
unnamed component), keep the case `Ready` and record the gap in `notes`. Block only the cases the
open item touches: when one of eight routes is unknown, one case is Blocked and seven are Ready.

Write the first line of `notes` as `Blocked by <ID>:` plus the question in under 20 words, taken from
`lookup` or the plan, and put any further explanation on following lines; the summary lists first
lines only. The spec bundle may number its own clarifications with the same IDs as the plan, so the
question text is what lets a reader find the right one.

**Keep it safe and spreadsheet-friendly.** Refer to roles and setting names, never to passwords,
tokens or secret values. Use plain text in every field: no markdown, no tables, and do not begin a
field with `=`, `+`, `-` or `@`, because a spreadsheet treats that as a formula.

### 5. Build and validate

```
python <skill>/scripts/build_csv.py <working folder>/plan.json <working folder>/cases <plan folder>/manual-test-cases-<slug>.csv
```

The script writes the CSV only when there are no errors. Fix every `ERROR` in the case files and run
it again. Then go through the output:
- **Count differences vs plan:** revisit each one. Add the missing variation or merge the duplicate
  when the sources support it; otherwise leave it and report it.
- **Warnings** about rows whose notes mention an open item with no Blocked case: confirm that every
  case in the row can really be written and run today.
- **Warnings** about vague wording: rewrite the expected result to say what the tester will observe.

If `manual-test-cases-<slug>.csv` already exists, tell the user it will be replaced before you build.

### 6. Report and clean up

Give the user a short summary taken from the script output:
- the CSV path and the total number of cases, by priority and by execution mode;
- the plan rows skipped and why;
- the Blocked cases with what blocks each;
- any count differences against the plan, with the reason for each;
- any gaps you recorded in notes that someone should confirm (undocumented routes, missing spec files);
- which source repos were used for step details, or that none were found. Labels and routes taken from
  the code are as of the branch checked out locally, which may differ from the test environment.

Then delete the working folder `.manual-test-cases-<slug>/`. Keep it only if the user wants to adjust
cases and rebuild.

## CSV columns

Each test case takes one CSV row per step. Columns marked "first row" are filled on the case's
step 1 row and left blank on its later step rows. A new TC ID in the TC ID column marks the start of
the next case.

| Column | Filled from | On which rows |
|---|---|---|
| TC ID | `<Plan Test ID>-TC<nn>`, assigned by the build script in file order | first row |
| Plan Test ID | plan row | first row |
| Title | case | first row |
| Priority | plan row (P0 to P3) | first row |
| Test Level | plan row | first row |
| Story Scenario | case | first row |
| Requirement | case | first row |
| Risk | plan row, unless the case overrides it | first row |
| Preconditions | case, numbered lines in one cell | first row |
| Test Data | case, one value per line in one cell | first row |
| Step # | step number (1, 2, 3, ...), assigned by the build script | every row |
| Step | the step's `do` text | every row |
| Expected Result | the step's `expect` text; blank when the step has none | every row |
| Execution Mode | `UI` or `API` | first row |
| Status | `Ready` or `Blocked` | first row |
| Notes | case; starts with `Blocked by <ID>:` for Blocked cases | first row |

Example of one case with three steps:

| TC ID | Title | ... | Step # | Step | Expected Result | Status |
|---|---|---|---|---|---|---|
| ORD-API-004-TC01 | Staff cancel of a Paid order refunds the full amount | ... | 1 | Open the order from the Orders list | | Ready |
| | | | 2 | Select Cancel order and confirm | Order status changes to Cancelled | |
| | | | 3 | Open the Payments tab of the order | A refund of $120.00 is listed against the original payment | |

The file is UTF-8 with a byte-order mark and every field quoted, so Excel shows multi-line cells and
non-English characters correctly.
