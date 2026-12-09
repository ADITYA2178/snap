#!/usr/bin/env python3
"""Write and read the context lake's `lake.yaml`.

`lake.yaml` sits at the lake root. It is the one file Snap reads to learn which
contract the lake follows, which commits it was built from, and how much of it a
given task should load. It also carries the lake's own version and status, which
used to live in `context-lake-version.md`.

The writer is a script, not Carter, so the contract version, the commits and the
dates are never typed by hand. Run it at the end of every build phase and after
every refresh promote.

    python lake_yaml.py write                       # create or refresh lake.yaml
    python lake_yaml.py write --status verified --verification-result pass
    python lake_yaml.py write --bump minor          # 0.1.0 -> 0.2.0
    python lake_yaml.py write --repo backend=../backend --repo web=../web
    python lake_yaml.py show [--json]               # print what is recorded
    python lake_yaml.py baseline [--repo NAME=PATH] # are the recorded commits in this repo? (S2)

A greenfield lake has no code yet: `source_commits` may be empty and the branch reads
`unknown`. It records `use_case`, `plan_revision` (from prd/sources.md) and
`planning.root` (the planning folder, relative to the workspace root) instead.

`baseline` is the git check intake runs before it merges a plan into an existing lake. A
project made with `git clone` or a fork has the lake's commits; one copied without history does
not, and then `refresh` stops and `check_lake.py --stale` warns on every line. Exit 0: every
recorded commit is in the repo. Exit 1: one is missing (the JSON names it). Exit 2: nothing to check.

Options:
    --lake PATH        lake root (default: preferences.output_root in config.yaml)
    --repo NAME=PATH   a target repo the lake was built from; repeatable.
                       Default: project.target_root from config.yaml.
    --status S         in-progress | baseline | verified | stale | issues-found
    --verification-result R
    --bump patch|minor raise lake_version
    --keep-commits     leave source_commits as recorded (a partial refresh promote)
    --config PATH      config.yaml to read (default: snapct/config.yaml)
    --use-case U       greenfield | brownfield | rewrite (default: project.use_case in config)
    --json             machine-readable output

Standard library only. The file is written with a fixed layout and read back with
a small parser that knows only that layout, so it needs no PyYAML.

Exit codes: 0 ok · 1 nothing to read · 2 usage or write error.
"""

import argparse
import importlib.util
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

CONTRACT_VERSION = "2.1.0"
USE_CASES = ("greenfield", "brownfield", "rewrite")
OLD_FEATURE_BUDGET = 6000      # the default before contract 2.1.0
NEW_FEATURE_BUDGET = 10000
FILENAME = "lake.yaml"
STATUSES = ("in-progress", "baseline", "verified", "stale", "issues-found")

HERE = Path(__file__).resolve().parent
SNAPCT_DIR = HERE.parent

DEFAULT_PROFILES = """\
profiles:
  rules: { budget: 1500 }
  feature: { budget: 10000 }
  overview: { budget: 10000, files: [prd/index.md, prd/personas/, prd/product-journeys/, prd/product-rules.md, prd/nfr.md] }
  requirements: { files: [overview, features/] }
"""

# Keys written in this order. Anything else found in an existing file is kept at
# the end, so a team's own additions survive a refresh.
SCALAR_KEYS = ("contract", "snapct_version", "generated", "branch", "use_case", "plan_revision",
               "lake_version", "status", "last_verified", "verification_result")


# ── Reading ──────────────────────────────────────────────────────────────────

def _unquote(v: str) -> str:
    v = v.split(" #", 1)[0].strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def parse(text: str) -> Dict[str, object]:
    """lake.yaml -> {scalar: str, source_commits: {name: sha}, profiles: raw text,
    extra: raw text}. Knows only the layout `render` writes."""
    out: Dict[str, object] = {"source_commits": {}, "planning": {}, "profiles": "", "extra": ""}
    block: Optional[str] = None
    raw: Dict[str, List[str]] = {}
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            if block in ("profiles", "extra"):
                raw.setdefault(block, []).append(line)
            continue
        if not line.startswith((" ", "\t")):
            m = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", line)
            if not m:
                continue
            key, val = m.group(1), m.group(2)
            if key == "source_commits":
                block = "source_commits"
            elif key == "planning":
                block = "planning"
            elif key == "profiles":
                block = "profiles"
                raw["profiles"] = [line]
            elif key in SCALAR_KEYS:
                block = None
                out[key] = _unquote(val)
            else:
                block = "extra"
                raw.setdefault("extra", []).append(line)
            continue
        if block == "source_commits":
            m = re.match(r"^\s+([^\s:]+)\s*:\s*(.*)$", line)
            if m:
                out["source_commits"][_unquote(m.group(1))] = _unquote(m.group(2))  # type: ignore[index]
        elif block == "planning":
            m = re.match(r"^\s+([^\s:]+)\s*:\s*(.*)$", line)
            if m:
                out["planning"][m.group(1)] = _unquote(m.group(2))  # type: ignore[index]
        elif block in ("profiles", "extra"):
            raw.setdefault(block, []).append(line)
    out["profiles"] = "\n".join(raw.get("profiles", []))
    out["extra"] = "\n".join(raw.get("extra", []))
    return out


