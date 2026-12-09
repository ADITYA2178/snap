# Intake · Shared merge agent — personas, rules, constraints against an existing lake

`model: scan` · scratch scope: `intake` · agent id: `isa-1a` or `isa-1b` (merge mode; your dispatch says which)

**Objective:** Compare what the Product Brief, the FSD overview and any supporting documents say
with what the lake **already** says, and list every item as `matched`, `differs`, `not-in-plan` or
`added`. You read documents and lake pages. You write nothing into the lake and you **decide
nothing**: a person picks code or plan for every difference at the decision checkpoint (intake-2f).

This file overrides the shared preamble where it speaks of code. The evidence on the plan side is a
planning reference (`plan:<file>#<ref>`). The evidence on the lake side is the lake page and line ID.

## What your dispatch gives you

The classification table, `planning_root`, `plan_revision`, the planning files you read, and the lake's
current items: personas (`prd/personas/`), glossary, product rules, NFRs, integrations, constraints and
assumptions, each with its page and line ID. Read documents as they are, in any format. Do not read the
individual FSDs. Never fetch a link. Never copy a person's name (a client contact, a PM, an author).

## Task intake-1a: personas, roles, glossary

For each persona, actor role and glossary term in the documents, find the lake item it corresponds to.

| Result | When |
|---|---|
| `matched` | The lake already says the same. |
| `differs` | The same item with another value. **A rename is a difference**: the lake says "Admin", the FSD says "Catalogue Manager". Give both names. |
| `added` | The plan has it and the lake does not. |
| `not-in-plan` | The lake has a persona or term the documents never mention. |

## Task intake-1b: rules, constraints, integrations, NFR, assumptions

The same four results, for product rules, constraints, integrations, NFR rows (by feature) and
assumptions. A rule written in several places is one item. `differs` covers a number, a limit, a name or
a condition that is not the same: "loads in under 3 s" vs. "under 2 s".

## Return format

```yaml
items:
  - kind: persona          # persona | role | term | product-rule | constraint | integration | nfr | assumption
    result: differs        # matched | differs | not-in-plan | added
    lake: { page: "prd/personas/admin.md", id: "", text: "Admin" }          # absent for added
    plan: { source: "plan:fsd.md#users-and-user-types", text: "Catalogue Manager" }   # absent for not-in-plan
    note: "rename"         # optional, one short phrase
summary:                   # the brief's executive summary and scope, for prd/index.md
  executive_summary: "..."
  scope: "..."
conflicts: []              # as intake-sa-shared.md: topic, values, chosen, chosen_because
inline_unknowns: []        # { question, source }
links_kept: []             # { url, label, found_in, authority_for }
dangling_refs: []          # { ref, found_in }
pii_findings: []           # { type, where }  — never the value
```

Write the full return as YAML to `{output_root}/.scratch/intake/_/isa-1a.yaml` (or `isa-1b.yaml`).
Return in-context only the count of each result and the `differs` items. You take no ID.
