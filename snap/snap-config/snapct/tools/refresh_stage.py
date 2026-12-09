#!/usr/bin/env python3
"""
refresh_stage.py — stage a refresh, review it in one place, promote what you keep.

A refresh rewrites finished documents. Writing them in place and telling the user
afterwards is the wrong order: by the time they disagree, the old text is gone.
So step-09 writes candidates to a staging tree instead, and this script turns that
tree into one reviewable diff the user can accept or reject document by document.

    <lake>/.cache/refresh-staging/<same relative paths as the lake>

Five operations:

    --diff       compare staging against the live lake and write the review
    --list       the documents still awaiting a decision, worst-first, as JSON —
                 what an interactive review walks through
    --show PATH  one document's diff, so a review can go one at a time instead of
                 dumping everything at once
    --promote    copy named documents (or --all) from staging into the lake
    --discard    drop named documents (or --all) from staging, unchanged in the lake

`--diff` writes `<lake>/refresh-review.md`: every changed document, its unified
diff, and — called out separately — every confirmation the refresh would
invalidate. That file is the one place to look. The terminal gets a summary.

Nothing here decides anything. It computes what would change and applies what a
person said to apply, one document at a time, so a partial approval is a normal
outcome rather than an error state. Staging survives between sessions: review
twenty documents, promote twelve, come back to the rest.

Requirements: Python 3.8+, no external dependencies.

Exit codes:
    0  completed (with --diff: differences may or may not exist)
    1  nothing staged, or a named document is not in staging
    2  bad usage
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import shutil
import sys
from typing import Any, Dict, List, Optional

STAGING = os.path.join(".cache", "refresh-staging")
MANIFEST = "_manifest.json"
REVIEW = "refresh-review.md"
CONFIRMED = re.compile(r"\[CONFIRMED — ([^\]]+)\]")
PROMOTED = os.path.join(".cache", "refresh-promoted.json")


def _read(path: str) -> Optional[str]:
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return None


def staged_documents(lake: str) -> List[str]:
    """Lake-relative paths of every staged document, excluding the manifest."""
    root = os.path.join(lake, STAGING)
    out: List[str] = []
    for dirpath, _dirnames, filenames in os.walk(root):
        for fn in filenames:
            # os.path.relpath renders backslash on Windows; every path this
            # returns is later compared against or written as a forward-slash
            # lake-relative path (MANIFEST, --show/--promote arguments, the
            # review file), so normalize here rather than at every call site.
            rel = os.path.relpath(os.path.join(dirpath, fn), root).replace(os.sep, "/")
            if rel != MANIFEST:
                out.append(rel)
    return sorted(out)


def _staged_removals(lake: str) -> List[str]:
    """Lake-relative paths the manifest has marked for removal."""
    raw = _read(os.path.join(lake, STAGING, MANIFEST))
    if not raw:
        return []
    try:
        manifest = json.loads(raw)
    except ValueError:
        return []
    return sorted({p for p in (manifest.get("removals") or []) if isinstance(p, str)})


def _write_manifest(lake: str, **fields: Any) -> Dict[str, Any]:
    """Merge fields into the staging manifest, creating it if this is the first write."""
    path = os.path.join(lake, STAGING, MANIFEST)
    manifest: Dict[str, Any] = {}
    raw = _read(path)
    if raw:
        try:
            manifest = json.loads(raw)
        except ValueError:
            manifest = {}
    manifest.update({k: v for k, v in fields.items() if v is not None})
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=1)
    return manifest


def stage_removal(lake: str, paths: List[str], base: Optional[str],
                  head: Optional[str]) -> Dict[str, Any]:
    """Mark live documents for removal on the next promote/discard pass.

    A removal has nothing to regenerate and nothing to diff -- the manifest is
    the only record of the proposal. This is the one write this script does
    outside promote/discard, and it writes only the manifest, never the live
    document: promote is still the only place a live file is ever touched.
    """
    os.makedirs(os.path.join(lake, STAGING), exist_ok=True)
    not_live = [p for p in paths if not os.path.isfile(os.path.join(lake, p))]
    existing = set(_staged_removals(lake))
    existing.update(paths)
    _write_manifest(lake, base=base, head=head, removals=sorted(existing))
    return {"error": None, "staged_removals": sorted(existing), "not_live": not_live}


def compare(lake: str) -> Dict[str, Any]:
    """Every staged document against its live counterpart."""
    root = os.path.join(lake, STAGING)
    manifest = {}
    raw = _read(os.path.join(root, MANIFEST))
    if raw:
        try:
            manifest = json.loads(raw)
        except ValueError:
            manifest = {}

    result: Dict[str, Any] = {
        "lake": lake, "staged": 0, "changed": [], "identical": [], "new": [],
        "removed": [], "confirmations_at_risk": [], "base": manifest.get("base"),
        "head": manifest.get("head"), "generated": manifest.get("generated"),
        "error": None,
    }

    if not os.path.isdir(root):
        result["error"] = (f"nothing staged — no {STAGING}/ under {lake}. "
                           f"A refresh writes its candidates there before anything "
                           f"is reviewed or promoted.")
        return result

    docs = staged_documents(lake)
    removals = _staged_removals(lake)
    result["staged"] = len(docs) + len(removals)
    if not docs and not removals:
        result["error"] = f"{STAGING}/ exists but holds no documents"
        return result

    for rel in removals:
        body = _read(os.path.join(lake, rel))
        if body is None:
            continue  # already gone -- nothing left to stage a removal of
        lost = [{"path": rel, "confirmation": who, "line": line.strip()[:120]}
                for line in body.splitlines() for who in CONFIRMED.findall(line)]
        result["confirmations_at_risk"].extend(lost)
        result["removed"].append({"path": rel, "lines": len(body.splitlines()),
                                  "confirmations_at_risk": len(lost)})

    for rel in docs:
        new = _read(os.path.join(root, rel))
        if new is None:
            continue
        old = _read(os.path.join(lake, rel))

        if old is None:
            result["new"].append({"path": rel, "lines": len(new.splitlines())})
            continue
        if old == new:
            result["identical"].append(rel)
            continue

        diff = list(difflib.unified_diff(
            old.splitlines(), new.splitlines(),
            fromfile=f"a/{rel}", tofile=f"b/{rel}", lineterm="", n=3))
        added = sum(1 for l in diff if l.startswith("+") and not l.startswith("+++"))
        removed = sum(1 for l in diff if l.startswith("-") and not l.startswith("---"))

        # A confirmation is an answer a person gave. If the line carrying it is
        # rewritten, the stamp no longer describes the text beside it.
        lost = []
        for line in diff:
            if line.startswith("-") and not line.startswith("---"):
                for who in CONFIRMED.findall(line):
                    if who not in new:
                        lost.append({"path": rel, "confirmation": who,
                                     "line": line[1:].strip()[:120]})
        result["confirmations_at_risk"].extend(lost)

        result["changed"].append({
            "path": rel, "added": added, "removed": removed,
            "confirmations_at_risk": len(lost), "diff": diff,
        })

    return result


def write_review(lake: str, r: Dict[str, Any]) -> str:
    """One file holding every proposed change. Returns its path."""
    path = os.path.join(lake, REVIEW)
    L: List[str] = []
    L.append("---")
    L.append("type: Refresh Review")
    L.append('title: "Refresh review — proposed changes, pending approval"')
    L.append('description: "Every document a refresh would rewrite, with its diff. '
             'Nothing here has been applied to the lake."')
    L.append(f'timestamp: "{(r.get("generated") or "")[:10]}"')
    L.append("---")
    L.append("")
    L.append("# Refresh review")
    L.append("")
    L.append(f"**{r['base'] or '?'} → {r['head'] or '?'}** · "
             f"{len(r['changed'])} document(s) would change, "
             f"{len(r['new'])} new, {len(r['removed'])} would be removed, "
             f"{len(r['identical'])} re-run and identical.")
    L.append("")
    L.append("**Nothing below has been applied.** Promote what you accept:")
    L.append("")
    L.append("```bash")
    L.append("python3 snapct/tools/refresh_stage.py --lake <lake> --promote-all")
    L.append("python3 snapct/tools/refresh_stage.py --lake <lake> --promote <path> ...")
    L.append("python3 snapct/tools/refresh_stage.py --lake <lake> --discard <path> ...")
    L.append("```")
    L.append("")

    if r["confirmations_at_risk"]:
        L.append("---")
        L.append("")
        L.append(f"## ⚠ Confirmations this refresh would invalidate "
                 f"({len(r['confirmations_at_risk'])})")
        L.append("")
        L.append("Each of these is an answer a person gave about a claim the refresh "
                 "rewrites. Promoting the document drops the confirmation back to "
                 "`[NEEDS CONFIRMATION]` — the stamp cannot stand on text its author "
                 "never saw. Read these before anything else.")
        L.append("")
        L.append("| Document | Confirmed by | The claim as it stands today |")
        L.append("|---|---|---|")
        for c in r["confirmations_at_risk"]:
            claim = c["line"].replace("|", "\\|")
            L.append(f"| `{c['path']}` | {c['confirmation']} | {claim} |")
        L.append("")

    if r["changed"]:
        L.append("---")
        L.append("")
        L.append("## Changed documents")
        L.append("")
        L.append("| Document | + | − | Confirmations at risk |")
        L.append("|---|---|---|---|")
        for c in r["changed"]:
            flag = str(c["confirmations_at_risk"]) if c["confirmations_at_risk"] else "—"
            L.append(f"| [`{c['path']}`](#{_anchor(c['path'])}) | "
                     f"{c['added']} | {c['removed']} | {flag} |")
        L.append("")
        for c in r["changed"]:
            L.append(f"### {c['path']}")
            L.append("")
            L.append("```diff")
            L.extend(c["diff"])
            L.append("```")
            L.append("")

    if r["removed"]:
        L.append("---")
        L.append("")
        L.append(f"## Would remove ({len(r['removed'])})")
        L.append("")
        L.append("These documents' sources no longer exist — nothing was regenerated for "
                 "them because there is nothing left to regenerate. Promoting deletes the "
                 "live file; discarding leaves it exactly as it is.")
        L.append("")
        for rm in r["removed"]:
            flag = f" — ⚠ {rm['confirmations_at_risk']} confirmation(s) lost" \
                if rm["confirmations_at_risk"] else ""
            L.append(f"- `{rm['path']}` — {rm['lines']} lines{flag}")
        L.append("")

    if r["new"]:
        L.append("---")
        L.append("")
        L.append("## New documents")
        L.append("")
        for n in r["new"]:
            L.append(f"- `{n['path']}` — {n['lines']} lines, no current counterpart")
        L.append("")

    if r["identical"]:
        L.append("---")
        L.append("")
        L.append(f"## Re-run and unchanged ({len(r['identical'])})")
        L.append("")
        L.append("These were re-run because the diff reached them, and came back "
                 "byte-identical. Promoting them changes nothing.")
        L.append("")
        for rel in r["identical"]:
            L.append(f"- `{rel}`")
        L.append("")

    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L).rstrip() + "\n")
    return path


def _anchor(path: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", path.lower()).strip("-")


def worklist(lake: str) -> Dict[str, Any]:
    """Documents still needing a decision, worst-first.

    Order is the point. A document whose promotion would invalidate somebody's
    confirmation is the one most likely to be waved through in a long review, so
    it goes first, while attention is fresh. Documents that came back identical
    need no decision at all and are reported as a count, not as items.
    """
    r = compare(lake)
    if r["error"]:
        return {"error": r["error"], "items": []}
    items = []
    scored = list(r["changed"]) + [
        {"path": rm["path"], "added": 0, "removed": rm["lines"],
         "confirmations_at_risk": rm["confirmations_at_risk"], "kind": "removed"}
        for rm in r["removed"]
    ]
    for c in sorted(scored, key=lambda c: (-c["confirmations_at_risk"],
                                            -(c["added"] + c["removed"]), c["path"])):
        items.append({"path": c["path"], "kind": c.get("kind", "changed"),
                      "added": c["added"], "removed": c["removed"],
                      "confirmations_at_risk": c["confirmations_at_risk"]})
    for n in r["new"]:
        items.append({"path": n["path"], "kind": "new", "added": n["lines"],
                      "removed": 0, "confirmations_at_risk": 0})
    return {"error": None, "items": items, "base": r["base"], "head": r["head"],
            "identical": len(r["identical"]),
            "confirmations_at_risk": r["confirmations_at_risk"]}


def show(lake: str, rel: str) -> Dict[str, Any]:
    """One document's diff, for a review that goes a document at a time."""
    r = compare(lake)
    if r["error"]:
        return {"error": r["error"]}
    for c in r["changed"]:
        if c["path"] == rel:
            return {"error": None, "path": rel, "kind": "changed",
                    "added": c["added"], "removed": c["removed"],
                    "confirmations_at_risk": [x for x in r["confirmations_at_risk"]
                                              if x["path"] == rel],
                    "diff": c["diff"]}
    for n in r["new"]:
        if n["path"] == rel:
            body = _read(os.path.join(lake, STAGING, rel)) or ""
            return {"error": None, "path": rel, "kind": "new", "added": n["lines"],
                    "removed": 0, "confirmations_at_risk": [],
                    "diff": ["+" + l for l in body.splitlines()]}
    for rm in r["removed"]:
        if rm["path"] == rel:
            body = _read(os.path.join(lake, rel)) or ""
            return {"error": None, "path": rel, "kind": "removed", "added": 0,
                    "removed": rm["lines"],
                    "confirmations_at_risk": [x for x in r["confirmations_at_risk"]
                                              if x["path"] == rel],
                    "diff": ["-" + l for l in body.splitlines()]}
    if rel in r["identical"]:
        return {"error": None, "path": rel, "kind": "identical", "added": 0,
                "removed": 0, "confirmations_at_risk": [], "diff": []}
    return {"error": f"{rel} is not staged"}


