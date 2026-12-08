#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# ///
"""snap-jira-story-sync helper. Every Jira call made by the skill goes through here.

  uv run jira_sync.py check
  uv run jira_sync.py plan        --spec <dir>
  uv run jira_sync.py projects
  uv run jira_sync.py epic        --key <KEY>
  uv run jira_sync.py create-epic --project <KEY> --spec <dir> [--dry-run]
  uv run jira_sync.py sync        --spec <dir> (--epic <KEY> | --project <KEY>)
                                  [--dry-run] [--recreate-missing] [--force-update] [--no-update]
                                  [--no-comments] [--no-write-back]

  --no-comments    do not add the "created and added by SNAP" comments (JIRA_COMMENTS=false does the same)
  --no-write-back  do not write the Jira keys into stories-functional.md

Add --json to any subcommand for one JSON document on stdout (progress then goes to stderr).
Exit codes: 0 ok · 1 stopping error · 2 finished with partial failures.
"""

import os
import sys

# Installed scripts are consumer files, not a location for interpreter caches.
sys.dont_write_bytecode = True

from jira_sync_lib.deps import link_pairs  # noqa: E402
from jira_sync_lib.env import PROJECT_ROOT, host_of, load_config  # noqa: E402
from jira_sync_lib.jira_client import JiraApi, create_jira_client  # noqa: E402
from jira_sync_lib.spec_parser import parse_spec, resolve_spec_dir  # noqa: E402
from jira_sync_lib.sync import (  # noqa: E402
    build_epic_description, build_labels, build_summary, check_required_fields, detect_renames, epic_label,
    lookup_issue_type, plan_story_statuses, removed_story_ids, rename_warning, resolve_epic, run_sync, stale_links,
)
from jira_sync_lib.sync_state import empty_state, load_state, save_state  # noqa: E402
from jira_sync_lib.util import json_text  # noqa: E402

SUBCOMMANDS = ["check", "plan", "projects", "epic", "create-epic", "sync"]
FLAGS = {"json", "dry-run", "recreate-missing", "force-update", "no-update", "no-comments", "no-write-back", "help"}


class Stop(Exception):
    """A stopping error: the message is shown to the user and the exit code is 1."""

    def __init__(self, message, extra=None):
        super().__init__(message)
        self.message = message
        self.extra = extra or {}


def parse_args(argv):
    opts = {"_": []}
    index = 0
    while index < len(argv):
        arg = argv[index]
        index += 1
        if not arg.startswith("--"):
            opts["_"].append(arg)
            continue
        name, has_inline, inline = arg[2:].partition("=")
        if name in FLAGS:
            opts[name] = True
        elif has_inline:
            opts[name] = inline
        else:
            if index >= len(argv) or argv[index].startswith("--"):
                raise Stop(f"--{name} needs a value")
            opts[name] = argv[index]
            index += 1
    return opts


def to_spec_rel(directory, root=None):
    root = PROJECT_ROOT if root is None else root
    try:
        rel = os.path.relpath(directory, root)
    except ValueError:  # another drive on Windows
        return os.path.basename(directory)
    # outside the project: never put a local absolute path into Jira; use the folder name
    if rel in ("", ".") or rel.startswith("..") or os.path.isabs(rel):
        return os.path.basename(directory)
    return rel.replace(os.sep, "/")


