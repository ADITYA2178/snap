---
type: Feature
title: "InfoSec re-check & findings closure"
slug: m4-f05-infosec-re-check-findings-closure
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M4-F05
release: M4
origin: snapct-intake
owner: needs-confirmation
---

# InfoSec re-check & findings closure

## 1. Purpose and scope

The feature closes all security findings raised at the M2 review and confirms that all controls pass. It is an enhancement of M2-F17. It depends on M2-F17 and M3-F07. Its output feeds M4-F06 (PoV sign-off). The user story is M4-F05-US01: S&P InfoSec wants evidence that findings are closed, so that it can approve the PoV.

**In scope**
- A re-check pack (M4-F05-SF01).
- A closure log with one entry for every M2 finding (M4-F05-SF02).
- Remediation of security findings, moved here from M4-F04.
- Contract security evidence for the mint and DvP paths: the Hardhat test results of M3-F10 and M3-F15, and the manual audit record of the contract code.
- The M4 security report pack from Wiz, Checkmarx, Dependabot and CodeQL.

**Out of scope**
- Slither in CI. Slither is not run in CI.

## 2. Who uses it

| Persona or actor role | What they can do here |
|---|---|
| Deal User | The one authenticated POV user (BR-150). No feature-specific action is written for this user. |
| Delivery team's security owner | Prepares the closure log. |
| Product owner | Signs the closure log. Can accept a finding with a reason. |
| S&P InfoSec | Reviews the re-check pack (M4-F05-US01, M4-F05-AC01). |

## 3. Feature journeys

#### UJ-19: Re-check and close findings
scope: feature
feature: m4-f05-infosec-re-check-findings-closure

**Actor:** Delivery team's security owner · **Goal:** Give S&P InfoSec a re-check pack that shows every M2 finding closed and no high finding open.

1. The security owner generates the milestone security report from CodeQL, Wiz, Checkmarx and Dependabot.
2. The security owner adds the contract security evidence: Hardhat results for the mint and DvP paths, and the manual audit record.
3. The security owner re-checks controls S-01..S-19 and records a closure entry for each M2 finding.
4. The product owner signs the closure log.
5. S&P InfoSec reviews the re-check pack.
6. The pack shows every M2 finding with a closure entry and no open high finding.

**Alternate paths**
- At step 3: a finding is not fixed but the product owner accepts it → the entry records the acceptance and its reason.

**Error paths**
- At step 3: the re-scan still shows a finding that is not accepted → the finding stays open and is remediated.
- At step 6: a high CodeQL finding is open → the re-check does not pass.

```mermaid
flowchart LR
  A[Generate report pack] --> B[Add contract evidence] --> C[Re-check S-01..S-19 and log findings] --> D[Product owner signs log] --> E[S&P InfoSec review]
```

## 4. Functional requirements

#### FR-502: Re-check evidence pack
The delivery team's security owner can assemble a re-check pack that shows all controls S-01..S-19 passing and the milestone security report. Realizes UJ-19. (M4-F05-SF01, planner FR-613, FR-614)

**Consequences (testable):**
- The pack states a pass result for each control S-01..S-19.
- The pack holds the M4 security report with CodeQL, Wiz, Checkmarx and Dependabot results.
- The pack shows zero open high findings from CodeQL.

Rules: BR-211, BR-212, VAL-22, BR-169

#### FR-503: Contract security evidence
The delivery team's security owner can add contract security evidence for the mint and DvP paths to the re-check pack. Realizes UJ-19. (M4-F05-SF01, planner FR-614)

**Consequences (testable):**
- The pack holds the Hardhat test results of M3-F10 and M3-F15.
- The pack holds the manual audit record of the contract code.
- The audit record shows no high vulnerability.

Rules: BR-212, VAL-22

#### FR-504: Closure log
The delivery team's security owner can prepare a closure log with one entry for every M2 finding, and the product owner can sign it. Realizes UJ-19. (M4-F05-SF02, planner FR-613, M4-F05-AC01)

**Consequences (testable):**
- Every M2 finding has a closure entry.
- The log is prepared by the delivery team's security owner.
- The log is signed by the product owner.
- When S&P InfoSec reviews the pack, every M2 finding has a closure entry and no high finding is open.

Rules: BR-210, BR-213, VAL-22

#### FR-505: Finding remediation and closure
The delivery team can remediate security findings, and a finding is closed under the closure rule. Realizes UJ-19. (M4-F05-SF02, description and scope)