def promote(lake: str, paths: List[str], all_: bool) -> Dict[str, Any]:
    root = os.path.join(lake, STAGING)
    staged = staged_documents(lake)
    removals = _staged_removals(lake)
    universe = staged + removals
    if all_:
        paths = universe
    missing = [p for p in paths if p not in universe]
    if missing:
        return {"error": f"not in staging: {', '.join(missing)}", "promoted": [], "removed": []}

    done, removed_done = [], []
    for rel in paths:
        if rel in removals:
            dst = os.path.join(lake, rel)
            if os.path.isfile(dst):
                os.remove(dst)
            removed_done.append(rel)
        else:
            src = os.path.join(root, rel)
            dst = os.path.join(lake, rel)
            os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
            shutil.copy2(src, dst)
            os.remove(src)
            done.append(rel)

    if removed_done:
        remaining_removals = [p for p in removals if p not in removed_done]
        _write_manifest(lake, removals=remaining_removals)

    # Record what was accepted, so a later session can tell a promoted refresh
    # from a discarded one without re-deriving it.
    log_path = os.path.join(lake, PROMOTED)
    log: List[Any] = []
    raw = _read(log_path)
    if raw:
        try:
            log = json.loads(raw)
        except ValueError:
            log = []
    log.append({"promoted": done, "removed": removed_done})
    os.makedirs(os.path.dirname(log_path) or ".", exist_ok=True)
    with open(log_path, "w", encoding="utf-8") as fh:
        json.dump(log, fh, indent=1)

    _prune(root)
    return {"error": None, "promoted": done, "removed": removed_done,
            "remaining": staged_documents(lake) + _staged_removals(lake)}


