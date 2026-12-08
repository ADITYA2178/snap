<!--
Functional story-breakdown template. Flat list, no epic wrapper — one entry
per stories.yaml entry, same order, same id. Story shape follows the team's
9-section User Story Template: User Story, Context, Acceptance Criteria,
Validations, Edge Cases, Out of Scope, Assumptions, References & Dependencies,
Open Questions.

Use each section for its purpose. Do not force-fit content to fill a section,
do not duplicate content across sections, and omit contextual sections that
do not apply. Required sections are always present.

A story heading may be followed by a line `**Jira:** [KEY](url)`, written by
snap-jira-story-sync. Never write it; when re-deriving this file, keep an
existing one by id.
-->

# {{spec_title}} — Functional Story Breakdown

Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

<!-- Optional. Rules that apply the same way to many stories (permissions,
     audit trail, shared validation). State each once here with an id; each
     story cites the ids under References & Dependencies instead of repeating
     them as an AC. Omit this block when there are none. -->

## Cross-cutting rules

- **CC-1** {{rule}}

<!-- Repeat per story, same id/order as stories.yaml -->

## Story {{id}}: {{title}}

**User Story** (required)

As a {{user_type}}, I want to {{action_goal}}, so that {{benefit_value}}.

**Context** (recommended)

{{business_background_and_functional_detail}}

**Acceptance Criteria** (required)

<!-- About 3-5 criteria is a guide, not a limit. One logical behaviour per
     scenario. Cover positive, negative, permission, validation, error and
     boundary behaviour where they apply. Add Scenario 2, 3... as needed. -->

_Scenario 1_
**GIVEN** {{precondition}}
**WHEN** {{action}}
**THEN** {{expected_outcome}}
**AND** {{additional_outcome}}

**Validations** (contextual)

{{input_checks_mandatory_fields_business_rules_data_constraints}}

**Edge Cases** (recommended)

<!-- Omit this table when the story has none; do not fill it with
     boilerplate rows just to have content. -->

| Edge Case     | Expected Behaviour    |
| :------------ | :-------------------- |
| {{edge_case}} | {{expected_behaviour}} |

**Out of Scope** (required)

{{what_this_story_does_not_include}}

**Assumptions** (contextual)

{{assumptions}}

**References & Dependencies** (required)

{{designs_documents_related_stories_integrations_dependencies_or_None}}

**Open Questions** (contextual)

| Question     | Owner     | Due date     |
| :----------- | :-------- | :----------- |
| {{question}} | {{owner}} | {{due_date}} |

<!-- End story repeat -->
