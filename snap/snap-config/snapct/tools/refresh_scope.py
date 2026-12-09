#!/usr/bin/env python3
"""
refresh_scope.py — what a `refresh lake` would have to re-run, computed.

step-09 refreshes a lake by diffing the target against the commit the lake was
built from and re-running only the documents that diff reaches. Two parts of that
are arithmetic, not judgement: bucketing changed paths onto lake documents, and
deciding whether the change is small enough for an incremental refresh at all.

This script does both and emits JSON. Carter reads it, renders it, and decides —
the same "script computes facts, Carter renders" split the rest of snapct/tools/
follows. Nothing here writes to the lake or the target.

    python refresh_scope.py --root ../my-app
    python refresh_scope.py --root ../my-app --threshold 30

Bucketing uses whatever the lake already knows, most precise first:

    blast-radius-map.json  owns_files globs   -> which module owns a path
    .cache/repo-map.json   dirs tree          -> which top-level area it is in
    .cache/entry-points.json                  -> whether it declares a route

A path that matches nothing mapped is reported as unmapped rather than guessed
at. Refreshing a document because a changed file was merely *near* it is how a
refresh quietly rewrites something it had no evidence about.

The threshold is a share of mapped files, so on a small repository a couple of
changed files can exceed it. That is the right outcome, not a bug to round away:
the threshold exists to stop a lake ending up half-old and half-new, and on a
small repository a full rebuild is cheap enough that tripping it costs nothing.

Requirements: Python 3.8+, no external dependencies. Needs `git` on PATH.

Exit codes:
    0  scope computed (check `over_threshold` before acting on it)
    1  could not compute — no lake, no source commit, not a git repo, bad base
    2  bad usage
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SOURCE_COMMIT = re.compile(r"source_commit[\"']?\s*[:=]\s*[\"'`]?([0-9a-f]{7,40})", re.I)
# `git diff --name-status` line: a status letter, a tab, one or two paths.
DIFF_LINE = re.compile(r"^([A-Z])\d*\t(.+?)(?:\t(.+))?$")


def _read(path: str) -> str:
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def _load_json(path: str) -> Optional[Dict[str, Any]]:
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def find_source_commit(lake: str, root: str = "") -> Optional[str]:
    """The commit the lake says it was built from: lake.yaml's `source_commits`
    (the entry named after the target repo, else the only one), then the lake index."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import lake_yaml
    sha = lake_yaml.source_commit_for(Path(lake), os.path.basename(os.path.abspath(root)) if root else None)
    if sha:
        return sha
    m = SOURCE_COMMIT.search(_read(os.path.join(lake, ".cache/lake-index.yaml")))
    return m.group(1) if m else None


def git_diff(root: str, base: str) -> Tuple[Optional[List[Tuple[str, str]]], str]:
    """(status, path) per changed file, or (None, reason)."""
    if not os.path.isdir(os.path.join(root, ".git")):
        return None, "target is not a git repository — nothing to diff against"
    try:
        proc = subprocess.run(
            ["git", "-C", root, "diff", "--name-status", f"{base}..HEAD"],
            capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError) as exc:
        return None, f"could not run git: {exc}"
    if proc.returncode != 0:
        err = (proc.stderr or "").strip().splitlines()
        detail = err[-1] if err else f"git exited {proc.returncode}"
        return None, (f"{detail} — the lake's source_commit is not reachable from "
                      f"this checkout, so there is no baseline to diff against")
    out: List[Tuple[str, str]] = []
    for line in proc.stdout.splitlines():
        m = DIFF_LINE.match(line)
        if m:
            # For a rename the second path is where the file ended up.
            out.append((m.group(1), m.group(3) or m.group(2)))
    return out, ""


