"""Final story -> Jira mapping: one console table and the same data written to
jira-sync-report.md in the spec folder (overwritten each run). No secrets in either."""

import os

from .util import parse_iso_ms, write_text_atomic

REPORT_FILE = "jira-sync-report.md"


def _failed_comments(summary):
    return (summary.get("comments") or {}).get("failed") or []


def _rerun_ids(summary, rows, rerun_statuses):
    """Stories a re-run would finish: failed or missing ones, pending links, and comments to retry."""
    ids = [r["id"] for r in rows if r["status"] in rerun_statuses or any(b["link"] == "pending" for b in r["blockers"])]
    ids += [f["id"] for f in _failed_comments(summary) if f["id"] != "epic"]
    return list(dict.fromkeys(ids))


def compute_counts(summary):
    rows = summary["rows"]
    all_links = [b for r in rows for b in r["blockers"]]
    rerun_statuses = ("failed", "update-failed", "missing")
    return {
        "total": len(rows),
        "created": sum(1 for r in rows if r.get("key") and r["status"] != "missing"),  # in Jira now
        "createdNow": sum(1 for r in rows if r["status"] == "created"),
        "reused": sum(1 for r in rows if r["status"] == "reused"),
        "alreadySynced": sum(1 for r in rows if r["status"] == "synced"),
        "linksDone": sum(1 for b in all_links if b["link"] == "done"),
        "linksPending": sum(1 for b in all_links if b["link"] == "pending"),
        "rerun": _rerun_ids(summary, rows, rerun_statuses),
        "updated": sum(1 for r in rows if r["status"] == "updated") + (1 if summary.get("epicUpdated") else 0),
        "unchanged": sum(1 for r in rows if r["status"] == "synced"),
        "conflicts": sum(1 for a in summary.get("actionNeeded") or [] if a["kind"] == "conflict"),
        "removed": len(summary.get("removedNow") or []),
        "linksRemoved": len(summary.get("linksRemoved") or []),
        "failed": len(summary["failures"]),
    }


def _stories_line(c):
    parts = [f"{c['createdNow']} created this run", f"{c['alreadySynced']} already synced"]
    if c["reused"]:
        parts.append(f"{c['reused']} found by label and reused")
    return f"In Jira {c['created']}/{c['total']} ({', '.join(parts)}) · Links {c['linksDone']} done, {c['linksPending']} pending"


def _changes_line(c, summary):
    if summary.get("dryRun"):
        would_update = sum(1 for r in summary["rows"] if r["status"] == "would-update")
        return (
            f"Would update {would_update} · Would flag {len(summary.get('wouldFlag') or [])} removed · "
            f"Would remove {len(summary.get('wouldRemoveLinks') or [])} links · Conflicts {c['conflicts']}"
        )
    return (
        f"Updated {c['updated']} · Unchanged {c['unchanged']} · Conflicts {c['conflicts']} · "
        f"Removed from spec {c['removed']} · Links removed {c['linksRemoved']} · Failed {c['failed']}"
    )


def _fail_label(failure):
    return failure.get("what") or f"Story {failure['id']}"


def _who(item):
    return "Epic" if item["kind"] == "conflict" and item["id"] == "epic" else f"Story {item['id']}"


def action_needed_lines(summary):
    """Lines of the Action needed block (plain text); empty when nothing is pending."""
    items = summary.get("actionNeeded") or []
    if not items:
        return []
    out = [f"ACTION NEEDED ({len(items)}): these need you, and are listed again on every run until handled"]
    for item in items:
        out.append(f'  {_who(item)} "{item["title"]}" — {item["key"]} {item["url"]}')
        out.append(f"    Why: {item['reason']}")
        out.append(f"    Options: {', '.join(item['options'])}")
        if item.get("labelByHand"):
            out.append(f"    Label: {item['labelByHand']}")
    if summary.get("actionNeededUrl"):
        out.append(f"  Find them in Jira: {summary['actionNeededUrl']}")
    return out


def _key_cell(row):
    if row["status"] == "failed":
        return "FAILED"
    if row["status"] == "missing":
        return f"MISSING ({row.get('key')})"
    if row["status"] == "would-create":
        return "(new)"
    return row.get("key") or "—"


