"""Target checks, issue content and the main sync loop.

Talks to Jira only through the api object from jira_client.py, so tests can stub it.
"""

import hashlib
import json
import os
import re

from .adf import doc, heading, link, markdown_to_blocks, paragraph, text
from .jira_client import enc, find_link_id, has_link_between, status_category_of
from .report import REPORT_FILE, format_console, write_report
from .spec_parser import KNOWN_SECTIONS, REF_RE
from .sync_state import STATE_FILE, add_history, empty_state, find_link, load_state, save_state, upsert_link
from .util import iso, ordered_keys, parse_iso_ms, utc_now
from .writeback import write_jira_ids

SUMMARY_MAX = 255
_ALLOWED_REQUIRED = {"summary", "project", "issuetype", "parent", "description", "reporter", "labels"}


def _noop(*_args):
    return None


# ---------------- content ----------------


def _label_safe(value):
    return re.sub(r"\s+", "-", str(value).strip())


def build_labels(folder_name, extra=()):
    out = []
    for label in ["snap", folder_name, *extra]:
        value = _label_safe(label)
        if value and value not in out:
            out.append(value)
    return out


def story_label(folder_name, story_id):
    """Idempotency label: found by search before any create."""
    return f"snap-{_label_safe(folder_name)}-s{_label_safe(story_id)}"


def epic_label(folder_name):
    return f"snap-{_label_safe(folder_name)}-epic"


def build_summary(title, warn=_noop):
    value = re.sub(r"\s+", " ", "" if title is None else str(title)).strip()
    if len(value) <= SUMMARY_MAX:
        return value
    warn(f'Summary cut to {SUMMARY_MAX} characters: "{value[:40]}…"')
    return value[:SUMMARY_MAX - 1] + "…"


def annotate_dependencies(dep_text, key_of):
    """ "Story 1 for X; Stories 2 and 3" -> "Story 1 (TRAVEL-101) for X; Stories 2 (TRAVEL-102) and 3 (TRAVEL-103)" """

    def annotate_id(match):
        key = key_of(match.group(0))
        return f"{match.group(0)} ({key})" if key else match.group(0)

    def annotate_ref(match):
        whole, ids = match.group(0), match.group(1)
        return whole[:len(whole) - len(ids)] + re.sub(r"[0-9]+(?:\.[0-9]+)?", annotate_id, ids)

    return REF_RE.sub(annotate_ref, "" if dep_text is None else str(dep_text))


_SCENARIO_LINE = re.compile(r"^(?:_([^_]+)_|\*([^*]+)\*)$")


def _acceptance_to_markdown(value):
    # each line its own paragraph; "_Scenario 1_" lines become headings
    out = []
    for line in value.replace("\r\n", "\n").split("\n"):
        line = line.strip()
        if not line:
            continue
        match = _SCENARIO_LINE.match(line)
        out.append(f"### {match.group(1) if match.group(1) is not None else match.group(2)}" if match else line)
    return "\n\n".join(out)


def build_story_description(story, spec_rel, key_of=_noop):
    """ADF description for a story: known sections in a fixed order, then any other sections, then the footer."""
    blocks = []
    by_name = {}
    others = []
    for section in story["sections"]:
        if section["name"] and section["name"] in KNOWN_SECTIONS and section["name"] not in by_name:
            by_name[section["name"]] = section
        else:
            others.append(section)

    def add(name, markdown):
        body = markdown_to_blocks(markdown)
        if not body:
            return
        if name:
            blocks.append(heading(2, [text(name)]))
        blocks.extend(body)

    # text before the first section heading, if any
    for section in others:
        if section["name"] is None:
            add(None, section["text"])
    for name in KNOWN_SECTIONS:
        section = by_name.get(name)
        if not section:
            continue
        if name == "Acceptance Criteria":
            add(name, _acceptance_to_markdown(section["text"]))
        elif name == "Dependencies":
            add(name, annotate_dependencies(section["text"], key_of))
        else:
            add(name, section["text"])
    for section in others:
        if section["name"] is not None:
            add(section["name"], section["text"])
    blocks.append({"type": "rule"})
    blocks.append(paragraph([text(f"Source: {spec_rel}/stories-functional.md · Story {story['id']} · synced by snap-jira-story-sync")]))
    return doc(blocks)


def build_epic_description(spec, spec_rel):
    blocks = markdown_to_blocks(spec["summary"]) if spec.get("summary") else []
    blocks.append(paragraph([text(f"Source: {spec_rel}/SPEC.md · synced by snap-jira-story-sync")]))
    return doc(blocks)


# ---------------- comments ----------------
# Comments are written for the people reading Jira. The last line of each carries a marker, which
# add_comment_guarded looks for before it retries, so a lost response never doubles a comment.


def story_comment_marker(spec_rel, story_id):
    return f"snap-jira-story-sync · {spec_rel} · Story {story_id}"


def epic_comment_marker(spec_rel):
    return f"snap-jira-story-sync · {spec_rel} · epic"


def build_story_comment(spec_rel, story_id):
    return doc([
        paragraph([text("Created and added by SNAP.")]),
        paragraph([text(f"Source: {spec_rel}/stories-functional.md · Story {story_id}")]),
        paragraph([text(story_comment_marker(spec_rel, story_id))]),
    ])


def build_epic_comment(spec_rel, base_url, stories):
    """The one comment on the epic: the stories SNAP created in it, with links.

    stories: [{id, key, title}] in spec order.
    """
    items = [
        [text(f"Story {s['id']} {s['title']} → "), link(s["key"], f"{base_url}/browse/{s['key']}")]
        for s in stories
    ]
    return doc([
        paragraph([text(f"Stories created and added by SNAP from {spec_rel} ({len(stories)}):")]),
        {"type": "bulletList", "content": [{"type": "listItem", "content": [paragraph(parts)]} for parts in items]},
        paragraph([text(epic_comment_marker(spec_rel))]),
    ])


# ---------------- lookups ----------------


def _fields_of(result):
    data = result.get("data")
    fields = data.get("fields") if isinstance(data, dict) else None
    return fields if isinstance(fields, dict) else {}


