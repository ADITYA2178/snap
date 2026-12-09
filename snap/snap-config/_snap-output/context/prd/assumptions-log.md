---
type: Assumptions Log
title: "Smart Contract Orchestrator (SCO) — Assumptions Log"
description: "Assumptions, risks, success metrics, conflicts and open questions"
resource: "plan:02-master-prd/Master_PRD.md"
tags: [assumptions, prd]
timestamp: "2026-12-09"
snapct:
  status: proposed
  source_commit: "planned by snapct-intake"
  parent: ./index.md
---

# Assumptions Log

## Assumptions, dependencies and risks

| # | Assumption | Source | User verdict |
|---|---|---|---|
| A1 | A-01 Synthetic or masked data only. Testnet only. EURD test token is not real cash. | `plan:02-master-prd/Master_PRD.md#23-assumptions` | [Pending] |
| A2 | A-02 Single POV user, no role management. Blueprint adds roles without touching endpoints. | `plan:02-master-prd/Master_PRD.md#23-assumptions` | [Pending] |
| A3 | A-03 One wallet per investor. | `plan:02-master-prd/Master_PRD.md#23-assumptions` | [Pending] |
| A4 | A-04 Milestone structure and dates follow WBS v3. Engagement ends 22-Jan-2027. | `plan:02-master-prd/Master_PRD.md#23-assumptions` | [Pending] |
| A5 | A-05 Where the finalized M1/M2 workbooks differ from 05_Acceptance-Criteria v1.0, the workbooks prevail. | `plan:02-master-prd/Master_PRD.md#23-assumptions` | [Pending] |
| A6 | A-06 Decisions D-001..D-042 are confirmed by the product owner. | `plan:02-master-prd/Master_PRD.md#23-assumptions` | [Pending] |
| A7 | A-07 Step numbers 1-13 follow the UI deck. The deck is an early mock-up and the workbooks prevail where they differ. | `plan:02-master-prd/Master_PRD.md#23-assumptions` | [Pending] |
| A8 | A-08 Hosting and tooling: ECS, Java 21, IHS Markit Artifactory, Checkmarx, Terraform, internal ALB; one KMS key; SNS + SQS. | `plan:02-master-prd/Master_PRD.md#23-assumptions` | [Pending] |
| A9 | Dependency: S&P provides tenant and pipeline access, Okta tenant/clientID/test accounts, RPC provider choice and testnet funding route, German-law obligation content, reference data, UAT testers, InfoSec review window and Legal licensing decisions. | `plan:02-master-prd/Master_PRD.md#25-dependencies` | [Pending] |
| A10 | Dependency: M2-F13, M2-F15 and M2-F17 need M3-F15 (worker signing policy and ChainInstruction processing). This is a backward cross-milestone dependency. M2-F14 does not need the worker (wallet-based deployment). | `plan:02-master-prd/Master_PRD.md#92-material-conflicts-reconciled-confirmed-decisions-see-the-decision-log-in-102` | [Pending] |
| A11 | Dependency: feature chain Termsheet (M1-F03..F08) to Jurisdictional Profile (M1-F09/F10) to M2 steps to deploy (M2-F12..F14) to registration (M2-F15) to Review/Sign-off (M3) to Mint (M3-F06/F07) to Settlement (M3-F08..F11) to Audit and Trace (M3-F12..F14) to UAT (M4). | `plan:02-master-prd/Master_PRD.md#91-dependencies-and-reuse` | [Pending] |
| A12 | Risk: late tenant access. Mitigation: local Hardhat. | `plan:02-master-prd/Master_PRD.md#26-risks-scope-84-wbs` | [Pending] |
| A13 | Risk: single worker bottleneck. Accepted, with restart runbook. | `plan:02-master-prd/Master_PRD.md#26-risks-scope-84-wbs` | [Pending] |
| A14 | Risk: investor acceptance depends on an external wallet. Mitigation: scripted EOA and Awaiting acceptance state. | `plan:02-master-prd/Master_PRD.md#26-risks-scope-84-wbs` | [Pending] |
| A15 | Risk: T-REX suite configuration complexity. Mitigation: sprint-1 spike. | `plan:02-master-prd/Master_PRD.md#26-risks-scope-84-wbs` | [Pending] |
| A16 | Risk: late German-law obligation content. Mitigation: German law only, explainability first. | `plan:02-master-prd/Master_PRD.md#26-risks-scope-84-wbs` | [Pending] |
| A17 | Risk: RPC rate limits and outages. Mitigation: bounded retries, finalized-block indexing. | `plan:02-master-prd/Master_PRD.md#26-risks-scope-84-wbs` | [Pending] |
| A18 | Risk: InfoSec lead time unknown. Year-end availability. Licence interpretation (Legal Disposition). Conflicts between documents (resolved by decisions). | `plan:02-master-prd/Master_PRD.md#26-risks-scope-84-wbs` | [Pending] |
| A19 | Milestone entry: M2 needs M1 accepted, Okta details, allocation template and wallet model, Legal review of German-law content, RPC provider and testnet funds. M3 needs M2 accepted incl. InfoSec findings triaged. M4 needs M3 review on 04-Jan-2027 and a frozen UAT build. | `plan:03-milestones/M2_Identity_Stakeholders_Allocation_and_Deployment.md#5-entry-criteria` | [Pending] |