def _blocked_cell(row):
    if not row["blockers"]:
        return "—"

    def label(blocker):
        return blocker.get("key") or f"Story {blocker['id']}"

    done = [label(b) for b in row["blockers"] if b["link"] in ("done", "would-link")]
    pending = [label(b) for b in row["blockers"] if b["link"] not in ("done", "would-link")]
    parts = []
    if done:
        parts.append(", ".join(done))
    if pending:
        parts.append(f"({', '.join(pending)} pending)")
    return " ".join(parts)


def _target_line(summary):
    if summary.get("epic"):
        return f"epic {summary['epic']}"
    return f"project {summary['project']}, no epic"


def format_console(summary):
    c = compute_counts(summary)
    rows = [[r["id"], r["title"], _key_cell(r), _blocked_cell(r)] for r in summary["rows"]]
    head = ["ID", "Title", "Key", "Blocked by"]
    widths = [max([len(h)] + [len(str(r[i])) for r in rows]) for i, h in enumerate(head)]

    def fmt(cols):
        last = len(cols) - 1
        return "  " + "  ".join(str(col) if i == last else str(col).ljust(widths[i]) for i, col in enumerate(cols))

    dry_run = summary.get("dryRun")
    lines = [f"Story → Jira mapping ({_target_line(summary)}){' — DRY RUN, nothing sent' if dry_run else ''}", fmt(head)]
    lines.extend(fmt(r) for r in rows)
    lines.append("")
    tail = _stories_line(c)
    if dry_run:
        would_create = sum(1 for r in summary["rows"] if r["status"] == "would-create")
        would_link = sum(1 for r in summary["rows"] for b in r["blockers"] if b["link"] == "would-link")
        reuse = f" · Would reuse {c['reused']} found by label" if c["reused"] else ""
        tail = f"Would create {would_create}/{c['total']} · Would link {would_link} · Already synced {c['alreadySynced']}{reuse}"
    if c["rerun"]:
        tail += f" · Re-run to finish: {', '.join(f'Story {i}' for i in c['rerun'])}"
    lines.append(tail)
    lines.append(_changes_line(c, summary))
    for failure in summary["failures"]:
        lines.append(f"  FAILED {_fail_label(failure)}: {failure['error']}")
    for gone in summary.get("missing") or []:
        lines.append(f"  MISSING Story {gone['id']}: {gone['key']} no longer exists in Jira (re-run with --recreate-missing to create it again)")
    comments = summary.get("comments")
    if comments and not dry_run:
        if comments["stories"] or comments["epic"]:
            parts = [f"{len(comments['stories'])} on stories"]
            if comments["epic"]:
                parts.append("epic comment added")
            lines.append("Comments: " + ", ".join(parts))
        for failed in comments["failed"]:
            if failed["id"] == "epic":
                lines.append(f"  COMMENT PENDING Epic {failed['key']}: {failed['error']} (tried again on the next run)")
            else:
                lines.append(f"  COMMENT PENDING Story {failed['id']} ({failed['key']}): {failed['error']} (tried again on the next run)")
    if summary.get("idsWritten"):
        lines.append(f"Jira keys written to stories-functional.md for Story {', '.join(summary['idsWritten'])}")
    if not dry_run:
        lines.append(f"Saved: {summary['statePathRel']}")
        lines.append(f"Report: {summary['reportPathRel']}")
    action = action_needed_lines(summary)
    if action:
        lines.extend(["", *action])
    return "\n".join(lines)


def _md_esc(value):
    return ("" if value is None else str(value)).replace("|", "\\|")