def load(lake: Path) -> Optional[Dict[str, object]]:
    try:
        return parse((lake / FILENAME).read_text(encoding="utf-8"))
    except OSError:
        return None


def source_commit_for(lake: Path, repo_name: Optional[str] = None) -> Optional[str]:
    """The commit the lake says it was built from. With several repos, the one
    named `repo_name`; otherwise the only entry, otherwise the first."""
    data = load(lake)
    if not data:
        return None
    commits: Dict[str, str] = data["source_commits"]  # type: ignore[assignment]
    if not commits:
        return None
    if repo_name and repo_name in commits:
        return commits[repo_name]
    return next(iter(commits.values()))


# ── Writing ──────────────────────────────────────────────────────────────────

def _git(root: Path, *args: str) -> str:
    try:
        proc = subprocess.run(["git", "-C", str(root), *args],
                              capture_output=True, text=True, timeout=30)
        return proc.stdout.strip() if proc.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def baseline(lake: Path, repos: List[Tuple[str, Path]]) -> Dict[str, object]:
    """{"reachable": bool, "commits": [{"repo", "commit", "reachable"}]}: is each commit in
    `source_commits` a commit of the repo it names (or of the only repo, when names differ)?"""
    recorded: Dict[str, str] = (load(lake) or {}).get("source_commits") or {}  # type: ignore[assignment]
    by_name = {name: path for name, path in repos}
    rows = []
    for name, sha in recorded.items():
        path = by_name.get(name) or (repos[0][1] if len(repos) == 1 else None)
        ok = bool(path) and bool(sha) and bool(_git(path, "cat-file", "-t", f"{sha}^{{commit}}"))  # type: ignore[arg-type]
        rows.append({"repo": name, "commit": sha, "reachable": ok})
    return {"reachable": bool(rows) and all(r["reachable"] for r in rows), "commits": rows}


def snapct_version() -> str:
    try:
        text = (SNAPCT_DIR / "snapct-version.md").read_text(encoding="utf-8")
    except OSError:
        return "unknown"
    m = re.search(r"^snapct_version:\s*[\"']?([^\"'\s]+)", text, re.M)
    return m.group(1) if m else "unknown"


def config_target_roots(config: Optional[Path] = None) -> List[Path]:
    """project.target_root from config.yaml. Discovery writes it as a path from where the
    user runs SnapCT — "." inside the project, "../api" for a sibling — and that place is
    the workspace root, the parent of snapct/. Empty when unset or still a placeholder."""
    cfg = config or (SNAPCT_DIR / "config.yaml")
    try:
        text = cfg.read_text(encoding="utf-8")
    except OSError:
        return []
    for line in text.splitlines():
        m = re.match(r"^\s*target_root\s*:\s*(.*?)\s*$", line)
        if m:
            v = _unquote(m.group(1))
            if v and not v.startswith("["):
                p = Path(v).expanduser()
                return [(p if p.is_absolute() else cfg.resolve().parent.parent / p).resolve()]
    return []


def config_value(key: str, config: Optional[Path] = None) -> str:
    """A scalar from config.yaml by key name, or "" when unset or still a placeholder."""
    cfg = config or (SNAPCT_DIR / "config.yaml")
    try:
        text = cfg.read_text(encoding="utf-8")
    except OSError:
        return ""
    for line in text.splitlines():
        m = re.match(r"^\s*%s\s*:\s*(.*?)\s*$" % re.escape(key), line)
        if m:
            v = _unquote(m.group(1))
            return "" if (not v or v.startswith("[")) else v
    return ""


def config_use_case(config: Optional[Path] = None) -> str:
    v = config_value("use_case", config).lower()
    return v if v in USE_CASES else ""


def config_planning_root(config: Optional[Path] = None) -> str:
    """preferences.planning_root as a path from the workspace root, the parent of snapct/.
    The config value is taken from the snapct/ folder (or is absolute). "" when unset or
    when the folder lies outside the workspace: that real path stays in config.yaml."""
    cfg = config or (SNAPCT_DIR / "config.yaml")
    v = config_value("planning_root", cfg)
    if not v:
        return ""
    p = Path(v).expanduser()
    absolute = (p if p.is_absolute() else cfg.resolve().parent / p).resolve()
    workspace = cfg.resolve().parent.parent
    try:
        return absolute.relative_to(workspace).as_posix() or "."
    except ValueError:
        return ""


