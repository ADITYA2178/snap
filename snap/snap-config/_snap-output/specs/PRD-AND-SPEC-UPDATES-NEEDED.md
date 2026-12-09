# PRD and spec updates needed

Compiled from the `.memlog.md` notes of the 51 feature specs. Master_PRD.md was the only requirements source, and the product owner's answers override it where they differ. Finished specs were not edited when a later decision overrode them, so this list says what to change, where.

Part A lists changes to earlier specs. Part B lists decisions that cut across many features. Part C lists PRD changes per feature. This is also the input for the "decisions that differ from the original requirements" document of M4-F06.

## Status

**Part C (PRD changes by feature): applied to `docs/02-master-prd/Master_PRD.md` on 2026-12-09.**
- Every changed line ends with an `[Amended: product owner, spec-mN-fNN]` tag (or `cross-cutting` for lines outside the feature sections). Search the PRD for `Amended: product owner` to see them all.
- A copy of the PRD before the changes is kept as `docs/02-master-prd/Master_PRD.before-spec-updates.md`.
- Checked after the edits: no FR, BR or acceptance-criterion ID was lost or renumbered, no Jira key was added, and one merged line (FR-270 and FR-271 in M2-F07) was found and repaired.
- Applied beyond the Part C wording, taken from the finished specs: BR-012, AC03 and the normalization wording of M1-F04, F05 and F08; the step order in BR-038, BR-035, CR-13, section 3.3, UJ-2 and the decision log (D-004, D-040); the "mock cash" wording replaced by the EURD test token in the overview sections; the supply rule in section 7.2; Slither removed from the global Definition of Done and the KPI table; M4-F01 to M4-F07 text from the M4 specs.
- Not changed on purpose: the headings "Mock cash funding & gas top-up" (M3-F08) and "Traceability view" (M3-F14) and source citations, to keep anchors; the "mock" in D-005, which means the UI mock-up; M1-F01 to M1-F03 (no recorded changes), M2-F16 (no section) and M3-F03 (withdrawn).
- The PRD no longer says "Slither is taken in M3" in M2; it says Slither is not run and the M3 manual audit is the evidence.

**Part A (earlier specs that disagree with later decisions): not applied.** The finished specs were deliberately left unchanged. The PRD now holds the decided behaviour, so these spec edits can be made later if wanted.

**Part D (items to confirm outside the specs): still open.**

## Spec folder numbering

On 2026-12-09 the spec folders were renumbered to run in sequence within each milestone. The PRD feature IDs did not change, and they are still the IDs used inside the specs (headings, rules, story text) and in this file. The `[Amended: product owner, spec-mN-fNN]` tags in the PRD use the new folder numbers.

| PRD feature | Old folder | New folder |
| :--- | :--- | :--- |
| M2-F17 | spec-m2-f17-… | spec-m2-f16-infosec-review-evidence-pack |
| M3-F04 | spec-m3-f04-… | spec-m3-f03-issuance-sign-off-and-terms-lock |
| M3-F05 | spec-m3-f05-… | spec-m3-f04-smart-contract-code-preview-and-export |
| M3-F06 | spec-m3-f06-… | spec-m3-f05-mint-preparation-and-readiness |
| M3-F07 | spec-m3-f07-… | spec-m3-f06-mint-execution-under-b-and-d-approval |
| M3-F08 | spec-m3-f08-… | spec-m3-f07-mock-cash-funding-and-gas-top-up |
| M3-F09 | spec-m3-f09-… | spec-m3-f08-settlement-approval-and-trade-grid |
| M3-F10 | spec-m3-f10-… | spec-m3-f09-atomic-dvp-execution |
| M3-F11 | spec-m3-f11-… | spec-m3-f10-settlement-failure-handling-and-retry |
| M3-F12 | spec-m3-f12-… | spec-m3-f11-hash-chained-audit-trail |
| M3-F13 | spec-m3-f13-… | spec-m3-f12-chain-orchestrator-reconciliation |
| M3-F14 | spec-m3-f14-… | spec-m3-f13-traceability-view |
| M3-F15 | spec-m3-f15-… | spec-m3-f14-worker-signing-policy-and-chaininstruction-processing |

All other folders (M1-F01 to M1-F14, M2-F01 to M2-F15, M3-F01, M3-F02, M4-F01 to M4-F07) keep their names.

## A. Earlier specs that now disagree with later decisions

