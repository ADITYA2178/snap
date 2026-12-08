---
name: snap-jira-story-sync
description: 'Create the stories of a snap-spec (stories.yaml + stories-functional.md) as Jira Cloud stories under an epic, one at a time in dependency order with "blocked by" links, and print a story → Jira key mapping. Use when the user runs /snap-jira-story-sync, or asks to push, sync or create spec stories in Jira.'
---

# Snap Jira Story Sync

Usage: `/snap-jira-story-sync <spec path> epic=<KEY> [--dry-run]`

You run the conversation. **Every Jira call goes through the helper script** — never build Jira
requests yourself, never use a Jira MCP server, never read or print `.env` values.

`{skill-root}` is this skill's install dir (it differs per tool, such as `.claude/skills/snap-jira-story-sync`);
`{project-root}` is the working dir.

```
SCRIPT={skill-root}/scripts/jira_sync.py
uv run $SCRIPT <subcommand> [options] --json
```

Requires `uv` (it provides Python 3.11 or later; the script needs no packages). If `uv --version`
fails, tell the user to install uv and stop.

Exit codes: `0` ok · `1` stopping error (read `error`, tell the user, stop) · `2` finished with partial
failures. With `--json` the script prints one JSON document on stdout; progress goes to stderr.

## 1. Parse the arguments

- First positional argument = spec path: the spec folder or any file inside it
  (usually `_snap-output/specs/<spec>/`). If missing, ask for it.
- Epic: `epic=<KEY>`, `epic:<KEY>` or `--epic <KEY>` (optional). Upper-case the key. When none is
  given, the spec's own `epic:` frontmatter is used (step 4 shows it as `spec.epic`).
- `--dry-run` (optional): nothing is created, updated, removed or labelled, and no file is written.
- `--force-update` (optional): overwrite stories whose Jira text was edited by hand since the last sync.
- `--no-update` (optional): create-only; no update, link removal or labelling.
- `--no-comments` (optional): do not add the "created and added by SNAP" comments (`JIRA_COMMENTS=false` in
  `.env` does the same).
- `--no-write-back` (optional): do not write the Jira keys into `stories-functional.md`.

## 2. Check the spec folder

The folder must contain `stories.yaml` and `stories-functional.md`. If either is missing, say which
and stop.

## 3. Check credentials

`uv run $SCRIPT check --json`

- Exit 1 with `missing` → list the missing keys and tell the user to add them to the `.env` file at
  the project root (`JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN`). The file
  `{skill-root}/env.example` lists every key; `.env` must stay out of git. Stop.
- Exit 1 otherwise → relay `error` (e.g. "Check JIRA_EMAIL / JIRA_API_TOKEN"). Stop.
- Exit 0 → note `displayName` and `host` for the summary.

## 4. Plan the spec (no network)

`uv run $SCRIPT plan --spec <dir> --json`

- Exit 1 → list **all** `errors` (missing sections, unknown or self dependencies, cycles) and stop.
  Nothing has been sent to Jira.
- Relay any `warnings` (title mismatches, Dependencies text with no `Story <n>`, and a possible rename:
  a removed story whose title matches a new one).
- On a re-run, `stories[].status` is `new`, `changed` (with `changedSections`), `unchanged` or `legacy`;
  `removed` lists stories gone from the spec and `linkRemovals` the links that will be removed.
- `spec.epic` is the epic named in the `epic:` line of the SPEC.md frontmatter (written by `snap-spec`). It is
  absent when the spec names none.
- Keep `order`, `links`, `spec.title`, `spec.epic` and `state` for the next steps.

## 5. Choose where the stories go

If `state.epic` exists (an earlier run), use that epic and do not ask again or offer to create one;
if the user passed a different epic, the script will stop with instructions — relay them. If `spec.epic`
is set and differs from `state.epic`, tell the user the spec now names another epic and that the stories stay
under the synced one unless they delete `jira-sync.json`.

With no saved epic, the epic is the one the user passed, else `spec.epic`; say which one you are using and where
it came from.
If `state` exists with no epic, use `--project <state.project>` with no epic.

a. **Epic given, or `spec.epic` set** → `uv run $SCRIPT epic --key <KEY> --json`. Exit 0 → project = `project`.
   Exit 1 (not found / not an epic) → say why and ask for another key (b).

