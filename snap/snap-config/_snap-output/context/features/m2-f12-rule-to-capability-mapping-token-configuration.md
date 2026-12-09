---
type: Feature
title: "Rule-to-capability mapping & token configuration assembly"
slug: m2-f12-rule-to-capability-mapping-token-configuration
status: proposed
source_commit: none
timestamp: 2026-12-09
owner: needs-confirmation
ref: M2-F12
release: M2
origin: snapct-intake
---

# Rule-to-capability mapping & token configuration assembly

## 1. Purpose and scope

The feature turns jurisdiction obligations and Transfer Controls values into one token configuration. The configuration uses only a closed set of five capabilities. It serves the Deal User, who sees none of it in M2.

**In scope**
- Mapping obligations to the five capabilities: Whitelist transfer, Registrar approval, Mint authority, Transfer lock, Freeze wallet (M2-F12-SF01).
- Assembling one token configuration (capability manifest) per deal (M2-F12-SF02).
- Assembling the contract package: capability manifest, ABI and deploy script (M2-F12-SF02).
- Back-end contract generation from pre-reviewed obligation-selected modules (M2-F12-SF03).

**Out of scope**
- Any free-form contract setting.
- Generated Solidity beyond pre-reviewed modules.
- The Code Preview screen (M3).
- Obligation-content authoring. Only the Issuer writes it (D-023).
- Static analysis (Slither). It is not run in M2 and is taken in M3.
- Deployment of the package (M2-F14).

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| [Deal User](../prd/personas/deal-user.md) | Has no screen in M2. Their saved obligations and Transfer Controls are the inputs. |
| [Worker role](../prd/personas/worker-role.md) | Not named in the feature section. Listed only because the contract module runs on the api role. |
| [API role](../prd/personas/api-role.md) | Runs the `contract` module that assembles the manifest and package. |

## 3. Feature journeys

#### UJ-7: Assemble the token configuration and contract package
scope: feature
feature: m2-f12-rule-to-capability-mapping-token-configuration

**Actor:** Deal User · **Goal:** The deal gets a capability manifest and a contract package without any user action.

1. The Deal User completes the Transfer Controls step and resolves the mandatory obligations.
2. The system maps the obligations and Transfer Controls values to the five capabilities.
3. The system assembles one capability manifest for the deal, with a timestamp.
4. The system assembles the contract package: capability manifest, ABI and deploy script.
5. The system deploys nothing. The user sees nothing.

**Alternate paths**
- At step 1: an input changes later → the system replaces the manifest with a new current one.
- At step 2: an obligation has no capability mapping → it adds nothing and is listed as unmapped.

**Error paths**
- At step 2: a value outside the five capabilities appears → the mapping rejects it.
- At step 3: mandatory obligations are not resolved → no package is assembled.

```mermaid
flowchart LR
  A[Transfer Controls Complete and mandatory obligations resolved] --> B[Map to five capabilities] --> C[Capability manifest] --> D[Contract package, not deployed]
```

## 4. Functional requirements

#### FR-458: Map obligations to the five capabilities
The system maps obligations and Transfer Controls values only to the five capabilities. Realizes UJ-7. Covers M2-F12-SF01, FR-299.

**Consequences (testable):**
- The Whitelist Only obligation maps to Whitelist transfer.
- The Register Type obligation maps to Registrar approval.
- Mint authority is always included.
- Freeze wallet is included only when the Freeze Wallet Capability switch is On.
- Transfer lock is not included, because Lock-up Days is fixed at 0.
- Wallet Registration Required and Forced Transfer Capability stay configuration only, outside the five.
- The mapping is fixed in the spec. It is not built from a rule pack.

Rules: BR-173, BR-175, BR-176

#### FR-459: Reject any setting outside the five capabilities
No obligation, rule or Transfer Controls value can add a contract setting outside the five capabilities. Realizes UJ-7. Covers M2-F12-SF01, FR-300.

**Consequences (testable):**
- A mapping input that would add a sixth capability is rejected.
- No free-form contract setting appears in the manifest.

Rules: BR-173, BR-174, VAL-1

#### FR-460: Assemble the capability manifest per deal
The system assembles one capability manifest per deal from the mapped capabilities and the saved Transfer Controls configuration. It does this when the Transfer Controls step is Complete and mandatory obligations are resolved. Realizes UJ-7. Covers M2-F12-SF02, FR-301, M2-F12-AC01.

**Consequences (testable):**
- Every obligation in the manifest maps to one of the five capabilities.
- The manifest is replaced when an input changes.
- One current manifest is kept per deal, with a timestamp.
- No user action triggers the assembly and the user sees nothing.

Rules: BR-173, BR-174, BR-175

#### FR-461: Assemble the contract package without deploying it
The system assembles the contract package once mandatory obligations are resolved. The package holds the capability manifest, the ABI and the deploy script. Realizes UJ-7. Covers M2-F12-SF02, FR-302, M2-F12-AC02.

**Consequences (testable):**
- The package has exactly three parts: capability manifest, ABI, deploy script.
- Nothing is deployed when the package is assembled.
- The mapping in the package is the one fixed in the spec, not one built from a rule pack.