| Spec | What to change | Because of |
| :--- | :--- | :--- |
| M1-F12 workflow navigation | Step order is Obligations (6), Review (7), Smart Contract Code Preview (8), Sign-off (9), Code Deployment (10), Mint (11), B&D Approval (12), Initiate DVD Transaction (13). The text still says Review 6 and Obligations 7. | M3-F01, M3-F02, M3-F05 |
| M2-F07 transfer notes and compliance controls | Remove the statement that Review displays the Transfer Controls and Allocation sections. | M3-F01 (five tiles, sections removed) |
| M2-F13 deploy gate | "Obligation met" now means the user marks it complete in M3 while the satisfying step is Complete. Blocking reasons and their wording are shown in M3. | M3-F02 |
| M2-F14 deployment | Supply and cap are the Final Issuance Amount times 10^18 wei, not notional divided by the Multiple denomination (CAP-5, story 6, the constraint on the Multiple denomination). Signing and retry belong to M3-F15. Slither moves to M3. | M3-F06, M3-F15 |
| M2-F15 investor registration | B&D wallet is also registered. Wallets already registered are not registered again. | M2-F15 answers, M3-F08 |
| M2-F17 InfoSec pack | S-14 evidence is the manual audit record from M3 onwards, and FR-326-style handling belongs to M3-F15 and is not built. | M3-F05, M3-F15, M4-F05 |
| M3-F09 settlement approval | Story 7 says an accepted trade is ready for the swap, but it now waits for the Deal User's Settle click (M3-F10). CAP-5 and story 7 say re-initiation of an expired trade belongs to M3-F11, but there is no re-initiate path. | M3-F10, M3-F11 |
| M1-F11 sign-in | The demo-credential sign-in screen is superseded by Okta (the fallback stays only as agreed in M2-F01). | M2-F01 |

## B. Decisions that cut across features

1. **Authentication.** Okta handles authentication, with the password and Okta Verify MFA rules left to Okta policy (M2-F01, M2-F02).
2. **Slither.** It is not run in M2 or in CI. In M3 the contract code is manually audited with no high vulnerability, and that record is the S-14 evidence (M2-F12, M3-F05, M4-F05).
3. **No InfoSec team.** A consolidated internal report from CodeQL, Dependabot, Wiz and Checkmarx, generated on a pull request to main, replaces the client review report (M2-F17, M4-F05).
4. **Supply and cash.** Supply and cap are the Final Issuance Amount times 10^18 wei. EURD replaces the mock cash token. Cash due is the Allocation Amount at par, 1:1 with the bond tokens, in EURD's smallest unit. Gas top-up is 0.2 POL (M3-F06, M3-F08, M3-F09).
5. **No investor UI.** There is no investor portal, Connect Wallet or Save Deal. Investor actions are made by a scripted wallet (M3-F09, M3-F10, M4-F03).
6. **Settlement.** The swap runs on the Deal User's Settle click after the investor's acceptance. A repeat settlement is rejected and counted as failed. An investor who does not accept within 3 days gives a failed trade with no re-initiate path (M3-F09, M3-F10, M3-F11).
7. **Retries.** Send errors retry at most 3 times, reverts never retry automatically, and the same-nonce re-send by an operator is not built. A stuck or dropped transaction shows as failed (M3-F11, M3-F15).
8. **Signing.** One KMS key. A configured table of role against allowed contract and function limits each request (M3-F15).
9. **Tamper-evident audit.** No audit screen. One export API takes a start and an end date, and the verify job has no front end. The chain starts from a genesis entry (M3-F12).
10. **Obligations are off-chain.** They have no contract function or transaction, so the trace returns "none (off-chain)" (M3-F14).
11. **Sign-off.** A signed deal is final: no reopen and no new hash. No sign-off states in the UI. The Termsheet SHA is SHA-256 over the five deal-setup steps (M3-F04).
12. **Testing.** Playwright Java with BDD on QA for end-to-end tests (M2-F11, M4-F04).

## C. PRD changes by feature

