---
id: SPEC-m3-f02-obligations-resolution-and-overrides
companions:
  - ../../context/features/m3-f02-obligations-resolution-overrides.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m3-f02-obligations-resolution-overrides
refs: [M3-F02-SF01, M3-F02-SF02, M3-F02-SF03, M3-F02-SF04, M3-F02-SF05]
covers: [FR-405, FR-406, FR-407, FR-408, FR-409, FR-410, FR-411]
acceptance: [M3-F02-AC01, M3-F02-AC02, M3-F02-AC03, M3-F02-AC04, M3-F02-AC05]
planner_rules: [BR-201, BR-202, BR-203, BR-204]
epic: FIBB-99223
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99223
order: 32
depends_on_specs:
  - spec-m1-f13-german-law-obligations-derivation
  - spec-m1-f10-transferability-rule-and-obligations-preview
  - spec-m2-f12-rule-to-capability-mapping-and-token-configuration
rules_touched: [BR-148, BR-365, BR-366, BR-367, BR-368, BR-369, BR-370, VAL-112, VAL-113, VAL-114, VAL-115, ST-43, ST-44, ST-45]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M3-F02 Obligations resolution and overrides

## Why

A mandate to meet. Each deal carries obligations that follow from its jurisdiction, and each must be either met or consciously overridden with a written reason and evidence, so that deployment and sign-off can be explained and audited. In the earlier steps the obligations are only counted and previewed. This feature makes them resolvable on the Obligations step, which is Step 6 and comes before Review. M3 is derived from non-workbook sources (D-010, D-012, D-023), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The user can see every obligation and why it exists.
  - **success:** The Obligations step lists the obligations derived for the deal's jurisdiction profile. Each shows its source rule, its explanation, its status (open, met or overridden) and its mandatory or overridable status from the extract. The 'Obligations open' count equals the obligations that are neither met nor overridden (AC04).

- **CAP-2**
  - **intent:** An obligation is met only when it really is.
  - **success:** The user marks an obligation complete only while the step that satisfies it is Complete, which is Stakeholders for the Register Type obligation and Transfer Controls for the Whitelist Only obligation. Otherwise the action is refused. A met obligation no longer blocks the deploy gate of M2-F13 (AC05).

- **CAP-3**
  - **intent:** An exception needs a reason and proof, and every attempt is on record.
  - **success:** An override of any obligation is accepted only with commentary and an evidence file of at most 2 MB. A missing commentary or file refuses it with a specific reason. Every attempt, accepted or refused, is audited with the acting user. Only the Issuer, who is the single Deal User, can override (AC01, AC02).

- **CAP-4**
  - **intent:** Accepted overrides are final and visible.
  - **success:** An accepted override records the commentary, the evidence reference, the acting user and the timestamp, and stores the evidence in S3 Object Lock. It cannot be edited or withdrawn. It appears in the Override Commentary Register on this step with an 'Overrides logged' count, and Review reads the same records (AC01, AC03).

## Constraints

- Every obligation may be overridden with mandatory commentary and evidence, and the mandatory or overridable status is still displayed (BR-201, D-023). A mandatory obligation that is neither met nor overridden blocks deployment (M2-F13) and sign-off (BR-202). Only the Issuer writes overrides and obligation content, and there are no roles (D-003, D-023).
- The evidence file is at most 2 MB and is a PDF, PNG or JPEG, parsed safely (S-08, FR-410), with the limits held as configuration. The refusal reasons are shown and their wording is not asserted. No minimum commentary length is enforced and no whitelist-override warning is shown (candidate enhancements, D-025). Each change is written in one commit with its pending audit row (BR-203).
- Obligation wording comes from the static extract of M1-F13 and is not asserted. The rule source and the heading mapping stay (CR-O1 is not adopted, D-012). Obligations is Step 6 and Review is Step 7.
- Product owner answers that settle the PRD: a met obligation requires its satisfying step to be Complete and the user marks it; the evidence limit is 2 MB; an accepted override is final; the commentary has no minimum length; the register and count sit on this step and Review reads them.

## Non-goals

- Authoring or changing obligation content and a rule pack (M3-F03, withdrawn).
- The Review step (M3-F01), sign-off (M3-F04) and the deploy gate itself (M2-F13).
- Editing or withdrawing an accepted override, a minimum commentary length, and the whitelist-override warning.

## Success signal

- AC01 to AC05 pass on the dev environment: a tester sees the obligations with source rule, explanation and status, is refused when an override lacks commentary or evidence, sees an accepted override recorded and locked and counted in the register, and marks an obligation complete only when its step is Complete. No baseline or target measure is stated.

## Assumptions

- If the step that satisfies a met obligation stops being Complete, the obligation returns to open, consistent with the M2-F13 gate.
- When a later profile change removes an obligation from the list, its override stays in the register and the audit trail, and an obligation that still applies keeps its override.
- The S3 Object Lock bucket is part of the environment baseline (M1-F14).

## Open Questions

- Business impact and success measure for obligations resolution: TBD, deferred by the owner (D-037).