def _lower(value):
    return str("" if value is None else value).lower()


def resolve_epic(api, key, config):
    r = api.get_issue(key, "issuetype,project,summary")
    if not r["ok"]:
        if r.get("status") == 404:
            return {"ok": False, "error": f"Issue {key} not found (or you cannot see it)"}
        return {"ok": False, "error": f"Could not read {key}: {r.get('error')}"}
    fields = _fields_of(r)
    issue_type = fields.get("issuetype") or {}
    found_key = (r.get("data") or {}).get("key") or key
    is_epic = issue_type.get("hierarchyLevel") == 1 or _lower(issue_type.get("name")) == config["epicType"].lower()
    if not is_epic:
        return {"ok": False, "error": f"{found_key} is a {issue_type.get('name') or 'non-epic issue'}, not an epic"}
    return {"ok": True, "key": found_key, "summary": fields.get("summary") or "", "project": (fields.get("project") or {}).get("key")}


def lookup_issue_type(api, project_key, type_name):
    r = api.issue_types(project_key)
    if not r["ok"]:
        return {"ok": False, "error": f"Could not read issue types for {project_key}: {r.get('error')}"}
    types = r.get("data") or []
    hit = next((t for t in types if _lower(t.get("name")) == type_name.lower()), None)
    if not hit:
        available = ", ".join(str(t.get("name")) for t in types) or "none"
        return {"ok": False, "error": f'Project {project_key} has no "{type_name}" issue type. Available: {available}'}
    return {"ok": True, "type": {"id": str(hit.get("id")), "name": hit.get("name")}}


def check_required_fields(api, project_key, issue_type):
    r = api.issue_type_fields(project_key, issue_type["id"])
    if not r["ok"]:
        return {"ok": False, "error": f"Could not read fields for {issue_type['name']} in {project_key}: {r.get('error')}"}
    blocking = [
        f for f in (r.get("data") or [])
        if f.get("required") and not f.get("hasDefaultValue")
        and _lower(f.get("fieldId") if f.get("fieldId") is not None else f.get("key")) not in _ALLOWED_REQUIRED
    ]
    if blocking:
        names = ", ".join(str(f.get("name") if f.get("name") is not None else f.get("fieldId")) for f in blocking)
        return {"ok": False, "error": f"{issue_type['name']} in {project_key} requires field(s) with no default: {names}"}
    return {"ok": True}


def lookup_link_type(api, wanted):
    r = api.link_types()
    if not r["ok"]:
        return {"ok": False, "error": f"Could not read issue link types: {r.get('error')}"}
    types = r.get("data") or []
    hit = next((t for t in types if _lower(t.get("name")) == wanted.lower()), None)
    if hit:
        return {"ok": True, "name": hit.get("name")}
    relates = next((t for t in types if _lower(t.get("name")) == "relates"), None)
    if relates:
        return {"ok": True, "name": relates.get("name"), "warning": f'Link type "{wanted}" not found; using "{relates.get("name")}" instead'}
    available = ", ".join(str(t.get("name")) for t in types)
    return {"ok": False, "error": f'Link type "{wanted}" not found and no "Relates" type exists. Available: {available}'}


def _mismatch_error(state, target, base_url):
    if state.get("jiraBaseUrl") and state["jiraBaseUrl"] != base_url:
        return (
            f"This spec was synced to {state['jiraBaseUrl']}, but .env points to {base_url}. "
            f"Point JIRA_BASE_URL back, or delete jira-sync.json to start over."
        )
    saved_epic = (state.get("epic") or {}).get("key")
    want_epic = target.get("epic")
    if saved_epic and saved_epic != want_epic:
        return f"This spec was synced to {saved_epic}; pass epic={saved_epic} or delete jira-sync.json"
    has_keys = any(s.get("key") for s in state["stories"].values())
    if not saved_epic and want_epic and state.get("project") and has_keys:
        return (
            f"This spec was synced to project {state['project']} with no epic; "
            f"run without epic= (project {state['project']}) or delete jira-sync.json"
        )
    if state.get("project") and target.get("project") and state["project"] != target["project"]:
        return f"This spec was synced to project {state['project']}; use project {state['project']} or delete jira-sync.json"
    return None


# ---------------- change detection (re-run after a spec change) ----------------

REMOVED_LABEL = "no-longer-in-spec"
_TOMBSTONE_FIELDS = ["removedAt", "labelled", "labelError", "manualAction", "resolvedAt", "resolvedHow"]
_ISSUE_FIELDS = "summary,description,labels,status,issuelinks"
_PARSED_FILES = {"SPEC.md", "stories.yaml", "stories-functional.md"}  # the files the parser reads


def _canonical(value):
    """JSON with sorted object keys, so equal content always hashes equally."""
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(_canonical(v) for v in value) + "]"
    if isinstance(value, dict):
        return "{" + ",".join(f"{json.dumps(k, ensure_ascii=False)}:{_canonical(value[k])}" for k in sorted(value)) + "}"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return json.dumps(value, ensure_ascii=False)


def hash_of(value):
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def compute_story_content(story, spec_rel, folder_name, key_of=_noop, extra_labels=(), warn=_noop):
    """What a create would send for a story, plus hashes of it.

    Hashes cover what is sent (summary, description JSON, labels), so a changed blocker
    key in the Dependencies text changes the hash.
    """
    summary = build_summary(story["title"], warn)
    description = build_story_description(story, spec_rel, key_of)
    labels = [*build_labels(folder_name, extra_labels), story_label(folder_name, story["id"])]
    section_hashes = {"__title": hash_of(summary), "__labels": hash_of(labels)}
    for section in story["sections"]:
        name = section["name"] if section["name"] is not None else "(intro)"
        body = annotate_dependencies(section["text"], key_of) if section["name"] == "Dependencies" else section["text"]
        section_hashes[name] = hash_of(section_hashes.get(name, "") + body)
    return {
        "summary": summary, "description": description, "labels": labels,
        "contentHash": hash_of({"summary": summary, "description": description, "labels": labels}),
        "sectionHashes": section_hashes,
    }