def head_commit(root: str) -> str:
    # Full hash, not --short: `base` (find_source_commit) is always the full
    # hash a prior build or refresh wrote, and Carter stamps every promoted
    # document's snapct.source_commit with this value verbatim (Step 7 says
    # not to recompute it). A short head next to full-hash stamps everywhere
    # else in the lake makes every untouched document look commit-drifted to
    # check_lake.py, which compares the two as strings.
    try:
        proc = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"],
                              capture_output=True, text=True, timeout=30)
        return proc.stdout.strip() if proc.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def _module_globs(lake: str) -> Dict[str, List[str]]:
    """module name -> owns_files globs, from the blast-radius map if present."""
    data = _load_json(os.path.join(lake, "blast-radius-map.json"))
    out: Dict[str, List[str]] = {}
    if not isinstance(data, dict):
        return out
    # "module_boundaries" is the field every generated blast-radius-map.json and
    # the template actually use (see blast-radius-map.template.json). "boundaries"
    # and "modules" were never real keys, so this always returned {} -- every
    # refresh's affected.modules came back empty, on every project, every run.
    boundaries = data.get("module_boundaries") or {}
    if isinstance(boundaries, dict):
        items = boundaries.items()
    elif isinstance(boundaries, list):
        items = [(b.get("name", ""), b) for b in boundaries if isinstance(b, dict)]
    else:
        return out
    for name, body in items:
        if not name or not isinstance(body, dict):
            continue
        owns = body.get("owns_files")
        globs = owns.get("glob") if isinstance(owns, dict) else owns
        if isinstance(globs, str):
            globs = [globs]
        if isinstance(globs, list):
            out[name] = [g for g in globs if isinstance(g, str) and g]
    return out


def _repo_dirs(lake: str) -> List[str]:
    """Flat list of directory paths from the repo map, deepest first."""
    data = _load_json(os.path.join(lake, ".cache", "repo-map.json"))
    dirs: List[str] = []

    def walk(nodes: Any) -> None:
        if not isinstance(nodes, list):
            return
        for n in nodes:
            if isinstance(n, dict) and isinstance(n.get("path"), str):
                dirs.append(n["path"])
                walk(n.get("children"))

    if isinstance(data, dict):
        walk(data.get("dirs"))
    return sorted(dirs, key=len, reverse=True)


def _entry_point_records(lake: str) -> List[Dict[str, Any]]:
    """Raw entries from the lake's cached entry-points.json, whatever fields they carry."""
    data = _load_json(os.path.join(lake, ".cache", "entry-points.json"))
    out: List[Dict[str, Any]] = []
    if isinstance(data, dict):
        for e in data.get("entries") or []:
            if isinstance(e, dict) and isinstance(e.get("file"), str):
                out.append(e)
    return out


def _entry_point_files(lake: str) -> set:
    return {e["file"] for e in _entry_point_records(lake)}


def _current_entry_points(root: str) -> Optional[List[Dict[str, Any]]]:
    """Re-parse the target right now via entry_points.py.

    A file-level diff cannot tell a route was deleted from a file that still
    exists and still declares other routes -- routes.js stays a changed-but-
    present file either way. That needs a real re-parse, not a diff. Subprocess,
    not import: every script in snapct/tools/ runs standalone (see recon.py's
    run_tool for the same pattern) -- this is a deliberate small duplicate of
    it, not a shared import across scripts that are meant to work copied alone.
    Returns None on any failure; best-effort, never fatal to the rest of compute().
    """
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry_points.py")
    if not os.path.isfile(script):
        return None
    with tempfile.TemporaryDirectory(prefix="snapct-refresh-scope-") as tmp:
        out_path = os.path.join(tmp, "entry-points.json")
        try:
            proc = subprocess.run(
                [sys.executable, script, "--root", root, "--output", out_path, "--quiet"],
                capture_output=True, text=True, timeout=300)
        except (OSError, subprocess.SubprocessError):
            return None
        if proc.returncode not in (0, 1) or not os.path.isfile(out_path):
            return None
        data = _load_json(out_path)
    if not isinstance(data, dict):
        return None
    return [e for e in (data.get("entries") or [])
            if isinstance(e, dict) and e.get("method") and e.get("path")]


def _entry_key(e: Dict[str, Any]) -> Tuple[str, str, str]:
    # (method, path, file) -- not (method, path) alone. entry_points.py's path
    # is router-relative, not the full mounted URL, so unrelated modules
    # routinely share it: GET "/" is orders' list route, products' list route,
    # and users' list route all at once. Two routes only collide for real if
    # they also declare from the same file.
    return (str(e.get("method") or ""), str(e.get("path") or ""), str(e.get("file") or ""))


SCHEMA_HINT = re.compile(r"(^|/)(migrations?|schema|db)(/|$)", re.I)