## Success metrics (as written)

- Volume: deals end to end >=1; jurisdiction German law only; investors registered 5-10; trades settled >=5. (`plan:02-master-prd/Master_PRD.md#15-success-metrics-and-kpis-success-factors-doc-03-targets-confirmed-d-021`)
- Volume: failure scenarios 7 of 7; acceptance tests 14 of 14 (T1-T14). (`plan:02-master-prd/Master_PRD.md#15-success-metrics-and-kpis-success-factors-doc-03-targets-confirmed-d-021`)
- Explainability: obligation explainability, override evidence, audit linkage, end-to-end trace, audit chain integrity at 100% each. (`plan:02-master-prd/Master_PRD.md#15-success-metrics-and-kpis-success-factors-doc-03-targets-confirmed-d-021`)
- Explainability: evidence correctness and explanation clarity (panel rating) at least 90% agree. (`plan:02-master-prd/Master_PRD.md#15-success-metrics-and-kpis-success-factors-doc-03-targets-confirmed-d-021`)
- On-chain safety (zero tolerance): partial settlements, ineligible transfers, mints above cap, unapproved mints, off-policy signatures, duplicates, key exposures, unauthorised actions = 0 each. (`plan:02-master-prd/Master_PRD.md#15-success-metrics-and-kpis-success-factors-doc-03-targets-confirmed-d-021`)
- System: reconciliation completeness, allocation-validation detection (seeded malformed-file pack), deploy-gate correctness, failure handling at 100% each. (`plan:02-master-prd/Master_PRD.md#15-success-metrics-and-kpis-success-factors-doc-03-targets-confirmed-d-021`)
- System: open high findings = 0 (CodeQL; security report pack at M2, M3, M4). Nightly E2E stability >90% in the final two sprints. (`plan:02-master-prd/Master_PRD.md#15-success-metrics-and-kpis-success-factors-doc-03-targets-confirmed-d-021`)
- Performance: termsheet to deployed suite <30 min (user time); deployment confirmation on Amoy <2 min; settlement after investor acceptance <60 s. (`plan:02-master-prd/Master_PRD.md#15-success-metrics-and-kpis-success-factors-doc-03-targets-confirmed-d-021`)
- Financial: ROI is withdrawn and out of scope (D-034). (`plan:02-master-prd/Master_PRD.md#15-success-metrics-and-kpis-success-factors-doc-03-targets-confirmed-d-021`)
- UAT criterion: a business user completes the flow unaided from finalised termsheet to settlement. (`plan:02-master-prd/Master_PRD.md#13-business-goals-and-expected-outcomes`)
- Five QA claims: unaided user flow; every obligation explainable; transfer to unregistered wallet refused by the token; settlement atomic; every material event traceable. (`plan:06-quality/Testing_Strategy.md#1-objectives`)

## Conflicts, unknowns and dangling references

Product-wide for now. Intake-3 moves a line to the page of the feature that owns it.

- Q-1 [NEEDS CONFIRMATION] Name of the single POV user. plan:02-master-prd/Master_PRD.md#14-target-users-personas-and-stakeholders says: Deal User (also syndicate manager, issuer); plan:02-master-prd/Master_PRD.md#41-pov-position-confirmed says: Issuer (only user who writes rule content and overrides, D-023). Working value: Deal User, with Issuer as the same single POV user (Same document; section 1.4 lists Deal User as the only authenticated type and names issuer as an alias. Not a true cross-document conflict; confirm.).
  feature: product
  source: plan:02-master-prd/Master_PRD.md#14-target-users-personas-and-stakeholders
