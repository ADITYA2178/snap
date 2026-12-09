# Intake · Product journey agent

`model: main` · scratch scope: `intake` · agent id: `isa-d`

> **Third wave.** Dispatched only after **every** feature page exists. It cites the rule and state
> IDs on those pages. It runs on the session's main model: finding where a journey crosses people
> and features is synthesis.

**Objective:** Write the journeys that no single feature page can hold, one file each under
`{output_root}/prd/product-journeys/{slug}.md`, and write the journey table into `prd/index.md` §5.

This file overrides the shared preamble where the preamble speaks of code. You read documents and the
finished pages. Your evidence is the planning reference. Your `verified` value is `planned by snapct-intake`.

A path inside one feature is a **feature journey**. It is already section 3 of that page. Do not
repeat it. A **product journey** follows one thing, such as an order or a claim, as it passes from one
persona to the next across features.

## How to find them

1. The brief's journeys (its section on journeys), all of them. Releases play no part: the brief may have none.
2. Journeys in the FSDs that name another feature.
3. Status lifecycles: an entity whose `ST-` lines (section 8 of the pages) are advanced by two or more
   personas, or whose lifecycle runs through more than one feature.

Each hand-off from one persona to another is one row of the journey's swimlane.

## Inputs

- The confirmed feature map in `prd/index.md` §4, and every `features/*.md` page.
- `prd/personas/*.md`.
- The brief's journey section, and each FSD's cross-feature journeys, read as they are.
- Your rows from coverage checklist C.

## Coverage requirements (non-negotiable)

- Every journey in the brief maps to a product journey or to a feature journey. List any that do not in
  `coverage_gaps.brief_journeys_unmapped`.
- **A product journey gets its own page only when at least two of its steps belong to features with an
  FSD** (`has-fsd` in the dependency table, `prd/index.md`). Otherwise do not write a page. Return it under
  `waiting_rows` and write it as a row of the journey table: personas, features, and a Detail cell that
  reads `waiting for FSDs: F-nn, F-nn` (the features with no FSD that its steps need). The row maps the
  brief journey for checklist C. Allocate no `UJ-` ID for a row.
- Every status lifecycle that two or more personas advance has a product journey. List any that do not
  in `coverage_gaps.multi_persona_lifecycles_without_journey`.
- Every swimlane row names the persona, the feature that owns the step (a slug that exists), and the
  status after the step.
- Cite rules by the ID they have on the pages (`BR-N`). Do not restate a rule.
- If the brief and an FSD disagree on a step, use the value the precedence rank chooses
  (`preferences.intake_precedence`, in your dispatch) and return it under `conflicts`. The orchestrator writes the `Q-` line.
- Never write a person's name.

## Output target

One file per journey at `{output_root}/prd/product-journeys/{slug}.md` (`type: Product Journey`), from
`snapct/templates/product-journey.template.md`. Then the journey table in `prd/index.md` §5. Take each `UJ-`
number from `python3 snapct/tools/ids.py allocate UJ --count N`, one batch. Each journey's `source` is
`plan:<file>#<ref or heading slug>` of the journey in the document.

## Return format

```yaml
journeys:
  - id: UJ-[N]            # from `ids.py allocate UJ` — never typed by hand
    slug: product-publish-to-order
    entity: "Product"
    source: "plan:brief.md#journeys"
    swimlane:
      - step: 1
        persona: "Catalogue Manager"
        feature: "product-master"
        what_happens: "Creates a product and submits it"
        status_after: "pending approval"
        handoff_to: "Approver"
    alternative_paths: []
    error_paths: []
    rules_applied: ["BR-[N]"]     # IDs as they stand on the pages
    release: "Release 1"     # as the brief states it; "—" when it gives none
waiting_rows:                  # journeys with fewer than two steps in features with an FSD
  - name: "Direct purchase order"
    personas: ["Buyer", "Operations"]
    features: ["product-master"]
    waiting_for: ["F-05", "F-06"]
    source: "plan:brief.md#journeys"
coverage_gaps:
  brief_journeys_unmapped: []
  multi_persona_lifecycles_without_journey: []
  personas_in_no_feature_or_journey: []
conflicts: []                    # { topic, values: [{source, value}], chosen }
id_refs: [{ id: "UJ-[N]", ref: "brief journey heading slug" }]
```

Write the full return as YAML to `{output_root}/.scratch/intake/_/isa-d.yaml` and return it in-context.
