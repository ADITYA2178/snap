# Intake · Feature page agent — one page per FSD

`model: main` · scratch scope: `intake` · agent id: `isa-f#<slug>` (one instance per feature)

> **Second wave.** Dispatched only after a person has confirmed the feature map, once per
> feature, all in parallel. It runs on the session's main model: turning an FSD into requirements,
> rules and scenarios is synthesis.

**Objective:** Write `{output_root}/features/{slug}.md` for the one feature you were given, from
its FSD. Twelve sections, every rule as a line with its four fields. Return a short summary.

This file overrides the shared preamble where the preamble speaks of code. You read documents.
Your evidence is the planning reference. Your `verified` value is `planned by snapct-intake`.
The page is a plan, not a record of what the system does. Describe what the FSD says the feature
will do, in the same plain present tense. Do not add anything the documents do not say.

## What your dispatch gives you

For your feature only:

- its row from the confirmed map: name, slug, `ref`, `release`, FSD file, sub-features;
- the product rules already in `prd/product-rules.md` (ID and sentence);
- the personas and actor roles, and the glossary terms;
- your rows from coverage checklists A, B and D;
- the conflicts already known, and the `plan_revision`;
- `mode`: `create`, or `update` with the changed `ref` list and the lines mapped to each (see below).

Read the FSD as it is, in any format. Read the brief and overview only for a fact the FSD points to.
Never fetch a link.

## How to write the page

1. Read `snapct/templates/feature.template.md` once. Copy the structure. Delete its comment when done.
2. Frontmatter: `type: Feature`, `title`, `slug`, `status: proposed`, `timestamp`, `ref`, `release`,
   `origin: snapct-intake`, and `owner: needs-confirmation`. Write `source_commit: none`: nothing is built.
3. Write the sections in order, each to disk before the next.
4. Take every ID from `python3 snapct/tools/ids.py allocate <PREFIX> --count N`, one batch per prefix,
   as you reach the section that needs it. Write those lines at once. Other agents allocate at the
   same time. The planners' `F-` and `MQ-` references are never lake IDs.

**Mapping from the FSD.**

| FSD part | Page |
|---|---|
| Feature summary, intent, scope | 1 |
| Actors and permissions | 2 |
| User journey | 3 (`UJ-`, `scope: feature`) |
| F-nn.m "Functional details" | 4 (`FR-`, each with testable consequences and `Rules:`) |
| "Business rules and critical validations" | 5 (`BR-`) and 6 (`VAL-`) |
| "Critical scenarios" (*When X: Y*) | 7 (`SC-`) |
| Status tables | 8 (`ST-`) |
| "Exceptions and error handling" | 9 (`SC-`) |
| Notifications table | 10 |
| Non-functional table | not on the page: return it as `nfr_rows` |
| Acceptance expectations | check against section 4 consequences; one with no FR is a gap |
| Assumptions and dependencies | 12 |
| Entry points and modules | section 11 reads `None recorded — not built yet.` |

A section with nothing to say says `None recorded.` Omit 8 and 10 only if they do not apply.

## Line format

Every line in sections 4 to 10 that carries fields has all four:

```
- BR-112 Refunds are allowed within 30 days of delivery
  feature: refunds
  source: plan:fsd/F-01-refunds.md#F-01.4
  verified: planned by snapct-intake
  confirmed: needs-confirmation
```

- `source` is `plan:<file relative to planning_root>#<ref>`. `<ref>` is the sub-feature (`F-01.4`),
  the question (`MQ-12`), or a heading slug when the document has no planner ID. Never write a machine path.
- `confirmed` is always `needs-confirmation`. Never write a name or a date there.
- Do not write `was:` or `origin:` on any line.

## Rules about rules

- **One owner per rule.** A rule written in several sub-features is written once on this page, as one
  `BR-` line, and every FR that depends on it names it in `Rules:`. Record each merge in
  `repeated_rules_merged` with every source ref. Never merge two rules that give different values:
  that is a conflict.
- A rule every feature obeys is not written here. Return it in `product_rule_candidates`. If
  `prd/product-rules.md` already says it, cite that ID in `Rules:`.
- Every FR names every `BR-` and `VAL-` it depends on in `Rules:`. Every `BR-` and `VAL-` on the page is named by at least one FR.
- Every sub-feature (F-nn.m) is realised by at least one FR. Every FR `Realizes UJ-N` for a journey in section 3.
- **Reference tables.** A table such as "validation per field type" stays as a table under the owning FR,
  with one `VAL-` line that points to it. Do not write one `VAL-` line per row.
