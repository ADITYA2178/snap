---
type: Feature
title: "PoV sign-off, evidence pack & handover"
slug: m4-f06-pov-sign-off-evidence-pack-handover
status: proposed
source_commit: none
timestamp: 2026-12-09
ref: M4-F06
release: M4
origin: snapct-intake
owner: needs-confirmation
---

# PoV sign-off, evidence pack & handover

## 1. Purpose and scope

Formally closes the PoV with an auditable evidence pack and a clean handover. It serves the S&P sponsor, who approves the PoV, and the NTT DATA delivery lead, who hands the platform over.

**In scope**
- Evidence pack: recorded demonstration, tx hashes, test results, audit anchor evidence (M4-F06-SF01).
- Handover documents and runbooks (M4-F06-SF02).
- Closing demo, UAT exit, PoV sign-off and approval of external wording (M4-F06-SF03).

**Out of scope**
- ROI measurement. FR-618 is withdrawn (D-034).
- A new chain adapter. "Switch chain adapter" only points the platform at another RPC provider or chain configuration.
- SBOM and licence scan results are produced by M4-F07. The pack holds them by reference.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | Runs the closing demonstration on UAT. The POV has one authenticated user and no roles (BR-150). |
| S&P sponsor (sign-off party) | Reviews the evidence pack, approves external wording, signs the sign-off block. |
| NTT DATA delivery lead (sign-off party) | Delivers the pack, runbooks and handover documents, signs the sign-off block. |

## 3. Feature journeys

#### UJ-36: Close the PoV
scope: feature
feature: m4-f06-pov-sign-off-evidence-pack-handover

**Actor:** Deal User · **Goal:** Close the PoV with a signed sign-off and a complete evidence pack.

1. The delivery team confirms UAT exit: T1-T14 pass, no critical or high defects, InfoSec re-check closed.
2. The Deal User runs the closing demonstration on UAT. The demonstration is screen-recorded.
3. The delivery team assembles the evidence pack, runbooks and handover documents.
4. S&P approves the external wording.
5. The S&P sponsor and the NTT DATA delivery lead execute the sign-off block. The signed document is kept in the evidence pack.

**Alternate paths**
- At step 3: SBOM and licence scan results are added to the pack by reference to M4-F07.

**Error paths**
- At step 1: a critical or high defect is open, or the InfoSec re-check is not closed → UAT exit is not reached and the PoV is not signed off (M4-F06-AC01).
- At step 4: external wording is not approved by S&P → the wording is not released.

```mermaid
flowchart LR
  A[UAT exit] --> B[Closing demo] --> C[Evidence pack, runbooks, handover] --> D[Wording approved] --> E[Sign-off block signed]
```

## 4. Functional requirements

#### FR-565: Assemble the evidence pack
The delivery team can assemble an evidence pack for the S&P sponsor to review. Realizes UJ-36. Planner ref: FR-615 (M4-F06-SF01).

**Consequences (testable):**
- The pack holds the screen recording of the closing demonstration on UAT.
- The pack holds the tx hashes and the test results.
- The pack holds the audit anchor evidence: the S3 anchor hashes per step, the passing verify result and the audit export of the demo deal.
- The pack refers to the SBOM and licence scan results of M4-F07 and does not copy them.

Rules: VAL-48, BR-144

#### FR-566: Deliver handover documents
The delivery team can deliver the handover documents. Realizes UJ-36. Planner ref: M4-F06-SF02, M4-F06-AC01.

**Consequences (testable):**
- The handover set has the as-built architecture, the deployment and operations guide, the security pack reference and the known limitations.
- The handover set has the list of decisions that differ from the original requirements.

Rules: VAL-50

#### FR-567: Deliver runbooks
The delivery team can deliver the runbooks to operate the platform. Realizes UJ-36. Planner ref: FR-616 (M4-F06-SF02).

