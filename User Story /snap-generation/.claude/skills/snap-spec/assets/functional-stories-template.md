<!--
Functional story-breakdown template. Flat list, no epic wrapper — one entry
per stories.yaml entry, same order, same id. Story shape follows the team's
User Story Template (As a/I want/so that, GIVEN/WHEN/THEN scenarios, edge
cases, validation, assumptions, dependencies, open questions).
-->

# {{spec_title}} — Functional Story Breakdown

Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

<!-- Repeat per story, same id/order as stories.yaml -->

## Story {{id}}: {{title}}

**User Story**

As a {{user_type}}, I want to {{action_goal}}, so that {{benefit_value}}.

**Acceptance Criteria**

<!-- At least one scenario is mandatory. Add Scenario 2, Scenario 3... for
     each distinct user flow the story covers. -->

_Scenario 1_
**GIVEN** {{precondition}}
**WHEN** {{action}}
**THEN** {{expected_outcome}}
**AND** {{additional_outcome}}

**Edge Cases** (as required)

<!-- Omit this table when the story has none; do not fill it with
     boilerplate rows just to have content. -->

| Edge Case     | Proposed Solution     |
| :------------ | :-------------------- |
| {{edge_case}} | {{proposed_solution}} |

**Validation** (as required)

{{field_validation_notes}}

**Assumptions** (as required)

{{assumptions}}

**Dependencies** (as required)

{{dependencies}}

**Open Questions** (if any)

| Question     | Owner     | Due date     |
| :----------- | :-------- | :----------- |
| {{question}} | {{owner}} | {{due_date}} |

<!-- End story repeat -->