def main(argv, stdout=None, stderr=None, transport=None, sleep=None, root=None):
    stdout = stdout or sys.stdout
    stderr = stderr or sys.stderr
    root = PROJECT_ROOT if root is None else root
    as_json = "--json" in argv

    def say(line):
        (stderr if as_json else stdout).write(line + "\n")

    def emit(obj, text_fn=None):
        if as_json:
            stdout.write(json_text(obj) + "\n")
        elif text_fn:
            text_fn()

    try:
        opts = parse_args(argv)
    except Stop as err:
        if as_json:
            stdout.write(json_text({"ok": False, "error": err.message}) + "\n")
        else:
            stderr.write(f"✖ {err.message}\n")
        return 1
    cmd = opts["_"][0] if opts["_"] else None

    try:
        if not cmd or opts.get("help") or cmd not in SUBCOMMANDS:
            unknown = f' (unknown subcommand "{cmd}")' if cmd and not opts.get("help") else ""
            raise Stop(f"Usage: jira_sync.py <{'|'.join(SUBCOMMANDS)}> [options] [--json]{unknown}")

        # ---- no network ----
        if cmd == "plan":
            spec = _require_spec(opts)
            loaded = load_state(spec["dir"])
            state = loaded.get("state") if loaded["ok"] else None
            state_info = None
            if state:
                state_info = {
                    "project": state.get("project"), "epic": state.get("epic"),
                    "synced": sum(1 for s in state["stories"].values() if s.get("key")),
                }
            out = _plan_json(spec, root, state_info)
            if not loaded["ok"]:
                out["warnings"].append(loaded["error"])
            if spec["ok"] and state:
                cfg = load_config(root)
                spec_rel = to_spec_rel(spec["dir"], root)
                extra_labels = cfg["config"]["extraLabels"] if cfg["ok"] else []
                by_status = {s["id"]: s for s in plan_story_statuses(spec, state, spec_rel, extra_labels)}
                for story in out["stories"]:
                    status = by_status[story["id"]]
                    story["status"] = status["status"]
                    story["changedSections"] = status["changedSections"]
                    if status["status"] == "legacy":
                        story["legacyChanged"] = status["legacyChanged"]
                saved = state["stories"]
                out["removed"] = [
                    {
                        "id": i, "key": saved[i].get("key"), "title": saved[i].get("title"),
                        "alreadyFlagged": saved[i].get("status") == "removed",
                    }
                    for i in removed_story_ids(state, spec) if saved[i].get("manualAction") != "handled"
                ]
                out["linkRemovals"] = [
                    {"blocker": link["blocker"], "dependent": link["dependent"]}
                    for link in stale_links(state, spec) if link.get("status") != "pending"
                ]
                for rename in detect_renames(state, spec):
                    out["warnings"].append(rename_warning(rename))
            emit(out, lambda: _print_plan(say, spec, out))
            return 0 if spec["ok"] else 1

        # ---- network ----
        env = load_config(root)
        if not env["ok"]:
            raise Stop(
                env.get("error") or (
                    f"Missing in {env['envPath']}{'' if env['exists'] else ' (file not found)'}: {', '.join(env['missing'])}. "
                    f"Add them to .env at the project root; env.example in the skill folder lists the keys."
                ),
                {"missing": env["missing"]},
            )
        config = env["config"]

        def on_retry(info):
            path = info["path"].split("?")[0]
            say(f"    retry 1/1 in {round(info['waitMs'] / 1000)}s … ({info['method']} {path}: {info['error']})")

        client = create_jira_client(**config, transport=transport, sleep=sleep, onRetry=on_retry)
        api = JiraApi(client)
        base_url = config["baseUrl"]

        if cmd == "check":
            r = api.myself()
            if not r["ok"]:
                if r.get("status") in (401, 403):
                    raise Stop(f"Jira refused the credentials ({r['status']}). Check JIRA_EMAIL / JIRA_API_TOKEN in .env.")
                raise Stop(f"Could not reach Jira at {host_of(base_url)}: {r.get('error')}")
            data = r.get("data") if isinstance(r.get("data"), dict) else {}
            name = data.get("displayName") or data.get("emailAddress") or "unknown user"
            emit(
                {"ok": True, "displayName": name, "host": host_of(base_url), "baseUrl": base_url},
                lambda: say(f"✔ Auth: {name} @ {host_of(base_url)}"),
            )
            return 0

        if cmd == "projects":
            r = api.search_projects()
            if not r["ok"]:
                raise Stop(f"Could not list projects: {r.get('error')}")
            if not r["data"]:
                raise Stop("Your account cannot create issues in any project", {"projects": []})

            def print_projects():
                say(f"Projects you can create issues in ({len(r['data'])}):")
                for number, project in enumerate(r["data"], start=1):
                    say(f"  {number}. {project['key']}  {project['name']}")

            emit({"ok": True, "projects": r["data"]}, print_projects)
            return 0

        if cmd == "epic":
            if not opts.get("key"):
                raise Stop("epic needs --key <KEY>")
            epic = resolve_epic(api, str(opts["key"]).strip().upper(), config)
            if not epic["ok"]:
                raise Stop(epic["error"])
            emit(
                {"ok": True, "key": epic["key"], "summary": epic["summary"], "project": epic["project"], "url": f"{base_url}/browse/{epic['key']}"},
                lambda: say(f'✔ Epic: {epic["key"]} "{epic["summary"]}" in project {epic["project"]}'),
            )
            return 0

        if cmd == "create-epic":
            if not opts.get("project"):
                raise Stop("create-epic needs --project <KEY>")
            project = str(opts["project"]).strip().upper()
            spec = _require_spec(opts)
            if not spec["ok"]:
                raise Stop("Spec has errors; run plan first", {"errors": spec["errors"]})
            spec_rel = to_spec_rel(spec["dir"], root)
            loaded = load_state(spec["dir"])
            if not loaded["ok"]:
                raise Stop(loaded["error"])
            state = loaded["state"]
            saved_epic = (state or {}).get("epic") or {}
            if saved_epic.get("key"):
                if saved_epic.get("createdBySync") and (not state.get("project") or state["project"] == project):
                    emit(
                        {"ok": True, "key": saved_epic["key"], "reused": True, "url": f"{base_url}/browse/{saved_epic['key']}"},
                        lambda: say(f"✔ Epic {saved_epic['key']} was created by an earlier run; reusing it"),
                    )
                    return 0
                raise Stop(f"This spec was synced to {saved_epic['key']}; pass epic={saved_epic['key']} or delete jira-sync.json")
            if state and any(s.get("key") for s in state["stories"].values()):
                raise Stop(f"This spec was synced to project {state.get('project')} with no epic; run without an epic or delete jira-sync.json")
            issue_type = lookup_issue_type(api, project, config["epicType"])
            if not issue_type["ok"]:
                raise Stop(issue_type["error"])
            required = check_required_fields(api, project, issue_type["type"])
            if not required["ok"]:
                raise Stop(required["error"])
            label = epic_label(spec["folderName"])
            fields = {
                "project": {"key": project},
                "issuetype": {"id": issue_type["type"]["id"]},
                "summary": build_summary(spec["title"], lambda w: say(f"! {w}")),
                "description": build_epic_description(spec, spec_rel),
                "labels": [*build_labels(spec["folderName"], config["extraLabels"]), label],
            }
            if opts.get("dry-run"):
                found = api.find_by_label(label)
                existing = found.get("data") if found["ok"] else None

                def print_dry_run():
                    if existing:
                        say(f"(dry run) would reuse epic {existing} (found by label {label})")
                    else:
                        say(f'(dry run) would create epic "{fields["summary"]}" in {project} [labels: {", ".join(fields["labels"])}]')

                emit(
                    {"ok": True, "key": existing, "dryRun": True, "wouldReuse": bool(existing), "summary": fields["summary"], "project": project},
                    print_dry_run,
                )
                return 0
            r = api.create_issue_guarded(fields, label)
            new_key = (r.get("data") or {}).get("key") if r["ok"] else None
            if not new_key:
                raise Stop(f"Could not create the epic: {'Jira returned no key' if r['ok'] else r.get('error')}")
            reused = bool(r.get("reused"))
            new_state = state or empty_state(spec_rel, base_url)
            new_state["project"] = project
            new_state["jiraBaseUrl"] = base_url
            new_state["epic"] = {"key": new_key, "createdBySync": True, **({"reused": True} if reused else {})}
            save_state(spec["dir"], new_state)

            def print_created():
                if reused:
                    say(f"✔ Epic {new_key} found by label {label}; reusing it")
                else:
                    say(f'✔ Epic created: {new_key} "{fields["summary"]}" in {project}')

            emit({"ok": True, "key": new_key, "reused": reused, "url": f"{base_url}/browse/{new_key}"}, print_created)
            return 0

        if cmd == "sync":
            spec = _require_spec(opts)
            if not spec["ok"]:
                raise Stop("Spec has errors; run plan first", {"errors": spec["errors"]})
            epic_arg, project_arg = opts.get("epic"), opts.get("project")
            if not epic_arg and not project_arg and spec.get("epic"):
                # no target given: the epic frontmatter snap-spec wrote is the default
                epic_arg = spec["epic"]
                say(f"✔ Epic {epic_arg} taken from the SPEC.md frontmatter")
            if not epic_arg and not project_arg:
                raise Stop("sync needs --epic <KEY> or --project <KEY> (or an epic: line in the SPEC.md frontmatter)")
            spec_rel = to_spec_rel(spec["dir"], root)
            say(f"✔ Spec: {len(spec['stories'])} stories, order {' → '.join(spec['order'])}")
            result = run_sync(
                api=api,
                config=config,
                spec=spec,
                spec_rel=spec_rel,
                target={
                    "epic": str(epic_arg).strip().upper() if epic_arg else None,
                    "project": str(project_arg).strip().upper() if project_arg else None,
                },
                dry_run=bool(opts.get("dry-run")),
                recreate_missing=bool(opts.get("recreate-missing")),
                force_update=bool(opts.get("force-update")),
                no_update=bool(opts.get("no-update")),
                comments=config["comments"] and not opts.get("no-comments"),
                write_back=not opts.get("no-write-back"),
                log=say,
            )
            if result["exitCode"] == 1:
                raise Stop(result["error"])
            if as_json:
                emit({"ok": result["exitCode"] == 0, "exitCode": result["exitCode"], **result["summary"]})
            else:
                say("")
                say(result["consoleText"])
            return result["exitCode"]
        return 1
    except Stop as err:
        if as_json:
            stdout.write(json_text({"ok": False, "error": err.message, **err.extra}) + "\n")
        else:
            stderr.write(f"✖ {err.message}\n")
            for problem in err.extra.get("errors") or []:
                stderr.write(f"  - {problem}\n")
        return 1
    except Exception as err:  # noqa: BLE001 - report, never show a traceback to the user
        message = f"Unexpected error: {err}"
        if as_json:
            stdout.write(json_text({"ok": False, "error": message}) + "\n")
        else:
            stderr.write(f"✖ {message}\n")
        return 1


