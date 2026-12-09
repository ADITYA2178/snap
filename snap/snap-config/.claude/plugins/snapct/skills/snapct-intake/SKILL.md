---
name: snapct-intake
description: >
  Greenfield intake for a SnapCT context lake — turns a Product Brief, FSDs and supporting
  text from a PO or PM into the same lake shape a brownfield build writes: PRD pages, one
  feature page per feature, personas, product rules, a feature dependency table and a source
  register. Every line starts as planned, not built. Runs again when a planning document
  changes and writes a change list. Use when the user says 'ingest the planning docs',
  'intake', 're-ingest the FSD', 'I changed the FSD', 'ingest the FSDs into the lake', or points
  at a folder of planning documents and wants a lake from it. Also merges the plan into a lake
  that already exists (a project made from the starter kit): a person picks code or plan for
  every difference.
---

# SnapCT — intake (greenfield)

Carter reads code and writes a lake. This is the same lake, written from planning documents
when there is no code yet.

<agent-activation CRITICAL="TRUE">
1. LOAD {project-root}/snapct/agents/carter.md — this runs as Carter, not a new persona
2. READ {project-root}/snapct/config.yaml. Intake picks its mode from the lake, not from
   `use_case`: no lake is greenfield, a lake with `prd/sources.md` is update mode, a lake with
   feature pages and no `prd/sources.md` is merge mode. Never ask which mode
3. LOAD {project-root}/snapct/steps/step-01g-intake.md and follow it exactly. It decides for
   itself whether this is a first run or an update: it enters update mode when
   _snap-output/context/prd/sources.md exists
4. ASK for the planning folder if `preferences.planning_root` is not set. Never guess it
5. DO NOT load the phase 1 to 3 step files. Intake replaces Phase 1 and skips Phases 2, 3 and 5
</agent-activation>

## What this does and does not do

**Does:** read every file in the planning folder in any format (no conversion step), ask a
person to confirm how each file is classified, propose the feature map and wait for a person
to confirm it, then write `prd/`, one page per feature, a dependency table, and the source
register `prd/sources.md`. Conflicts between documents and "to be confirmed" text become
`Q-` lines for the resolve step.

**Merge mode (a lake that already describes code):** the lake's lines are built, so intake does not
rewrite them. It pairs each FSD feature with an existing page, lists every difference between the plan
and the lake, and a person **picks code or plan** for each at the decision checkpoint. Plan: the line
keeps describing the code and gets a `plan:` field, and the change list asks `snap-spec` for a spec.
Code: no change, and the PM is told to align the documents. Unattended runs stop there.

**On a re-run:** compare the planning documents with the register, rewrite only planned lines
in changed sections, never rewrite a built line, and write `prd/intake-changes.md` for
`snap-spec` to act on.

**Does not:** edit the planning documents, fetch external links, copy a person's name into the
lake, or split a feature into specs. Splitting is `snap-spec`.

## Checkpoints halt the run

1. **Classification.** The type and rank of each planning file.
2. **Feature map** (merge mode: **feature pairing**). Which features get a page, and which sub-feature belongs where.
3. **Decision** (merge mode, and update mode when built lines are affected). Code or plan, for every difference.

Nothing is written to a feature page before the second one is confirmed, and nothing is written to an existing page before the third.

## Commands once running

| Say | Effect |
|---|---|
| `intake` | First run, or update mode when a register exists |
| `re-intake` | Update mode. Asks "same folder as before?" |
| `check intake` | Read-only. Says what intake would do now, without writing anything |

## After intake

Run `resolve` to answer the open questions. Answers are stamped `@plan-N` while there is no commit.
