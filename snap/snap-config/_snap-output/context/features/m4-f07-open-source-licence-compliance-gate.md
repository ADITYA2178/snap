---
type: Feature
title: "Open-source licence compliance gate"
slug: m4-f07-open-source-licence-compliance-gate
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M4-F07
release: M4
origin: snapct-intake
owner: needs-confirmation
---

# Open-source licence compliance gate

## 1. Purpose and scope

Keeps POV use of T-REX inside the GPL-3.0 branch and excludes NonCommercial-licensed modules. It gives S&P the evidence for its production-implementation decision. It serves S&P Legal and S&P (M4-F07-US01).

**In scope**
- SPDX licence scan and release gate in the pipeline (M4-F07-SF01).
- CycloneDX SBOM for the smart-contract layer in the evidence pack (M4-F07-SF02).
- NTT DATA-authored compliance modules that replace the eleven shipped NonCommercial T-REX modules.
- Evidence, per-route cost and a recommendation at the production-implementation gate (M4-F07-SF03).

**Out of scope**
- The production-implementation gate decision. S&P owns it (D-022).
- Legal interpretation. S&P Legal owns it.
- Off-platform processes. They stay separate works with no GPL Solidity compiled or linked into them (BR-170).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | No action recorded in this feature. The POV has one authenticated user and no roles (BR-150). |
| S&P Legal (actor role) | Interprets licences. Is the stated beneficiary of build-enforced compliance (M4-F07-US01). |
| S&P (actor role) | Decides the production-implementation route at the gate. |
| NTT DATA (actor role) | Presents evidence, per-route cost and a recommendation at the gate. |
| Release pipeline (system) | Runs the SPDX scan, fails the build, and generates the SBOM. |

## 3. Feature journeys

#### UJ-30: Licence scan blocks a non-compliant build
scope: feature
feature: m4-f07-open-source-licence-compliance-gate

**Actor:** Release pipeline · **Goal:** No NonCommercial code is promoted in any environment.

1. A build starts.
2. The pipeline runs the SPDX scan over all Solidity sources and the vendored contract dependencies.
3. Every file carries an open SPDX identifier, so the release gate passes.

**Alternate paths**
- At step 3: the pipeline also regenerates the CycloneDX SBOM for the release candidate and adds it to the evidence pack.

**Error paths**
- At step 3: a file carries a NonCommercial or similar non-open identifier, or no identifier → the build fails and promotion is blocked in every environment.

```mermaid
flowchart LR
  A[Build starts] --> B[SPDX scan] --> C{All files open-licensed?}
  C -- yes --> D[Gate passes] --> F[SBOM in evidence pack]
  C -- no --> E[Build fails, promotion blocked]
```

#### UJ-31: Production-implementation gate evidence
scope: feature
feature: m4-f07-open-source-licence-compliance-gate

**Actor:** NTT DATA · **Goal:** S&P can choose a production route with evidence.

1. NTT DATA assembles the evidence pack with the SBOM and scan result.
2. NTT DATA presents evidence, per-route cost and a recommendation at the gate.
3. S&P decides the route.

**Alternate paths**
- At step 3: S&P chooses OpenZeppelin MIT (preferred), Tokeny commercial or CMTAT (fallback).

**Error paths**
- At step 1: the evidence pack has no SBOM for the contract layer → the pack is incomplete at review (SC-118).

```mermaid
flowchart LR
  A[Evidence pack] --> B[NTT DATA presents cost and recommendation] --> C[S&P decides route]
```

## 4. Functional requirements

#### FR-552: SPDX scan and release gate
The release pipeline fails the build when any NonCommercial-licensed file is present (planner FR-619). Realizes UJ-30.

**Consequences (testable):**
- The scan covers all Solidity sources and the vendored contract dependencies in the repository.
- A file with an SPDX identifier containing NonCommercial or a similar non-open term fails the scan.
- A file with no SPDX identifier fails the scan.
- A failing scan blocks promotion in every environment, with no override.
- Given a build containing a NonCommercial-licensed file, when the SPDX scan runs, the release gate fails (M4-F07-AC01).

Rules: BR-246, BR-247, BR-248, VAL-42, BR-170