def discard(lake: str, paths: List[str], all_: bool) -> Dict[str, Any]:
    root = os.path.join(lake, STAGING)
    staged = staged_documents(lake)
    removals = _staged_removals(lake)
    universe = staged + removals
    if all_:
        paths = universe
    missing = [p for p in paths if p not in universe]
    if missing:
        return {"error": f"not in staging: {', '.join(missing)}", "discarded": []}
    for rel in paths:
        if rel not in removals:
            os.remove(os.path.join(root, rel))
    dropped = [p for p in paths if p in removals]
    if dropped:
        _write_manifest(lake, removals=[p for p in removals if p not in dropped])
    _prune(root)
    return {"error": None, "discarded": paths,
            "remaining": staged_documents(lake) + _staged_removals(lake)}


def _prune(root: str) -> None:
    """Drop empty directories left behind, and the staging root once it empties.

    A manifest-only leftover used to mean "empty" -- but the manifest is now
    the only record of a pending removal (there is no physical staged file for
    one), so a manifest holding unpromoted removals is not empty and must
    survive until those are resolved too.
    """
    # Try every directory unconditionally rather than pre-checking emptiness
    # from the walk's own dirnames/filenames: topdown=False still computes
    # that listing during its initial descent, before this loop's own rmdir
    # calls on deeper directories run -- a directory whose only child this
    # same loop just removed still shows that child in its stale tuple, so
    # gating on "not dirnames" skips it. rmdir() itself is the live check;
    # OSError (not empty) is the expected outcome for most directories here.
    for dirpath, _dirnames, _filenames in os.walk(root, topdown=False):
        if dirpath == root:
            continue
        try:
            os.rmdir(dirpath)
        except OSError:
            pass
    left = [f for f in os.listdir(root)] if os.path.isdir(root) else []
    if left == []:
        shutil.rmtree(root, ignore_errors=True)
        return
    if left == [MANIFEST]:
        raw = _read(os.path.join(root, MANIFEST))
        try:
            manifest = json.loads(raw) if raw else {}
        except ValueError:
            manifest = {}
        if not (manifest.get("removals") or []):
            shutil.rmtree(root, ignore_errors=True)