**Consequences (testable):**
- Seven runbooks exist: reset environment, redeploy suite, recover stuck transaction, rotate secret or KMS key, restart worker, re-drive instructions, switch chain adapter.
- "Recover stuck transaction" describes the failed-and-retry behaviour as built, with no same-nonce re-send.
- "Switch chain adapter" describes pointing the platform at a different RPC provider or chain configuration.

Rules: VAL-49

**Out of Scope:** Writing a new chain adapter.

#### FR-568: Run the closing demo and sign off the PoV
The Deal User can run the closing demonstration on UAT. The S&P sponsor and the NTT DATA delivery lead can then sign off the PoV. Realizes UJ-36. Planner ref: M4-F06-SF03, M4-F06-AC01.

**Consequences (testable):**
- At UAT exit, T1-T14 pass with no critical or high defects.
- At UAT exit, the InfoSec re-check is closed.
- The evidence pack, runbooks and handover documents are delivered.
- The sign-off block is executed by both parties and kept in the evidence pack as a signed document.

Rules: BR-255, BR-257, BR-153

#### FR-569: Approve external wording
S&P can approve external wording before release. Realizes UJ-36. Planner ref: FR-617 (M4-F06-SF03).

**Consequences (testable):**
- No external wording is released before S&P approves it.
- Approved wording matches what was built.

Rules: BR-256, BR-145

## 5. Business rules this feature owns

- BR-255 The sign-off block is executed by both parties, the S&P sponsor and the NTT DATA delivery lead, as a signed document kept in the evidence pack.
  feature: m4-f06-pov-sign-off-evidence-pack-handover
  source: plan:02-master-prd/Master_PRD.md#M4-F06
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-256 External wording is approved by S&P before release.
  feature: m4-f06-pov-sign-off-evidence-pack-handover
  source: plan:02-master-prd/Master_PRD.md#FR-617
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-257 The PoV is signed off only when T1-T14 pass with no critical or high defects, the InfoSec re-check is closed, and the evidence pack, runbooks and handover documents are delivered.
  feature: m4-f06-pov-sign-off-evidence-pack-handover
  source: plan:02-master-prd/Master_PRD.md#M4-F06-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-48 The evidence pack contains the recorded demonstration, tx hashes, test results and audit anchor evidence (S3 anchor hashes per step, passing verify result, audit export of the demo deal).
  feature: m4-f06-pov-sign-off-evidence-pack-handover
  source: plan:02-master-prd/Master_PRD.md#FR-615
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-49 The runbook set covers the seven named runbooks: reset environment, redeploy suite, recover stuck transaction, rotate secret/KMS key, restart worker, re-drive instructions, switch chain adapter.
  feature: m4-f06-pov-sign-off-evidence-pack-handover
  source: plan:02-master-prd/Master_PRD.md#FR-616
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-50 The handover set contains the as-built architecture, deployment and operations guide, security pack reference, known limitations and the list of decisions that differ from the original requirements.
  feature: m4-f06-pov-sign-off-evidence-pack-handover
  source: plan:02-master-prd/Master_PRD.md#M4-F06
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-131 When UAT exit is reviewed → T1-T14 pass with no critical or high defects, the InfoSec re-check is closed, and the evidence pack, runbooks and handover documents are delivered.
  feature: m4-f06-pov-sign-off-evidence-pack-handover
  source: plan:02-master-prd/Master_PRD.md#M4-F06-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-132 When an operator follows the "recover stuck transaction" runbook → it describes the failed-and-retry behaviour as built, with no same-nonce re-send.
  feature: m4-f06-pov-sign-off-evidence-pack-handover
  source: plan:02-master-prd/Master_PRD.md#FR-616
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 9. Exceptions and error handling

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M4-F03 (UAT Wave 2), M4-F05 (InfoSec re-check) and M4-F07 (licence compliance gate).
- Module: M4-MOD-01 UAT & Acceptance. Priority: Must. Status in the PRD: Derived, from non-workbook sources.
- The security pack reference points to the milestone security report. BR-169 requires that pack at M4.

**Open questions**

None recorded.

**Decisions**
None recorded. (Planner decision log D-034: ROI is out of scope, FR-618 withdrawn.)