b. **No epic anywhere** (none passed, none in `spec.epic`) → ask: "Which epic should these stories go under? (give the key, or say none)".
   - Key given → as (a). After 2 invalid answers, fall through to "declined".
   - Declined → `uv run $SCRIPT projects --json`
     - Exit 1 (no projects) → stop: "Your account cannot create issues in any project".
     - 1 project → use it and say which.
     - More than 1 → ask the user to pick: a choice prompt when there are 4 or fewer, otherwise a
       numbered list.
   - Then ask: "Create epic '<spec.title>' in <PROJECT>?"
     - Yes → `uv run $SCRIPT create-epic --project <PROJECT> --spec <dir> --json` (add `--dry-run` in
       a dry run). Exit 0 → epic = `key` (`reused: true` means an earlier run made it, found by its
       `snap-<spec-folder>-epic` label). Exit 1 → relay `error` and stop.
       In a dry run `key` is null when the epic would be newly created (or the existing key when
       `wouldReuse` is true): with a null key, run step 7 as `sync --project <PROJECT> --dry-run` and tell
       the user the stories would go under the new epic '<spec.title>' in a real run.
     - No → stories are created with no parent (`--project <PROJECT>`).

## 6. Confirm

Show: Jira host and account, project, epic (or "no epic"), number of stories, the order
(`1 → 2 → …`) and the links ("Story 3 blocked by 1, 2"). On a re-run also show each story's plan status
(new / changed + sections / unchanged), the stories that will be labelled `no-longer-in-spec` (the user must close or
delete them by hand; nothing is closed or deleted for them) and the links that will be removed. If `plan` warned about
a rename, repeat that warning here before asking. Also say what else the sync will do, unless the user turned it off:
it adds a "created and added by SNAP" comment to each story it creates and one to the epic (one each, ever: re-runs and
updates add no more; the Jira account needs the "Add comments" permission), and it writes a `**Jira:**` line with the key under each story heading in
`stories-functional.md`. Ask to proceed.
On `--dry-run`, skip this question and go straight to step 7. A dry run posts no comments and writes no file.

## 7. Sync

Run **without** `--json` so progress lines stream to the user:

`uv run $SCRIPT sync --spec <dir> --epic <KEY>` (or `--project <PROJECT>`), plus `--dry-run` if given.

- Exit 1 → relay the error (target mismatch, missing Story issue type, required field with no
  default, …) and stop.
- Add `--force-update`, `--no-update`, `--no-comments` or `--no-write-back` only if the user passed them.
- Exit 2 means a write or delete failed after its retry; Action needed items alone never cause it. A comment that
  could not be added never causes it either: the output shows `COMMENT PENDING` for a story or the epic, and the next
  run tries again. When Jira answered 403, tell the user the account lacks the
  "Add comments" permission, or that they can use `--no-comments`.
- If the output reports a story **MISSING** in Jira (its saved key was deleted), ask the user before
  re-running with `--recreate-missing`.

## 8. Report

Relay the **ACTION NEEDED** block first when present (it is at the end of the console output and at the top of the
report): for each item give the title, key and link, the reason and the options, plus the one Jira search link; say it
repeats on every run until handled, and that a conflict can be overwritten with `--force-update`. Then relay the
final mapping table and the changes line (updated, unchanged, conflicts, removed from spec, links removed, failed). Show each key as a link `<JIRA_BASE_URL>/browse/<KEY>`, using the host from
`check`. List failed stories and pending links, and say that re-running the same command
finishes them (unchanged stories are skipped; changed ones are updated). Mention the comments line (how many stories
and whether the epic got its comment) and any that are pending. Mention the saved files:
`<spec>/jira-sync.json` (sync state) and `<spec>/jira-sync-report.md` (this mapping, overwritten each
run). Neither holds a secret. When the output says Jira keys were written, also say that `stories-functional.md`
now has a `**Jira:**` line under those story headings. Tell the user to **commit `jira-sync.json` and
`stories-functional.md`** so teammates sync from the same state, and to pull before running a sync. The report can
be committed or ignored; it is rebuilt on every run.

## Rules

- Never print, write or echo `JIRA_API_TOKEN` or any Authorization header.
- Do not edit `jira-sync.json` by hand; to start over, the user deletes it.
- Change no project file other than the two saved files in the spec folder and the `**Jira:**` lines the script
  writes into `stories-functional.md`. Never write or edit those lines yourself, and never add a comment to Jira
  yourself: the script does both.