def report_diff(lake: str, r: Dict[str, Any], as_json: bool) -> int:
    if as_json:
        slim = {k: v for k, v in r.items() if k != "changed"}
        slim["changed"] = [{k: v for k, v in c.items() if k != "diff"}
                           for c in r["changed"]]
        print(json.dumps(slim, indent=1))
        return 1 if r["error"] else 0
    if r["error"]:
        print(f"refresh_stage: {r['error']}", file=sys.stderr)
        return 1

    path = write_review(lake, r)
    print(f"refresh_stage: {r['base'] or '?'} → {r['head'] or '?'}")
    print(f"  staged        : {r['staged']} document(s)")
    print(f"  would change  : {len(r['changed'])}")
    print(f"  new           : {len(r['new'])}")
    print(f"  would remove  : {len(r['removed'])}")
    print(f"  unchanged     : {len(r['identical'])} (re-run, came back identical)")
    if r["confirmations_at_risk"]:
        print(f"  ⚠ confirmations invalidated : {len(r['confirmations_at_risk'])}")
    print()
    for c in r["changed"][:12]:
        flag = f"  ⚠{c['confirmations_at_risk']}" if c["confirmations_at_risk"] else ""
        print(f"    +{c['added']:<5} -{c['removed']:<5} {c['path']}{flag}")
    if len(r["changed"]) > 12:
        print(f"    … {len(r['changed']) - 12} more")
    print()
    print(f"  Full diffs: {path}")
    print("  Nothing has been applied. Promote with --promote-all or --promote <path>.")
    return 0


