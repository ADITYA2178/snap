# M2-F12 Rule-to-capability mapping and token configuration assembly — Functional Story Breakdown

Source of truth: SPEC.md, .memlog.md, Master_PRD.md M2-F12 (as overridden by the product owner in .memlog.md).

Epic: [FIBB-99202](https://teamipreo.atlassian.net/jira/browse/FIBB-99202)
Companion detail to `stories.yaml`: each entry below maps 1-1 by `id` to the
matching entry in `stories.yaml`, same order. This file carries the
functional shape of each story; `stories.yaml` carries the dispatch fields
(`spec_checkpoint`, `done_checkpoint`, `invoke_dev_with`).

This feature has no screen. Every scenario is checked at the API and server level.

## Cross-cutting rules

- **CC-1** The work runs on the server, in the contract module of the api role. Every endpoint is deny-by-default, so an unauthorized call returns nothing and changes nothing, and the acting user is recorded. There is one Deal User and no roles. (SPEC constraint; PRD BR-100, D-003.)
- **CC-2** The capability set is closed at five: Whitelist transfer, Registrar approval, Mint authority, Transfer lock and Freeze wallet. Extending it needs a change request. There is no free-form contract setting and no generated Solidity beyond pre-reviewed modules. (SPEC constraint; PRD BR-129, BR-130, D-07.)
- **CC-3** The fixed mapping: the Whitelist Only obligation maps to Whitelist transfer; the Register Type obligation maps to Registrar approval; Mint authority is always included; Freeze wallet is included only when the Freeze Wallet Capability switch is On; Transfer lock is not included because Lock-up Days is fixed at 0; Wallet Registration Required and Forced Transfer Capability stay configuration only, outside the five. (SPEC CAP-1; user answers.)
- **CC-4** Freeze, forced transfer, lock-up and wallet registration are stored as configuration only, with no on-chain enforcement. (SPEC constraint; PRD BR-131, D-026, D-028.)
- **CC-5** Slither and other static analysis are not part of this feature and are taken in M3. The message shown for a value outside the five capabilities is not asserted. (SPEC constraint; user answers.)
- **CC-6** Where this spec and the PRD differ, the product owner's decisions in the SPEC take precedence: the mapping is fixed here and not built from a rule pack, an unmapped obligation stays open until resolved by override in M3, and the mock cash token and test wallets belong to the settlement specs. (SPEC constraint.)
- **CC-7** Test data is synthetic only. (PRD S-01.)

## Story 1: Fixed mapping of obligations and Transfer Controls values to the five capabilities

**User Story**

As a Deal User, I want obligations and Transfer Controls mapped to the five supported capabilities by one fixed mapping, so that the token behaves exactly as the rules require.

**Context**

The server maps the deal's obligations and saved Transfer Controls to capabilities using the mapping in CC-3. Mapping is read-only and shows no screen.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a deal with Whitelist Only and Register Type obligations
**WHEN** the mapping is evaluated
**THEN** Whitelist transfer and Registrar approval are mapped
**AND** Mint authority is included

_Scenario 2_
**GIVEN** the Freeze Wallet Capability switch is On
**WHEN** the mapping is evaluated
**THEN** Freeze wallet is included

_Scenario 3_
**GIVEN** the Freeze Wallet Capability switch is Off
**WHEN** the mapping is evaluated
**THEN** Freeze wallet is not included

_Scenario 4_
**GIVEN** Lock-up Days is 0 and Forced Transfer Capability and Wallet Registration Required are On
**WHEN** the mapping is evaluated
**THEN** Transfer lock is not included
**AND** Forced transfer and wallet registration add no capability and stay configuration only

**Validations**

- Only the five capabilities can appear in a result (CC-2).
- The mapping is the same for every deal and does not depend on a rule pack (CC-3, CC-6).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| The same inputs are evaluated twice | The same capability set results. |

**Out of Scope**

Rejection and unmapped obligations (story 2); the manifest (story 3).

**Assumptions**

- The obligations are those of M1-F13 and the switches those of M2-F07.

**References & Dependencies**

CC-1 to CC-4, CC-6, CC-7. PRD M2-F12 SF01, FR-299, FR-300, BR-129, AC01. Depends on M1-F13, M2-F07.

**Traceability:** SF M2-F12-SF01; FR FR-299, FR-300; AC M2-F12-AC01; BR BR-129; Lake rules BR-173, BR-175, BR-176.

## Story 2: Values outside the five capabilities are rejected and unmapped obligations are listed

**User Story**

As a reviewer, I want no free-form contract settings, so that configurations stay within pre-reviewed code.

**Context**

A value outside the five is rejected and never enters a configuration. An obligation with no mapping adds nothing and is listed as unmapped.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a configuration request carries a setting outside the five capabilities
**WHEN** the request is made
**THEN** it is rejected
**AND** nothing is stored or added to any configuration

_Scenario 2_
**GIVEN** an obligation has no mapping
**WHEN** the mapping is evaluated
**THEN** it adds no capability
**AND** it is listed as unmapped
**AND** it stays open until resolved by override in M3

_Scenario 3_
**GIVEN** an unauthenticated call is made
**WHEN** the mapping is requested
**THEN** it is refused and returns no deal data

**Validations**

- No obligation, rule or Transfer Controls value can add a setting outside the five (CC-2).
- The rejection message is not asserted (CC-5).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A request carries both a valid capability and an outside value | The whole request is rejected and nothing is stored. |

**Out of Scope**

The override action (M3).

**Assumptions**

- Mandatory obligations are resolved by their own resolution action until the M3 override exists.

**References & Dependencies**

CC-1, CC-2, CC-5 to CC-7. PRD M2-F12 SF01, FR-300, BR-129, BR-130, AC01. Depends on M1-F13.

**Traceability:** SF M2-F12-SF01; FR FR-300; AC M2-F12-AC01; BR BR-129, BR-130; Lake rules BR-173, BR-174, VAL-1.

## Story 3: One capability manifest per deal is assembled and replaced on change

**User Story**

As a Deal User, I want one token configuration for my deal built from the mapped capabilities and my Transfer Controls, so that later steps rely on it.

**Context**

The server assembles the capability manifest once the Transfer Controls step is Complete and mandatory obligations are resolved. No user action triggers it and the user sees nothing. It is replaced when an input changes.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** the Transfer Controls step is Complete and mandatory obligations are resolved
**WHEN** the manifest is assembled
**THEN** one manifest exists for the deal
**AND** it lists the mapped capabilities and the unmapped obligations
**AND** it carries a timestamp

_Scenario 2_
**GIVEN** the Transfer Controls step is not Complete or a mandatory obligation is open
**WHEN** assembly is requested
**THEN** no manifest is assembled

_Scenario 3_
**GIVEN** a manifest exists and a Transfer Controls switch or an obligation input changes
**WHEN** the manifest is assembled again
**THEN** it replaces the earlier one
**AND** only one current manifest exists for the deal
**AND** its timestamp is updated

_Scenario 4_
**GIVEN** Freeze, forced transfer, lock-up and wallet registration are set
**WHEN** the manifest is read
**THEN** they are kept as configuration only with no on-chain enforcement

**Validations**

- One current manifest per deal (SPEC CAP-2).
- The gate on Complete and resolved obligations is tested here.

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| Assembly is requested twice with no input change | The manifest content is unchanged. |

**Out of Scope**

The package (story 4); the deploy gate (M2-F13).

**Assumptions**

- The manifest is not shown to the user in M2.

**References & Dependencies**

CC-1 to CC-4, CC-7. PRD M2-F12 SF02, FR-301, FR-302, BR-131, AC01. Depends on M1-F13, M2-F07.

**Traceability:** SF M2-F12-SF02; FR FR-301, FR-302; AC M2-F12-AC01; BR BR-131; Lake rules BR-175.

## Story 4: The contract package is generated from pre-reviewed modules only and nothing is deployed

**User Story**

As a reviewer, I want the contract package built only from pre-reviewed modules, so that no unreviewed code reaches a token.

**Context**

Once the manifest exists, the back end generates the package: capability manifest, ABI and deploy script. Users meet it only through the M3 Code Preview.

**Acceptance Criteria**

_Scenario 1_
**GIVEN** a manifest exists for the deal
**WHEN** the package is generated
**THEN** it comprises the capability manifest, the ABI and the deploy script
**AND** it uses only pre-reviewed obligation-selected modules
**AND** no Solidity beyond those modules is generated

_Scenario 2_
**GIVEN** the package is generated
**WHEN** the chain is checked
**THEN** nothing is deployed

_Scenario 3_
**GIVEN** the package exists
**WHEN** the user views the workflow
**THEN** no screen shows the package in M2

**Validations**

- Generation is at the back end only (SPEC CAP-3).
- No static analysis runs in this feature (CC-5).

**Edge Cases**

| Edge Case | Expected Behaviour |
| :-------- | :----------------- |
| A capability has no pre-reviewed module | The package is not generated for it. |

**Out of Scope**

Slither and static analysis (M3); the Code Preview (M3); deployment (M2-F14).

**Assumptions**

- The pre-reviewed modules are supplied outside this feature.

**References & Dependencies**

CC-1, CC-2, CC-5 to CC-7. PRD M2-F12 SF03, FR-303, FR-304, BR-130, AC02. Depends on story 3.

**Traceability:** SF M2-F12-SF03; FR FR-302, FR-303, FR-304; AC M2-F12-AC02; BR BR-130; Lake rules BR-174.