### M1
- **M1-F04** FR-022, FR-023, AC01, AC02, the check-digit cases of TS-050 to TS-054, and the notes text. **[Applied to PRD]**
- **M1-F05** Minimum and Multiple at least 1000, the texts "Value must be in thousands" and "Minimum value is 1000", the empty Fixed Coupon Rate text and the invalid-amount error text. **[Applied to PRD]**
- **M1-F06** FR-031, BR-020, AC01 (the 1-year rule and its text), FR-035 defaults and the Use of Proceeds default. Align the M1-F03 Load Test Data wording on the maturity date. **[Applied to PRD]**
- **M1-F07** FR-037, FR-038, AC01, AC02. TS-101 initial-value conflict resolved as a fixed value. **[Applied to PRD]**
- **M1-F08** FR-041, FR-042, AC01, AC02, the currency item of BR-027 and FR-042, and the panel label. **[Applied to PRD]**
- **M1-F09** FR-046 descriptions are now given. FR-049 and AC06 are handled in the Deal Calendar spec. **[Applied to PRD]**
- **M1-F10** AC01 and AC02 on the display of Total obligations while blocked (FR-050 against FR-051). The dropdown stays Unrestricted after OK. **[Applied to PRD]**
- **M1-F11** FR-053, AC04 invalid-credentials text, the sign-out control and the redirect behaviour. **[Applied to PRD]**
- **M1-F12** FR-058 deal header content, FR-059 auto-save and last-step resume, FR-060 location of post-deployment fields, and the rail shows all 13 steps. **[Applied to PRD]**
- **M1-F13** FR-065 mandatory-or-overridable status against BR-040 "all overridable": the status is carried and the override is in M3. Live recompute on each answer change. **[Applied to PRD]**
- **M1-F14** FR-071 severity set to High or Critical, FR-069 synthetic marker, and the runbook as an acceptance criterion. **[Applied to PRD]**

### M2
- **M2-F01** FR-203, FR-205, FR-209, FR-211, FR-214 thresholds and error wording, the sign-out behaviour, and the M1-F11 sign-in screen superseded. **[Applied to PRD]**
- **M2-F02** Retry and lock-out limits are left to Okta policy. The application builds nothing for this feature. **[Applied to PRD]**
- **M2-F03** BR-106 against D-033 on Common Safekeeper, the conditional Listing Agent and Common Safekeeper, reason text, the registrar card swap and the date format. Workbook anomaly: TS-040 has 8 examples although there are seven roles, recorded as written. **[Applied to PRD]**
- **M2-F04** Immediate LEI cleaning without a pending status, Name trimming, and the Copy wording. **[Applied to PRD]**
- **M2-F05** Name comparison ignores surrounding whitespace only. A Complete step reverts to incomplete on a bad edit. The server enforcement toaster. **[Applied to PRD]**
- **M2-F06** Where the settlement date is shown, the tooltip on keyboard focus, and fixed values stored on first continue. **[Applied to PRD]**
- **M2-F07** Switch defaults Off, note optional, and audit by the step-completion record only. **[Applied to PRD]**
- **M2-F08** The action bar is Back, Load Test Data and Continue. Allocation Version is incremental from 1. Allocation Date and Time is ISO 8601 UTC. Pricing, Trade and Settlement dates carry the Termsheet values. The record is created on first continue into the step. Load Test Data is not in the PRD. **[Applied to PRD]**
- **M2-F09** Next is Continue, a MISMATCH blocks Continue, Allocation Amount is greater than 0 with decimals, the Final Issuance Amount rules, and the empty-state message uses Load Test Data. **[Applied to PRD]**
- **M2-F10** Upload extracts and replaces all rows (the workbook said rows untouched), whole-file rejection, the template, versioning, and Save Draft replaced by auto-save. **[Applied to PRD]**
- **M2-F11** The automation tool and environment (Playwright Java BDD on QA), two data sets defined, Next is Continue, MISMATCH blocks, dates from the Termsheet, and popup text governed by M1-F10. **[Applied to PRD]**
- **M2-F12** The mapping table is fixed in the spec instead of built from a rule pack. Slither is taken in M3, so FR-303, AC02, the Definition of Done and S-14 move. The mock cash token and test wallets move to the settlement specs. **[Applied to PRD]**
- **M2-F13** Obligation met by step completion in M2 with the mark-complete action in M3, blocking reason display and wording moved to M3, and only blocked attempts audited here. **[Applied to PRD]**
- **M2-F14** Supply cap uses the wei rule (see Part A). Signing and retry go to M3-F15. Redeploy is a runbook. The 2-minute target is measured on QA. Slither moves to M3. **[Applied to PRD]**
- **M2-F15** B&D wallet also registered, removal of wallets no longer in the list, no re-registration of registered wallets, "final" means sign-off in M3, and Slither moves to M3. **[Applied to PRD]**
- **M2-F16** Moved to M3-F15, with FR-321 to FR-329 and BR-140 to BR-142 unchanged.
- **M2-F17** No external InfoSec team, a consolidated internal report, Slither and S-14 moved to M3, and the client review report dropped. **[Applied to PRD]**

