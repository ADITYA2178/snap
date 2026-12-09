# M1-F13 German-law obligations derivation — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M1-F13 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99174](https://teamipreo.atlassian.net/jira/browse/FIBB-99174)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** Only the single Deal User uses the workflow; there are no roles. Every endpoint of the Obligations module applies a deny-by-default authorization check, so an unauthorized call returns no deal data and changes nothing. (SPEC constraint; PRD D-003.)
- **CC-2** German law (eWpG, BaFin) is the only jurisdiction. There is no rule engine, no rule pack and no generic default. (SPEC constraint; PRD D-038.)
- **CC-3** Counts follow the contribution rules: Token Representation Model 0, Register Type 1 for either option, Whitelist Only 1, giving 2 total and all 2 blocking. Unrestricted is never evaluated; it is rejected by M1-F10. (SPEC constraint; PRD BR-033.)
- **CC-4** Every obligation carries a source rule, a status taken from the extract and a reason. The wording comes from the static extract and is not asserted by these stories. All obligations can be overridden, and the override action is M3. (SPEC constraint; PRD FR-065, BR-040, D-012.)
- **CC-5** Evaluation and persistence run on the server. The profile answers are validated by M1-F09 and M1-F10 before evaluation. (SPEC constraint.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: the status is carried from the extract, the totals are recomputed on each answer change, and a failed extract load stops the seed script with a specific reason. M1 shows counts only. (SPEC constraint; memlog direction.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: Load the German-law obligation set from the static extract

**User Story**

As a seed script operator, I want the German-law obligations loaded from a static extract and a bad extract rejected, so that the platform only holds a trusted obligation set.

**Context**

The obligations for German law are a fixed set held in a static extract and loaded by the seed script. This is the only way obligation content changes (D-023). There is no rule engine and no rule pack. A missing or invalid extract is rejected at load: the seed script stops with a specific reason message, and the wording of that message is set during the build.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a valid German-law extract is present
**WHEN** the seed script runs
**THEN** the obligation set is loaded
**AND** each obligation carries a source rule, a status and a reason.

_Scenario 2_
**GIVEN** the extract is missing
**WHEN** the seed script runs
**THEN** the load is rejected
**AND** the script stops with a specific reason that names the missing extract.

_Scenario 3_
**GIVEN** the extract is invalid, for example an obligation without a source rule
**WHEN** the seed script runs
**THEN** the load is rejected
**AND** the script stops with a specific reason that names the problem
**AND** no partial set is loaded.

_Scenario 4_
**GIVEN** an obligation set is loaded
**WHEN** the user opens the application
**THEN** there is no screen to configure rules, rule packs or other jurisdictions.

**Validations**

- Every obligation in the extract needs a source rule, a status and a reason.
- A rejected load leaves the previous set unchanged.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The seed script is run twice with the same extract | The set is the same after each run. |
| The extract holds an obligation without a reason | The load is rejected with a reason naming it. |

**Out of Scope**

A rule engine, rule packs and other jurisdictions (withdrawn, D-038); changing obligations without a code release; overrides (M3).

**Assumptions**

- The extract and the load failure wording are build inputs.

**References & Dependencies**

CC-1, CC-2, CC-4, CC-6, CC-7. PRD M1-F13 SF01, FR-062, BR-040, BR-041, D-038. Depends on the environment and seed setup of M1-F14.

**Traceability:** SF M1-F13-SF01; FR FR-062; BR BR-040; Lake rules BR-147, BR-148, BR-149, BR-346, VAL-91.

## Story 2: Evaluate the profile into explained obligations

**User Story**

As a Deal User, I want my jurisdiction answers turned into obligations with a clear count, so that I know the effort ahead and why.

**Context**

When a complete profile is evaluated, the server matches the answers against the German-law set and returns Total and Blocking obligations. For Whitelist Only the result is 2 total and 2 blocking, whichever Token Representation Model and Register Type are chosen. Each obligation returned carries its source rule, its status and a reason. M1 shows counts only on screen; the explanation data is returned by the server.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a complete profile with Whitelist Only
**WHEN** it is evaluated
**THEN** Total obligations is 2
**AND** Blocking obligations is 2.

_Scenario 2_
**GIVEN** any of the four Token Representation Model and Register Type combinations with Whitelist Only
**WHEN** each is evaluated
**THEN** each gives 2 total and 2 blocking.

_Scenario 3_
**GIVEN** an evaluation returns its obligations
**WHEN** the result is read
**THEN** each obligation carries a source rule, a status and a reason.

_Scenario 4_
**GIVEN** a profile with Unrestricted is sent for evaluation
**WHEN** it reaches the server
**THEN** it is rejected by the profile validation and no obligations are evaluated.

**Validations**

- Counts follow CC-3.
- Every returned obligation has all three explanation fields (CC-4).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| An incomplete profile is evaluated | No counts are returned; the preview stays unresolved (M1-F09). |
| Evaluation of the same profile twice | The same result is returned both times. |

**Out of Scope**

The preview display, popups and Continue state (M1-F09, M1-F10); showing source rules on screen; overrides and the obligation detail list (M3).

**Assumptions**

- The returned wording comes from the static extract.

**References & Dependencies**

CC-1 to CC-7. PRD M1-F13 SF02, FR-063, FR-065, BR-033, AC02, AC03. Depends on story 1 and on M1-F09 (profile answers).

**Traceability:** SF M1-F13-SF02; FR FR-063, FR-065; AC M1-F13-AC02, M1-F13-AC03; BR BR-033, BR-040; Lake rules BR-147, BR-148, BR-149, BR-218, BR-344, BR-345.

## Story 3: Persist the counts and recompute on each answer change

**User Story**

As a Deal User, I want the obligation counts saved and kept live as I answer, so that the preview is current and survives reopening the deal.

**Context**

The totals are stored with the deal. Each time the user changes a profile answer, the server evaluates again and stores the new totals, so the preview is live. Reopening a deal shows the stored counts and they match the preview. If persistence fails, the user sees the error message from the response in a toaster and the preview keeps its last stored counts.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a complete profile is evaluated
**WHEN** the result is stored
**THEN** Total and Blocking obligations are stored with the deal.

_Scenario 2_
**GIVEN** the stored counts exist
**WHEN** the user changes a profile answer
**THEN** the server evaluates again
**AND** the new totals are stored
**AND** the preview shows the new totals.

_Scenario 3_
**GIVEN** a deal with stored counts
**WHEN** it is reopened
**THEN** the stored counts are shown
**AND** they match the preview.

_Scenario 4_
**GIVEN** persistence fails after an answer change
**WHEN** the failure is returned
**THEN** the error message from the response is shown in a toaster
**AND** the preview keeps its last stored counts.

**Validations**

- Stored counts equal the evaluated counts.
- Persistence is on the server (CC-5).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The answer changes to Unrestricted | The profile is rejected by M1-F10 and the stored counts are not changed. |
| The profile answers are changed back | The counts are recomputed and stored again. |

**Out of Scope**

The preview display (M1-F09, M1-F10); the obligation detail list (M3).

**Assumptions**

- A change that does not alter the counts still writes the current counts.

**References & Dependencies**

CC-1, CC-3, CC-5 to CC-7. PRD M1-F13 SF03, FR-064, AC02. Depends on story 2 and on M1-F02 (the deal record).

**Traceability:** SF M1-F13-SF03; FR FR-064; AC M1-F13-AC02; BR BR-033; Lake rules BR-218, BR-344.