- Q-2 [NEEDS CONFIRMATION] Common Safekeeper card visibility. plan:02-master-prd/Master_PRD.md#d-032 says: Common Safekeeper (NGN only); plan:02-master-prd/Master_PRD.md#m2-f03--stakeholder-role-cards--derived-registrar says: BR-106: all seven cards show whatever the bond type; qualifiers do not hide a card. Working value: All seven cards always shown (Same document; BR-106 and the workbook count of seven are the later, specific rule. Confirm.).
  feature: product
  source: plan:02-master-prd/Master_PRD.md#d-032
- Q-4 [NEEDS CONFIRMATION] Same-nonce re-send of a stuck or dropped transaction. plan:02-master-prd/Master_PRD.md#75-integration-workflows-and-failure-handling says: Stuck or dropped transaction: operator re-sends with same nonce and more gas; plan:02-master-prd/Master_PRD.md#m3-f11-settlement-failure-handling-and-retry says: FR-457 Withdrawn (product owner): same-nonce re-send is not built; such a transaction shows as failed; plan:06-quality/Testing_Strategy.md#5-failure-scenario-pack-scope-54 says: Failure pack includes 'transaction dropped and replaced' with a retry path. Working value: Not built: stuck or dropped transaction shows as failed (FR-457 Withdrawn) (PRD feature text (rank 1, product-owner amendment) is the later, specific statement. PRD section 7.5 was not updated, and Testing_Strategy follows the older text. Needs confirmation.).
  feature: product
  source: plan:02-master-prd/Master_PRD.md#75-integration-workflows-and-failure-handling
- Q-5 [NEEDS CONFIRMATION] Non-overridable obligations (test T4). plan:06-quality/Testing_Strategy.md#4-uat-acceptance-tests-scope-52-mapping-per-wbs-v3-scripts--acceptance-criteria-scripts-only--d-030 says: T4 Non-overridable: attempt override is refused, reason shown, attempt audited; plan:02-master-prd/Master_PRD.md#102-decision-log-product-owner-answers-2026-12-09 says: D-023 and FR-408 Withdrawn: all obligations can be overridden; no obligation is refused as non-overridable (Scope T4 superseded). Working value: All obligations can be overridden (D-023) (fsd outranks supporting).
  feature: product
  source: plan:06-quality/Testing_Strategy.md#4-uat-acceptance-tests-scope-52-mapping-per-wbs-v3-scripts--acceptance-criteria-scripts-only--d-030
- Q-6 [NEEDS CONFIRMATION] Status of NFR-028 (quality targets) and NFR-027 (backup). plan:06-quality/NFR.md#non-functional-requirements-register says: NFR-028 Proposed; NFR-027 Confirmed / Proposed; plan:02-master-prd/Master_PRD.md#6-non-functional-requirements says: NFR-028, NFR-029 and NFR-027 Confirmed (D-021). Working value: Confirmed (D-021) (fsd outranks supporting. NFR.md legend says D-021 confirmed Proposed items, so the Proposed label is stale.).
  feature: product
  source: plan:06-quality/NFR.md#non-functional-requirements-register
- Q-7 [NEEDS CONFIRMATION] Highest decision number in the decision log. plan:01-discovery/Source_Inventory.md#5-source-priority-applied says: Product-owner answers listed as D-001..D-037; plan:02-master-prd/Master_PRD.md#102-decision-log-product-owner-answers-2026-12-09 says: D-001..D-042. Working value: D-001..D-042 (fsd outranks supporting; D-038..D-042 are later decisions).
  feature: product
  source: plan:01-discovery/Source_Inventory.md#5-source-priority-applied
- Q-8 [NEEDS CONFIRMATION] KMS key count wording. plan:06-quality/NFR.md#non-functional-requirements-register says: NFR-014: 'each key may call only its allowed contracts/functions'; NFR-006: KMS multi-region; plan:02-master-prd/Master_PRD.md#102-decision-log-product-owner-answers-2026-12-09 says: D-016: ONE KMS key in the POV; role separation by signing policy, not by separate keys. Working value: One KMS key; separation by signing policy per request (D-016) (fsd outranks supporting. NFR-014 wording still reads as several keys.).
  feature: product
  source: plan:06-quality/NFR.md#non-functional-requirements-register
