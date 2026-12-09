#!/usr/bin/env python3
"""
refresh_specs.py — what Snap's finished work adds to a refresh.

A refresh that only reads the git diff misses what Snap already knows. A build that
changed `BR-112` wrote that line itself and marked it `verified ... by snap-build`;
the same diff may also have changed a rule the spec never cited. This script holds
the facts a refresh needs to handle both, and the one mechanical write it makes:

    specs               done Snap specs and stories newer than the last refresh
    mark                set a feature-page line's trust marks in staging
    flag-architecture   stage "no architecture note found" lines in architecture/index.md

`refresh_scope.py` calls `plan()` and puts the result in its JSON, so Carter reads
one report. Nothing here writes to the lake itself: `mark` and `flag-architecture`
write into `<lake>/.cache/refresh-staging/`, and a person promotes.

Where done work lives (both are searched, under `<workspace root>/_snap-output/`):

    implementation-artifacts/**/spec-*.md        a build with no spec folder
    specs/spec-{slug}/stories/{id}-{slug}.md     a story built from a spec folder

A spec counts when its frontmatter says `status: done`, names a `feature:`, and the
file is newer than the lake's `generated` date. `SPEC.md` is the parent spec, not a
build record, and is never read.

    python refresh_specs.py specs --lake LAKE
    python refresh_specs.py mark --lake LAKE --page features/refunds.md --head SHA \\
        --verified BR-112 --changed "BR-113=return window now 30 days in code"
    python refresh_specs.py flag-architecture --lake LAKE --line "2026-10-01 — ..."

Requirements: Python 3.8+, no external dependencies (git on PATH for the diff checks).

Exit codes:
    0  done
    1  nothing to do, or a named page / line was not found
    2  bad usage
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

STAGING = os.path.join(".cache", "refresh-staging")
UNREVIEWED = "## Unreviewed changes"
NEEDS_CONFIRMATION = "needs-confirmation"

# A directory directly under one of these is read as a service or module directory.
SERVICE_PARENTS = {"services", "modules", "packages", "apps", "workers", "functions",
                   "lambdas", "microservices", "bg-modules", "jobs"}
MANIFESTS = ("package.json", "composer.json", "go.mod", "Gemfile", "pom.xml",
             "Cargo.toml", "pyproject.toml")
INFRA_PATH = re.compile(
    r"(^|/)(Dockerfile[^/]*|docker-compose[^/]*\.ya?ml|serverless\.ya?ml|[^/]+\.tf|"
    r"(k8s|kubernetes|helm|terraform|infra|deploy)/[^/]+)$", re.I)
QUEUE_PATTERNS = (
    ("cron", re.compile(r"@Cron\(|cron\.schedule\(|CronJob\b|@Scheduled\b|schedule\.every", re.I)),
    ("queue", re.compile(r"new\s+Queue\(|registerQueue|createQueue|BullModule|@Processor\(|"
                         r"\bSQS\b|\bamqp\b|rabbitmq|Celery\(|\bsidekiq\b", re.I)),
    ("topic", re.compile(r"\bKafka(Client|Producer|Consumer)?\b|createTopic|\bSNS\b|"
                         r"PubSub\b|EventBridge|@EventPattern|@MessagePattern", re.I)),
)
NON_DEP_KEYS = {"version", "name", "node", "npm", "license", "main", "type", "private",
                "description", "author", "module", "types", "url", "go"}


def _git(root: str, *args: str) -> Tuple[int, str]:
    try:
        proc = subprocess.run(["git", "-C", root, *args], capture_output=True,
                              text=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return 127, ""
    return proc.returncode, proc.stdout


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def _check_lake():
    import check_lake
    return check_lake


# ── Done specs ────────────────────────────────────────────────────────────────

def outputs_root(lake: str) -> Path:
    """`<workspace root>/_snap-output/` — the folder the lake sits inside."""
    return Path(os.path.abspath(lake)).parent


def last_refresh(lake: str) -> Optional[float]:
    """Start of the day `lake.yaml` says it was last written, as a timestamp."""
    import lake_yaml
    data = lake_yaml.load(Path(lake)) or {}
    raw = str(data.get("generated") or "")[:10]
    try:
        return datetime.datetime.strptime(raw, "%Y-%m-%d").timestamp()
    except ValueError:
        return None


def design_notes_present(text: str) -> bool:
    """True when a `## Design Notes` section holds something besides comments and the
    template's own placeholder."""
    m = re.search(r"^##\s+Design Notes\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    if not m:
        return False
    body = re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S)
    body = body.replace("DESIGN_RATIONALE_AND_EXAMPLES", "")
    return bool(body.strip())


