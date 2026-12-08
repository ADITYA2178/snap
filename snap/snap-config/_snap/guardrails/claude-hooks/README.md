# Claude Code hooks for snap-guard

`hooks.json` wires `snap-guard` into Claude Code, so the slop rules are checked while the
agent works, not only at commit time. The edit-time hooks only warn: nothing is blocked except edits to the
guardrails' own files. The git hook blocks by default. The whole-change check runs in the build flows, pre-commit and CI.

## What each hook does

Every hook calls `run.sh <event>` in this folder.

| Hook | When | What it does |
|---|---|---|
| `UserPromptSubmit` | A prompt is sent | If the prompt starts with `/snap-build` or `/snap-build-auto` and snap-guard is missing or too old, **blocks the prompt** and shows the install message (exit code 2). Any other prompt passes untouched. |
| `PreToolUse` | Before an edit or a shell command | **Denies** edits to `_snap/_config/guardrails.yaml`, to `.git/hooks/`, and removing the snap-guard hooks from `.claude/settings*.json`. **Asks the person** (yes or no) before `git ... --no-verify` and before installing a package that is not in the project's package files yet. Says nothing otherwise. |
| `PostToolUse` | After an edit | Checks only the lines the agent just changed and tells the agent what it found. It never blocks. |
| `SessionStart` | When a session starts | Says snap-guard is active, or prints the install message if it is missing. It never blocks. |

**Deny** has no prompt: only a person may change those files. **Ask** shows the person a
prompt with the reason. If the person says no, the command is cancelled and the agent is told.

## When snap-guard is missing or old

snap-guard is required for the two build skills. `preflight.sh` (one folder up) checks that it is
installed and that `snap-guard hook` works; no version numbers are compared. Only that check can
block, and only for `/snap-build` and `/snap-build-auto`. A problem inside snap-guard or `run.sh`
never blocks: `snap-guard hook <event>` exits 0 on any error, and an old build that exits 2 is turned
into exit 0. `snap.guard=off` (or `SNAP_GUARD=off`) skips the check.

## For the installer: merge, do not replace

Write these hooks into the project's `.claude/settings.json` (a committed file):

1. Read the existing `.claude/settings.json` (or start from `{}`).
2. For each event in `hooks.json`, **append** Snap's entry to that event's array. Keep every
   existing hook. Skip an entry whose `command` is already there (re-running must not duplicate).
3. Keep all other settings as they are.
4. Write the hooks even when snap-guard is missing: the prompt hook is what stops a build.
5. Replace Snap's own older entries (`snap-guard hook <event>` commands) with the `run.sh` ones.

## Windows

The guard (`command -v`, `&&`, `||`, `if ... fi`) needs a bash-like shell (Git Bash). It is
not tested on Windows. Other known Windows points are in `docs/guardrails-handoff.md`.