def plan_revision_from(lake: Path) -> str:
    """plan_revision from prd/sources.md, as a frontmatter key or a `plan_revision: N`
    line. "" when the register is absent or carries none."""
    try:
        text = (lake / "prd" / "sources.md").read_text(encoding="utf-8")
    except OSError:
        return ""
    m = re.search(r"^[\s>*-]*\**plan_revision\**\s*:\s*\**\s*[\"']?(\d+)", text, re.M)
    return m.group(1) if m else ""


def _contract_tuple(v: str) -> Tuple[int, ...]:
    return tuple(int(x) if x.isdigit() else 0 for x in (v.split(".") + ["0", "0", "0"])[:3])


def upgrade_profiles(profiles: str, old_contract: str) -> str:
    """One-time rule: a lake moving from a contract before 2.1.0 with the old default
    feature budget (6000) gets the new one (10000). A custom value is left alone."""
    if not profiles or not old_contract:
        return profiles
    if _contract_tuple(old_contract) >= _contract_tuple(CONTRACT_VERSION):
        return profiles
    return re.sub(r"(\bfeature\s*:\s*\{\s*budget\s*:\s*)%d(\s*[,}])" % OLD_FEATURE_BUDGET,
                  r"\g<1>%d\g<2>" % NEW_FEATURE_BUDGET, profiles)


def bump(version: str, kind: str) -> str:
    parts = [int(x) if x.isdigit() else 0 for x in (version.split(".") + ["0", "0", "0"])[:3]]
    if kind == "minor":
        parts[1] += 1
        parts[2] = 0
    else:
        parts[2] += 1
    return ".".join(str(x) for x in parts)


def render(data: Dict[str, object]) -> str:
    q = lambda v: f'"{v}"' if re.search(r"[:#\s]|^$", str(v)) or re.match(r"^\d", str(v)) else str(v)
    lines = [
        f"# {FILENAME} — written by snapct/tools/lake_yaml.py. Do not edit by hand.",
        f'contract: "{data["contract"]}"',
        f'snapct_version: "{data["snapct_version"]}"',
        f'generated: {data["generated"]}',
        f'branch: {data["branch"]}',
    ]
    if data.get("use_case"):
        lines.append(f'use_case: {data["use_case"]}')
    if data.get("plan_revision"):
        lines.append(f'plan_revision: {data["plan_revision"]}')
    if data.get("planning_root"):
        lines += ["planning:", f'  root: {q(data["planning_root"])}']
    lines.append("source_commits:")
    commits: Dict[str, str] = data["source_commits"]  # type: ignore[assignment]
    for name, sha in commits.items():
        lines.append(f'  {q(name)}: "{sha}"')
    if not commits:
        lines[-1] = "source_commits: {}"
    lines += [
        f'lake_version: "{data["lake_version"]}"',
        f'status: {data["status"]}',
        f'last_verified: {q(data["last_verified"])}',
        f'verification_result: {q(data["verification_result"])}',
    ]
    profiles = str(data.get("profiles") or DEFAULT_PROFILES).rstrip("\n")
    lines.append(profiles)
    extra = str(data.get("extra") or "").strip("\n")
    # `features:` is a folder, or a list once a feature is promoted to a folder of
    # its own — a team may change it, so an existing value is kept as it stands.
    if not re.search(r"^features\s*:", extra, re.M):
        extra = ("features: features/\n" + extra).strip("\n")
    if extra:
        lines.append(extra)
    return "\n".join(lines) + "\n"


def build(lake: Path, repos: List[Tuple[str, Path]], status: Optional[str],
          result: Optional[str], bump_kind: Optional[str],
          keep_commits: bool = False, config: Optional[Path] = None,
          use_case: Optional[str] = None) -> Dict[str, object]:
    old = load(lake) or {}
    today = datetime.date.today().isoformat()
    commits: Dict[str, str] = {}
    branch = ""
    for name, path in ([] if keep_commits else repos):
        sha = _git(path, "rev-parse", "HEAD")
        if sha:
            commits[name] = sha
        if not branch:
            branch = _git(path, "rev-parse", "--abbrev-ref", "HEAD")
    if not commits:
        commits = dict(old.get("source_commits") or {})  # type: ignore[arg-type]
    version = str(old.get("lake_version") or "0.1.0")
    if bump_kind:
        version = bump(version, bump_kind)
    new_status = status or str(old.get("status") or "in-progress")
    old_planning: Dict[str, str] = old.get("planning") or {}  # type: ignore[assignment]
    return {
        "contract": CONTRACT_VERSION,
        "use_case": use_case or config_use_case(config) or str(old.get("use_case") or ""),
        "plan_revision": plan_revision_from(lake) or str(old.get("plan_revision") or ""),
        "planning_root": (config_planning_root(config) if config_value("planning_root", config)
                          else str(old_planning.get("root") or "")),
        "snapct_version": snapct_version(),
        "generated": today,
        "branch": branch or str(old.get("branch") or "unknown"),
        "source_commits": commits,
        "lake_version": version,
        "status": new_status,
        "last_verified": today if new_status == "verified" else str(old.get("last_verified") or "not yet verified"),
        "verification_result": result or str(old.get("verification_result") or "not yet run"),
        "profiles": upgrade_profiles(str(old.get("profiles") or ""), str(old.get("contract") or "")),
        "extra": old.get("extra") or "",
    }