def _candidate_files(out: Path) -> Iterable[Tuple[Path, str]]:
    impl = out / "implementation-artifacts"
    if impl.is_dir():
        for p in sorted(impl.rglob("spec-*.md")):
            yield p, "spec"
    specs = out / "specs"
    if specs.is_dir():
        for p in sorted(specs.glob("spec-*/stories/*.md")):
            yield p, "story"


def find_done_specs(lake: str, since: Optional[float] = None) -> List[Dict[str, Any]]:
    """Done specs and stories that name a feature and are newer than `since`."""
    cl = _check_lake()
    out = outputs_root(lake)
    found: List[Dict[str, Any]] = []
    for path, kind in _candidate_files(out):
        if path.name == "SPEC.md":
            continue
        if since is not None and path.stat().st_mtime < since:
            continue
        text = _read(path)
        if not text.startswith("---"):
            continue
        end = text.find("\n---", 3)
        if end == -1:
            continue
        fm = cl.parse_simple_yaml(text[3:end])
        if str(fm.get("status", "")).strip().lower() != "done":
            continue
        feature = str(fm.get("feature") or "").strip()
        if not feature:
            continue
        rules = fm.get("rules_touched") or []
        if isinstance(rules, str):
            rules = [r.strip() for r in rules.strip("[]").split(",") if r.strip()]
        label = path.stem if kind == "spec" else f"{path.parent.parent.name}/{path.stem}"
        found.append({
            "path": os.path.relpath(path, out), "kind": kind, "label": label,
            "feature": feature, "rules_touched": [str(r) for r in rules],
            "design_notes": design_notes_present(text),
        })
    return found


# ── Feature pages ─────────────────────────────────────────────────────────────

def feature_page_slugs(lake: str) -> set:
    base = Path(lake) / "features"
    slugs = set()
    if base.is_dir():
        for p in base.iterdir():
            if p.is_file() and p.suffix == ".md":
                slugs.add(p.stem)
            elif p.is_dir() and (p / "index.md").is_file():
                slugs.add(p.name)
    return slugs


def page_sources(lake: str) -> Dict[str, Dict[str, List[str]]]:
    """page path -> {source file: [line IDs citing it]}, for every feature page line
    that names a `source:` in code."""
    cl = _check_lake()
    result: Dict[str, Dict[str, List[str]]] = {}
    for page in cl.v2_pages(Path(lake)):
        if not page.rel.startswith("features/"):
            continue
        for line in page.lines:
            if line.retired:
                continue
            source = line.fields.get("source", "")
            if not source or source.startswith("["):
                continue
            path = re.split(r":\d", source, maxsplit=1)[0].strip()
            result.setdefault(page.rel, {}).setdefault(path, []).append(line.ident)
    return result


def page_for_feature(lake: str, slug: str) -> Optional[str]:
    for rel in (f"features/{slug}.md", f"features/{slug}/index.md"):
        if (Path(lake) / rel).is_file():
            return rel
    return None


