# Testing Strategy

Derived from Scope Report §5 and §7, Success Factors, WBS v3 and the finalized M1/M2 workbooks. It describes *what must be proven and how*; detailed test design (plans, scenarios, test cases) is a later phase and is not produced here. Last updated 2026-12-09.

## 1. Objectives
QA proves five claims: (1) an unaided business user completes the flow; (2) every obligation is explainable; (3) a transfer to an unregistered wallet is refused by the token; (4) settlement is atomic; (5) every material event is traceable (Scope §5). Safety metrics are zero-tolerance (NFR-028).

## 2. Test levels
| Level | Scope | Tooling (stated) | Runs |
|---|---|---|---|
| Unit | Obligations logic, validators, state machines, signing policy; mock cash contract | JUnit, Jest, Hardhat | Every commit |
| Module | Each Spring Modulith module in isolation; boundary verification | Spring Modulith test support | Every commit |
| Contract | T-REX deployment config, identity registration, mint cap, DVD Transfer Manager flow, invariants | Hardhat, Slither | Every commit touching contracts |
| Integration | api and worker against real PostgreSQL and the queue; worker against local Hardhat node and Amoy | Testcontainers, Hardhat node | Every pull request |
| End to end | Demonstration flow in a browser with a scripted investor EOA accepting trades | Playwright | Nightly and before each demo |
| Security | Deny-by-default per endpoint, malformed files, forged logs, tamper checks, off-policy signing | per NFR.md | Before M2 review, mint review, final re-check |
| Acceptance (UAT) | T1–T14 scripted, run by S&P users in UAT | Scripted | Sprints 9–10 |

## 3. Baselined acceptance assets
| Asset | Milestone | Content | Status |
|---|---|---|---|
| M1 Test Scenarios and Acceptance Criteria.xlsx | M1 | 120 scenarios (TS-013..TS-132), 44 ACs; Deal Calendar, Termsheet, Jurisdictional Profile | All Passed / Met (workbook dashboard) |
| M2 Test Scenarios and Acceptance Criteria.xlsx | M2 | 104 scenarios (TS-001..TS-104; 96 functional, 8 end-to-end), 48 ACs; Okta, Stakeholders, Transfer Controls, Allocation | All Not Executed / Pending |
| 05_Acceptance-Criteria_v1.0.xlsx | M3 (supporting) | 129 scenarios / 189 ACs, mostly Not Run; older than the finalized workbooks | Reference only (D-024/D-025) |
| Acceptance tests T1–T14 | M4 (UAT) | See §4 | UAT scripts = the acceptance-criteria scripts only (D-030) |

Gaps to design later: no scenarios exist for M1 sign-in (TS-001..012 absent from M1 workbook; derived ACs confirmed, D-002), for M2-F12..F15 and M2-F17 (deploy gate, deployment, registration, InfoSec pack) and M3-F15 (signing policy, queue; moved from M2), or for M3 features other than via 05_AC and T-tests.

## 4. UAT acceptance tests (Scope §5.2; mapping per WBS v3; scripts = acceptance-criteria scripts only – D-030)
| Test | Action → expected | Wave |
|---|---|---|
| T1 Deal creation | Sign in; create deal from finalised terms; enter termsheet incl. DLT info → deal persisted, validated, events audited under acting user | 1 |
| T2 Jurisdiction profile | Complete eWpG questionnaire → obligations fill live, each with explanation and source rule (D-012) | 1 |
| T3 Override | Override without commentary, then with commentary and evidence → refused, then accepted and recorded | 1 |
| T4 Non-overridable | Attempt override → refused, reason shown, attempt audited | 1 |
| T5 Allocation validation | Upload totals mismatch and malformed wallet → row-level errors, upload rejected | 1 |
| T6 Investor registration | Upload clean file, re-upload revised, confirm final, register after deployment → each wallet gets identity, claim, registry entry; tx hashes audited | 1 |
| T7 Deployment validation | Deploy with mandatory obligation open → blocked with specific reason | 1 |
| T8 Deployment | Resolve, then deploy suite to Amoy → addresses, deployment ID, tx hash, timestamp captured | 1 |
| T9 Mint governance | Mint without approval refused; after approval full supply minted to B&D wallet; event indexed | 1 |
| T10 Quantity | Minted supply equals allocation total and notional ÷ denomination in whole units | 1 |
| T11 Atomic DvP | Fund mock cash; investor approves; B&D initiates; investor accepts → one transaction, trade Settled | 2 |
| T12 Eligibility failure | Trade to unregistered wallet → both legs revert, reason code shown, retry after correction | 2 |
| T13 Funds/acceptance missing | Short cash/allowance refused by pre-trade check; un-accepted trade stays Awaiting acceptance | 2 |
| T14 Traceability | Trace one obligation to tx hash; audit verify job passes | 2 |

## 5. Failure-scenario pack (Scope §5.4)
Unregistered wallet; missing cash approval; insufficient cash; investor never accepts; RPC outage mid-settlement; duplicate retry; transaction dropped and replaced. For each: both legs revert or nothing is sent, and a retry path exists.

## 6. Test data and environments
One realistic synthetic deal with 5–10 investors and wallets supplied by S&P; until then fixtures are built from the allocation template and labelled synthetic. Investor test wallets generated per run, testnet only, topped up with POL. Environments: local (Docker Compose, Hardhat node), dev (ECS, Amoy), QA, UAT (ECS, D-031). Reset via seed script. Malformed-file pack covers totals, whole units, checksum, formula injection (SF §4.3).

## 7. Exit criteria per milestone (Scope §5.5, WBS v3)
All tests mapped to the milestone pass in the target environment from a clean deploy; no open critical/high defect and medium defects have a named fix date; evidence pack complete (recorded demonstration, tx hashes, test results, audit anchor).

## 8. Traceability
Every PRD acceptance criterion cites its source ID and priority; `/docs/05-traceability/Requirements_Traceability_Matrix.md` maps source → feature → requirement → AC. Test design should create one test per AC (or scenario outline) and carry the PRD AC ID. Existing guidance in `/docs/guidelines/` and the `snap-test-*` skills apply to the later test-design phase.
