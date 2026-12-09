# Hooks (Claude Code only, optional)

Two convenience hooks, registered by `plugin.json`. **Neither is load-bearing.** SnapCT's
correctness comes from the prompt path in `snapct/SNAPCT.md`, which every IDE follows;
these only save a round-trip for Claude Code users. Deleting this directory changes
nothing about whether a context lake builds correctly.

| Hook | What it does |
|---|---|
| `SessionStart` | Runs `snapct status --json` and injects the result, so the agent starts a session already knowing the phase, the task counts, and `next_task` instead of reading state files first. |
| `Stop` | If `within_task_flush` is on in `config.yaml` and a task is still `in-progress`, prints a reminder to flush partial scratch before the session ends. |

Both are written to fail silently and exit 0 under every failure mode — no `snapct/`
directory, no `state.yaml`, npx unable to resolve the package, malformed JSON. A hook that
breaks a session is worse than a hook that does nothing.

## Enabling the hooks

Both hooks invoke `npx --no-install @snap/snapct`, which only resolves if the package is
installed in the project (a plain `npx @snap/snapct init` does not leave it there). To
make the hooks actually fire:

```bash
npm install --save-dev @snap/snapct
```

Until then they are silent no-ops — by design, per the fail-silent rule above. `snapct
init` prints this same tip when it installs the Claude Code files into a project where
the package isn't resolvable.

The `Stop` hook calls `snapct status --json` rather than reading `state.yaml` itself. That
is deliberate: an earlier version pattern-matched the YAML text and fired on
`overall_status: in-progress`, because `status:` is a substring of `overall_status:` —
the same bug the CLI's own task counting had before 3.0.0. Parsing belongs in one place.