#### FR-553: Smart-contract SBOM
The release pipeline produces an SBOM for the smart-contract layer in the evidence pack (planner FR-620). Realizes UJ-30.

**Consequences (testable):**
- The SBOM is in CycloneDX format.
- It lists each contract dependency, its version and its licence.
- It is regenerated on each release candidate.
- It is added to the SBOM that M1-F14 already generates.
- Given the evidence pack, when it is reviewed, an SBOM for the contract layer is included (M4-F07-AC02).

Rules: VAL-43

#### FR-554: Production-implementation gate evidence
NTT DATA presents evidence, per-route cost and a recommendation at the production-implementation gate. S&P decides (planner FR-621). Realizes UJ-31.

**Consequences (testable):**
- The gate material contains evidence, a per-route cost and a recommendation.
- The routes are OpenZeppelin MIT (preferred), Tokeny commercial and CMTAT (fallback).
- The decision is recorded as S&P's, not NTT DATA's.

Rules: BR-249, BR-247

## 5. Business rules this feature owns

- BR-246 T-REX under GPL-3.0 is used for the testnet POV only (planner BR-301)
  feature: m4-f07-open-source-licence-compliance-gate
  source: plan:02-master-prd/Master_PRD.md#BR-301
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-247 Legal interpretation rests with S&P Legal (planner BR-302)
  feature: m4-f07-open-source-licence-compliance-gate
  source: plan:02-master-prd/Master_PRD.md#BR-302
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-248 NTT DATA-authored compliance modules replace the eleven shipped NonCommercial T-REX modules
  feature: m4-f07-open-source-licence-compliance-gate
  source: plan:02-master-prd/Master_PRD.md#M4-F07-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-249 The production-implementation gate decision is owned by S&P (D-022). The routes are OpenZeppelin MIT (preferred), Tokeny commercial and CMTAT (fallback)
  feature: m4-f07-open-source-licence-compliance-gate
  source: plan:02-master-prd/Master_PRD.md#FR-621
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-42 The SPDX scan fails a file whose identifier contains NonCommercial or a similar non-open term, or that has no SPDX identifier. It covers all Solidity sources and vendored contract dependencies.
  feature: m4-f07-open-source-licence-compliance-gate
  source: plan:02-master-prd/Master_PRD.md#FR-619
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-43 The SBOM is CycloneDX and lists each contract dependency with its version and licence.
  feature: m4-f07-open-source-licence-compliance-gate
  source: plan:02-master-prd/Master_PRD.md#FR-620
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-115 When a build contains a NonCommercial-licensed file → the SPDX scan runs and the release gate fails (M4-F07-AC01)
  feature: m4-f07-open-source-licence-compliance-gate
  source: plan:02-master-prd/Master_PRD.md#M4-F07-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-116 When the scan fails in any environment → promotion is blocked and no override exists
  feature: m4-f07-open-source-licence-compliance-gate
  source: plan:02-master-prd/Master_PRD.md#FR-619
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-117 When a release candidate is built → the CycloneDX SBOM is regenerated and added to the M1-F14 SBOM
  feature: m4-f07-open-source-licence-compliance-gate
  source: plan:02-master-prd/Master_PRD.md#FR-620
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

None recorded.

## 9. Exceptions and error handling

- SC-118 When the evidence pack is reviewed and has no SBOM for the contract layer → the pack fails M4-F07-AC02
  feature: m4-f07-open-source-licence-compliance-gate
  source: plan:02-master-prd/Master_PRD.md#M4-F07-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M2-F14 (ERC-3643 suite deployment).
- Extends the SBOM that M1-F14 already generates.
- M4-F06 (PoV sign-off, evidence pack and handover) depends on this feature.
- Module: M4-MOD-02 Security & Licence Closure. Priority Must. Status in the PRD: Derived.
- Definition of Done is the global one (BR-161).

**Open questions**
- None.

**Decisions**
- Resolved Q-70: The decision paper with the per-route cost estimates is delivered before the M4-F06 sign-off, using cost figures agreed with the commercial team (product owner, via spec-m4-f07-open-source-licence-compliance-gate).
  feature: m4-f07-open-source-licence-compliance-gate

## Retired

None.
