---
id: SPEC-m4-f01-uat-environment-readiness-and-build-freeze
companions:
  - ../../context/features/m4-f01-uat-environment-readiness-build-freeze.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m4-f01-uat-environment-readiness-build-freeze
refs: [M4-F01-SF01, M4-F01-SF02, M4-F01-SF03]
covers: [FR-600, FR-601, FR-602, FR-603]
acceptance: [M4-F01-AC01, M4-F01-AC02]
planner_rules: [BR-300]
epic: FIBB-99277
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99277
order: 45
depends_on_specs:
  - spec-m1-f14-environments-cicd-and-key-vault-baseline
  - spec-m3-f13-traceability-view
rules_touched: [BR-262, BR-263, BR-264, BR-265, BR-266, VAL-53, VAL-54, ST-9]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M4-F01 UAT environment readiness and build freeze

## Why

Give S&P users a stable, seeded UAT environment, frozen for sign-off, so they can run the acceptance scripts unaided. M4 adds no new user functionality; it proves M1 to M3. M4 is derived from non-workbook sources (WBS v3, Scope Report, Environment Readiness), with the product owner's answers noted in Constraints. Hosting and tooling (D-031) are those of M1-F14 and are not repeated here.

## Capabilities

- **CAP-1**
  - **intent:** The tested build is the build testers use.
  - **success:** The UAT build is the image built once per commit, promoted unchanged from QA through CI/CD only, and a smoke test passes before UAT starts (FR-600, AC01). The smoke test checks that the app opens, Okta sign-in works, the Deal Calendar loads, the api, worker, database, queue and KMS answer, the Amoy RPC is reachable, and the DVD Transfer Manager and EURD are present on Amoy. It does not create a full deal.

- **CAP-2**
  - **intent:** Testers start from a known state with everything they need.
  - **success:** UAT holds synthetic data only. The seeded state holds the rule content, templates, allocation file and the single synthetic demo deal data, with no pre-created deal, so testers start at deal creation. The deployer wallet, the B&D wallet and the EURD holder are funded with POL, and each run's investor wallets are generated and funded by the normal flow of M3-F08. The tester accounts are created by the S&P Okta administrator, and an entry check confirms each listed tester can sign in (FR-601).

- **CAP-3**
  - **intent:** A used environment can be put back.
  - **success:** A runbook restores the database to the clean seeded state, leaves the on-chain contracts alone, and generates new test wallets (FR-602, AC02).

- **CAP-4**
  - **intent:** The build does not move during sign-off.
  - **success:** The CI/CD pipeline blocks promotion to UAT during the change freeze unless a named approver lifts it, and every lift is recorded. No new scope enters during UAT; changes follow change-request governance (FR-603, BR-300).

## Constraints

- Promotion is dev, QA, UAT through CI/CD only. Code freeze is from 04-Jan-2027 and the milestone is 22-Jan-2027 (D-029).
- Data is synthetic only (S-01). Authentication is Okta (S&P tenant) for the testers.
- The runbooks (reset and freeze) are documented before UAT starts.

## Non-goals

- Executing the UAT scripts and defect triage (M4-F02, M4-F03), the closing demonstration and sign-off (M4-F05), production setup, and resetting the chain.
- Changing hosting or tooling (M1-F14).

## Success signal

- AC01 and AC02 pass: the frozen build is deployed to UAT and the smoke test passes; a used environment is reset by the runbook to the seeded state with new wallets; a promotion attempt during the freeze is blocked; and every listed tester signs in. No baseline or target measure is stated.

## Assumptions

- The S&P Okta administrator is available to create the tester accounts before the entry check.
- The list of testers, entry criteria and wording is agreed in the planning of M4-F02.

## Open Questions

- Business impact and success measure for UAT readiness: TBD, deferred by the owner (D-037).