### M3
- **M3-F01** Obligations before Review (BR-038, D-004), five summary tiles replace the three counters, Transfer Controls and Allocation sections dropped from Review (FR-400, FR-401, AC02), contract address, public key and DTI removed from Review, and the label "Edit" only. **[Applied to PRD]**
- **M3-F02** Obligations is Step 6 before Review (the UI deck order is superseded). "Met" means the user marks it complete. Evidence limit 2 MB. No minimum commentary length. Accepted overrides are final. The whitelist warning is not included. **[Applied to PRD]**
- **M3-F03** Withdrawn. No spec.
- **M3-F04** Preview before sign-off (FR-422, AC05 overridden), the label "Termsheet SHA", no reopen or new hash after sign-off, no UI sign-off states, and the hash scope is the five deal-setup steps. **[Applied to PRD]**
- **M3-F05** Preview before sign-off with versioning (FR-422, AC05), ZIP download added (FR-425), server-side deploy instead of a connected wallet (FR-426), Slither replaced by a manual audit in the Definition of Done, and S-14 evidence is the manual audit. **[Applied to PRD]**
- **M3-F06** Supply is the Final Issuance Amount in wei (FR-430, BR-210). Readiness is the four FR-428 conditions, not the UI-deck seven checks. The snapshot contents are defined. **[Applied to PRD]**
- **M3-F07** Explicit approve then mint (two clicks), approval final, a manual retry button on a failed mint, totalSupply equals the supply in wei (AC04), and no automatic retry on revert. **[Applied to PRD]**
- **M3-F08** EURD replaces the mock cash token (FR-438, FR-440 wording, the "mock" label in AC02). Funding amount equals the Allocation Amount in the token's smallest unit. Gas top-up 0.2 POL. Funding starts automatically on mint confirmation. **[Applied to PRD]**
- **M3-F09** Cash due is 1:1 with the bond quantity, no investor portal, Connect Wallet or Save Deal, FR-446 not built, a 3-day timeout for Awaiting acceptance, trade quantity in wei, and AC04 replaced by trade-to-allocation reconciliation. **[Applied to PRD]**
- **M3-F10** The swap needs the Settle click, so the FR-453 target is measured from the investor's acceptance being final to the Settled status and is recorded, not a pass condition. A repeat settlement counts as failed. **[Applied to PRD]**
- **M3-F11** FR-457 (same nonce, more gas) is not built. An expired trade has no re-initiate path. The notification is a recorded email-like message, and the operator alert is a banner, a log entry and an email, with no external pager. **[Applied to PRD]**
- **M3-F12** No audit screen or verify button. The user story "reviewer verifies the chain" is met by the verify job and the export API. **[Applied to PRD]**
- **M3-F14** FR-469 and AC01 expected a contract function and tx hash per obligation. Obligations are off-chain, so those links are "none (off-chain)". **[Applied to PRD]**
- **M3-F15** FR-326 same-nonce re-send not built. FR-327 "a replacement reuses the same nonce" applies only if a replacement is added. **[Applied to PRD]**

### M4
- **M4-F01** FR-601 says investor wallets are topped up with POL in UAT setup. M3-F08 now does that in the flow. **[Applied to PRD]**
- **M4-F04** The PRD description lists remediation of security findings. That moves to M4-F05. **[Applied to PRD]**
- **M4-F05** FR-614 Slither wording is replaced by CodeQL, Wiz, Checkmarx and Dependabot only, plus the manual audit. **[Applied to PRD]**

## D. Items to confirm outside the specs
- The NTT DATA replacement modules for the eleven NonCommercial T-REX modules exist in the contract suite (M4-F07).
- S&P Legal supplies the blocked SPDX identifier list (M4-F07).
- The delivery team names its security owner for the closure log (M4-F05).
- The operator alert email in M3-F11 goes to the Deal User, as read from a cut-off answer.
- D-037 (business impact and success measure) is open in every spec, deferred by the owner.
