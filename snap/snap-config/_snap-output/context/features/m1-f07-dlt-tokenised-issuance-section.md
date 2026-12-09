---
type: Feature
title: "DLT / tokenised-issuance section"
slug: m1-f07-dlt-tokenised-issuance-section
status: proposed
source_commit: none
timestamp: 2026-12-09
owner: needs-confirmation
ref: M1-F07
release: M1
origin: snapct-intake
---

# DLT / tokenised-issuance section

## 1. Purpose and scope

The Termsheet workspace records the DLT information block that describes the tokenised issuance. Every field in the block is fixed to the pilot setup. The Deal User cannot select an unsupported network (M1-F07-US01).

**In scope**
- Blockchain / Platform, shown read-only with tag 'EVM' (M1-F07-SF01).
- Network, fixed to 'TestNet (Amoy)' (M1-F07-SF02).
- Platform operator name, fixed by the system (M1-F07-SF03).
- Read-only descriptors: issuance descriptor, Smart Contract Type, Token Type (M1-F07-SF04).
- Server-side validation of Network and Platform operator name.

**Out of scope**
- Mainnet networks.
- Post-deployment fields (contract address, DTI). They are read-only in M1 and belong to M1-F12.

## 2. Who uses it

| Persona | What they can do here |
|---|---|
| Deal User | View the DLT block. No field in it can be edited. |
| the system | Sets the Platform operator name. Validates Network and Platform operator name on the server. |

## 3. Feature journeys

#### UJ-13: View the fixed DLT block
scope: feature
feature: m1-f07-dlt-tokenised-issuance-section

**Actor:** Deal User · **Goal:** See the DLT attributes of the tokenised issuance, already set to the pilot setup.

1. The Deal User opens the DLT / Tokenised Issuance section of the Termsheet.
2. The system shows Blockchain / Platform as read-only with tag 'EVM'.
3. The system shows Network as 'TestNet (Amoy)', disabled, with no error.
4. The system shows Platform operator name disabled with a fixed value.
5. The system shows 'Issuance and Settlement', 'ERC-3643' and 'Security' as read-only.

**Alternate paths**
- At step 3: the Deal User tries to change Network → the field is disabled and nothing changes.

**Error paths**
- At step 3: a request reaches the server with another network value → the server rejects it (VAL-10).
- At step 4: a request reaches the server with a blank Platform operator name while Network is 'TestNet (Amoy)' → the server rejects it (VAL-11).

```mermaid
flowchart LR
  A[Open DLT section] --> B[Read-only fields shown] --> C[Network TestNet Amoy, no error]
  A --> D[Invalid request to server] --> E[Server rejects]
```

## 4. Functional requirements

#### FR-476: Show Blockchain / Platform as EVM
The Deal User can see Blockchain / Platform as a read-only value with tag 'EVM'. Realizes UJ-13. Planner ref: FR-036, M1-F07-SF01.

**Consequences (testable):**
- Blockchain / Platform is displayed read-only with tag 'EVM' (M1-F07-AC01).
- The Deal User cannot edit the field.

Rules: BR-195

#### FR-477: Fix Network to TestNet (Amoy)
The Deal User can see Network fixed to 'TestNet (Amoy)', disabled and non-editable. The server rejects any other network value. Realizes UJ-13. Planner ref: FR-037, M1-F07-SF02.

**Consequences (testable):**
- Network shows 'TestNet (Amoy)', is disabled and cannot be edited (M1-F07-AC01).
- The asterisk stays on the label. The field is always satisfied.
- No error is shown against Network.
- Network adds nothing to Blocking errors.
- The server rejects any network value other than 'TestNet (Amoy)'.

Rules: BR-193, BR-194, BR-195, BR-196, BR-197, VAL-10

#### FR-478: Fix Platform operator name
The Deal User can see Platform operator name disabled, with a fixed non-empty value set by the system. Realizes UJ-13. Planner ref: FR-038, M1-F07-SF03.

**Consequences (testable):**
- Platform operator name is disabled and cannot be changed (M1-F07-AC02).
- Its value is non-empty and set by the system.
- When Network is 'TestNet (Amoy)' and a blank name reaches the server, the server rejects it with 'Platform operator name is mandatory for DLT issuances'.

Rules: BR-195, VAL-11

#### FR-479: Show read-only issuance descriptors
The Deal User can see the issuance descriptor, Smart Contract Type and Token Type as read-only values. Realizes UJ-13. Planner ref: FR-039, M1-F07-SF04.

**Consequences (testable):**
- The issuance descriptor shows 'Issuance and Settlement' and is read-only (M1-F07-AC02).
- Smart Contract Type shows 'ERC-3643' and is read-only.
- Token Type shows 'Security' and is read-only.

Rules: BR-195

## 5. Business rules this feature owns

