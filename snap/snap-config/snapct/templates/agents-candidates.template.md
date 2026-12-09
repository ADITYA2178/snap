---
type: Agents Candidates
title: "[System name] — AGENTS.md candidates"
source_commit: [commit]
timestamp: [YYYY-MM-DD]
---

<!--
  Placeholders:
  - [System name]    the system, as the client names it.
  - [commit]         full git hash of the code this file was checked against.
  - [YYYY-MM-DD]     a date.
  - [Instruction]    one sentence. It tells an agent what to do or not to do, and names the alternative when it forbids something.
  - [path:line]      where the code or the lake backs the line. A lake artifact is allowed when it is followed by the code path it points at.

  How to fill this file (written by Phase 2, SA-6; read by Snap's `snap-project-context`):
  - Fewer than 40 lines in all. Each item counts once; its `source` line does not.
  - Only lines an agent would otherwise get wrong and that name a path or command that exists.
  - Not here: a repo overview, a stack list, a directory tree, commands the manifest holds,
    general good practice, a refactoring suggestion.
  - A line with no source is dropped. A runtime quirk the code cannot answer carries
    `source: [not in code]` and the `[NEEDS HUMAN INPUT]` marker. At most five.
  - No IDs, and no `verified` or `confirmed` fields: these are proposals, not lake rules.
  - Omit a heading with no lines. Delete this comment when the file is done.
-->

# AGENTS.md candidates: [System name]

Proposed lines for the repo's `AGENTS.md`. `snap-project-context` path-checks each one and asks
an engineer before keeping it.

## Policy

- [Instruction]
  source: [path:line]

## Cross-component rules

- [Instruction]
  source: [path:line]

## Frozen areas

- [Instruction]
  source: [path:line]

## Runtime quirks

- [NEEDS HUMAN INPUT] [Instruction]
  source: [not in code]

## Pitfalls

- [Instruction]
  source: [path:line]
