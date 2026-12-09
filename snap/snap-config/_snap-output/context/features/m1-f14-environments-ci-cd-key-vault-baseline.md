---
type: Feature
title: "Environments, CI/CD & key vault baseline"
slug: m1-f14-environments-ci-cd-key-vault-baseline
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M1-F14
release: M1
origin: snapct-intake
owner: needs-confirmation
---

# Environments, CI/CD & key vault baseline

## 1. Purpose and scope

This feature gives the team a working, secure dev environment and a pipeline. M1 can then be demonstrated and later features can be delivered. It serves the delivery engineer and the InfoSec reviewer (M1-F14-US01, M1-F14-US02). It is Must priority, module M1-MOD-04 Platform Foundation, and has no dependencies.

**In scope**
- Repository and GitHub Actions pipeline (completed, D-041).
- Dev environment in the client tenant, plus QA and UAT environments (D-01).
- Key vault (dev) and secret handling.
- Synthetic-data control, edge and transport controls, dependency hygiene.

**Out of scope**
- KMS signing keys and the chain adapter (M2).
- Production deployment.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Nothing directly. This feature is infrastructure with no user interface and no API. |
| Delivery engineer (system role in the user stories) | Commits code and relies on the pipeline to deploy it to dev. |
| InfoSec reviewer (system role in the user stories) | Reviews the secret, dependency and Terraform evidence that CI produces. |
| The pipeline (system actor) | Builds, scans, and deploys the sco-app image (api and worker roles) and the Angular shell. |

## 3. Feature journeys

#### UJ-42: Commit reaches the dev environment
scope: feature
feature: m1-f14-environments-ci-cd-key-vault-baseline

**Actor:** Delivery engineer · **Goal:** Each commit is deployed to dev and can be tested.

1. The engineer pushes a commit.
2. The pipeline runs the checks and builds the sco-app image and the Angular shell.
3. The pipeline deploys the image in the api role and the worker role, and the Angular shell, to dev.
4. The engineer tests the commit on dev.

**Alternate paths**
- At step 4: the dev environment needs a clean state → the engineer follows the environment reset runbook.

**Error paths**
- At step 2: a check fails (secret scan, vulnerability scan) → the build is blocked and nothing is deployed.
- At step 3: tenant or access onboarding is late → the team uses the local Docker Compose fallback.

```mermaid
flowchart LR
  A[Commit] --> B[Pipeline checks] --> C[Build image and shell] --> D[Deploy to dev]
  B -->|check fails| E[Build blocked]
```

#### UJ-43: Reviewer checks secrets, dependencies and infrastructure
scope: feature
feature: m1-f14-environments-ci-cd-key-vault-baseline

**Actor:** InfoSec reviewer · **Goal:** Evidence exists that secrets, dependencies and the network design are controlled.

1. The reviewer opens the CI reports for a commit.
2. The reviewer sees the secret scan, image scan, vulnerability scan, lint results and the SBOM.
3. The reviewer reviews the Terraform and confirms TLS, WAF-fronted CloudFront and private subnets.

**Alternate paths**
- At step 3: the Terraform review is the verification method for the edge controls (S-09).

**Error paths**
- At step 2: a secret or a High or Critical vulnerability is found → the build is blocked and the report shows the cause.

```mermaid
flowchart LR
  A[CI reports] --> B[Scan results and SBOM] --> C[Terraform review] --> D[Evidence for M2 review]
```

## 4. Functional requirements

#### FR-586: Deploy the application to dev
The pipeline deploys the sco-app image in both roles (api, worker) and the Angular shell to the dev environment in the client tenant. Realizes UJ-42. Covers M1-F14-SF01, FR-066.

**Consequences (testable):**
- After a commit, the api-role container, the worker-role container and the Angular shell run on dev.
- A run whose checks fail deploys nothing.

Rules: BR-272, VAL-61

#### FR-587: QA and UAT environments and hosting stack
QA and UAT environments exist per D-01. Realizes UJ-42. Covers M1-F14-SF01, FR-067.

**Consequences (testable):**
- A QA environment and a UAT environment exist.
- Hosting is ECS, runtime is Java 21, the container registry is IHS Markit Artifactory, static analysis is Checkmarx, IaC is Terraform, and the load balancer is internal (D-031).

Rules: BR-273

#### FR-588: Environment reset runbook and demo environment
The delivery engineer can reset an environment by a documented runbook, and a demo environment is live for the M1 review. Realizes UJ-42. Covers M1-F14-SF01, M1-F14-AC01 (amended by the product owner).

**Consequences (testable):**
- A documented environment reset runbook exists.
- A demo environment is live for the M1 review.

Rules: none

#### FR-589: Secrets in Secrets Manager and key vault (dev)
Secrets are kept in Secrets Manager (KMS-encrypted, read at startup). None is in the repository, images, env files or CI logs. A secret scan in CI blocks the build. A key vault (dev) is established. Realizes UJ-43. Covers M1-F14-SF02, FR-068.

**Consequences (testable):**
- The application reads its secrets from Secrets Manager at startup.
- A secret placed in code or in CI logs makes the secret scan block the build.
- A key vault (dev) exists.

Rules: BR-271, BR-274, VAL-58

#### FR-590: Reject non-synthetic fixtures
The data-load script rejects a fixture that does not carry the synthetic marker. The message names the file. Realizes UJ-43. Covers M1-F14-SF03, FR-069 (amended by the product owner).

