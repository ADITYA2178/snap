---
id: SPEC-m4-f04-end-to-end-hardening-and-regression
companions:
  - ../../context/features/m4-f04-end-to-end-hardening-regression.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m4-f04-end-to-end-hardening-regression
refs: [M4-F04-SF01, M4-F04-SF02, M4-F04-SF03]
covers: [FR-610, FR-611, FR-612]
acceptance: [M4-F04-AC01, M4-F04-AC02]
planner_rules: []
epic: FIBB-99277
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99277
order: 48
depends_on_specs:
  - spec-m3-f13-traceability-view
  - spec-m4-f01-uat-environment-readiness-and-build-freeze
  - spec-m4-f02-uat-wave-1-deal-setup-through-mint
  - spec-m4-f03-uat-wave-2-atomic-settlement
rules_touched: [BR-214, BR-215, BR-216, BR-217, VAL-23, VAL-24]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M4-F04 End-to-end hardening and regression

## Why

Ensure the whole Deal Calendar and issuance journey, including settlement failure, reversion and retry, is stable before and during UAT, with automated regression guarding every release. M4 adds no new functionality. It is derived from non-workbook sources (WBS v3 Sprints 8 and 10, Scope Report, Success Factors), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** A release cannot silently break the journey.
  - **success:** The tests T1 to T14 run as automated regression, with Playwright Java and BDD, against the target environment from a clean deploy: nightly on QA, and once on UAT after the freeze using test accounts that sign in through Okta (FR-610). The suite drives the investor actions through the scripted wallet and the 3-day timeout through the simulated clock.

- **CAP-2**
  - **intent:** The automation is trustworthy.
  - **success:** The nightly run is above 90% stable in the final two sprints (Sprints 9 and 10 of the WBS). A night is stable if the whole suite passes on its first attempt, and stability is stable nights divided by nights run, with no re-run counted as a pass (FR-611, AC01).

- **CAP-3**
  - **intent:** The journey can be shown live without failing.
  - **success:** A timed run of the seeded synthetic demo deal, from deal creation through settlement, on the release candidate, with the investor actions scripted and the timeout scenario excluded, completes cleanly in 15 minutes or less (FR-612, AC02).

- **CAP-4**
  - **intent:** The shipped release is the one that was proven, and then it stays still.
  - **success:** The final regression passes before the release freeze. A failed test blocks the freeze until it is fixed or accepted by a named approver with the reason recorded. The final release is deployed and a release tag is applied, with the pipeline blocking promotion and every lift recorded, as in M4-F01.

## Constraints

- Automated end-to-end tests use Playwright Java with BDD on QA. A clean deploy means the reset of M4-F01. The UAT scripts remain those of M4-F02 and M4-F03.
- Test data is synthetic only, and the on-chain steps run on Polygon Amoy.
- Security finding remediation and the InfoSec re-check are M4-F05; this feature covers functional hardening, regression and release only.

## Non-goals

- Security remediation and the InfoSec re-check (M4-F05), the UAT waves (M4-F02, M4-F03), the closing demonstration for S&P and sign-off (M4-F05 onward), and new functionality.
- Performance or load testing.

## Success signal

- AC01 and AC02 pass: the nightly stability over the final two sprints is above 90%; the 15-minute demonstration completes on the release candidate; the final regression passes; and the release is tagged and frozen with a recorded pipeline block. No baseline or target measure beyond these is stated.

## Assumptions

- The nightly runs begin early enough to have the final two sprints of results.
- Okta test accounts for the automation are provided with the UAT readiness of M4-F01.

## Open Questions

- Business impact and success measure for hardening and regression: TBD, deferred by the owner (D-037).
