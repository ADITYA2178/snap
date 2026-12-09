---
title: "<area name>"
generated_by: snapct
generated: <YYYY-MM-DD>
lake_version: "<from lake.yaml>"
source_commits:
  "<repo-dir-name>": "<full-git-hash from lake.yaml>"
---

# HOWTO: <area name> (`<path/to/unit>`)

<One or two sentences: what kind of task this file covers.>

All paths below are relative to `<path/to/unit/src>` unless stated otherwise.

---

## <Task title, starting with a verb>

**When you need this:** <one sentence>

**Before you start:** <optional — a decision to make, or something that must be running>

**Steps:**
1. <Verb + file. One action.>
2. <Verb + file. One action.>
3. <Verb + command.>

**Copy this example:** `<real/path/file.ts>` — <what to look at in it>

**Watch out for:**
- <Symptom the reader will see.> <What to do about it.>

---

## <Next task title>

...

---

<!--
Reference — delete this block before shipping the file.

Frontmatter: copy `lake_version` and `source_commits` from `lake.yaml` as it stood when
you read the lake. Refresh reads them to tell which guides are stale. Never invent them.


Section shape:
  When you need this  — one sentence. Skip only if the title is unmistakable.
  Before you start    — optional. A decision or a prerequisite.
  Steps               — required. Numbered. Max 7. One action each.
  Copy this example   — required. A real file you opened.
  Watch out for       — optional. One bullet = one problem + one fix.

Hard rules:
  - Sentences under 25 words.
  - One parenthetical per sentence, never nested.
  - Every step names a file or a command.
  - No "simply", "just", "leverage", "in order to".
  - Reasons go on their own line, after the instruction.

A worked example of a good step:

  3. Add your variable to `envSchema` in `config/env.schema.ts`.
     Give it a default if the app can run without it. Leave it required if a
     missing value should stop startup — `DATABASE_URL` works that way.
  4. Add a getter to `config/app-config.service.ts`.
     Feature code reads config through this service, never `process.env`.

A worked example of a good gotcha:

  - The app crashes at boot with `SyntaxError: Unexpected token 'export'`. A new
    ESM-only package needs adding to `transformIgnorePatterns` in `jest-e2e.json`.
-->