def _lake_default(*parts: str) -> str:
    """Default lake location, from preferences.output_root in config.yaml."""
    import os as _os
    import sys as _sys
    _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
    from lake_paths import lake_root
    return str(lake_root().joinpath(*parts))


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(
        description="Stage a refresh, review it in one place, promote what you keep.")
    p.add_argument("--lake", default=None,
                   help="lake root (default: preferences.output_root in config.yaml)")
    p.add_argument("--diff", action="store_true",
                   help="compare staging against the lake and write the review file")
    p.add_argument("--list", action="store_true", dest="list_",
                   help="documents awaiting a decision, worst-first (JSON)")
    p.add_argument("--show", metavar="PATH",
                   help="one document's diff, for a document-at-a-time review")
    p.add_argument("--promote", nargs="*", metavar="PATH",
                   help="promote these staged documents into the lake")
    p.add_argument("--promote-all", action="store_true", help="promote everything staged")
    p.add_argument("--discard", nargs="*", metavar="PATH",
                   help="drop these staged documents, leaving the lake unchanged")
    p.add_argument("--discard-all", action="store_true", help="drop everything staged")
    p.add_argument("--stage-removal", nargs="*", metavar="PATH",
                   help="mark these live documents (lake-relative paths) for removal "
                        "on the next promote — for a document whose source no longer "
                        "exists, so there is nothing to regenerate")
    p.add_argument("--base", default=None, help="commit to record with --stage-removal")
    p.add_argument("--head", default=None, help="commit to record with --stage-removal")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    p.add_argument("--self-test", action="store_true",
                   help="run this script's own assertions and exit")
    a = p.parse_args(argv)
    a.lake = a.lake or _lake_default()

    if a.self_test:
        return self_test()

    if a.stage_removal is not None:
        r = stage_removal(a.lake, a.stage_removal, a.base, a.head)
        print(f"refresh_stage: marked {len(r['staged_removals'])} document(s) for removal")
        if r["not_live"]:
            print(f"  not currently live: {', '.join(r['not_live'])}", file=sys.stderr)
        return 0

    if a.list_:
        r = worklist(a.lake)
        print(json.dumps(r, indent=1))
        return 1 if r["error"] else 0

    if a.show:
        r = show(a.lake, a.show)
        if r.get("error"):
            print(f"refresh_stage: {r['error']}", file=sys.stderr)
            return 1
        if a.json:
            print(json.dumps(r, indent=1))
            return 0
        flag = (f"  ⚠ would invalidate {len(r['confirmations_at_risk'])} confirmation(s)"
                if r["confirmations_at_risk"] else "")
        if r["kind"] == "removed":
            print(f"{r['path']}  (removal — {r['removed']} lines currently live){flag}")
        else:
            print(f"{r['path']}  ({r['kind']}, +{r['added']} -{r['removed']}){flag}")
        for c in r["confirmations_at_risk"]:
            print(f"    confirmed by {c['confirmation']}")
        print()
        for line in r["diff"]:
            print(line)
        return 0

    if a.promote or a.promote_all:
        r = promote(a.lake, a.promote or [], a.promote_all)
        if r["error"]:
            print(f"refresh_stage: {r['error']}", file=sys.stderr)
            return 1
        print(f"refresh_stage: promoted {len(r['promoted'])} document(s), "
              f"removed {len(r['removed'])}; {len(r['remaining'])} still staged")
        return 0

    if a.discard or a.discard_all:
        r = discard(a.lake, a.discard or [], a.discard_all)
        if r["error"]:
            print(f"refresh_stage: {r['error']}", file=sys.stderr)
            return 1
        print(f"refresh_stage: discarded {len(r['discarded'])} document(s); "
              f"{len(r['remaining'])} still staged")
        return 0

    return report_diff(a.lake, compare(a.lake), a.json)