def compute(lake: str, root: str, threshold: float) -> Dict[str, Any]:
    result: Dict[str, Any] = {
        "lake": lake, "root": root, "base": None, "head": None,
        "error": None, "changed": 0, "changed_mapped": 0, "total_mapped": 0,
        "pct": 0.0, "threshold": threshold, "over_threshold": False,
        "current": False,
        "affected": {"modules": [], "entry_points": [], "data_model": [], "areas": []},
        "unmapped": [],
        "removed_entry_points": [],
        "added_entry_points": [],
        # What Snap's finished work adds (refresh_specs.py): done specs and stories,
        # every feature page to re-scan, pages to create, architecture lines to flag.
        "done_specs": [], "pages_to_rescan": [], "new_feature_pages": [],
        "architecture_flags": [],
    }

    if not os.path.isdir(lake):
        result["error"] = f"no lake at {lake}"
        return result

    base = find_source_commit(lake, root)
    if not base:
        result["error"] = ("the lake records no source_commit — cannot tell what it "
                           "was built from, and guessing a baseline would rewrite "
                           "documents that are currently correct")
        return result
    result["base"] = base

    changes, reason = git_diff(root, base)
    if changes is None:
        result["error"] = reason
        return result
    result["head"] = head_commit(root)
    result["changed"] = len(changes)

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import refresh_specs
    result.update(refresh_specs.plan(lake, root, base, changes))

    if not changes:
        result["current"] = not (result["done_specs"] or result["new_feature_pages"])
        return result

    globs = _module_globs(lake)
    dirs = _repo_dirs(lake)
    entry_files = _entry_point_files(lake)
    result["total_mapped"] = sum(1 for _ in _mapped_universe(root, globs, dirs))

    modules, eps, dm, areas, unmapped = set(), set(), set(), set(), []
    for _status, path in changes:
        hit = False
        for name, patterns in globs.items():
            if any(fnmatch.fnmatch(path, g) for g in patterns):
                modules.add(name)
                hit = True
        if path in entry_files:
            eps.add(path)
            hit = True
        if SCHEMA_HINT.search(path):
            dm.add(path)
            hit = True
        if not hit:
            top = next((d for d in dirs if path.startswith(d + "/")), None)
            if top:
                areas.add(top)
                hit = True
        if not hit:
            unmapped.append(path)

    result["affected"] = {
        "modules": sorted(modules), "entry_points": sorted(eps),
        "data_model": sorted(dm), "areas": sorted(areas),
    }
    result["unmapped"] = sorted(unmapped)
    result["changed_mapped"] = len(changes) - len(unmapped)
    if result["total_mapped"]:
        result["pct"] = round(100.0 * result["changed_mapped"] / result["total_mapped"], 1)
    result["over_threshold"] = result["pct"] > threshold

    # Cheap short-circuit: most refreshes touch zero entry-point files, and this
    # is the one check here that costs a real subprocess re-scan rather than
    # arithmetic over what is already cached.
    if eps:
        old = _entry_point_records(lake)
        current = _current_entry_points(root)
        if old and current is not None:
            old_keyed = [e for e in old if e.get("method") and e.get("path")]
            live = {_entry_key(e) for e in current}
            cached = {_entry_key(e) for e in old_keyed}
            result["removed_entry_points"] = sorted(
                (e for e in old_keyed if _entry_key(e) not in live), key=_entry_key)
            # The mirror image: routes the fresh scan finds that the cache never
            # knew about. Nothing here inherently needs a NEW document -- a route
            # renamed within the same commit shows up as one added and one
            # removed -- but it is the fact Carter needs to stop treating "no
            # citing document found" as ambiguous between "genuinely new" and
            # "docs have always been stale here".
            result["added_entry_points"] = sorted(
                (e for e in current if _entry_key(e) not in cached), key=_entry_key)

    return result


def _mapped_universe(root: str, globs: Dict[str, List[str]], dirs: List[str]):
    """Every file under a mapped module glob or mapped directory — the denominator."""
    seen = set()
    prefixes = tuple(d + os.sep for d in dirs) if dirs else ()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in
                       (".git", "node_modules", "__pycache__", "dist", "build", ".venv")]
        for fn in filenames:
            rel = os.path.relpath(os.path.join(dirpath, fn), root)
            if rel in seen:
                continue
            if prefixes and not rel.startswith(prefixes) and os.sep in rel:
                if not any(fnmatch.fnmatch(rel, g) for gs in globs.values() for g in gs):
                    continue
            seen.add(rel)
            yield rel