def pages_to_rescan(lake: str, changed: List[str],
                    done: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Every page that cites a changed file — cited by a done spec or not — plus the page
    of every feature a done spec names."""
    changed_set = set(changed)
    rows: Dict[str, Dict[str, Any]] = {}
    for rel, sources in page_sources(lake).items():
        hit = {src: ids for src, ids in sources.items() if src in changed_set}
        if hit:
            rows[rel] = {"page": rel, "changed_sources": sorted(hit),
                         "lines": sorted({i for ids in hit.values() for i in ids}),
                         "specs": []}
    for spec in done:
        rel = page_for_feature(lake, spec["feature"])
        if not rel:
            continue
        row = rows.setdefault(rel, {"page": rel, "changed_sources": [], "lines": [],
                                    "specs": []})
        row["specs"].append(spec["label"])
        for rule in spec["rules_touched"]:
            if rule not in row["lines"]:
                row["lines"].append(rule)
    return [rows[k] for k in sorted(rows)]


def new_feature_pages(lake: str, done: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    have = feature_page_slugs(lake)
    seen: Dict[str, List[str]] = {}
    for spec in done:
        if spec["feature"] not in have:
            seen.setdefault(spec["feature"], []).append(spec["path"])
    return [{"feature": k, "page": f"features/{k}.md", "specs": v}
            for k, v in sorted(seen.items())]


# ── Architecture flags ────────────────────────────────────────────────────────

def _architecture_text(lake: str) -> str:
    base = Path(lake) / "architecture"
    if not base.is_dir():
        return ""
    return "\n".join(_read(p) for p in sorted(base.rglob("*.md"))).lower()


def _added_dependencies(path: str, patch: str) -> List[str]:
    names: List[str] = []
    base = os.path.basename(path)
    # A line that only gained or lost a trailing comma shows up as removed and added;
    # it is not a new dependency.
    removed = {raw[1:].strip().rstrip(",") for raw in patch.splitlines()
               if raw.startswith("-") and not raw.startswith("---")}
    for raw in patch.splitlines():
        if not raw.startswith("+") or raw.startswith("+++"):
            continue
        line = raw[1:].strip()
        if line.rstrip(",") in removed:
            continue
        name = None
        if base in ("package.json", "composer.json"):
            m = re.match(r'"([^"]+)"\s*:\s*"[\^~><=*\d]', line)
            name = m.group(1) if m and m.group(1) not in NON_DEP_KEYS else None
        elif base == "go.mod":
            m = re.match(r"([\w./\-]+)\s+v\d", line)
            name = m.group(1) if m else None
        elif base == "Gemfile":
            m = re.match(r"gem\s+['\"]([^'\"]+)['\"]", line)
            name = m.group(1) if m else None
        elif base == "pom.xml":
            m = re.match(r"<artifactId>([^<]+)</artifactId>", line)
            name = m.group(1) if m else None
        elif base in ("Cargo.toml", "pyproject.toml"):
            m = re.match(r'([\w\-]+)\s*=\s*["{]', line)
            name = m.group(1) if m and m.group(1) not in NON_DEP_KEYS else None
        if name:
            names.append(name)
    return names


def _new_service_dirs(root: str, base: str, changes: List[Tuple[str, str]]) -> List[str]:
    out: List[str] = []
    seen = set()
    for status, path in changes:
        if status != "A":
            continue
        parts = path.split("/")
        for i in range(1, len(parts)):
            if parts[i - 1] not in SERVICE_PARENTS:
                continue
            directory = "/".join(parts[:i + 1]) if i + 1 < len(parts) else None
            if not directory or directory in seen:
                continue
            seen.add(directory)
            rc, listing = _git(root, "ls-tree", "-r", "--name-only", base, "--", directory)
            if rc == 0 and not listing.strip():
                out.append(directory)
    return sorted(out)


def architecture_flags(lake: str, root: str, base: str,
                       changes: List[Tuple[str, str]],
                       done: List[Dict[str, Any]],
                       today: Optional[str] = None) -> List[Dict[str, str]]:
    """One staged line per thing that appeared with no architecture note: a service or
    module directory, a dependency, a queue/topic/cron, an infra file, or a done spec
    with Design Notes."""
    today = today or datetime.date.today().isoformat()
    known = _architecture_text(lake)
    spec_slugs = ", ".join(s["label"] for s in done) or "none"
    flags: List[Dict[str, str]] = []

    def add(kind: str, what: str, key: str) -> None:
        if key.lower() in known:
            return
        flags.append({"kind": kind, "what": what, "line":
                      f"{today} — {what}; no architecture note found; spec: {spec_slugs}"})

    for directory in _new_service_dirs(root, base, changes):
        add("directory", f"new service/module directory {directory}", directory)

    for _status, path in changes:
        if os.path.basename(path) in MANIFESTS:
            rc, patch = _git(root, "diff", "-U0", f"{base}..HEAD", "--", path)
            if rc == 0:
                for name in sorted(set(_added_dependencies(path, patch))):
                    add("dependency", f"new dependency {name} in {path}", name)

    for status, path in changes:
        if status == "A" and INFRA_PATH.search(path):
            add("infra", f"new infra file {path}", path)

    rc, patch = _git(root, "diff", "-U0", f"{base}..HEAD")
    if rc == 0:
        current, hits = "", {}
        for raw in patch.splitlines():
            if raw.startswith("+++ b/"):
                current = raw[6:]
            elif raw.startswith("+") and not raw.startswith("+++") and current:
                if re.search(r"(^|/)(tests?|__tests__|spec|fixtures?)(/|$)|\.(test|spec)\.", current):
                    continue
                for kind, pattern in QUEUE_PATTERNS:
                    if pattern.search(raw) and (kind, current) not in hits:
                        hits[(kind, current)] = True
        for (kind, file) in sorted(hits):
            add(kind, f"new {kind} in {file}", file)

    for spec in done:
        if spec["design_notes"]:
            add("design-notes", f"{spec['label']} records design notes", spec["label"])
    return flags


# ── Plan (what refresh_scope.py calls) ────────────────────────────────────────

def plan(lake: str, root: str, base: Optional[str],
         changes: Optional[List[Tuple[str, str]]],
         since: Optional[float] = None) -> Dict[str, Any]:
    done = find_done_specs(lake, since if since is not None else last_refresh(lake))
    changed = [p for _s, p in (changes or [])]
    return {
        "done_specs": done,
        "pages_to_rescan": pages_to_rescan(lake, changed, done),
        "new_feature_pages": new_feature_pages(lake, done),
        "architecture_flags": (architecture_flags(lake, root, base, changes or [], done)
                               if base and changes is not None else []),
    }


# ── Marks ─────────────────────────────────────────────────────────────────────

def _staged_path(lake: str, rel: str) -> Path:
    return Path(lake) / STAGING / rel


def _set_field(lines: List[str], start: int, name: str, value: str) -> int:
    """Set `  name: value` in the field block under lines[start]; returns lines added."""
    i = start + 1
    while i < len(lines) and re.match(r"^\s{2,}[A-Za-z_]+:", lines[i]):
        if re.match(rf"^\s{{2,}}{name}:", lines[i], re.I):
            indent = re.match(r"^(\s+)", lines[i]).group(1)
            lines[i] = f"{indent}{name}: {value}"
            return 0
        i += 1
    lines.insert(i, f"  {name}: {value}")
    return 1


def mark_lines(lake: str, page: str, head: str, verified: List[str],
               changed: Dict[str, str]) -> Dict[str, Any]:
    """Write trust marks onto a staged copy of a feature page.

    verified  the code still matches: `verified: <head> by refresh`; `confirmed` is left
              alone, because nothing about the behaviour changed.
    changed   the code no longer matches: the old `verified` stays, `confirmed` becomes
              needs-confirmation and a `note:` says what differs. The sentence itself is
              rewritten by the re-scan, not here.
    """
    live = Path(lake) / page
    staged = _staged_path(lake, page)
    source = staged if staged.is_file() else live
    if not source.is_file():
        return {"error": f"{page} is neither staged nor in the lake", "marked": []}
    lines = _read(source).split("\n")
    marked, missing = [], []
    for ident, how in [(i, None) for i in verified] + [(i, n) for i, n in changed.items()]:
        idx = next((n for n, raw in enumerate(lines)
                    if re.match(rf"^-\s+{re.escape(ident)}\b", raw)), None)
        if idx is None:
            missing.append(ident)
            continue
        if how is None:
            _set_field(lines, idx, "verified", f"{head} by refresh")
            marked.append({"id": ident, "mark": "verified"})
        else:
            _set_field(lines, idx, "confirmed", NEEDS_CONFIRMATION)
            _set_field(lines, idx, "note", how)
            marked.append({"id": ident, "mark": NEEDS_CONFIRMATION})
    if missing and not marked:
        return {"error": f"no line {', '.join(missing)} on {page}", "marked": []}
    staged.parent.mkdir(parents=True, exist_ok=True)
    staged.write_text("\n".join(lines), encoding="utf-8")
    return {"error": None, "page": page, "staged": str(staged), "marked": marked,
            "missing": missing}


def stage_architecture_flags(lake: str, flag_lines: List[str]) -> Dict[str, Any]:
    rel = "architecture/index.md"
    live = Path(lake) / rel
    staged = _staged_path(lake, rel)
    source = staged if staged.is_file() else live
    if not source.is_file():
        return {"error": f"{rel} does not exist, so there is nowhere to flag it", "added": []}
    text = _read(source)
    new = [ln for ln in flag_lines if ln not in text]
    if not new:
        return {"error": None, "added": [], "staged": str(staged)}
    block = "\n".join(f"- {ln}" for ln in new)
    if UNREVIEWED in text:
        text = re.sub(rf"({re.escape(UNREVIEWED)}[^\n]*\n)", lambda m: m.group(1) + "\n" + block + "\n",
                      text, count=1)
    else:
        text = text.rstrip("\n") + f"\n\n{UNREVIEWED}\n\n{block}\n"
    staged.parent.mkdir(parents=True, exist_ok=True)
    staged.write_text(text, encoding="utf-8")
    return {"error": None, "added": new, "staged": str(staged)}


# ── CLI ───────────────────────────────────────────────────────────────────────

def _lake_default() -> str:
    from lake_paths import lake_root
    return str(lake_root())


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description="What Snap's finished work adds to a refresh.")
    p.add_argument("--self-test", action="store_true", help="run this script's own assertions")
    sub = p.add_subparsers(dest="cmd")

    s = sub.add_parser("specs", help="done specs and stories since the last refresh (JSON)")
    s.add_argument("--lake", default=None)
    s.add_argument("--all", action="store_true", help="ignore the last-refresh date")

    m = sub.add_parser("mark", help="set trust marks on a staged feature page")
    m.add_argument("--lake", default=None)
    m.add_argument("--page", required=True, help="lake-relative page, e.g. features/refunds.md")
    m.add_argument("--head", required=True, help="full HEAD commit to record")
    m.add_argument("--verified", default="", help="comma-separated IDs whose code still matches")
    m.add_argument("--changed", action="append", default=[], metavar="ID=NOTE",
                   help="an ID whose code no longer matches, with a note (repeatable)")

    f = sub.add_parser("flag-architecture", help="stage architecture/index.md flag lines")
    f.add_argument("--lake", default=None)
    f.add_argument("--line", action="append", default=[], required=True)

    a = p.parse_args(argv)
    if a.self_test:
        return self_test()
    if not a.cmd:
        p.print_usage(sys.stderr)
        return 2
    lake = a.lake or _lake_default()

    if a.cmd == "specs":
        print(json.dumps(find_done_specs(lake, None if a.all else last_refresh(lake)), indent=1))
        return 0
    if a.cmd == "mark":
        changed: Dict[str, str] = {}
        for item in a.changed:
            ident, _, note = item.partition("=")
            changed[ident.strip()] = note.strip() or "code no longer matches this line"
        r = mark_lines(lake, a.page, a.head,
                       [i.strip() for i in a.verified.split(",") if i.strip()], changed)
        if r["error"]:
            print(f"refresh_specs: {r['error']}", file=sys.stderr)
            return 1
        print(f"refresh_specs: marked {len(r['marked'])} line(s) on {a.page} (staged)")
        if r["missing"]:
            print(f"  not found: {', '.join(r['missing'])}", file=sys.stderr)
        return 0
    r = stage_architecture_flags(lake, a.line)
    if r["error"]:
        print(f"refresh_specs: {r['error']}", file=sys.stderr)
        return 1
    print(f"refresh_specs: staged {len(r['added'])} architecture flag(s)")
    return 0


# ── Self-test ─────────────────────────────────────────────────────────────────

PAGE = """---
type: Feature
title: Refunds
slug: refunds
status: verified
source_commit: a1b2c3d
timestamp: 2026-09-01
owner: "[not stated]"
---

# Refunds

## 4. Functional requirements

#### FR-1: Refund an order
A buyer can ask for a refund. Realizes UJ-1.

Rules: BR-112, BR-113

## 5. Business rules this feature owns

- BR-112 Refunds are allowed within 45 days of delivery
  feature: refunds
  source: services/refunds/validate.ts:41
  verified: a1b2c3d by refresh
  confirmed: Priya (client), 2026-09-12
- BR-113 A refund over 500 needs approval
  feature: refunds
  source: services/refunds/approve.ts:9
  verified: a1b2c3d by refresh
  confirmed: Priya (client), 2026-09-12
"""

SPEC = """---
title: Partial refunds
status: done
feature: refunds
rules_touched: [BR-112]
---

## Design Notes

Queue the payout so a retry cannot double-pay.
"""


def self_test() -> int:
    failures: List[str] = []

    def expect(cond: bool, msg: str) -> None:
        print(("  ok    " if cond else "  FAIL  ") + msg)
        if not cond:
            failures.append(msg)

    def w(path: Path, text: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def git(root: str, *args: str) -> None:
        subprocess.run(["git", "-C", root, "-c", "user.email=t@t", "-c", "user.name=t", *args],
                       check=True, capture_output=True)

    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp)
        lake, repo = ws / "_snap-output" / "context", ws / "app"
        w(lake / "lake.yaml", 'contract: "2.0.0"\ngenerated: 2026-01-01\nsource_commits:\n  app: "x"\n')
        w(lake / "features" / "refunds.md", PAGE)
        w(lake / "architecture" / "index.md", "# Architecture\n\nQueues: none yet.\n")
        out = ws / "_snap-output"
        w(out / "implementation-artifacts" / "spec-partial-refunds.md", SPEC)
        w(out / "specs" / "spec-orders" / "stories" / "2-1-cancel.md",
          SPEC.replace("refunds", "orders").replace("BR-112", "BR-7"))
        w(out / "specs" / "spec-orders" / "SPEC.md", SPEC)
        w(out / "implementation-artifacts" / "spec-draft.md",
          SPEC.replace("done", "draft"))
        w(out / "implementation-artifacts" / "spec-nofeature.md",
          SPEC.replace("feature: refunds\n", ""))

        done = find_done_specs(str(lake), None)
        labels = sorted(d["label"] for d in done)
        expect(labels == ["spec-orders/2-1-cancel", "spec-partial-refunds"],
               f"finds a done spec and a done story, skips SPEC.md, drafts, and specs with no feature ({labels})")
        old = out / "implementation-artifacts" / "spec-partial-refunds.md"
        os.utime(old, (1_000_000, 1_000_000))
        newer = find_done_specs(str(lake), last_refresh(str(lake)))
        expect([d["label"] for d in newer] == ["spec-orders/2-1-cancel"],
               "a spec older than the last refresh is left out")
        expect(done[0]["rules_touched"] or done[1]["rules_touched"], "rules_touched is read")
        expect(all(d["design_notes"] for d in done), "non-empty Design Notes is detected")
        expect(not design_notes_present("## Design Notes\n\n<!-- delete -->\n\nDESIGN_RATIONALE_AND_EXAMPLES\n\n## V\n"),
               "the template's placeholder is not design notes")

        expect([n["feature"] for n in new_feature_pages(str(lake), done)] == ["orders"],
               "a feature with no page is reported; one with a page is not")

        rows = pages_to_rescan(str(lake), ["services/refunds/approve.ts"],
                               [d for d in done if d["feature"] == "refunds"])
        expect(len(rows) == 1 and rows[0]["page"] == "features/refunds.md"
               and "BR-113" in rows[0]["lines"] and "BR-112" in rows[0]["lines"],
               "a changed source file pulls in its page (BR-113, not cited by the spec) beside the cited BR-112")

        r = mark_lines(str(lake), "features/refunds.md", "f" * 40, ["BR-112"],
                       {"BR-113": "approval limit is 1000 in code"})
        staged = _read(Path(r["staged"]))
        expect(r["error"] is None and ("verified: " + "f" * 40 + " by refresh") in staged,
               "a matching line is marked verified by refresh")
        b113 = staged.split("- BR-113")[1]
        expect("confirmed: needs-confirmation" in b113 and "note: approval limit is 1000" in b113
               and "verified: a1b2c3d by refresh" in b113,
               "a changed line keeps its old verified, goes to needs-confirmation, and carries a note")
        expect("confirmed: Priya" in staged.split("- BR-113")[0],
               "a matching line keeps its confirmation")
        expect(PAGE == _read(lake / "features" / "refunds.md"), "the live page is untouched")
        expect(mark_lines(str(lake), "features/refunds.md", "f" * 40, ["BR-999"], {})["error"],
               "an unknown ID is an error")

        added = stage_architecture_flags(str(lake), ["2026-10-01 — new queue in a.ts; no architecture note found; spec: s"])
        again = stage_architecture_flags(str(lake), ["2026-10-01 — new queue in a.ts; no architecture note found; spec: s"])
        text = _read(Path(added["staged"]))
        expect(UNREVIEWED in text and "new queue in a.ts" in text and again["added"] == [],
               "an architecture flag is staged once, under Unreviewed changes")

        # git-backed flags
        repo.mkdir()
        git(str(repo), "init", "-q")
        w(repo / "package.json", '{\n  "name": "app",\n  "version": "1.0.0",\n  "dependencies": {\n    "express": "^4.0.0"\n  }\n}\n')
        w(repo / "services" / "refunds" / "validate.ts", "export const a = 1\n")
        git(str(repo), "add", "-A"); git(str(repo), "commit", "-qm", "base")
        base = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                              capture_output=True, text=True).stdout.strip()
        w(repo / "package.json", '{\n  "name": "app",\n  "version": "1.0.1",\n  "dependencies": {\n    "express": "^4.0.0",\n    "bullmq": "^5.0.0"\n  }\n}\n')
        w(repo / "services" / "payouts" / "run.ts", "import { Queue } from 'bullmq'\nconst q = new Queue('payouts')\n")
        w(repo / "Dockerfile", "FROM node\n")
        w(repo / "services" / "refunds" / "extra.ts", "export const b = 2\n")
        git(str(repo), "add", "-A"); git(str(repo), "commit", "-qm", "work")
        changes = [("M", "package.json"), ("A", "services/payouts/run.ts"),
                   ("A", "Dockerfile"), ("A", "services/refunds/extra.ts")]
        flags = architecture_flags(str(lake), str(repo), base, changes, done[:1], "2026-10-01")
        kinds = sorted(f["kind"] for f in flags)
        expect(kinds == ["dependency", "design-notes", "directory", "infra", "queue"],
               f"flags a new directory, dependency, queue, infra file and design notes ({kinds})")
        expect(not any("version" in f["what"] for f in flags),
               "a version bump is not a dependency")
        expect(not any("services/refunds" in f["what"] and f["kind"] == "directory" for f in flags),
               "a file added inside an existing directory is not a new directory")
        expect(all("no architecture note found; spec: " in f["line"] for f in flags),
               "every flag line has the contract's wording")
        w(lake / "architecture" / "index.md", "# Architecture\n\nWe use bullmq for payouts.\n")
        again = architecture_flags(str(lake), str(repo), base, changes, [], "2026-10-01")
        expect(not any(f["kind"] == "dependency" for f in again),
               "a dependency the architecture already mentions is not flagged")

    print(f"\nrefresh_specs self-test: {'FAILED' if failures else 'all passed'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