Rules: BR-176

#### FR-462: Generate contracts only from pre-reviewed modules
Contract generation uses only pre-reviewed obligation-selected modules. Realizes UJ-7. Covers M2-F12-SF03, FR-303, M2-F12-AC01.

**Consequences (testable):**
- No Solidity beyond the pre-reviewed modules is generated.
- Static analysis (Slither) is not run in M2.
- Hardhat tests cover any contract change.

Rules: BR-174

#### FR-463: Keep contract generation back-end only
Contract generation has no user interface in M2. Users see it through the Smart Contract Code Preview screen in M3. Realizes UJ-7. Covers M2-F12-SF03, FR-304.

**Consequences (testable):**
- No M2 screen shows the manifest, ABI or deploy script.

Rules: none

**Out of Scope:** The Code Preview screen.

## 5. Business rules this feature owns

- BR-173 The capability set is closed at five: Whitelist transfer, Registrar approval, Mint authority, Transfer lock, Freeze wallet. Extending it requires a change request. (planner BR-129)
  feature: m2-f12-rule-to-capability-mapping-token-configuration
  source: plan:02-master-prd/Master_PRD.md#BR-129
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-174 There are no free-form contract settings and no generated Solidity beyond pre-reviewed modules (Scope D-07). (planner BR-130)
  feature: m2-f12-rule-to-capability-mapping-token-configuration
  source: plan:02-master-prd/Master_PRD.md#BR-130
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-175 Freeze, forced transfer and lock-up set on the Transfer Controls screen are stored as configuration. There is no on-chain enforcement (D-026, D-028). (planner BR-131; see product rule BR-165)
  feature: m2-f12-rule-to-capability-mapping-token-configuration
  source: plan:02-master-prd/Master_PRD.md#BR-131
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-176 The mapping from obligations and Transfer Controls switches to capabilities is fixed in the spec. It is not built from a rule pack, because M1-F13 has a static extract and no rule pack (D-023, D-026).
  feature: m2-f12-rule-to-capability-mapping-token-configuration
  source: plan:02-master-prd/Master_PRD.md#M2-F12-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-1 The mapping rejects any value outside the five capabilities. The message is not specified in the sources and is set during build (D-023).
  feature: m2-f12-rule-to-capability-mapping-token-configuration
  source: plan:02-master-prd/Master_PRD.md#M2-F12-SF01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-1 When the Freeze Wallet Capability switch is On → Freeze wallet is in the manifest.
  feature: m2-f12-rule-to-capability-mapping-token-configuration
  source: plan:02-master-prd/Master_PRD.md#FR-299
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-2 When the Freeze Wallet Capability switch is Off → Freeze wallet is not in the manifest.
  feature: m2-f12-rule-to-capability-mapping-token-configuration
  source: plan:02-master-prd/Master_PRD.md#FR-299
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-3 When an input changes after assembly → the manifest is replaced, and one current manifest with a timestamp remains for the deal.
  feature: m2-f12-rule-to-capability-mapping-token-configuration
  source: plan:02-master-prd/Master_PRD.md#FR-301
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-4 When mandatory obligations are not resolved → the manifest and contract package are not assembled.
  feature: m2-f12-rule-to-capability-mapping-token-configuration
  source: plan:02-master-prd/Master_PRD.md#FR-302
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 9. Exceptions and error handling

- SC-5 When an obligation has no capability mapping → it adds nothing, is listed as unmapped, and stays open until resolved by override with commentary in M3 (D-023).
  feature: m2-f12-rule-to-capability-mapping-token-configuration
  source: plan:02-master-prd/Master_PRD.md#M2-F12-error-handling
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-6 When a mapping input falls outside the five capabilities → the mapping rejects it and the manifest gains no setting.
  feature: m2-f12-rule-to-capability-mapping-token-configuration
  source: plan:02-master-prd/Master_PRD.md#M2-F12-validations
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F13 (obligations derivation) and M2-F07 (Transfer controls and step completion).
- The feature is owned by the `contract` module (api role), module M2-MOD-06. No API contract is defined in the sources.
- Security: deny-by-default, and the acting user is recorded (BR-151). The S-14 evidence is the manual audit of contract code in M3.
- Definition of Done is the global one (BR-161), without a Slither report.
- M2-F13 (deploy gate), M3-F02 and M3-F05 depend on this feature.

**Open questions**
- Related open question: Q-11 (defined in prd/assumptions-log.md).
- Related open question: Q-33 (defined in prd/assumptions-log.md).
- Q-44 [NEEDS HUMAN INPUT] What message does the mapping show when it rejects a value outside the five capabilities? The sources say it is set during build.
  feature: m2-f12-rule-to-capability-mapping-token-configuration
  source: plan:02-master-prd/Master_PRD.md#M2-F12-validations

**Decisions**
- Resolved Q-43: Slither is not run in M2 or in CI; static analysis is taken in M3 (product owner, via spec-m2-f12-rule-to-capability-mapping-and-token-configuration).
  feature: m2-f12-rule-to-capability-mapping-token-configuration