# ── Self-test ─────────────────────────────────────────────────────────────────

def self_test() -> int:
    import tempfile
    failures: List[str] = []

    def expect(c: bool, m: str) -> None:
        if not c:
            failures.append(m)

    def w(path: str, text: str) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)

    def world(tmp: str) -> str:
        lake = os.path.join(tmp, "lake")
        w(os.path.join(lake, "modules/orders.md"), "# Orders\n\nOld body.\n")
        w(os.path.join(lake, "modules/billing.md"), "# Billing\n\nUnchanged.\n")
        st = os.path.join(lake, STAGING)
        w(os.path.join(st, "modules/orders.md"), "# Orders\n\nNew body.\n")
        w(os.path.join(st, "modules/billing.md"), "# Billing\n\nUnchanged.\n")
        w(os.path.join(st, MANIFEST), json.dumps({"base": "aaa1111", "head": "bbb2222"}))
        return lake

    with tempfile.TemporaryDirectory() as tmp:
        lake = world(tmp)
        r = compare(lake)
        expect([c["path"] for c in r["changed"]] == ["modules/orders.md"],
               f"only the document that actually differs is 'changed': {r['changed']}")
        expect(r["identical"] == ["modules/billing.md"],
               "a re-run that came back identical is reported, not hidden")
        expect(r["base"] == "aaa1111", "the manifest's commits are carried through")

        path = write_review(lake, r)
        body = _read(path) or ""
        expect("```diff" in body and "New body." in body,
               "the review file carries the actual diff, not a summary of it")
        expect("Nothing below has been applied" in body,
               "and says plainly that it is a proposal")

    with tempfile.TemporaryDirectory() as tmp:
        lake = world(tmp)
        r = promote(lake, ["modules/orders.md"], False)
        expect(r["promoted"] == ["modules/orders.md"], "the named document is promoted")
        expect("New body." in (_read(os.path.join(lake, "modules/orders.md")) or ""),
               "and the lake now holds the staged text")
        expect(r["remaining"] == ["modules/billing.md"],
               "a partial approval leaves the rest staged, not lost")

    with tempfile.TemporaryDirectory() as tmp:
        lake = world(tmp)
        before = _read(os.path.join(lake, "modules/orders.md"))
        r = discard(lake, [], True)
        expect(r["error"] is None and len(r["discarded"]) == 2, "discard-all clears staging")
        expect(_read(os.path.join(lake, "modules/orders.md")) == before,
               "and the lake is untouched by a discard")

    with tempfile.TemporaryDirectory() as tmp:
        lake = world(tmp)
        r = promote(lake, ["modules/nope.md"], False)
        expect(r["error"] and "not in staging" in r["error"],
               "promoting something unstaged is refused, not silently skipped")

    with tempfile.TemporaryDirectory() as tmp:
        # A confirmation whose claim the refresh rewrites.
        lake = os.path.join(tmp, "lake")
        w(os.path.join(lake, "prd/rules.md"),
          "Orders expire after 30 days. [CONFIRMED — Sam Okafor, 2026-09-04, @abc, verified]\n")
        w(os.path.join(lake, STAGING, "prd/rules.md"),
          "Orders expire after 60 days. [NEEDS CONFIRMATION]\n")
        w(os.path.join(lake, STAGING, MANIFEST), json.dumps({"base": "a", "head": "b"}))
        r = compare(lake)
        expect(len(r["confirmations_at_risk"]) == 1,
               f"a rewritten confirmed claim is flagged: {r['confirmations_at_risk']}")
        expect("Sam Okafor" in r["confirmations_at_risk"][0]["confirmation"],
               "and names who confirmed it, so someone can go back to them")
        body = _read(write_review(lake, r)) or ""
        expect("would invalidate" in body and body.index("would invalidate") < body.index("Changed documents"),
               "the review leads with confirmations at risk, above the ordinary diffs")

    with tempfile.TemporaryDirectory() as tmp:
        r = compare(os.path.join(tmp, "lake"))
        expect(r["error"] and "nothing staged" in r["error"],
               "an unstaged lake is explained, not crashed on")

    for f in failures:
        print(f"  FAIL  {f}")
    if failures:
        print(f"refresh_stage: self-test FAILED ({len(failures)})")
        return 1
    print("refresh_stage: self-test passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
