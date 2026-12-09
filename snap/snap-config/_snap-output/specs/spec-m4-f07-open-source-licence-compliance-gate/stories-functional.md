# M4-F07 Open-source licence compliance gate — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M4-F07 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99270](https://teamipreo.atlassian.net/jira/browse/FIBB-99270)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature has no screen: it is pipeline, evidence and document work.

## Cross-cutting rules

- **CC-1** T-REX under GPL-3.0 is used for the testnet proof of value only. Legal interpretation rests with S&P Legal, who confirm the list of blocked identifiers. (SPEC constraints; PRD BR-301, BR-302.)
- **CC-2** This feature only checks and gates. If any of the eleven NonCommercial modules is still in the build, the gate fails and the fix is a defect, not part of this feature. (SPEC constraints.)
- **CC-3** A failing licence scan blocks promotion in every environment with no override. (SPEC CAP-1.)
- **CC-4** The SBOM is CycloneDX, added to the SBOM that M1-F14 already generates. (SPEC CAP-3.)
- **CC-5** S&P decides the production route. The decision paper states no cost figure that has not been agreed with the commercial team. (SPEC constraints.)
- **CC-6** Choosing the production route, legal advice and a licence scan of non-contract dependencies beyond M1-F14 are not built here. Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence. (SPEC non-goals.)

## Story 1: The SPDX scan fails the release gate on a NonCommercial or unlabelled file and blocks promotion everywhere

**User Story**

As S&P Legal, I want licence compliance enforced by the build, so that no NonCommercial code is shipped.

**Context**

The scan covers all Solidity sources and the vendored contract dependencies in the repository.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a build containing a file with a NonCommercial SPDX identifier
**WHEN** the SPDX scan runs
**THEN** the release gate fails

_Scenario 2_
**GIVEN** a build containing a file with no SPDX identifier
**WHEN** the SPDX scan runs
**THEN** the release gate fails

_Scenario 3_
**GIVEN** a build where every file carries an allowed identifier
**WHEN** the SPDX scan runs
**THEN** the release gate passes

_Scenario 4_
**GIVEN** a failing release gate
**WHEN** a promotion to any environment is attempted
**THEN** it is blocked
**AND** there is no override

**Validations**

- The blocked identifiers are those confirmed with S&P Legal (CC-1).
- The scan covers contract sources and vendored dependencies.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A new vendored dependency is added | It is scanned in the next build. |

**Out of Scope**

Legal interpretation of a licence (CC-1).

**Assumptions**

- S&P Legal supplies or confirms the blocked list.

**References & Dependencies**

CC-1, CC-3. PRD M4-F07 SF01, FR-619, AC01. Depends on M2-F14.

**Traceability:** SF M4-F07-SF01; FR FR-619; AC M4-F07-AC01; BR BR-302; Lake rules BR-170, BR-247, VAL-42.

## Story 2: The eleven NonCommercial modules are confirmed absent and the GPL separation check is recorded

**User Story**

As S&P Legal, I want proof that only compliant modules are built in and that the platform is a separate work, so that the GPL branch is respected.

**Context**

NTT DATA-authored compliance modules replace the eleven shipped NonCommercial T-REX modules.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the build
**WHEN** the scan is reviewed
**THEN** none of the eleven NonCommercial T-REX modules is present

_Scenario 2_
**GIVEN** one of the eleven modules is still present
**WHEN** the scan runs
**THEN** the gate fails
**AND** the fix is raised as a defect

_Scenario 3_
**GIVEN** the Java and Angular build artifacts
**WHEN** they are checked
**THEN** they do not include the Solidity sources

_Scenario 4_
**GIVEN** the check
**WHEN** it has run
**THEN** its result is recorded in the evidence pack

**Validations**

- Only checking and gating happens here (CC-2).
- No GPL Solidity is compiled or linked into the off-platform processes.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A replacement module is later removed | The next scan fails if a NonCommercial module returns. |

**Out of Scope**

Writing the replacement modules.

**Assumptions**

- The delivery team confirms the replacement modules exist in M2-F14's suite.

**References & Dependencies**

CC-1, CC-2. PRD M4-F07 SF01, BR-301. Depends on story 1.

**Traceability:** SF M4-F07-SF01; BR BR-301; Lake rules BR-246, BR-248.

## Story 3: The CycloneDX SBOM for the contract layer is produced on each release candidate and included in the pack

**User Story**

As S&P Legal, I want to see what the contract layer is made of, so that I can review its licences.

**Context**

The SBOM lists each contract dependency, its version and its licence.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a release candidate
**WHEN** it is built
**THEN** a CycloneDX SBOM for the contract layer is regenerated

_Scenario 2_
**GIVEN** the SBOM
**WHEN** it is read
**THEN** each contract dependency is listed with its version and licence

_Scenario 3_
**GIVEN** the SBOM
**WHEN** it is compared with the one M1-F14 generates
**THEN** the contract layer is added to it

_Scenario 4_
**GIVEN** the evidence pack
**WHEN** it is reviewed
**THEN** the contract SBOM is included

**Validations**

- The format is CycloneDX (CC-4).
- It is regenerated on each release candidate.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A dependency has no declared licence | It is listed as unknown and fails the scan of story 1. |

**Out of Scope**

The application SBOM (M1-F14).

**Assumptions**

- The SBOM tooling of M1-F14 is extended.

**References & Dependencies**

CC-4. PRD M4-F07 SF02, FR-620, AC02. Depends on M1-F14, story 1.

**Traceability:** SF M4-F07-SF02; FR FR-620; AC M4-F07-AC02; Lake rules VAL-43.

## Story 4: The production-implementation decision paper is delivered and S&P's decision is recorded

**User Story**

As S&P Legal and the sponsor, I want the production routes compared, so that I can decide how to go live.

**Context**

The paper presents OpenZeppelin (MIT, preferred), Tokeny commercial and CMTAT (fallback).

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the decision paper
**WHEN** it is delivered
**THEN** it presents the three routes with the evidence for each
**AND** it gives a per-route cost estimate and a recommendation

_Scenario 2_
**GIVEN** the cost estimates
**WHEN** they are read
**THEN** they use figures agreed with the commercial team

_Scenario 3_
**GIVEN** the paper
**WHEN** it is delivered
**THEN** it is delivered before the sign-off of M4-F06

_Scenario 4_
**GIVEN** S&P's decision
**WHEN** it is made
**THEN** it is recorded separately from the paper

**Validations**

- S&P decides (CC-5).
- No invented cost figures.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| S&P defers the decision | The deferral is recorded and the pack notes it. |

**Out of Scope**

Choosing the route (CC-6).

**Assumptions**

- The commercial team provides the cost figures.

**References & Dependencies**

CC-5, CC-6. PRD M4-F07 SF03, FR-621. Depends on story 3.

**Traceability:** SF M4-F07-SF03; FR FR-621; BR BR-302; Lake rules BR-247, BR-249.