**Consequences (testable):**
- A finding that is fixed and no longer shown by the tool re-scan is closed.
- A finding that the product owner accepts with a reason is closed.
- A finding that is neither fixed nor accepted stays open.

Rules: BR-210, SC-58

## 5. Business rules this feature owns

- BR-210 A finding is closed when it is fixed and the tool re-scan no longer shows it, or when the product owner accepts it with a reason.
  feature: m4-f05-infosec-re-check-findings-closure
  source: plan:02-master-prd/Master_PRD.md#M4-F05-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-211 Zero open high findings from CodeQL exist at the re-check.
  feature: m4-f05-infosec-re-check-findings-closure
  source: plan:02-master-prd/Master_PRD.md#FR-614
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-213 The closure log is prepared by the delivery team's security owner and signed by the product owner.
  feature: m4-f05-infosec-re-check-findings-closure
  source: plan:02-master-prd/Master_PRD.md#FR-613
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-22 The re-check passes only when all controls S-01..S-19 pass, every M2 finding has a closure entry, and the contract audit shows no high vulnerability.
  feature: m4-f05-infosec-re-check-findings-closure
  source: plan:02-master-prd/Master_PRD.md#M4-F05-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-57 When S&P InfoSec reviews the re-check pack → every M2 finding has a closure entry and no high finding is open.
  feature: m4-f05-infosec-re-check-findings-closure
  source: plan:02-master-prd/Master_PRD.md#M4-F05-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-58 When the tool re-scan still shows a finding and the product owner has not accepted it → the finding is not closed.
  feature: m4-f05-infosec-re-check-findings-closure
  source: plan:02-master-prd/Master_PRD.md#M4-F05-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-59 When the product owner accepts a finding with a reason → the finding is closed and the closure entry records the reason.
  feature: m4-f05-infosec-re-check-findings-closure
  source: plan:02-master-prd/Master_PRD.md#M4-F05-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

- ST-6 Finding: open → closed when it is fixed and the tool re-scan no longer shows it.
  feature: m4-f05-infosec-re-check-findings-closure
  source: plan:02-master-prd/Master_PRD.md#M4-F05-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- ST-69 Finding: open → closed when the product owner accepts it with a reason.
  feature: m4-f05-infosec-re-check-findings-closure
  source: plan:02-master-prd/Master_PRD.md#M4-F05-SF02
  verified: planned by snapct-intake
  confirmed: needs-confirmation

```mermaid
stateDiagram-v2
  [*] --> Open
  Open --> Closed: fixed and re-scan clear
  Open --> Closed: accepted with reason by product owner
```

## 9. Exceptions and error handling

- SC-60 When a high CodeQL finding is open at the re-check → the re-check does not pass.
  feature: m4-f05-infosec-re-check-findings-closure
  source: plan:02-master-prd/Master_PRD.md#FR-614
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-61 When any control S-01..S-19 does not pass at the re-check → the re-check does not pass.
  feature: m4-f05-infosec-re-check-findings-closure
  source: plan:02-master-prd/Master_PRD.md#FR-613
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

- BR-212 The milestone security report is generated only through CodeQL, Wiz, Checkmarx and Dependabot (D-035), plus the manual audit of the contract code. Slither is not run in CI.
  feature: m4-f05-infosec-re-check-findings-closure
  source: plan:02-master-prd/Master_PRD.md#FR-614
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M2-F17 (InfoSec review evidence pack) and M3-F07 (Mint execution under B&D approval).
- M4-F06 (PoV sign-off) depends on this feature.
- The security report pack is submitted at each milestone M2, M3 and M4 (BR-169, D-035).
- The scanner set and the Slither wording differ between documents. See Q-9 in prd/assumptions-log.md.

**Open questions**
- Q-61 [NEEDS HUMAN INPUT] The document does not say who performs the manual audit of the contract code or where its record is kept.
  feature: m4-f05-infosec-re-check-findings-closure
  source: plan:02-master-prd/Master_PRD.md#FR-614

**Decisions**
- Resolved Q-59: There is no InfoSec team, so the consolidated internal report replaces the client review report, as in M2-F17 (product owner, via spec-m4-f05-infosec-re-check-and-findings-closure).
  feature: m4-f05-infosec-re-check-findings-closure
- Resolved Q-60: The control texts S-01..S-19 are those of the Scope Report, and each control passes when its matrix row shows evidence, or an agreed deferral that the product owner accepts in writing (product owner, via spec-m4-f05-infosec-re-check-and-findings-closure).
  feature: m4-f05-infosec-re-check-findings-closure
