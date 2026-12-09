# Phase 1 · Sub-agent D — Product journey mapper

`model: main` · scratch scope: `prd` · agent id: `sa-d`

> **Third wave.** Dispatched only after the feature map is confirmed and **every** feature page
> exists. It cites the rule and state IDs on those pages. It runs on the session's main model,
> not the scan tier: finding where a lifecycle crosses people and features is synthesis, not
> scanning.

**Objective:** Write the journeys that no single feature page can hold — the ones that cross
personas and features — as one file each under `{output_root}/prd/product-journeys/{slug}.md`,
and write the journey table into `prd/index.md`.

A path that stays inside one feature is a **feature journey**. It is already section 3 of that
feature's page, written by its feature agent. Do not repeat it here. A **product journey**
follows one thing — a job, an order, a claim — as it passes from one persona to the next across
features.

## How to find them

Start from **status lifecycles**: an entity whose status is moved forward by two or more
personas. Sources, in order:

1. The `ST-` lines in section 8 of the feature pages, grouped by entity.
2. Sub-agent B's `state_machines`, and each transition's `by_role`.
3. The entry points that make each transition, and the personas allowed to call them (Sub-agent A).

An entity is a candidate when its transitions are made by **at least two different personas**, or
when its lifecycle runs through **more than one feature**. Each hand-off from one persona to
another is one row of the journey's swimlane.

## Inputs

- The confirmed feature map in `prd/index.md` §4, and every `features/*.md` page.
- `{output_root}/prd/entry-point-inventory.md` — read this file directly; do NOT re-derive
  entry points.
- `prd/personas/*.md` — every persona and what it can do.
- Sub-agent B's `state_machines` and rules, from the orchestrator's dispatch.

## Coverage requirements (non-negotiable)

- Every status lifecycle that two or more personas advance has a product journey. Flag any that
  do not in `coverage_gaps.multi_persona_lifecycles_without_journey`.
- Every swimlane row names the persona, the feature that owns the step (a slug that exists), and
  the status after the step.
- Cite rules by the ID they have on the feature pages (`BR-N`). Do not restate a rule.

## Output target

One file per journey at `{output_root}/prd/product-journeys/{slug}.md` (`type: Product Journey`),
using `snapct/templates/product-journey.template.md`. Then write the journey table into
`prd/index.md` §5.

IDs: take each `UJ-` number from `ids.py allocate UJ`; see the shared preamble, "IDs and line
fields".

## Return format

YAML per journey, for orchestrator logging:

```yaml
journeys:
  - id: UJ-[N]          # from `ids.py allocate UJ` — never typed by hand
    slug: job-created-to-claim
    entity: "Job"
    lifecycle_source: "models/Job.ts:40"
    swimlane:
      - step: 1
        persona: "Dispatcher"
        feature: "dispatch"
        what_happens: "Dispatcher assigns a crew to the job"
        status_after: "dispatched"
        handoff_to: "Crew lead"
      - step: 2
        persona: "Crew lead"
        feature: "paperwork"
        what_happens: "Crew lead completes the delivery paperwork"
        status_after: "delivered"
        handoff_to: "Claims handler"
    alternative_paths:
      - at_step: 2
        condition: "Customer refuses delivery"
        behavior: "Job returns to dispatched with a note"
    error_paths:
      - at_step: 1
        condition: "No crew available"
        behavior: "Job stays unassigned"
    rules_applied: ["BR-[N]", "BR-[N]"]    # IDs as they stand on the feature pages
    confidence: verified

coverage_gaps:
  multi_persona_lifecycles_without_journey: []
  personas_in_no_feature_or_journey: []
```