- Q-9 [NEEDS CONFIRMATION] Security gate scanner set and severity wording. plan:02-master-prd/Master_PRD.md#15-success-metrics-and-kpis-success-factors-doc-03-targets-confirmed-d-021 says: Open high findings: CodeQL, security report pack from Wiz, Checkmarx, Dependabot, CodeQL; plan:06-quality/NFR.md#non-functional-requirements-register says: NFR-029: zero open high Slither/CodeQL findings; NFR-017: Slither with no unresolved high findings. Working value: Report pack from Wiz, Checkmarx, Dependabot and CodeQL at M2, M3, M4 (D-035); Slither covers contracts per NFR.md (Not a hard contradiction. Recorded as a difference in scope of the zero-high-findings metric. Needs confirmation.).
  feature: product
  source: plan:02-master-prd/Master_PRD.md#15-success-metrics-and-kpis-success-factors-doc-03-targets-confirmed-d-021
- Q-10 [NEEDS CONFIRMATION] M2 journey end point (M2-F11 title). plan:03-milestones/M2_Identity_Stakeholders_Allocation_and_Deployment.md#3-modules-and-features says: M2-F11 Cross-step journey integrity Deal Calendar to Allocation to Review; plan:02-master-prd/Master_PRD.md#34-user-journeys says: D-040: UJ-2 (M2) ends at Allocation (Step 5); Review (Step 7) is delivered in M3. Working value: Journey ends at Allocation (Step 5) (fsd outranks fsd-overview. The feature title in both documents still says Review.).
  feature: product
  source: plan:03-milestones/M2_Identity_Stakeholders_Allocation_and_Deployment.md#3-modules-and-features
- Q-11 [NEEDS CONFIRMATION] M2-F13, M2-F14, M2-F15, M2-F17 dependency on M3-F15. plan:02-master-prd/Master_PRD.md#92-material-conflicts-reconciled-confirmed-decisions-see-the-decision-log-in-102 says: M2-F13, M2-F15, M2-F17 list M3-F15 as prerequisite; M2-F14 itself does not need the worker; plan:02-master-prd/Master_PRD.md#m2-f14--erc-3643-suite-deployment-to-polygon-amoy-via-orchestrator--chain-adapter and Feature_Dependency_Matrix says: M2-F14, M2-F15, M2-F17 list M3-F15; M2-F13 does not (it lists M1-F13, M2-F09, M2-F12). Working value: Per-feature Depends on (M2-F14, M2-F15, M2-F17 depend on M3-F15; M2-F13 does not) (Rank 1 document, feature attribute table; the matrix is generated from it and agrees. Section 9.2 text disagrees for M2-F13 and M2-F14 and needs a human fix.).
  feature: product
  source: plan:02-master-prd/Master_PRD.md#92-material-conflicts-reconciled-confirmed-decisions-see-the-decision-log-in-102
- Q-12 [NEEDS CONFIRMATION] M3 requirement counts. plan:03-milestones/M3_Review_Mint_and_Atomic_Settlement.md, Requirement_Inventory, RTM says: 80 FR, 47 AC; plan:02-master-prd/Master_PRD.md section 5.1 (M3) says: 81 FR bullets (FR-440a extra in M3-F08), 49 AC bullets (includes 2 withdrawn AC in M3-F03). Working value: PRD section 5.1 counts, shown in requirement_breakdown (Rank 1. FR-440a is outside the numbered range and absent from the RTM. The 47 figure excludes the withdrawn M3-F03 AC.).
  feature: product
  source: plan:03-milestones/M3_Review_Mint_and_Atomic_Settlement.md, Requirement_Inventory, RTM
- Q-13 [NEEDS CONFIRMATION] M3-F15 FR/BR number range. plan:02-master-prd/Master_PRD.md#50-conventions-definition-of-done-and-priority-scheme says: M3 FR 400-599, BR 200-299; plan:02-master-prd/Master_PRD.md#m3-f15--worker-signing-policy--chaininstruction-processing says: FR-321..329 and BR-140..142 (former M2-F16 numbers). Working value: The M3-F15 section numbers (Rank 1 feature section; D-015 moved the feature but kept its IDs. Section 5.0 ranges are not updated.).
  feature: product
  source: plan:02-master-prd/Master_PRD.md#50-conventions-definition-of-done-and-priority-scheme