def changed_section_names(old_hashes, new_hashes):
    """Names of the parts that differ between two sectionHashes maps, in a readable form."""
    old_hashes = old_hashes or {}
    names = [k for k in new_hashes if old_hashes.get(k) != new_hashes[k]]
    names.extend(k for k in old_hashes if k not in new_hashes)
    readable = {"__title": "Title", "__labels": "Labels"}
    out = [readable.get(k, k) for k in names]
    return out if out else ["Description"]


def spec_changed_since(directory, synced_at):
    """True when any spec file (not our own state/report) was modified after `synced_at`;
    an unknown synced_at counts as changed."""
    since = parse_iso_ms(synced_at)
    if since is None:
        return True
    try:
        for name in os.listdir(directory):
            if name not in _PARSED_FILES:
                continue
            path = os.path.join(directory, name)
            if os.path.isfile(path) and os.stat(path).st_mtime * 1000 > since:
                return True
        return False
    except OSError:
        return True


def _jira_text_hash(fields):
    """What conflict detection compares: the Jira summary and description together."""
    fields = fields or {}
    return hash_of({"summary": fields.get("summary"), "description": fields.get("description")})


def _has_key(record):
    return bool(record and record.get("key"))


def _is_tombstone(record):
    return bool(record) and record.get("status") == "removed"


def _clear_tombstone(record):
    for field in _TOMBSTONE_FIELDS:
        record.pop(field, None)


def removed_story_ids(state, spec):
    """Story ids in state with a Jira key that the spec no longer has."""
    in_spec = {s["id"] for s in spec["stories"]}
    stories = (state or {}).get("stories") or {}
    return [i for i in ordered_keys(stories) if i not in in_spec and _has_key(stories[i])]


def stale_links(state, spec):
    """Links this skill created that the spec no longer asks for (pending ones included: they are just dropped)."""
    wanted = {f"{b}>{s['id']}" for s in spec["stories"] for b in s["blockedBy"]}
    return [
        link for link in ((state or {}).get("links") or [])
        if f"{link.get('blocker')}>{link.get('dependent')}" not in wanted
        and (link.get("status") == "pending" or link.get("createdBySync") is True)
    ]


def detect_renames(state, spec):
    """A removed story whose title matches a story new to Jira: probably a rename, not a removal."""

    def norm(title):
        return re.sub(r"\s+", " ", "" if title is None else str(title)).strip().lower()

    stories = (state or {}).get("stories") or {}
    fresh = [s for s in spec["stories"] if not _has_key(stories.get(s["id"]))]
    out = []
    for story_id in removed_story_ids(state, spec):
        record = stories[story_id]
        if _is_tombstone(record) or record.get("status") == "missing":
            continue
        hit = next((s for s in fresh if norm(s["title"]) == norm(record.get("title"))), None)
        if hit:
            out.append({"removedId": story_id, "removedKey": record["key"], "title": record.get("title"), "newId": hit["id"]})
    return out


def rename_warning(rename):
    return (
        f'Story {rename["removedId"]} "{rename["title"]}" ({rename["removedKey"]}) is gone from the spec and '
        f'Story {rename["newId"]} has the same title: if it was renumbered, {rename["removedKey"]} will be flagged '
        f'{REMOVED_LABEL} and Story {rename["newId"]} created as a new issue; rename or close {rename["removedKey"]} by hand'
    )


def plan_story_statuses(spec, state, spec_rel, extra_labels=()):
    """Per-story plan status without touching the network (used by the plan subcommand)."""
    stories = (state or {}).get("stories") or {}

    def key_of(story_id):
        return (stories.get(story_id) or {}).get("key")

    out = []
    for story in spec["stories"]:
        record = stories.get(story["id"])
        if not _has_key(record) or record.get("status") == "missing":
            out.append({"id": story["id"], "status": "new", "changedSections": []})
            continue
        content = compute_story_content(story, spec_rel, spec["folderName"], key_of, extra_labels)
        if _is_tombstone(record):
            out.append({"id": story["id"], "status": "changed", "changedSections": ["returns to the spec"]})
        elif not record.get("contentHash"):
            out.append({
                "id": story["id"], "status": "legacy", "changedSections": [],
                "legacyChanged": spec_changed_since(spec["dir"], record.get("syncedAt")),
            })
        elif record["contentHash"] == content["contentHash"]:
            out.append({"id": story["id"], "status": "unchanged", "changedSections": []})
        else:
            out.append({
                "id": story["id"], "status": "changed",
                "changedSections": changed_section_names(record.get("sectionHashes"), content["sectionHashes"]),
            })
    return out


# ---------------- main loop ----------------


def _pick(source, keys):
    return {k: source[k] for k in keys if k in source}