def _require_spec(opts):
    spec_arg = opts.get("spec")
    if not spec_arg or spec_arg is True:
        raise Stop("Missing --spec <spec folder>")
    directory = resolve_spec_dir(str(spec_arg))
    if not directory:
        raise Stop(f"Spec path not found: {spec_arg}")
    return parse_spec(directory)


def _plan_json(spec, root, state_info):
    return {
        "ok": spec["ok"],
        "spec": {
            "dir": to_spec_rel(spec["dir"], root), "folderName": spec["folderName"], "title": spec["title"], "summary": spec["summary"],
            # only when SPEC.md names one: the epic frontmatter written by snap-spec
            **({"epic": spec["epic"]} if spec.get("epic") else {}),
        },
        "order": spec["order"],
        "stories": [
            {"id": s["id"], "title": s["title"], "blockedBy": s["blockedBy"], "dependencyReasons": s["depRefs"]}
            for s in spec["stories"]
        ],
        "links": link_pairs(spec["stories"], spec["order"]) if spec["ok"] else [],
        "errors": spec["errors"],
        "warnings": spec["warnings"],
        "state": state_info,
    }


def _print_plan(say, spec, out):
    if not spec["ok"]:
        say(f"✖ Spec has {len(spec['errors'])} problem(s); nothing was sent to Jira:")
        for problem in spec["errors"]:
            say(f"  - {problem}")
    else:
        say(f"✔ Spec: {len(spec['stories'])} stories, order {' → '.join(spec['order'])}")
        say(f"  Epic title: {spec['title']}")
        if spec.get("epic"):
            say(f"  Epic (SPEC.md frontmatter): {spec['epic']}")
        by_id = {s["id"]: s for s in spec["stories"]}
        width = max([len(s["title"]) for s in spec["stories"]] + [5])
        info = {s["id"]: s for s in out["stories"]}
        has_status = any(s.get("status") for s in out["stories"])
        say(f"  {'ID'.ljust(4)}{'Title'.ljust(width + 2)}{'Status'.ljust(11) if has_status else ''}Blocked by")
        for story_id in spec["order"]:
            story = by_id[story_id]
            entry = info[story_id]
            shown = ""
            if has_status:
                if entry["status"] == "changed":
                    shown = f"changed: {', '.join(entry['changedSections'])}"
                elif entry["status"] == "legacy":
                    note = " (spec newer than last sync; Jira edits cannot be detected)" if entry.get("legacyChanged") else ""
                    shown = f"legacy{note}"
                else:
                    shown = entry["status"]
                shown = shown.ljust(11) + "  "
            blocked = ", ".join(story["blockedBy"]) if story["blockedBy"] else "—"
            say(f"  {story_id.ljust(4)}{story['title'].ljust(width + 2)}{shown}{blocked}")
        for removed in out.get("removed") or []:
            action = "stay flagged" if removed["alreadyFlagged"] else "be labelled no-longer-in-spec"
            say(f'  Removed from spec: Story {removed["id"]} "{removed["title"]}" ({removed["key"]}) will {action}; you close or delete it')
        for link in out.get("linkRemovals") or []:
            say(f"  Link no longer in spec: Story {link['blocker']} blocks Story {link['dependent']} will be removed from Jira")
    for warning in out["warnings"]:
        say(f"! {warning}")
    state = out.get("state")
    if state:
        epic = f", epic {state['epic']['key']}" if state.get("epic") else ""
        say(f"  Saved sync: project {state['project']}{epic}, {state['synced']} stories already in Jira")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        # The output uses characters such as ✔ and →; a Windows console defaults to a code page without them.
        stream.reconfigure(encoding="utf-8", newline="\n")
    sys.exit(main(sys.argv[1:]))
