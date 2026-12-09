---
id: SPEC-m1-f14-environments-cicd-and-key-vault-baseline
companions:
  - ../../context/features/m1-f14-environments-ci-cd-key-vault-baseline.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m1-f14-environments-ci-cd-key-vault-baseline
refs: [M1-F14-SF01, M1-F14-SF02, M1-F14-SF03, M1-F14-SF04, M1-F14-SF05]
covers: [FR-066, FR-067, FR-068, FR-069, FR-070, FR-071]
acceptance: [M1-F14-AC01, M1-F14-AC02, M1-F14-AC03, M1-F14-AC04, M1-F14-AC05]
planner_rules: [BR-042, BR-043, BR-044]
epic: FIBB-99155
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99155
order: 14
depends_on_specs: []
rules_touched: [BR-270, BR-271, BR-272, BR-273, BR-274, VAL-58, VAL-59, VAL-60]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M1-F14 Environments, CI/CD and key vault baseline

## Why

A mandate to meet. M1 must be demonstrable on a working, secure environment, and every later item must be deliverable through the same pipeline. The InfoSec review in M2 needs evidence that secrets, data, transport and dependencies were controlled from the start. M1 is derived from the Scope Report and the WBS (D-01, S-01, S-05, S-06, S-09, S-13), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** Every commit can be tested on a working dev environment, and a demo environment is ready for the M1 review.
  - **success:** The pipeline deploys the sco-app image in both roles (api, worker) and the Angular shell to dev in the client tenant. QA and UAT environments exist. An environment reset runbook is documented, and a demo environment is live for the M1 review (AC01).

- **CAP-2**
  - **intent:** No secret is ever exposed in code, images or logs.
  - **success:** Secrets are held in Secrets Manager (KMS-encrypted, read at startup) and none appears in the repository, images, env files or CI logs. A secret scan in CI blocks the build when it finds one. The dev key vault is established (AC02).

- **CAP-3**
  - **intent:** Only synthetic or masked data enters the environments.
  - **success:** The data-load script rejects any fixture that does not carry the synthetic marker, and its message names the file (AC03).

- **CAP-4**
  - **intent:** The environment is reachable only through a controlled edge.
  - **success:** The Terraform review confirms TLS everywhere, only CloudFront public and behind WAF, and the app and database in private subnets (AC04).

- **CAP-5**
  - **intent:** Vulnerable or unknown dependencies do not reach a build.
  - **success:** Dependencies are pinned, an SBOM is generated, Dependabot is enabled for Java, Angular and contracts, and the known-vulnerability scan fails the build at High or Critical severity (AC05).

## Constraints

- Platform: ECS, Java 21, container registry IHS Markit Artifactory, static analysis Checkmarx, infrastructure as code in Terraform, internal ALB (PRD D-031). The GitHub Actions pipeline is completed (D-041).
- Configuration comes only from environment variables and Secrets Manager (PRD BR-043). Only synthetic or masked data is used (BR-042). Least-privilege roles apply, with a tenant access review (S-01).
- Sign-in in M1 uses demo credentials, although the Scope Report allocates the Okta control S-06 to M1 (the WBS wins, D-001, D-014; BR-044). Signing keys per on-chain role, KMS keys and the chain adapter are M2.
- Product owner answers that settle the PRD: the vulnerability scan fails the build at High or Critical; a fixture is judged synthetic by a marker it carries, and a fixture without it is rejected with the file named; the reset runbook is an acceptance criterion.
- No secret value appears in any story or test data.

## Non-goals

- KMS signing keys, per-role signing keys and the chain adapter: M2. Production deployment.
- The local Docker Compose fallback, and the milestone security report pack (Wiz, Checkmarx, Dependabot, CodeQL) from M2 (D-035).
- Release candidate builds, Okta setup and application screens.

## Success signal

- AC01..AC05 pass on the dev environment: a commit deploys both app roles and the Angular shell to dev, a planted secret blocks the build, a fixture without the synthetic marker is rejected, the Terraform review confirms the edge controls, and a High or Critical dependency fails the build while an SBOM is produced. No baseline or target measure is stated.

## Assumptions

- The synthetic marker is a flag carried in each fixture file; its exact form is set during the build.
- Acceptance is observed in pipeline runs, scan reports and Terraform review output, not in the application UI.

## Open Questions

- Business impact and success measure for the environments baseline: TBD, deferred by the owner (D-037).
