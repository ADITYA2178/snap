---
id: SPEC-m1-f12-workflow-navigation-header-and-draft-resume
companions:
  - ../../context/features/m1-f12-workflow-navigation-deal-header-draft-save-resume.md
sources:
  - ../../../docs/02-master-prd/Master_PRD.md
feature: m1-f12-workflow-navigation-deal-header-draft-save-resume
refs: [M1-F12-SF01, M1-F12-SF02, M1-F12-SF03, M1-F12-SF04, M1-F12-SF05, M1-F12-SF06]
covers: [FR-056, FR-057, FR-058, FR-059, FR-060, FR-061]
acceptance: [M1-F12-AC01, M1-F12-AC02, M1-F12-AC03, M1-F12-AC04, M1-F12-AC05]
planner_rules: [BR-038, BR-039]
epic: FIBB-99183
epic_url: https://teamipreo.atlassian.net/jira/browse/FIBB-99183
order: 12
depends_on_specs:
  - spec-m1-f02-open-and-create-deal
  - spec-m1-f03-termsheet-workspace-and-gating
rules_touched: [BR-144, BR-151, BR-155, BR-275, BR-276, BR-277, ST-11, VAL-62, VAL-63]
---

> **Canonical contract.** This SPEC and the files in `companions:` are the complete, preservation-validated contract for what to build, test, and validate. Source documents listed in frontmatter are for traceability — consult them only if you need narrative rationale or prose color this contract intentionally omits.

# M1-F12 Workflow navigation, deal header and draft save/resume

## Why

A mandate to meet. The Deal User moves through a 13-step workflow over several sittings, so the platform must show where the deal stands, let the user go back to correct entries, and keep a draft so that nothing is re-entered. Every deal change must also leave an audit record. M1 is derived from the WBS (Sprint 3) and the UI deck (D-004, D-005), with the product owner's answers noted in Constraints.

## Capabilities

- **CAP-1**
  - **intent:** The Deal User sees the whole workflow and where the deal stands in it.
  - **success:** The rail shows 13 steps in 3 phases with step status such as 'Complete'. A completed step can be reopened from the rail. Steps beyond the Jurisdictional Profile are shown but not reachable, and a gated or unfinished step cannot be reached via the rail (AC01).

- **CAP-2**
  - **intent:** The Deal User moves between steps without losing entries.
  - **success:** Back and Continue change the step and every entered value is still present on return (AC01).

- **CAP-3**
  - **intent:** The Deal User always knows which deal is open.
  - **success:** The deal header shows Issuer, Governing Law, Update, Deal ID, Tranche ID and deal Status, read-only, on every step of an opened deal (AC02).

- **CAP-4**
  - **intent:** The Deal User can leave a draft and pick it up again.
  - **success:** Entries save automatically as the user moves between fields and steps. Reopening the draft from the Deal Calendar opens the last step reached with every entered value present (AC03).

- **CAP-5**
  - **intent:** The Deal User sees the post-deployment details without being able to change them.
  - **success:** Contract address and DTI are shown in the DLT section of the Termsheet, read-only and empty until deployment, and an edit attempt changes nothing (AC04).

- **CAP-6**
  - **intent:** Every deal change is on the audit record under the person who made it.
  - **success:** Creating a deal and completing a step each write an audit record under the acting user, in the same commit as the state change (AC05).

## Constraints

- Step order and numbering follow the 13-step UI deck: Review is Step 6 and Obligations Step 7, and Obligations before Review is not adopted (PRD BR-038, D-004). Phases are Deal Setup 1–5, Review and Authorization 6–9, Execution and Settlement 10–13.
- Gating comes from the other specs: the rail cannot skip a step that M1-F03 or M1-F09 holds closed, and the server applies the same gating.
- Draft save mechanism and timing are open in the workbook (D-007), and the product owner set automatic save with reopening at the last step reached. The server persists the draft. One Deal User, no roles (D-003).
- The audit record is written in the same commit as each state change (Global DoD). Events beyond deal creation and step completion are not specified (D-007).
- Contract address and DTI are not editable in M1 (PRD BR-039).
- Product owner answers that settle the PRD: the header content, the rail showing all 13 steps with the later ones not reachable, the location of the post-deployment fields, and audit records without a viewing screen.

## Non-goals

- Steps beyond the Jurisdictional Profile and their screens: M2, M3.
- Audit viewing screens, and the session audit of sign-in and sign-out: M1-F11.
- The Continue gating rules and the Termsheet fields: M1-F03..F07, M1-F09.
- Contract deployment and generating the contract address and DTI: M2.
- Conflict handling and optimistic locking for concurrent edits: not a PRD requirement.

## Success signal

- The M1 acceptance checks AC01..AC05 pass on the dev environment: a tester sees the 13-step rail with 'Complete' on finished steps, moves Back and Continue without losing data, sees the header on every step, leaves a draft and reopens it at the last step reached, cannot edit contract address or DTI, and finds audit records for deal creation and each completed step. No baseline or target measure is stated.

## Assumptions

- Step status values other than 'Complete', such as the current step and not started, are set during the build.
- The header's deal Status is the Draft or Signed status owned by M1-F02.

## Open Questions

- Business impact and success measure for workflow navigation and draft resume: TBD, deferred by the owner (D-037).