**Consequences (testable):**
- A fixture without the synthetic marker is rejected.
- The rejection message contains the file name.
- A fixture with the marker is loaded.

Rules: BR-270, VAL-59

#### FR-591: Transport and edge controls
TLS is used everywhere. Only CloudFront is public, and it sits behind a WAF. The application and the database are in private subnets. Realizes UJ-43. Covers M1-F14-SF04, FR-070.

**Consequences (testable):**
- A Terraform review confirms TLS, WAF-fronted CloudFront and private subnets for the application and the database.

Rules: none

#### FR-592: Dependency and supply-chain checks
Dependencies are pinned and an SBOM is generated. Dependabot is enabled for Java, Angular and contracts. A known-vulnerability scan fails the build at High or Critical severity. Realizes UJ-43. Covers M1-F14-SF05, FR-071 (amended by the product owner).

**Consequences (testable):**
- A dependency with a High or Critical vulnerability fails the build.
- An SBOM is generated.
- Dependabot is enabled for Java, Angular and contracts.

Rules: VAL-60, VAL-61

## 5. Business rules this feature owns

- BR-270 Only synthetic or masked data is used (planner BR-042, S-01).
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#M1-F14-BR-042
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-271 Configuration is supplied by environment variables and Secrets Manager only (planner BR-043, Scope section 6.2).
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#M1-F14-BR-043
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-272 Okta control S-06 is allocated to M1 by the Scope Report, but sign-in in M1 uses demo credentials. WBS v3 wins (planner BR-044, D-001, D-014).
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#M1-F14-BR-044
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-273 The hosting stack is fixed: ECS, Java 21, IHS Markit Artifactory registry, Checkmarx static analysis, Terraform IaC, internal ALB (D-031).
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#FR-067
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-274 No secret is kept in the repository, images, env files or CI logs.
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#FR-068
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-58 The secret scan in CI blocks the build when it finds a secret (S-05).
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#M1-F14-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-59 The data-load script rejects a fixture without the synthetic marker, and the message names the file.
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#M1-F14-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-60 The known-vulnerability scan fails the build at High or Critical severity (S-13).
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#M1-F14-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-61 The pipeline runs a secret scan, an image scan, a vulnerability scan and lint.
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#m1-f14-environments-ci-cd-key-vault-baseline (Validations)
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-151 When a commit runs through the pipeline → the sco-app image in both roles and the Angular shell are deployed to dev, QA and UAT environments exist, a reset runbook exists, and a demo environment is live for the M1 review (M1-F14-AC01).
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#M1-F14-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-152 When a secret is in code or CI logs and the secret scan runs → the build is blocked (M1-F14-AC02).
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#M1-F14-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-153 When a fixture without the synthetic marker is given to the data-load script → it is rejected and the message names the file (M1-F14-AC03).
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#M1-F14-AC03
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-154 When the Terraform is reviewed → TLS, WAF-fronted CloudFront and private subnets are confirmed (M1-F14-AC04).
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#M1-F14-AC04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-155 When a dependency has a High or Critical vulnerability and the vulnerability scan runs → the build fails (M1-F14-AC05).
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#M1-F14-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-156 When the vulnerability scan runs on a build → an SBOM is generated (M1-F14-AC05).
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#M1-F14-AC05
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 9. Exceptions and error handling

- SC-157 When tenant or access onboarding is late (the critical path) → the team uses the local Docker Compose fallback (Scope section 8.4).
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#m1-f14-environments-ci-cd-key-vault-baseline (Error handling)
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- No feature dependencies. M1-F11, M1-F13, M2-F14, M2-F17, M3-F15 and M4-F01 depend on this feature.
- The seed script and demo deal dataset depend on client test data.
- Product rules BR-152, BR-161 and BR-169 apply: authenticated access, the global Definition of Done, and the security report pack from M2 (Wiz, Checkmarx, Dependabot, CodeQL).
- Least-privilege roles and a tenant access review apply (S-01).
- Definition of Done adds a documented environment reset runbook and a live demo environment for the M1 review.

**Open questions**
- Q-82 [NEEDS HUMAN INPUT] What failure threshold applies to the image scan and to lint? The Validations list names them, with no threshold.
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#M1-F14
- Q-83 [NEEDS HUMAN INPUT] The Definition of Done gives the M1 review date as 27-Nov or 30-Nov (WBS). Which date applies?
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#M1-F14
- Q-84 [NEEDS HUMAN INPUT] Which least-privilege roles and which tenant access review steps are required (S-01)? The section states no detail.
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#M1-F14
- Q-85 [NEEDS HUMAN INPUT] What is the synthetic marker, and who supplies the client test data for the seed script and demo deal dataset?
  feature: m1-f14-environments-ci-cd-key-vault-baseline
  source: plan:02-master-prd/Master_PRD.md#M1-F14

**Decisions**
- Resolved Q-80: A fixture is judged synthetic by a synthetic marker it carries, and the data-load script rejects a fixture without it, naming the file (product owner, via spec-m1-f14-environments-cicd-and-key-vault-baseline).
  feature: m1-f14-environments-ci-cd-key-vault-baseline
- Resolved Q-81: The known-vulnerability scan fails the build at High or Critical severity (product owner, via spec-m1-f14-environments-cicd-and-key-vault-baseline).
  feature: m1-f14-environments-ci-cd-key-vault-baseline