def run_sync(
    api, config, spec, spec_rel, target, dry_run=False, recreate_missing=False, force_update=False,
    no_update=False, comments=True, write_back=True, log=print, now=utc_now,
):
    """
    api          high-level Jira api (JiraApi or a stub)
    config       from env.py
    spec         from parse_spec (must be ok)
    spec_rel     spec folder relative to the project root, forward slashes
    target       {epic?, project?}
    force_update overwrite stories edited in Jira since the last sync
    no_update    create-only: no update, link removal or labelling
    comments     add the "created and added by SNAP" comments (a story it creates, and the epic)
    write_back   write each story's Jira key into stories-functional.md
    -> {exitCode: 0|1|2, error?, summary?, consoleText?}
    """
    started_at = iso(now())
    spec_dir = spec["dir"]

    def stop(error):
        return {"exitCode": 1, "error": error}

    loaded = load_state(spec_dir)
    if not loaded["ok"]:
        return stop(loaded["error"])
    state = loaded["state"]

    # target
    project = target.get("project")
    epic_key = target.get("epic")
    if epic_key:
        epic = resolve_epic(api, epic_key, config)
        if not epic["ok"]:
            return stop(epic["error"])
        epic_key = epic["key"]
        if project and epic["project"] and project != epic["project"]:
            return stop(f"Epic {epic_key} is in project {epic['project']}, not {project}")
        project = epic["project"]
    if not project:
        return stop("No target: pass --epic <KEY> or --project <KEY>")
    if state:
        mismatch = _mismatch_error(state, {"epic": epic_key, "project": project}, config["baseUrl"])
        if mismatch:
            return stop(mismatch)

    # lookups, once
    story_type = lookup_issue_type(api, project, config["storyType"])
    if not story_type["ok"]:
        return stop(story_type["error"])
    required = check_required_fields(api, project, story_type["type"])
    if not required["ok"]:
        return stop(required["error"])
    link_type = lookup_link_type(api, config["blocksLinkType"])
    if not link_type["ok"]:
        return stop(link_type["error"])
    if link_type.get("warning"):
        log(f"! {link_type['warning']}")

    log(
        f"✔ Target: project {project}{f', epic {epic_key}' if epic_key else ', no epic'}"
        f"{' (dry run: nothing is sent or saved)' if dry_run else ''}"
    )

    had_state = bool(state)
    if not state:
        state = empty_state(spec_rel, config["baseUrl"])
    state["spec"] = spec_rel
    state["jiraBaseUrl"] = config["baseUrl"]
    state["project"] = project
    if epic_key and (state.get("epic") or {}).get("key") != epic_key:
        state["epic"] = {"key": epic_key, "createdBySync": False}
    if not epic_key:
        state["epic"] = None
    for link in state["links"]:
        if link.get("linkType") is None:
            link["linkType"] = link_type["name"]  # v1 links: the link type the skill uses today

    def persist():
        if not dry_run:
            save_state(spec_dir, state)

    def stamp():
        return iso(now())

    by_id = {s["id"]: s for s in spec["stories"]}
    keys = {}  # id -> key valid in Jira this run
    row_status = {}
    missing = []
    write_failures = []  # failed updates, label writes, link deletes (after their retry)
    action_needed = []  # things only the user can do, reported every run until handled
    handled = []  # removed stories the user dealt with
    updated_now = []  # {id, key, sections}
    links_removed = []
    removed_now = []
    would_flag = []
    would_remove_links = []
    epic_updated = False
    epic_mode = {"mode": "parent", "field": None}
    created_now_list = []  # {id, key, title}: stories this run created
    commented = []  # story ids that got their comment this run
    comment_failures = []  # {id, key, error}: comments that could not be added (a story's is retried next run)
    epic_commented = False

    def comment_on_story(story_id, key):
        """Add the 'created and added by SNAP' comment. A failure never fails the sync: it is
        remembered in the saved state and tried again on the next run."""
        record = state["stories"][story_id]
        r = api.add_comment_guarded(key, build_story_comment(spec_rel, story_id), story_comment_marker(spec_rel, story_id))
        if r["ok"]:
            record.pop("commentPending", None)
            record.pop("commentError", None)
            record["commentedAt"] = stamp()
            commented.append(story_id)
            persist()
            return True
        record["commentPending"] = True
        record["commentError"] = r.get("error")
        persist()
        comment_failures.append({"id": story_id, "key": key, "error": r.get("error") or ""})
        log(f"! Story {story_id}: could not comment on {key}: {r.get('error')}; it will be tried again on the next run")
        return False

    def key_of(story_id):
        return keys.get(story_id) or (state["stories"].get(story_id) or {}).get("key")

    def content_of(story, warn):
        return compute_story_content(story, spec_rel, spec["folderName"], key_of, config["extraLabels"], warn)

    def browse(key):
        return f"{config['baseUrl']}/browse/{key}"

    if had_state:
        for rename in detect_renames(state, spec):
            log(f"! {rename_warning(rename)}")

    def create_story(fields, label):
        def with_epic(base):
            if not epic_key:
                return base
            if epic_mode["mode"] == "legacy":
                return {**base, epic_mode["field"]: epic_key}
            return {**base, "parent": {"key": epic_key}}

        r = api.create_issue_guarded(with_epic(fields), label)
        mentions_parent = (
            not r["ok"] and epic_key and epic_mode["mode"] == "parent"
            and ("parent" in (r.get("fieldErrors") or {}) or re.search(r"parent", r.get("error") or "", re.I))
        )
        if mentions_parent:
            fr = api.fields()
            candidates = fr.get("data") if fr["ok"] and isinstance(fr.get("data"), list) else []
            field = next(
                (
                    x for x in candidates
                    if isinstance(x, dict) and (
                        (x.get("schema") or {}).get("custom") == "com.pyxis.greenhopper.jira:gh-epic-link"
                        or _lower(x.get("name")) == "epic link"
                    )
                ),
                None,
            )
            if field:
                log(f'! "parent" rejected; using the "{field.get("name")}" field for the epic from now on')
                epic_mode["mode"] = "legacy"
                epic_mode["field"] = field.get("id")
                r = api.create_issue_guarded(with_epic(fields), label)
        return r

    def read_back_hash(key):
        """Hash of the summary and description Jira holds now, or None when it cannot be read."""
        g = api.get_issue(key, "summary,description")
        return _jira_text_hash(_fields_of(g)) if g["ok"] else None

    def conflict_item(item_id, title, key, what):
        return {
            "kind": "conflict",
            "id": item_id,
            "title": title,
            "key": key,
            "url": browse(key),
            "reason": f"{what} was edited in Jira since the last sync, so the spec change was not applied",
            "options": [
                "re-run with --force-update to overwrite the Jira text with the spec",
                "or copy your Jira edits into the spec and re-run",
            ],
        }

    # ---- epic (only one this skill created) ----
    if epic_key and (state.get("epic") or {}).get("createdBySync") and not no_update:
        summary_text = build_summary(spec["title"], lambda w: log(f"! {w}"))
        description = build_epic_description(spec, spec_rel)
        content_hash = hash_of({"summary": summary_text, "description": description})
        g = api.get_issue(epic_key, "summary,description")
        if not g["ok"]:
            log(f"! Epic {epic_key}: could not read it ({g.get('error')}); not updated")
        else:
            jira_hash = _jira_text_hash(_fields_of(g))
            record = state["epic"]
            if not record.get("contentHash"):
                record.update({"contentHash": content_hash, "jiraDescHash": jira_hash})
                persist()
            elif record["contentHash"] != content_hash:
                if record.get("jiraDescHash") and record["jiraDescHash"] != jira_hash and not force_update:
                    action_needed.append(conflict_item("epic", spec["title"], epic_key, f"Epic {epic_key}"))
                    log(f"  Epic {epic_key} → CONFLICT: edited in Jira since the last sync; skipped (use --force-update to overwrite)")
                elif dry_run:
                    epic_updated = True
                    log(f"  Epic {epic_key} → would update")
                else:
                    w = api.update_issue(epic_key, summary_text, description)
                    if w["ok"]:
                        record.update({"contentHash": content_hash, "updatedAt": stamp()})
                        read_hash = read_back_hash(epic_key)
                        if read_hash:
                            record["jiraDescHash"] = read_hash
                        else:
                            record.pop("jiraDescHash", None)
                        persist()
                        epic_updated = True
                        log(f"  Epic {epic_key} → updated")
                    else:
                        write_failures.append({
                            "id": "epic", "what": f"Epic {epic_key}", "title": spec["title"],
                            "error": f"update failed: {w.get('error')}",
                        })

    # ---- stories ----
    for story_id in spec["order"]:
        story = by_id[story_id]
        record = state["stories"].get(story_id)
        issue_links = None
        links_unknown = False
        created_now = False
        line = f"  Story {story_id} → "

        # 1. existing key?
        needs_create = True
        if record and record.get("key"):
            record_key = record["key"]
            r = api.get_issue(record_key, _ISSUE_FIELDS)
            if r["ok"]:
                needs_create = False
                keys[story_id] = record_key
                jira_fields = _fields_of(r)
                issue_links = jira_fields.get("issuelinks") or []
                restoring = _is_tombstone(record) and not no_update
                if not _is_tombstone(record) and record.get("status") != "created":
                    refreshed = {**record, "status": "created"}
                    refreshed.pop("error", None)
                    _clear_tombstone(refreshed)
                    state["stories"][story_id] = refreshed
                    persist()
                row_status[story_id] = "synced"
                line += f"{record_key} (already synced)"

                if comments and not dry_run and not _is_tombstone(record) and state["stories"][story_id].get("commentPending"):
                    if comment_on_story(story_id, record_key):
                        line += " (comment added)"

                if not no_update:
                    current = state["stories"][story_id]
                    content = content_of(story, lambda w, i=story_id: log(f"! Story {i}: {w}"))
                    jira_hash = _jira_text_hash(jira_fields)
                    legacy = False
                    legacy_note = " [legacy state: edits made in Jira cannot be detected]"
                    if restoring:
                        changed = True
                    elif current.get("contentHash"):
                        changed = current["contentHash"] != content["contentHash"]
                    else:
                        changed = spec_changed_since(spec_dir, current.get("syncedAt"))  # legacy state: no hash yet
                        legacy = changed
                    if not changed:
                        if not current.get("contentHash"):
                            # baseline: remember what the spec says now, write nothing
                            state["stories"][story_id] = {
                                **current, "contentHash": content["contentHash"],
                                "sectionHashes": content["sectionHashes"], "jiraDescHash": jira_hash,
                            }
                            persist()
                    else:
                        if restoring:
                            sections = ["returns to the spec"]
                        else:
                            sections = changed_section_names(current.get("sectionHashes"), content["sectionHashes"])
                        shown = ", ".join(sections)
                        edited = bool(current.get("jiraDescHash")) and current["jiraDescHash"] != jira_hash
                        if edited and not force_update:
                            row_status[story_id] = "conflict"
                            action_needed.append(conflict_item(story_id, story["title"], record_key, f"Story {story_id} ({record_key})"))
                            line = (
                                f"  Story {story_id} → {record_key} CONFLICT: edited in Jira since the last sync; "
                                f"skipped (use --force-update to overwrite)"
                            )
                        elif dry_run:
                            row_status[story_id] = "would-update"
                            line = (
                                f"  Story {story_id} → {record_key} would update ({shown})"
                                f"{f' and remove label {REMOVED_LABEL}' if restoring else ''}"
                                f"{' [overwrites edits made in Jira]' if edited else ''}{legacy_note if legacy else ''}"
                            )
                        else:
                            ok = True
                            jira_labels = jira_fields.get("labels") or []
                            if restoring and REMOVED_LABEL in jira_labels:
                                rl = api.remove_label(record_key, REMOVED_LABEL)
                                if not rl["ok"]:
                                    ok = False
                                    row_status[story_id] = "update-failed"
                                    write_failures.append({
                                        "id": story_id, "title": story["title"],
                                        "error": f"could not remove label {REMOVED_LABEL}: {rl.get('error')}",
                                    })
                                    line = f"  Story {story_id} → {record_key} FAILED (could not remove label {REMOVED_LABEL}: {rl.get('error')})"
                            if ok:
                                have = set(jira_labels)
                                w = api.update_issue(
                                    record_key, content["summary"], content["description"],
                                    [label for label in content["labels"] if label not in have],
                                )
                                if not w["ok"]:
                                    row_status[story_id] = "update-failed"
                                    write_failures.append({"id": story_id, "title": story["title"], "error": f"update failed: {w.get('error')}"})
                                    line = f"  Story {story_id} → {record_key} FAILED (update: {w.get('error')})"
                                else:
                                    updated = {
                                        **current, "title": story["title"], "status": "created", "updatedAt": stamp(),
                                        "contentHash": content["contentHash"], "sectionHashes": content["sectionHashes"],
                                    }
                                    updated.pop("error", None)
                                    _clear_tombstone(updated)
                                    read_hash = read_back_hash(record_key)
                                    if read_hash:
                                        updated["jiraDescHash"] = read_hash
                                    else:
                                        updated.pop("jiraDescHash", None)
                                    state["stories"][story_id] = updated
                                    add_history(
                                        state, at=updated["updatedAt"], event="restored" if restoring else "updated",
                                        id=story_id, key=record_key, detail=shown,
                                    )
                                    persist()
                                    row_status[story_id] = "updated"
                                    updated_now.append({"id": story_id, "key": record_key, "sections": sections})
                                    line = (
                                        f"  Story {story_id} → {record_key} updated ({shown})"
                                        f"{f'; label {REMOVED_LABEL} removed' if restoring else ''}"
                                        f"{' [overwrote edits made in Jira]' if edited else ''}{legacy_note if legacy else ''}"
                                    )
            elif r.get("status") == 404:
                if not recreate_missing:
                    needs_create = False
                    state["stories"][story_id] = {**record, "status": "missing", "error": f"{record_key} not found in Jira"}
                    persist()
                    row_status[story_id] = "missing"
                    missing.append({"id": story_id, "key": record_key})
                    line += f"{record_key} MISSING in Jira (deleted?) — not recreated; re-run with --recreate-missing to create it again"
                else:
                    log(f"! Story {story_id}: {record_key} no longer exists in Jira; creating it again")
            else:
                # could not verify: assume it exists, but do not risk duplicate links
                needs_create = False
                keys[story_id] = record_key
                links_unknown = True
                row_status[story_id] = "synced"
                line += f"{record_key} (already synced; could not read links: {r.get('error')})"

        # 2. create
        if needs_create:
            content = content_of(story, lambda w, i=story_id: log(f"! Story {i}: {w}"))
            fields = {
                "project": {"key": project},
                "issuetype": {"id": story_type["type"]["id"]},
                "summary": content["summary"],
                "description": content["description"],
                "labels": content["labels"],
            }
            label = story_label(spec["folderName"], story_id)
            if dry_run:
                found = api.find_by_label(label)
                if found["ok"] and found.get("data"):
                    keys[story_id] = found["data"]
                    row_status[story_id] = "reused"
                    line += f"would reuse {found['data']} (found by label {label})"
                else:
                    row_status[story_id] = "would-create"
                    line += (
                        f'would create "{fields["summary"]}"{f" under {epic_key}" if epic_key else ""} '
                        f'[labels: {", ".join(fields["labels"])}]'
                    )
            else:
                r = create_story(fields, label)
                new_key = (r.get("data") or {}).get("key") if r["ok"] else None
                if new_key:
                    keys[story_id] = new_key
                    entry = {"key": new_key, "title": story["title"], "status": "created", "syncedAt": stamp()}
                    if r.get("reused"):
                        entry["reused"] = True
                    entry["contentHash"] = content["contentHash"]
                    entry["sectionHashes"] = content["sectionHashes"]
                    state["stories"][story_id] = entry
                    persist()
                    if r.get("reused"):
                        # an earlier run made it: its links may already exist; keep what Jira holds
                        # as the baseline, write nothing
                        g = api.get_issue(new_key, "issuelinks,summary,description")
                        if g["ok"]:
                            issue_links = _fields_of(g).get("issuelinks") or []
                            entry["jiraDescHash"] = _jira_text_hash(_fields_of(g))
                        else:
                            links_unknown = True
                        row_status[story_id] = "reused"
                        line += f"{new_key} (found by label {label}, reused)"
                    else:
                        created_now = True
                        read_hash = read_back_hash(new_key)
                        if read_hash:
                            entry["jiraDescHash"] = read_hash
                        row_status[story_id] = "created"
                        line += new_key
                        created_now_list.append({"id": story_id, "key": new_key, "title": story["title"]})
                        if comments and comment_on_story(story_id, new_key):
                            line += " (comment added)"
                    persist()
                else:
                    error = "Jira returned no issue key" if r["ok"] else r.get("error")
                    state["stories"][story_id] = {"key": None, "title": story["title"], "status": "failed", "error": error}
                    persist()
                    row_status[story_id] = "failed"
                    line += f"FAILED ({error})"

        # 3. links, right after the create
        dependent_key = keys.get(story_id)
        linked = []
        pending_here = []
        for blocker_id in story["blockedBy"]:
            blocker_key = keys.get(blocker_id)
            shown_blocker = blocker_key or f"Story {blocker_id}"

            def set_pending(error, b=blocker_id, shown=shown_blocker):
                if not dry_run:
                    upsert_link(state, b, story_id, {"status": "pending", "error": error})
                    persist()
                pending_here.append(shown)

            if dry_run and "would-create" in (row_status.get(story_id), row_status.get(blocker_id)):
                linked.append(shown_blocker)
                continue
            if not dependent_key:
                set_pending("story missing in Jira" if row_status.get(story_id) == "missing" else "story not created")
                continue
            if not blocker_key:
                set_pending("blocker not created")
                continue
            existing = find_link(state, blocker_id, story_id)
            if (
                not created_now and existing and existing.get("status") == "done"
                and existing.get("blockerKey") == blocker_key and existing.get("dependentKey") == dependent_key
            ):
                linked.append(shown_blocker)
                continue
            if not created_now:
                if links_unknown:
                    set_pending(f"could not read existing links of {dependent_key}")
                    continue
                if has_link_between(issue_links, link_type["name"], blocker_key):
                    # found in Jira, not made by us: adopted links are never deleted later
                    if not dry_run:
                        created_by_sync = (existing or {}).get("createdBySync")
                        saved_type = (existing or {}).get("linkType")
                        upsert_link(state, blocker_id, story_id, {
                            "status": "done", "blockerKey": blocker_key, "dependentKey": dependent_key,
                            "createdBySync": created_by_sync if created_by_sync is not None else False,
                            "linkType": saved_type if saved_type is not None else link_type["name"],
                        })
                        persist()
                    linked.append(shown_blocker)
                    continue
            if dry_run:
                linked.append(shown_blocker)
                continue
            r = api.link_blocks(link_type["name"], blocker_key, dependent_key)
            if r["ok"]:
                upsert_link(state, blocker_id, story_id, {
                    "status": "done", "blockerKey": blocker_key, "dependentKey": dependent_key,
                    "createdBySync": True, "linkType": link_type["name"],
                })
                persist()
                linked.append(shown_blocker)
            else:
                set_pending(r.get("error"))
        if linked:
            line += f"   {'would link' if dry_run else 'linked'}: blocked by {', '.join(linked)}"
        if pending_here:
            line += f"   pending: {', '.join(pending_here)}"
        log(line)

    # ---- stories removed from the spec: label them, remind the user until they are handled ----
    def pending_tomb(story_id, record):
        label_missing = not record.get("labelled")
        item = {
            "kind": "removed",
            "id": story_id,
            "title": record.get("title"),
            "key": record["key"],
            "url": browse(record["key"]),
            "reason": "removed from the spec; Jira still holds it" + (
                f" and the label {REMOVED_LABEL} could not be added" if label_missing else f" (labelled {REMOVED_LABEL})"
            ),
            "options": ["close it", "delete it", "or add the story back to the spec"],
        }
        if label_missing:
            item["labelByHand"] = f"add the label {REMOVED_LABEL} to {record['key']} by hand"
        action_needed.append(item)

    for story_id in removed_story_ids(state, spec):
        record = state["stories"][story_id]
        record_key = record["key"]
        if record.get("manualAction") == "handled":
            handled.append({"id": story_id, **record})
            continue
        if no_update or dry_run:
            if _is_tombstone(record):
                pending_tomb(story_id, record)  # reminder from saved state, no network
            elif dry_run and record.get("status") != "missing" and not no_update:
                would_flag.append({"id": story_id, "key": record_key, "title": record.get("title")})
                log(f"  Story {story_id} → {record_key} is no longer in the spec: would label it {REMOVED_LABEL} and ask you to close or delete it")
            continue
        g = api.get_issue(record_key, "status,labels")
        at = stamp()
        if not g["ok"] and g.get("status") == 404:
            state["stories"][story_id] = {
                **record, "status": "removed" if _is_tombstone(record) else "missing",
                "removedAt": record.get("removedAt") or at, "manualAction": "handled",
                "resolvedAt": at, "resolvedHow": "deleted in Jira",
            }
            add_history(state, at=at, event="handled", id=story_id, key=record_key, detail="deleted in Jira")
            persist()
            handled.append({"id": story_id, **state["stories"][story_id]})
            log(f"  Story {story_id} → {record_key} is gone from Jira and from the spec: handled")
            continue
        if not g["ok"]:
            write_failures.append({
                "id": story_id, "title": record.get("title"),
                "error": f"could not read {record_key} to flag it as removed: {g.get('error')}",
            })
            if _is_tombstone(record):
                pending_tomb(story_id, record)
            continue
        jira_fields = _fields_of(g)
        category = status_category_of(jira_fields)
        jira_labels = jira_fields.get("labels") or []
        status_name = (jira_fields.get("status") or {}).get("name") or "done"
        closed_how = f"closed in Jira ({status_name})"
        if _is_tombstone(record) and category == "done":
            state["stories"][story_id] = {**record, "manualAction": "handled", "resolvedAt": at, "resolvedHow": closed_how}
            add_history(state, at=at, event="handled", id=story_id, key=record_key, detail=closed_how)
            persist()
            handled.append({"id": story_id, **state["stories"][story_id]})
            log(f"  Story {story_id} → {record_key} was closed in Jira: handled")
            continue
        # label: the only Jira write for a removed story
        labelled = record.get("labelled") if _is_tombstone(record) else None
        label_error = None
        if not labelled:
            if REMOVED_LABEL in jira_labels:
                labelled = {"at": at, "alreadyThere": True}
            else:
                w = api.add_label(record_key, REMOVED_LABEL)
                if w["ok"]:
                    labelled = {"at": at}
                else:
                    label_error = w.get("error")
                    write_failures.append({
                        "id": story_id, "title": record.get("title"),
                        "error": f"could not add label {REMOVED_LABEL} to {record_key}: {w.get('error')}; add it by hand",
                    })
        fresh = not _is_tombstone(record)
        updated = {**record, "status": "removed", "removedAt": record.get("removedAt") or at, "manualAction": "pending"}
        if labelled:
            updated["labelled"] = labelled
            updated.pop("labelError", None)
        else:
            updated.pop("labelled", None)
            updated["labelError"] = label_error
        if category == "done":
            updated.update({"manualAction": "handled", "resolvedAt": at, "resolvedHow": closed_how})
        state["stories"][story_id] = updated
        if fresh:
            add_history(
                state, at=at, event="removed", id=story_id, key=record_key,
                detail=f"labelled {REMOVED_LABEL}" if labelled else "label needed by hand",
            )
            removed_now.append({"id": story_id, "key": record_key, "title": record.get("title")})
            log(
                f"  Story {story_id} → {record_key} is no longer in the spec: "
                f"{f'labelled {REMOVED_LABEL}' if labelled else 'label could not be added'}"
            )
        persist()
        if updated["manualAction"] == "handled":
            handled.append({"id": story_id, **updated})
        else:
            pending_tomb(story_id, updated)

    # ---- links the skill created that the spec no longer has ----
    if not no_update:
        for link in stale_links(state, spec):

            def forget(target_link=link):
                state["links"] = [x for x in state["links"] if x is not target_link]

            if link.get("status") == "pending":
                if not dry_run:
                    forget()
                    persist()
                continue
            dependent_key = link.get("dependentKey") or (state["stories"].get(link.get("dependent")) or {}).get("key")
            blocker_key = link.get("blockerKey") or (state["stories"].get(link.get("blocker")) or {}).get("key")
            if not dependent_key or not blocker_key:
                if not dry_run:
                    forget()
                    persist()
                continue
            pair = {"blocker": link["blocker"], "dependent": link["dependent"], "blockerKey": blocker_key, "dependentKey": dependent_key}
            if dry_run:
                would_remove_links.append(pair)
                log(f"  Link {blocker_key} blocks {dependent_key} is no longer in the spec: would remove it")
                continue

            def drop(detail, dependent=link["dependent"], key=dependent_key, forget_link=forget):
                forget_link()
                add_history(state, at=stamp(), event="link-removed", id=dependent, key=key, detail=detail)
                persist()

            def fail(error, target_link=link, what=f"Link {blocker_key} blocks {dependent_key}"):
                target_link["status"] = "stale"
                target_link["error"] = error
                persist()
                write_failures.append({"id": target_link["dependent"], "what": what, "title": "", "error": error})

            g = api.get_issue(dependent_key, "issuelinks")
            if not g["ok"] and g.get("status") == 404:
                drop("issue gone")
                continue
            if not g["ok"]:
                fail(f"could not read links of {dependent_key}: {g.get('error')}")
                continue
            link_id = find_link_id(_fields_of(g).get("issuelinks") or [], link.get("linkType") or link_type["name"], blocker_key)
            if not link_id:
                drop("already gone in Jira")
                continue
            d = api.delete_link(link_id)
            if d["ok"] or d.get("status") == 404:
                drop(f"{blocker_key} blocks {dependent_key}")
                links_removed.append(pair)
                log(f"  Link {blocker_key} blocks {dependent_key} removed (no longer in the spec)")
            else:
                fail(f"could not remove link {blocker_key} blocks {dependent_key}: {d.get('error')}")

    # ---- the epic: one comment, ever. Posted by the first run that creates stories in it; a comment
    # that failed is tried again on the next run, and nothing more is posted once it is there ----
    epic_state = state.get("epic") or {}
    if (
        comments and not dry_run and epic_key and not epic_state.get("commentedAt")
        and (created_now_list or epic_state.get("commentPending"))
    ):
        listed = [{"id": i, "key": k, "title": by_id[i]["title"]} for i, k in keys.items() if i in by_id]
        r = api.add_comment_guarded(epic_key, build_epic_comment(spec_rel, config["baseUrl"], listed), epic_comment_marker(spec_rel))
        if r["ok"]:
            epic_state["commentedAt"] = stamp()
            epic_state.pop("commentPending", None)
            epic_commented = True
            log(f"  Epic {epic_key} → comment added")
        else:
            epic_state["commentPending"] = True
            comment_failures.append({"id": "epic", "key": epic_key, "error": r.get("error") or ""})
            log(f"! Epic {epic_key}: could not add the comment: {r.get('error')}; it will be tried again on the next run")

    # summary
    finished_at = iso(now())
    state["lastRun"] = finished_at
    persist()

    # ---- Jira keys into stories-functional.md ----
    ids_written = []
    if write_back and not dry_run:
        try:
            ids_written = write_jira_ids(spec_dir, dict(keys), config["baseUrl"])["changed"]
            if ids_written:
                log(f"  stories-functional.md → Jira keys written for Story {', '.join(ids_written)}")
        except OSError as err:
            log(f"! Could not write the Jira keys into stories-functional.md: {err}")

    def link_status(blocker_id, dependent_id):
        if dry_run and "would-create" in (row_status.get(dependent_id), row_status.get(blocker_id)):
            return "would-link"
        link = find_link(state, blocker_id, dependent_id)
        if link and link.get("status") == "done":
            return "done"
        return "would-link" if dry_run and keys.get(blocker_id) and keys.get(dependent_id) else "pending"

    rows = []
    for story_id in spec["order"]:
        story = by_id[story_id]
        key = keys.get(story_id)
        if key is None and row_status.get(story_id) == "missing":
            key = (state["stories"].get(story_id) or {}).get("key")
        rows.append({
            "id": story_id,
            "title": story["title"],
            "key": key,
            "status": row_status.get(story_id),
            "blockers": [{"id": b, "key": keys.get(b), "link": link_status(b, story_id)} for b in story["blockedBy"]],
        })
    failures = [
        {"id": r["id"], "title": r["title"], "error": (state["stories"].get(r["id"]) or {}).get("error") or ""}
        for r in rows if r["status"] == "failed"
    ] + write_failures
    pending_links = [] if dry_run else [
        {"blocker": b["id"], "dependent": r["id"], "error": (find_link(state, b["id"], r["id"]) or {}).get("error") or ""}
        for r in rows for b in r["blockers"] if b["link"] == "pending"
    ]
    pending_keys = list(dict.fromkeys(a["key"] for a in action_needed if a.get("key")))
    action_needed_url = None
    if pending_keys:
        jql = "key in (" + ",".join(pending_keys) + ")"
        action_needed_url = f"{config['baseUrl']}/issues/?jql={enc(jql)}"

    summary = {
        "rows": rows,
        "project": project,
        "epic": epic_key,
        "baseUrl": config["baseUrl"],
        "dryRun": dry_run,
        "noUpdate": no_update,
        "startedAt": started_at,
        "finishedAt": finished_at,
        "specRel": spec_rel,
        "statePathRel": f"{spec_rel}/{STATE_FILE}",
        "reportPathRel": f"{spec_rel}/{REPORT_FILE}",
        "failures": failures,
        "pendingLinks": pending_links,
        "missing": missing,
        "updated": updated_now,
        "epicUpdated": epic_updated,
        "removedNow": removed_now,
        "linksRemoved": links_removed,
        "wouldFlag": would_flag,
        "wouldRemoveLinks": would_remove_links,
        "actionNeeded": action_needed,
        "actionNeededUrl": action_needed_url,
        "handled": [_pick(h, ["id", "key", "title", "removedAt", "resolvedAt", "resolvedHow"]) for h in handled],
    }
    if comments:
        summary["comments"] = {"stories": commented, "epic": epic_commented, "failed": comment_failures}
    if write_back:
        summary["idsWritten"] = ids_written
    console_text = format_console(summary)
    if not dry_run:
        write_report(spec_dir, summary)
    incomplete = bool(failures or pending_links or missing)
    return {"exitCode": 2 if not dry_run and incomplete else 0, "summary": summary, "consoleText": console_text}