- Q-14 [NEEDS CONFIRMATION] M1 acceptance criteria count. plan:03-milestones/M1_Deal_Setup_and_Jurisdiction_Profile.md (Basis row) says: 44 workbook ACs, 120 scenarios; plan:03-milestones/M1_Deal_Setup_and_Jurisdiction_Profile.md (Counts line) and PRD 5.1 says: 61 PRD acceptance criteria (includes 13-14 derived-feature ACs). Working value: 61 for PRD-level counts; 44 is the workbook count only (Different bases, not a true conflict. Recorded so the page author does not mix them.).
  feature: product
  source: plan:03-milestones/M1_Deal_Setup_and_Jurisdiction_Profile.md (Basis row)
- Q-15 [NEEDS CONFIRMATION] Test scenario ID overlap. PRD 5.1 M1 intro says: M1 uses TS-013..TS-132; TS-001..TS-012 absent (D-002); PRD 5.1 M2 intro and Source_Inventory says: M2 workbook uses TS-001..TS-104. Working value: Both ranges kept, qualified by milestone (TS-013..TS-104 exists in both workbooks, so a bare TS-nnn is ambiguous. Needs a person to confirm.).
  feature: product
  source: PRD 5.1 M1 intro
- Q-16 [NEEDS HUMAN INPUT] Formal problem statement wanted? (TBD, deferred by owner D-037)
  feature: product
  source: plan:02-master-prd/Master_PRD.md#12-business-background-and-problem-statement
- Q-17 [NEEDS HUMAN INPUT] UAT tester dates 11-22 Jan 2027 are TBC
  feature: product
  source: plan:02-master-prd/Master_PRD.md#14-target-users-personas-and-stakeholders
- Q-18 [NEEDS HUMAN INPUT] Stakeholder role reason text per card: wording set during the build, not asserted
  feature: product
  source: plan:02-master-prd/Master_PRD.md#m2-f03--stakeholder-role-cards--derived-registrar
- Q-19 [NEEDS HUMAN INPUT] Availability SLA is not stated. Deferred by owner, discuss after M2 completion. (D-037)
  feature: product
  source: plan:02-master-prd/Master_PRD.md#103-remaining-open-items
- Q-20 [NEEDS HUMAN INPUT] Accessibility standard (NFR-026) is not stated. Deferred by owner. (D-037)
  feature: product
  source: plan:02-master-prd/Master_PRD.md#6-non-functional-requirements
- Q-21 [NEEDS HUMAN INPUT] Supported browsers are not stated. Deferred by owner. (D-037)
  feature: product
  source: plan:02-master-prd/Master_PRD.md#103-remaining-open-items
- Q-22 [NEEDS HUMAN INPUT] Data-retention periods beyond the 90-day audit anchor are TBD. Deferred by owner. (D-037)
  feature: product
  source: plan:02-master-prd/Master_PRD.md#71-core-business-entities
- Q-23 [NEEDS HUMAN INPUT] Formal problem statement is not written. TBD if wanted. Deferred by owner. (D-037)
  feature: product
  source: plan:02-master-prd/Master_PRD.md#12-business-background-and-problem-statement
- Q-24 [NEEDS HUMAN INPUT] UAT tester dates 11-22 Jan 2027 are marked TBC.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#14-target-users-personas-and-stakeholders
- Q-25 [NEEDS HUMAN INPUT] Splunk forwarding method is TBC.
  feature: product
  source: plan:06-quality/NFR.md#non-functional-requirements-register
- Q-26 [NEEDS HUMAN INPUT] RPC provider and testnet funding route are open.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#73-external-integrations
- Q-27 [NEEDS HUMAN INPUT] Demo sign-in credential values and error texts are set during build. (D-002)
  feature: product
  source: plan:02-master-prd/Master_PRD.md#102-decision-log-product-owner-answers-2026-12-09
- Q-28 [NEEDS HUMAN INPUT] Okta session lifetime, 'Keep me signed in' duration, and tenant/clientID/redirect are not specified in the workbook. (D-014)
  feature: product
  source: plan:02-master-prd/Master_PRD.md#m2-f01-okta-sign-in-redirect-and-sso-session-establishment
