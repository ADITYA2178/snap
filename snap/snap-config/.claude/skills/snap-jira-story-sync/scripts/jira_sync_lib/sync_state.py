"""jira-sync.json read/write. Writes go to a temp file that is then renamed over the
old one, so an interrupted write never leaves a half-written file."""

import json
import os

from .util import json_text, ordered_keys, read_text, write_text_atomic

STATE_FILE = "jira-sync.json"


def state_path(spec_dir):
    return os.path.join(spec_dir, STATE_FILE)


def empty_state(spec, jira_base_url, project=None, epic=None):
    return {
        "version": 2, "spec": spec, "jiraBaseUrl": jira_base_url, "project": project, "epic": epic,
        "stories": {}, "links": [], "history": [], "lastRun": None,
    }


def load_state(spec_dir):
    """-> {ok: True, state: dict|None} | {ok: False, error}"""
    path = state_path(spec_dir)
    if not os.path.exists(path):
        return {"ok": True, "state": None}
    try:
        state = json.loads(read_text(path))
    except (OSError, ValueError) as err:
        return {"ok": False, "error": f"{STATE_FILE} is not valid JSON ({err}); move it aside and re-run"}
    version = state.get("version") if isinstance(state, dict) else None
    if isinstance(version, bool) or version not in (1, 2):
        return {"ok": False, "error": f"{STATE_FILE} has an unknown format (expected version 1 or 2); move it aside and re-run"}
    return {"ok": True, "state": migrate_state(state)}


def migrate_state(state):
    """v1 -> v2, in memory only (the file on disk changes only when a run saves).

    Links a v1 run recorded were made by this skill, so they get createdBySync: true;
    linkType is filled in by the sync run once it knows the Jira link type name.
    """
    if state.get("stories") is None:
        state["stories"] = {}
    if state.get("links") is None:
        state["links"] = []
    if state["version"] == 1:
        for link in state["links"]:
            if link.get("createdBySync") is None:
                link["createdBySync"] = True
            if link.get("linkType") is None:
                link["linkType"] = None
        state["version"] = 2
    if state.get("history") is None:
        state["history"] = []
    return state


def add_history(state, at, event, id=None, key=None, detail=""):
    if state.get("history") is None:
        state["history"] = []
    state["history"].append({"at": at, "event": event, "id": id, "key": key, "detail": detail})


def save_state(spec_dir, state):
    stories = state.get("stories") or {}
    out = {**state, "stories": {k: stories[k] for k in ordered_keys(stories)}}
    write_text_atomic(state_path(spec_dir), json_text(out) + "\n")


def upsert_link(state, blocker, dependent, fields):
    entry = {"blocker": blocker, "dependent": dependent, **fields}
    for i, link in enumerate(state["links"]):
        if link.get("blocker") == blocker and link.get("dependent") == dependent:
            state["links"][i] = entry
            return entry
    state["links"].append(entry)
    return entry


def find_link(state, blocker, dependent):
    for link in state["links"]:
        if link.get("blocker") == blocker and link.get("dependent") == dependent:
            return link
    return None