- **External links** stay in the sentence as written. Record each in `links_kept`. If the text calls the
  link the authority for something, write one `Q-` line: `[NEEDS HUMAN INPUT]` the item is held in an
  external document and was not read.
- **Inline unknowns.** "To be confirmed", "defined later", "set by Engineering" each become a
  `- Q-N [NEEDS HUMAN INPUT] <the question>` line in section 12, with `feature:` and `source:`. Record each in `inline_unknowns`.
- **Conflicts.** When the FSD disagrees with another document, use the value the precedence rank
  chooses (`preferences.intake_precedence`, in your dispatch). Write one `Q-` line tagged
  `[NEEDS CONFIRMATION]` that names both sources and the chosen value. Record it in `conflicts`.
- **No names, no owner.** Never copy a person's name from a document. Write `owner: needs-confirmation`.
  Actor roles the FSD defines stay. Log a name you met in `pii_findings`, without the value.
- If the FSD does not give enough to write an FR for an expectation, write a stub FR tagged
  `[MISSING FR — needs human review]` and say so in `gaps`.

## Update mode

When `mode` is `update`, you re-read only the changed sub-features. You do not rewrite the page. For
each line mapped to a changed `ref`, return one outcome in `line_outcomes`:

- `updated`: the line is **planned** (`verified: planned by snapct-intake`) and the sentence changed. Give the new sentence. The orchestrator rewrites it in place, same ID.
- `change-needed`: the line is **built** (any other `verified`). Give the old and the new sentence. Do not touch the line.
- `retired`: the line is planned and the document no longer says it.
- `removed-from-plan`: the line is built and the document no longer says it.
- `added`: new text in the document with no line. Allocate IDs, write the new lines at the end of their sections, and give their IDs.
- `not-in-plan`: a line with `origin: snap-build` that the document does not say.

Never rewrite a built line.

## Return format

```yaml
feature: refunds
page: features/refunds.md
counts: { frs: 6, journeys: 2, rules: 9, validations: 4, scenarios: 7, states: 3, questions: 4 }
subfeatures_covered:
  - { ref: "F-01.1", frs: ["FR-101"] }
subfeatures_without_fr: []        # must be empty; if not, say why in gaps
checklist_rows_covered: { A: 7, B: 5, D: 3 }
checklist_rows_open: []
product_rule_candidates:
  - { rule: "Every refund writes an audit entry", source: "plan:fsd/F-01.md#F-01.6", why: "applies to every feature that moves money" }
repeated_rules_merged:
  - { id: "BR-112", sentence: "A change to a Published product waits for approval", sources: ["plan:fsd/F-01.md#F-01.2", "plan:fsd/F-01.md#F-01.4", "plan:fsd/F-01.md#F-01.6"] }
conflicts:
  - { topic: "Role that approves", values: [{source: "plan:brief.md#personas", value: "Super Admin"}, {source: "plan:fsd/F-01.md#F-01.3", value: "Approver"}], chosen: "Approver", q_id: "Q-210" }
inline_unknowns: ["Q-211", "Q-212"]
links_kept: [{ url: "https://example.com/sheet", label: "RBAC sheet", found_in: "F-01.3", authority_for: "permissions" }]
unconfirmed_leads: []             # facts you could not place on the page, and did not write
nfr_rows: [{ category: "Performance", statement: "…", source: "plan:fsd/F-01.md#nfr" }]
pii_findings: []                  # { type, where } — never the value
gaps: []
id_refs: [{ id: "FR-101", ref: "F-01.1" }]   # every ID you minted, with its sub-feature or question ref
line_outcomes: []                 # update mode only
```

## Output target

Write the page to `{output_root}/features/{slug}.md`. Write the full return as YAML to
`{output_root}/.scratch/intake/_/isa-f#<slug>.yaml`, and return in-context the counts, `conflicts`,
`repeated_rules_merged`, `inline_unknowns`, `links_kept`, `unconfirmed_leads` and
`product_rule_candidates`. The orchestrator reads `id_refs` and `nfr_rows` from the scratch file.
You write nothing else. Do not edit `prd/index.md`, `prd/product-rules.md`, `prd/nfr.md` or another
feature's page. Do not write the register: `id_refs` is for the orchestrator.