def format_report_md(summary):
    c = compute_counts(summary)

    def browse(key):
        return f"[{key}]({summary['baseUrl']}/browse/{key})"

    def key_md(row):
        if row["status"] == "failed":
            return "**FAILED**"
        if row["status"] == "missing":
            return f"**MISSING** ({row.get('key')})"
        return browse(row["key"]) if row.get("key") else "—"

    def blocked_md(row):
        if not row["blockers"]:
            return "—"

        def label(blocker):
            return browse(blocker["key"]) if blocker.get("key") else f"Story {blocker['id']}"

        done = [label(b) for b in row["blockers"] if b["link"] == "done"]
        pending = [label(b) for b in row["blockers"] if b["link"] != "done"]
        parts = [", ".join(done), f"({', '.join(pending)} pending)" if pending else ""]
        return " ".join(p for p in parts if p)

    started = parse_iso_ms(summary.get("startedAt"))
    finished = parse_iso_ms(summary.get("finishedAt"))
    secs = f"{(finished - started) / 1000:.1f}" if started is not None and finished is not None else "?"
    epic = summary.get("epic")
    out = [
        "# Jira sync report",
        "",
        f"- Spec: `{summary['specRel']}`",
        f"- Target: project {summary['project']}{f', epic {browse(epic)}' if epic else ', no epic'}",
        f"- Run: {summary['startedAt']} → {summary['finishedAt']} ({secs} s)",
        f"- Result: {_stories_line(c)}",
        f"- Changes: {_changes_line(c, summary)}",
        "",
    ]
    items = summary.get("actionNeeded") or []
    if items:
        out.extend(["## Action needed", "", "These need you. They are listed again on every run until handled.", ""])
        for item in items:
            by_hand = f" Also {item['labelByHand']}." if item.get("labelByHand") else ""
            out.append(
                f"- **{_who(item)}** {_md_esc(item['title'])} — {browse(item['key'])}: {item['reason']}. "
                f"Options: {', '.join(item['options'])}.{by_hand}"
            )
        if summary.get("actionNeededUrl"):
            out.append(f"- [Find them in Jira]({summary['actionNeededUrl']})")
        out.append("")
    out.extend(["## Story → Jira mapping", "", "| ID | Title | Key | Blocked by |", "| :- | :---- | :-- | :--------- |"])
    for row in summary["rows"]:
        out.append(f"| {_md_esc(row['id'])} | {_md_esc(row['title'])} | {key_md(row)} | {blocked_md(row)} |")
    out.extend(["", "## Failures", ""])
    missing = summary.get("missing") or []
    if not summary["failures"] and not missing:
        out.append("None.")
    for failure in summary["failures"]:
        if failure.get("what"):
            out.append(f"- {failure['what']}: {failure['error']}")
        else:
            out.append(f"- Story {failure['id']} ({_md_esc(failure.get('title'))}): {failure['error']}")
    for gone in missing:
        out.append(f"- Story {gone['id']}: {gone['key']} no longer exists in Jira; re-run with `--recreate-missing` to create it again")
    out.extend(["", "## Pending links", ""])
    if not summary["pendingLinks"]:
        out.append("None.")
    for link in summary["pendingLinks"]:
        reason = f" — {link['error']}" if link.get("error") else ""
        out.append(f"- Story {link['blocker']} blocks Story {link['dependent']}{reason}")
    out.append("")
    failed_comments = _failed_comments(summary)
    if failed_comments:
        out.extend(["## Comments that could not be added", ""])
        for failed in failed_comments:
            if failed["id"] == "epic":
                out.append(f"- Epic {browse(failed['key'])}: {failed['error']}; tried again on the next run")
            else:
                out.append(f"- Story {failed['id']} ({browse(failed['key'])}): {failed['error']}; tried again on the next run")
        out.append("")
    handled = summary.get("handled") or []
    if handled:
        out.extend(["## Handled removals", "", "| Story | Title | Key | Removed | Resolved | How |", "| :---- | :---- | :-- | :------ | :------- | :-- |"])
        for item in handled:
            out.append(
                f"| Story {_md_esc(item['id'])} | {_md_esc(item.get('title'))} | {browse(item.get('key'))} | "
                f"{item.get('removedAt') or ''} | {item.get('resolvedAt') or ''} | {_md_esc(item.get('resolvedHow'))} |"
            )
        out.append("")
    if c["rerun"]:
        out.append(f"Re-run `/snap-jira-story-sync` with the same epic to finish: {', '.join(f'Story {i}' for i in c['rerun'])}.")
        out.append("")
    return "\n".join(out)


def write_report(spec_dir, summary):
    path = os.path.join(spec_dir, REPORT_FILE)
    write_text_atomic(path, format_report_md(summary))
    return path