- BR-193 The pilot network is TestNet (Amoy). Chain selection is configuration, not user input. (planner BR-025)
  feature: m1-f07-dlt-tokenised-issuance-section
  source: plan:02-master-prd/Master_PRD.md#M1-F07-BR-025
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-194 Network names 'Polygon' and 'Amoy Testnet' on deployment screens (CR-10, CR-12) are treated as reflected where the workbook shows them. M1 keeps 'TestNet (Amoy)' (D-033). (planner BR-026)
  feature: m1-f07-dlt-tokenised-issuance-section
  source: plan:02-master-prd/Master_PRD.md#M1-F07-BR-026
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-195 Every field in the DLT block is fixed. The block takes no user input. The fields are blockchainPlatform, network, platformOperatorName, smartContractType and tokenType, plus the issuance descriptor.
  feature: m1-f07-dlt-tokenised-issuance-section
  source: plan:02-master-prd/Master_PRD.md#M1-F07-SF04
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-196 Network is always satisfied. It shows no error and adds nothing to Blocking errors.
  feature: m1-f07-dlt-tokenised-issuance-section
  source: plan:02-master-prd/Master_PRD.md#FR-037
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- BR-197 Only testnet is supported in M1. Mainnet networks are out of scope. Enforcement is in M2 (S-02 intent).
  feature: m1-f07-dlt-tokenised-issuance-section
  source: plan:02-master-prd/Master_PRD.md#m1-f07-dlt--tokenised-issuance-section
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 6. Critical validations

- VAL-10 The server rejects any Network value other than 'TestNet (Amoy)'.
  feature: m1-f07-dlt-tokenised-issuance-section
  source: plan:02-master-prd/Master_PRD.md#FR-037
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- VAL-11 When Network is 'TestNet (Amoy)', the server rejects a blank Platform operator name with 'Platform operator name is mandatory for DLT issuances'. The check runs on the server only.
  feature: m1-f07-dlt-tokenised-issuance-section
  source: plan:02-master-prd/Master_PRD.md#FR-038
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 7. Critical scenarios

- SC-27 When the Deal User views the DLT / Tokenised Issuance section → Blockchain / Platform shows 'EVM' read-only, Network shows 'TestNet (Amoy)' disabled with no error, and the descriptors show 'Issuance and Settlement', 'ERC-3643' and 'Security' read-only.
  feature: m1-f07-dlt-tokenised-issuance-section
  source: plan:02-master-prd/Master_PRD.md#M1-F07-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-28 When the Blocking errors count is computed for the Termsheet → the Network field contributes nothing to it.
  feature: m1-f07-dlt-tokenised-issuance-section
  source: plan:02-master-prd/Master_PRD.md#M1-F07-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 8. States and transitions

None recorded.

## 9. Exceptions and error handling

- SC-29 When a request carries a Network value other than 'TestNet (Amoy)' → the server rejects it.
  feature: m1-f07-dlt-tokenised-issuance-section
  source: plan:02-master-prd/Master_PRD.md#M1-F07-AC01
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-30 When a blank Platform operator name reaches the server and Network is 'TestNet (Amoy)' → the server rejects it with 'Platform operator name is mandatory for DLT issuances'.
  feature: m1-f07-dlt-tokenised-issuance-section
  source: plan:02-master-prd/Master_PRD.md#M1-F07-AC02
  verified: planned by snapct-intake
  confirmed: needs-confirmation
- SC-31 When the Deal User tries to change a non-editable DLT field → the change is not applied and the field keeps its fixed value.
  feature: m1-f07-dlt-tokenised-issuance-section
  source: plan:02-master-prd/Master_PRD.md#error-handling--edge-cases
  verified: planned by snapct-intake
  confirmed: needs-confirmation

## 10. Notifications and integrations

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Assumptions, dependencies, open questions, decisions

**Assumptions and dependencies**
- Depends on M1-F03 (Termsheet workspace, auto-generated values and step gating).
- M2-F14 (ERC-3643 suite deployment to Polygon Amoy) depends on this feature.
- Contract address and DTI are read-only here and are handled in M1-F12.
- The initial-value conflict for Network between AC and TS-101 is resolved as a fixed value (amended by product owner, spec-m1-f07).
- Persona: one authenticated Deal User, no roles (BR-150). Rules from the product: BR-150, BR-152, BR-160.

**Open questions**
- Q-54 [NEEDS HUMAN INPUT] What message or response does the server return when it rejects a Network value other than 'TestNet (Amoy)'? The section gives a message only for the Platform operator name.
  feature: m1-f07-dlt-tokenised-issuance-section
  source: plan:02-master-prd/Master_PRD.md#M1-F07-AC01

**Decisions**
- Resolved Q-52: The fixed Platform operator name is system configuration and non-empty; its literal value is not specified and tests assert non-empty only (product owner, via spec-m1-f07-dlt-tokenised-issuance-section).
  feature: m1-f07-dlt-tokenised-issuance-section
- Resolved Q-53: Network is fixed to TestNet (Amoy), disabled, always satisfied and adds nothing to Blocking errors, as in the Master PRD (product owner, via spec-m1-f07-dlt-tokenised-issuance-section).
  feature: m1-f07-dlt-tokenised-issuance-section

## Retired

None.
