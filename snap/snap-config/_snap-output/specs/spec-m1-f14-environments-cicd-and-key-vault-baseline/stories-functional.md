# M1-F14 Environments, CI/CD and key vault baseline — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M1-F14 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99155](https://teamipreo.atlassian.net/jira/browse/FIBB-99155)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

## Cross-cutting rules

- **CC-1** These stories have no application screen. Their outcomes are seen in the pipeline run's report, the scan output and the Terraform review, and a failed deployment or a blocked build is visible there. (SPEC assumption; memlog direction.)
- **CC-2** The platform is ECS with runtime Java 21, container registry IHS Markit Artifactory, static analysis Checkmarx, infrastructure as code in Terraform and an internal ALB; the pipeline is GitHub Actions. (SPEC constraint; PRD D-031, D-041.)
- **CC-3** Configuration comes only from environment variables and Secrets Manager. No secret value appears in the repository, an image, an env file, a CI log, a story or test data. (SPEC constraint; PRD BR-043.)
- **CC-4** Only synthetic or masked data is used in every environment. (SPEC constraint; PRD BR-042, S-01.)
- **CC-5** Roles are least-privilege and tenant access is reviewed. (SPEC constraint; PRD S-01.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: a vulnerability at High or Critical fails the build, a fixture is judged synthetic by a marker it carries, and the environment reset runbook is an acceptance criterion. Sign-in in M1 uses demo credentials, and signing keys, KMS keys and the chain adapter are M2. (SPEC constraint; PRD BR-044, D-001, D-014.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: Deploy each commit to dev, with QA, UAT, a reset runbook and the demo environment

**User Story**

As a delivery engineer, I want a pipeline that deploys the application and the Angular shell on every commit, so that each commit is testable on dev.

**Context**

On each commit the pipeline deploys the sco-app image in both roles (api and worker) and the Angular shell to the dev environment in the client tenant. QA and UAT environments also exist. An environment reset runbook is documented, and a demo environment with the M1 build is live for the M1 review. A failed deployment shows in the pipeline run's report.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a commit is pushed
**WHEN** the pipeline runs
**THEN** the sco-app image is deployed in the api role
**AND** the sco-app image is deployed in the worker role
**AND** the Angular shell is deployed to the dev environment.

_Scenario 2_
**GIVEN** the environments are provisioned
**WHEN** they are listed
**THEN** dev, QA and UAT environments exist in the client tenant.

_Scenario 3_
**GIVEN** a step of the pipeline fails
**WHEN** the run ends
**THEN** nothing is reported as deployed
**AND** the failure is shown in the run's report.

_Scenario 4_
**GIVEN** the environment reset runbook is requested
**WHEN** it is opened
**THEN** it is documented and describes how to reset an environment.

_Scenario 5_
**GIVEN** the M1 review is due
**WHEN** the demo environment is visited
**THEN** it is live and runs the M1 build.

**Validations**

- Both app roles and the shell must deploy for a run to pass.
- The platform tools are as in CC-2.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Two commits arrive close together | Each run is reported separately and the later deployment wins. |
| Late tenant or access onboarding | The dependent steps wait; the run reports the access failure. |

**Out of Scope**

KMS signing keys, the chain adapter and production deployment (M2); release candidate builds; the local Docker Compose fallback.

**Assumptions**

- The reset runbook is a document in the delivery repository.

**References & Dependencies**

CC-1 to CC-3, CC-5 to CC-7. PRD M1-F14 SF01, FR-066, FR-067, AC01 and the Definition of Done. No dependency on another M1 spec.

**Traceability:** SF M1-F14-SF01; FR FR-066, FR-067; AC M1-F14-AC01; BR BR-044; Lake rules BR-272, BR-273.

## Story 2: Keep secrets out of the repository and CI

**User Story**

As an InfoSec reviewer, I want secrets held only in Secrets Manager and a scan that blocks leaks, so that no secret is exposed.

**Context**

Secrets live in Secrets Manager, encrypted with KMS and read at startup. None appears in the repository, an image, an env file or a CI log. A secret scan runs in CI and blocks the build when it finds one. The development key vault is established; the signing keys per on-chain role are M2.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a secret is committed to code
**WHEN** the secret scan runs
**THEN** the build is blocked
**AND** the report names the file.

_Scenario 2_
**GIVEN** a secret appears in a CI log
**WHEN** the secret scan runs
**THEN** the build is blocked.

_Scenario 3_
**GIVEN** the application starts
**WHEN** its configuration is read
**THEN** secrets are read from Secrets Manager at startup
**AND** none is read from an env file or the repository.

_Scenario 4_
**GIVEN** the development key vault is reviewed
**WHEN** it is inspected
**THEN** it is established and holds no signing key for on-chain roles.

**Validations**

- A found secret always blocks the build.
- Configuration follows CC-3.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A test value that looks like a secret | The scan reports it and the build is blocked until it is removed or allowed through an approved exception. |
| A secret rotated in Secrets Manager | The application reads the new value at its next start. |

**Out of Scope**

Signing keys per on-chain role and KMS signing (M2); the milestone security report pack (M2); the Okta application and test accounts.

**Assumptions**

- An approved exception list for false positives is set during the build.

**References & Dependencies**

CC-1 to CC-3, CC-5 to CC-7. PRD M1-F14 SF02, FR-068, BR-043, AC02. Depends on story 1 for the pipeline.

**Traceability:** SF M1-F14-SF02; FR FR-068; AC M1-F14-AC02; BR BR-043; Lake rules BR-271, BR-274, VAL-58.

## Story 3: Reject non-synthetic fixtures in the data-load script

**User Story**

As an InfoSec reviewer, I want the data-load script to refuse real data, so that only synthetic data enters the environments.

**Context**

Each fixture carries a synthetic marker. The data-load script loads a fixture only when the marker is present and rejects any other, with a message that names the file. The exact form of the marker is set during the build.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a fixture carries the synthetic marker
**WHEN** the data-load script runs
**THEN** the fixture is loaded.

_Scenario 2_
**GIVEN** a fixture has no synthetic marker
**WHEN** the data-load script runs
**THEN** the fixture is rejected
**AND** the message names the file
**AND** nothing from it is loaded.

_Scenario 3_
**GIVEN** several fixtures are given and one lacks the marker
**WHEN** the script runs
**THEN** the one without the marker is rejected and named
**AND** the rejection is reported to the runner.

**Validations**

- Only marked fixtures load (CC-4).
- The rejection message names the fixture file.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| An empty fixture file | It is rejected because it carries no marker. |
| The same synthetic fixture loaded twice | It loads the same way both times. |

**Out of Scope**

The demo deal dataset content and the obligation extract (other specs); masking of real data.

**Assumptions**

- Whether the rest of a batch loads when one fixture is rejected is set during the build; the rejected fixture never loads.

**References & Dependencies**

CC-1, CC-4, CC-6, CC-7. PRD M1-F14 SF03, FR-069, BR-042, AC03. Depends on story 1.

**Traceability:** SF M1-F14-SF03; FR FR-069; AC M1-F14-AC03; BR BR-042; Lake rules BR-270, VAL-59.

## Story 4: Confirm TLS, WAF-fronted CloudFront and private subnets

**User Story**

As an InfoSec reviewer, I want the transport and edge controls confirmed by review, so that the environment is only reachable through a controlled edge.

**Context**

The environment uses TLS everywhere. Only CloudFront is public and it sits behind a WAF. The application and the database run in private subnets. The Terraform review confirms each of these.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Terraform is reviewed
**WHEN** the review checks transport
**THEN** TLS is configured for all traffic.

_Scenario 2_
**GIVEN** the Terraform is reviewed
**WHEN** the review checks the edge
**THEN** only CloudFront is public
**AND** it sits behind the WAF.

_Scenario 3_
**GIVEN** the Terraform is reviewed
**WHEN** the review checks the network
**THEN** the application and the database are in private subnets
**AND** neither has a public address.

_Scenario 4_
**GIVEN** a control is missing in the Terraform
**WHEN** the review runs
**THEN** the review fails and names the missing control.

**Validations**

- All three controls are confirmed for the review to pass.
- The review reads the Terraform and does not call the application.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A new resource added later | It is reviewed against the same controls. |
| Internal ALB traffic | It also uses TLS. |

**Out of Scope**

Production network design; penetration testing; the milestone security report pack (M2).

**Assumptions**

- The review is a documented step carried out on the Terraform.

**References & Dependencies**

CC-1, CC-2, CC-5, CC-7. PRD M1-F14 SF04, FR-070, AC04. Depends on story 1.

**Traceability:** SF M1-F14-SF04; FR FR-070; AC M1-F14-AC04.

## Story 5: Dependency pinning, SBOM, Dependabot and the vulnerability gate

**User Story**

As an InfoSec reviewer, I want dependencies controlled in CI, so that vulnerable or unknown dependencies do not reach a build.

**Context**

Dependencies are pinned. An SBOM is generated on each build. Dependabot is enabled for Java, Angular and the contracts, each as its own ecosystem. The known-vulnerability scan fails the build when a dependency is at High or Critical severity.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a build runs
**WHEN** dependencies are checked
**THEN** all dependencies are pinned to exact versions.

_Scenario 2_
**GIVEN** a build completes
**WHEN** its outputs are listed
**THEN** an SBOM is generated.

_Scenario 3_
**GIVEN** the repository is inspected
**WHEN** Dependabot is checked for Java
**THEN** it is enabled for Java.

_Scenario 4_
**GIVEN** the repository is inspected
**WHEN** Dependabot is checked for Angular
**THEN** it is enabled for Angular.

_Scenario 5_
**GIVEN** the repository is inspected
**WHEN** Dependabot is checked for the contracts
**THEN** it is enabled for the contracts.

_Scenario 6_
**GIVEN** a dependency has a High or Critical vulnerability
**WHEN** the vulnerability scan runs
**THEN** the build fails
**AND** the report names the dependency and its severity.

_Scenario 7_
**GIVEN** a dependency has only a Medium or lower vulnerability
**WHEN** the vulnerability scan runs
**THEN** the build does not fail on it
**AND** it is shown in the report.

**Validations**

- The failing threshold is High or Critical.
- The SBOM is produced for every build.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A High vulnerability with no fix available | The build still fails until it is removed or approved through an exception. |
| A new dependency added without a pinned version | The build fails the pinning check. |

**Out of Scope**

The milestone security report pack (Wiz, Checkmarx, Dependabot, CodeQL) from M2; production dependency policy.

**Assumptions**

- An approved exception process for unfixable findings is set during the build.

**References & Dependencies**

CC-1 to CC-3, CC-6, CC-7. PRD M1-F14 SF05, FR-071, AC05. Depends on story 1.

**Traceability:** SF M1-F14-SF05; FR FR-071; AC M1-F14-AC05; Lake rules VAL-60.