def apply_page_status(lake: Path) -> List[Dict[str, str]]:
    """Set every feature page's `status` from its lines (page_status.py). Returns the changes."""
    if not (lake / "features").is_dir():
        return []
    spec = importlib.util.spec_from_file_location("_snapct_page_status_ly", HERE / "page_status.py")
    module = importlib.util.module_from_spec(spec)          # type: ignore[arg-type]
    spec.loader.exec_module(module)                         # type: ignore[union-attr]
    return module.apply(lake)["changed"]


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description="Write or read the lake's lake.yaml.")
    p.add_argument("command", choices=("write", "show", "baseline"))
    p.add_argument("--lake", default=None, help="lake root (default: preferences.output_root)")
    p.add_argument("--repo", action="append", default=[], metavar="NAME=PATH")
    p.add_argument("--status", choices=STATUSES, default=None)
    p.add_argument("--verification-result", default=None)
    p.add_argument("--bump", choices=("patch", "minor"), default=None)
    p.add_argument("--keep-commits", action="store_true")
    p.add_argument("--config", default=None, help="config.yaml (default: snapct/config.yaml)")
    p.add_argument("--use-case", choices=USE_CASES, default=None)
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    config = Path(a.config) if a.config else None

    if a.lake:
        lake = Path(a.lake)
    else:
        sys.path.insert(0, str(HERE))
        from lake_paths import lake_root
        lake = lake_root()

    if a.command == "show":
        data = load(lake)
        if data is None:
            print(f"lake_yaml: no {FILENAME} in {lake} — a legacy lake, or none yet", file=sys.stderr)
            return 1
        print(json.dumps(data, indent=2) if a.json else (lake / FILENAME).read_text(encoding="utf-8"), end="" if not a.json else "\n")
        return 0

    repos: List[Tuple[str, Path]] = []
    for spec in a.repo:
        name, _, path = spec.partition("=")
        if not path:
            print(f"lake_yaml: --repo wants NAME=PATH, got {spec!r}", file=sys.stderr)
            return 2
        repos.append((name, Path(path).expanduser().resolve()))
    if not repos:
        repos = [(r.name, r) for r in config_target_roots(config)]

    if a.command == "baseline":
        result = baseline(lake, repos)
        if not result["commits"]:
            print("lake_yaml: the lake records no source commit — nothing to check", file=sys.stderr)
            return 2
        print(json.dumps(result, indent=2) if a.json else
              "lake_yaml: " + ("every recorded commit is in the repo" if result["reachable"] else
                               "not in the repo: " + ", ".join(r["commit"] for r in result["commits"] if not r["reachable"])))
        return 0 if result["reachable"] else 1

    data = build(lake, repos, a.status, a.verification_result, a.bump, a.keep_commits,
                 config, a.use_case)
    try:
        lake.mkdir(parents=True, exist_ok=True)
        (lake / FILENAME).write_text(render(data), encoding="utf-8")
    except OSError as exc:
        print(f"lake_yaml: could not write {lake / FILENAME}: {exc}", file=sys.stderr)
        return 2
    changed = apply_page_status(lake)
    if a.json:
        print(json.dumps({**data, "page_status_changed": changed}, indent=2))
    else:
        if changed:
            print(f"lake_yaml: page status updated on {len(changed)} page"
                  f"{'s' if len(changed) != 1 else ''} (page_status.py)")
        n = len(data["source_commits"])  # type: ignore[arg-type]
        print(f"lake_yaml: wrote {lake / FILENAME} "
              f"(contract {data['contract']}, {n} source commit{'s' if n != 1 else ''}, "
              f"status {data['status']})")
        if not n and data.get("use_case") != "greenfield":
            print("lake_yaml: warning — no source commit recorded; pass --repo NAME=PATH "
                  "or set project.target_root in config.yaml", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