- Q-29 [NEEDS HUMAN INPUT] Session audit record fields, obligation extract rejection wording, and capability-mapping error message are set during build.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#m1-f11-sign-in-with-demo-credentials-and-session-audit
- Q-30 [NEEDS HUMAN INPUT] API contracts are not defined in the sources and are not invented.
  feature: product
  source: plan:02-master-prd/Master_PRD.md#74-api-requirements
- Q-31 [NEEDS HUMAN INPUT] EIP-55 checksum for EVM wallets is not specified in M2. (D-025)
  feature: product
  source: plan:02-master-prd/Master_PRD.md#72-data-validation
- Q-32 [NEEDS HUMAN INPUT] Multi-AZ and RDS PITR for UAT proposed, subject to cost.
  feature: product
  source: plan:06-quality/NFR.md#non-functional-requirements-register
- Q-33 [NEEDS HUMAN INPUT] No test scenarios exist for M1 sign-in, M2-F12..F15, M2-F17, M3-F15 and most M3 features. Test design is a later phase.
  feature: product
  source: plan:06-quality/Testing_Strategy.md#3-baselined-acceptance-assets
- Q-34 [NEEDS HUMAN INPUT] Synthetic deal with 5-10 investors and wallets is to be supplied by S&P. Until then fixtures are built from the allocation template.
  feature: product
  source: plan:06-quality/Testing_Strategy.md#6-test-data-and-environments
- Q-35 [NEEDS CONFIRMATION] Dangling reference: M2-F16 (worker signing policy). Moved to M3-F15 by D-015; M2 numbering skips F16
  feature: product
  source: plan:02-master-prd/Master_PRD.md#8-milestone-overview
- Q-36 [NEEDS CONFIRMATION] Dangling reference: Source documents cited by ID but not in planning_root: Scope Report (D-nn, S-nn, T1-T14), SCO Architecture (SCO-FR-0..19), Success Factors, Environment Readiness, 05_Acceptance-Criteria, Legal Disposition, Discussions log, WBS v3, UI deck, finalized M1/M2 workbooks
  feature: product
  source: plan:01-discovery/Source_Inventory.md#2-project-reference-documents-9-found-11-expected
- Q-37 [NEEDS CONFIRMATION] Dangling reference: Referenced but not supplied: detailed delivery plan; Technical Specification sections 3.2 and 3.3.1-3.3.3 and 7; agreed role matrix (DC-04); UAT scripts T1-T14
  feature: product
  source: plan:01-discovery/Source_Inventory.md#4-access-limitations
- Q-38 [NEEDS CONFIRMATION] Dangling reference: FR-440 appears twice in M3 (EURD labelling and one more FR-440 line); the queue requirement is numbered FR-440a
  feature: product
  source: plan:02-master-prd/Master_PRD.md#m3-f08-mock-cash-funding-and-gas-top-up
- Q-39 [NEEDS CONFIRMATION] Dangling reference: M2-F16
  feature: product
  source: plan:02-master-prd/Master_PRD.md#m2--identity-stakeholders-transfer-controls-allocation--deployment (modules list), section 8 and D-015; no M2-F16 section exists. It moved to M3-F15. No other planning file names it.
- Q-40 [NEEDS CONFIRMATION] One-sided dependency M3-F12 -> M1-F11: Matrix section 5 and PRD 9.1 call M3-F12 an enhancement of M1-F11. M3-F12 Depends on lists only M3-F15, and M1-F11 Required-by omits M3-F12.
  feature: product
  source: plan:05-traceability/Feature_Dependency_Matrix.md
- Q-41 [NEEDS CONFIRMATION] One-sided dependency M2-F02 -> M1-F11: Marked Enhancement of M1-F11, but Depends on lists only M2-F01 (indirect through M2-F01).
  feature: product
  source: plan:05-traceability/Feature_Dependency_Matrix.md
- Q-42 [NEEDS CONFIRMATION] One-sided dependency M1-F12 -> every workflow step: PRD 9.1 says M1-F12 is reused by every step. Matrix lists only M3-F01 (and M1-F12 depends_on) as users. No M2 step feature lists M1-F12.
  feature: product
  source: plan:05-traceability/Feature_Dependency_Matrix.md