def report(r: Dict[str, Any], as_json: bool = False) -> int:
    if as_json:
        print(json.dumps(r, indent=1))
        return 1 if r["error"] else 0
    if r["error"]:
        print(f"refresh_scope: {r['error']}", file=sys.stderr)
        return 1
    if r["current"]:
        print(f"refresh_scope: lake is current at {r['base']} — no changes to fold in")
        return 0

    a = r["affected"]
    print(f"refresh_scope: {r['base']} → {r['head'] or 'HEAD'}")
    print(f"  changed files      : {r['changed']} ({r['changed_mapped']} mapped, "
          f"{len(r['unmapped'])} outside the lake's mapped set)")
    print(f"  share of mapped    : {r['pct']}%  (threshold {r['threshold']}%)")
    print(f"  incremental ok     : {'NO — offer a full rebuild' if r['over_threshold'] else 'yes'}")
    for label, key in (("modules", "modules"), ("entry points", "entry_points"),
                       ("data model", "data_model"), ("areas", "areas")):
        if a[key]:
            print(f"  {label:18} : {', '.join(a[key][:8])}"
                  f"{' …' if len(a[key]) > 8 else ''}")
    if not any(a.values()) and not (r["done_specs"] or r["pages_to_rescan"]):
        print("  affected           : nothing the lake maps — no refresh needed")
    if r["done_specs"]:
        print(f"  done specs         : {len(r['done_specs'])} since the last refresh")
        for sp in r["done_specs"][:8]:
            print(f"    {sp['label']}  → feature {sp['feature']}")
    if r["pages_to_rescan"]:
        print(f"  pages to re-scan   : {', '.join(x['page'] for x in r['pages_to_rescan'][:8])}")
    if r["new_feature_pages"]:
        print(f"  pages to create    : {', '.join(x['page'] for x in r['new_feature_pages'])}"
              "  (status: proposed)")
    if r["architecture_flags"]:
        print(f"  architecture flags : {len(r['architecture_flags'])}")
        for fl in r["architecture_flags"][:8]:
            print(f"    {fl['line']}")
    if r["removed_entry_points"]:
        print(f"  removed entry points: {len(r['removed_entry_points'])}")
        for e in r["removed_entry_points"][:8]:
            print(f"    {e.get('method')} {e.get('path')}  (was declared in {e.get('file')})")
    if r["added_entry_points"]:
        print(f"  added entry points : {len(r['added_entry_points'])}")
        for e in r["added_entry_points"][:8]:
            print(f"    {e.get('method')} {e.get('path')}  (now declared in {e.get('file')})")
    return 0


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

    def git(root: str, *args: str) -> None:
        subprocess.run(["git", "-C", root] + list(args),
                       capture_output=True, text=True, check=False)

    def build(tmp: str):
        """A lake plus a git target with one commit, wired to each other."""
        root = os.path.join(tmp, "app")
        lake = os.path.join(tmp, "lake")
        w(os.path.join(root, "src/orders/service.js"), "// orders\n")
        w(os.path.join(root, "src/billing/service.js"), "// billing\n")
        w(os.path.join(root, "src/routes.js"), "// routes\n")
        w(os.path.join(root, "db/migrations/001.sql"), "-- m\n")
        w(os.path.join(root, ".github/workflows/ci.yml"), "on: push\n")
        git(root, "init", "-q")
        git(root, "config", "user.email", "t@t"); git(root, "config", "user.name", "t")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", "base")
        # Full hash: a real lake's source_commit always is (head_commit no longer
        # abbreviates either), and a short base here would mask a format bug.
        base = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"],
                              capture_output=True, text=True).stdout.strip()
        w(os.path.join(lake, "lake.yaml"),
          f'contract: "2.0.0"\nsource_commits:\n  app: "{base}"\n')
        # "module_boundaries" -- the real key every generated map uses (see
        # blast-radius-map.template.json). A fixture using "boundaries" here
        # would validate the bug rather than catch it.
        w(os.path.join(lake, "blast-radius-map.json"), json.dumps({"module_boundaries": {
            "orders": {"owns_files": {"glob": ["src/orders/*"]}},
            "billing": {"owns_files": {"glob": ["src/billing/*"]}}}}))
        w(os.path.join(lake, ".cache/repo-map.json"), json.dumps({"dirs": [
            {"path": "src", "children": [{"path": "src/orders", "children": []},
                                         {"path": "src/billing", "children": []}]},
            {"path": "db", "children": []}]}))
        w(os.path.join(lake, ".cache/entry-points.json"),
          json.dumps({"entries": [{"file": "src/routes.js", "method": "GET"}]}))
        return root, lake, base

    with tempfile.TemporaryDirectory() as tmp:
        root, lake, base = build(tmp)

        r = compute(lake, root, 30)
        expect(r["current"] and not r["error"], f"an unchanged repo is current: {r}")

        w(os.path.join(root, "src/orders/service.js"), "// orders v2\n")
        git(root, "commit", "-aqm", "orders")
        r = compute(lake, root, 30)
        expect(r["affected"]["modules"] == ["orders"],
               f"a module file reaches exactly its module: {r['affected']}")
        expect(not r["over_threshold"], "one file is not over a 30% threshold")

        w(os.path.join(root, "src/routes.js"), "// routes v2\n")
        git(root, "commit", "-aqm", "routes")
        r = compute(lake, root, 30)
        expect("src/routes.js" in r["affected"]["entry_points"],
               f"a changed entry point is recognised as one: {r['affected']}")

        w(os.path.join(root, "db/migrations/002.sql"), "-- m2\n")
        git(root, "add", "-A"); git(root, "commit", "-qm", "migration")
        r = compute(lake, root, 30)
        expect(r["affected"]["data_model"], "a migration reaches the data model")
        expect("billing" not in r["affected"]["modules"],
               "an untouched module is not dragged in")

    with tempfile.TemporaryDirectory() as tmp:
        root, lake, base = build(tmp)
        w(os.path.join(root, ".github/workflows/ci.yml"), "on: pull_request\n")
        git(root, "commit", "-aqm", "ci")
        r = compute(lake, root, 30)
        expect(not any(r["affected"].values()),
               f"a CI-only change maps to nothing: {r['affected']}")
        expect(r["unmapped"] == [".github/workflows/ci.yml"],
               f"and is reported as unmapped rather than guessed at: {r['unmapped']}")

    with tempfile.TemporaryDirectory() as tmp:
        root, lake, base = build(tmp)
        for i in range(40):
            w(os.path.join(root, f"src/orders/f{i}.js"), "//\n")
        git(root, "add", "-A"); git(root, "commit", "-qm", "many")
        r = compute(lake, root, 30)
        expect(r["over_threshold"], f"a large change trips the threshold: {r['pct']}%")

    with tempfile.TemporaryDirectory() as tmp:
        root, lake, base = build(tmp)
        w(os.path.join(lake, "lake.yaml"),
          'contract: "2.0.0"\nsource_commits:\n  app: "deadbee"\n')
        r = compute(lake, root, 30)
        expect(r["error"] and "not reachable" in r["error"],
               f"an unreachable base is reported, not crashed: {r['error']}")

    with tempfile.TemporaryDirectory() as tmp:
        root, lake, base = build(tmp)
        w(os.path.join(lake, "lake.yaml"), 'contract: "2.0.0"\nsource_commits: {}\n')
        r = compute(lake, root, 30)
        expect(r["error"] and "source_commit" in r["error"],
               "a lake with no source_commit is refused rather than guessed")

    for f in failures:
        print(f"  FAIL  {f}")
    if failures:
        print(f"refresh_scope: self-test FAILED ({len(failures)})")
        return 1
    print("refresh_scope: self-test passed")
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
        description="What a `refresh lake` would have to re-run, computed.")
    p.add_argument("--lake", default=None,
                   help="lake root (default: preferences.output_root in config.yaml)")
    p.add_argument("--root", default=".", help="target repo root")
    p.add_argument("--threshold", type=float, default=30.0,
                   help="percent of mapped files over which a full rebuild is advised")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    p.add_argument("--self-test", action="store_true",
                   help="run this script's own assertions and exit")
    a = p.parse_args(argv)
    if a.self_test:
        return self_test()
    return report(compute(a.lake or _lake_default(), a.root, a.threshold), a.json)


if __name__ == "__main__":
    sys.exit(main())
