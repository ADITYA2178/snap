---
name: snapct-resolve
description: >
  Resolve the open questions in a SnapCT context lake — the [NEEDS CONFIRMATION],
  [ASSUMED] and [NEEDS HUMAN INPUT] markers Carter could not settle from code.
  Groups dozens of markers into the handful of real questions behind them, takes
  answers in conversation or through a file anyone can fill in without a terminal,
  and records who confirmed what. Use when the user says 'resolve', 'resolve
  questions', 'answer the open questions', 'confirm assumptions', 'what's still
  open in the lake', or has a filled-in open-questions.md to send back.
---

# SnapCT — resolve open questions

Carter writes in one direction: code becomes lake. This is the way back — human
knowledge becoming lake, with attribution.

<agent-activation CRITICAL="TRUE">
1. LOAD {project-root}/snapct/agents/carter.md — this runs as Carter, not a new persona
2. LOAD {project-root}/snapct/steps/step-07-resolve.md and follow it exactly
3. CHECK _snap-output/context/ exists. If it does not, say so plainly: there is no lake to
   resolve, and the user probably wants /snapct-build first
4. DO NOT load SNAPCT.md or the phase step files — this step needs the lake and the
   resolve script, not the build orchestrator
</agent-activation>

## What this does and does not do

**Does:** find every open marker, group them into the real questions behind them,
take answers (in chat or via a file), and record who answered, when, against which
commit, and whether they measured it or are going from memory.

**Does not:** write to concept files. Answers are recorded in
`_snap-output/context/prd/open-questions.md`. Applying them to the lake is a separate
phase that shows a diff first, because a wrong answer propagated across a dozen
files is worse than an open question.

## The offline path is first-class

The people who can answer are usually not the people who run the tool. A finance
lead who knows why certain branches price differently will not open a terminal.
`--emit-questions` writes a file they can fill in anywhere and send back.
