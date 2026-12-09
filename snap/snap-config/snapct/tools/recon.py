#!/usr/bin/env python3
"""
recon.py — is this codebase safe to run SnapCT against, and will the tools work?

step-00 is SnapCT's pre-flight, but it is pre-flight for a flight already
booked: it writes config.yaml and state.yaml, and it assumes the answer to
"should we run this at all" is yes. This script asks that question first, writes
nothing anywhere, and answers two things step-00 never asks:

  Scale    — how the repo shards against dispatch.max_files_per_agent, how many
             module boundaries Phase 3 would face, and where the reading budget
             would actually go.

  Fit      — whether repo_map.py, entry_points.py and blast_radius_refresh.py
             understand THIS stack, or whether they will return something
             confident and wrong.

The second is the reason this exists. A tool that finds nothing says so loudly:
entry_points.py reports strategy "unsupported" and a diagnostic. A tool that
finds a *little* says nothing at all — two Express routes in a GraphQL monorepo
come back as `confidence: high` with an empty diagnostics array, and Phase 1
builds its controller inventory on them. So this script counts entry points a
second way, from evidence the parsers do not use, and compares.

Everything here is a candidate for a human to confirm. It never edits the
target, never writes into the lake, and a finding is a reason to look, not
a verdict on the codebase.

Checks
------
  scale          file/LOC totals, the shard plan against max_files_per_agent,
                 Phase 3 boundary count
  entry-points   independent evidence (GraphQL operations, serverless handlers,
                 gRPC services, framework decorators) vs. what entry_points.py
                 reported — the undercount check
  reading-budget how much of `largest_files` is generated code that no agent
                 should spend its budget reading
  blast-radius   whether import resolution works here, and how much cross-
                 boundary coupling travels through specifiers it cannot resolve
                 (workspace package names, unaliased paths)

Exit codes
    0  go — no blocking findings
    1  fix first — at least one blocking finding
    2  could not run (root missing, sibling tools unavailable)

Requirements: Python 3.8+, no external dependencies.

Usage:
    python recon.py --root /path/to/target [--json] [--max-files-per-agent N]
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

TOOL_VERSION = "1.0"
HERE = Path(__file__).resolve().parent

# Kept in step with repo_map.py's floor. Duplicated rather than imported: every
# script in snapct/tools/ runs standalone.
DEFAULT_SKIP_DIRS: Set[str] = {
    ".git", ".hg", ".svn",
    "node_modules", "bower_components", "vendor", "third_party",
    "dist", "build", "out", "target", "obj",
    "__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".tox",
    ".venv", "venv", "env",
    ".next", ".nuxt", ".svelte-kit", ".turbo", ".parcel-cache", ".gradle",
    "coverage", ".nyc_output", ".cache",
    ".idea", ".vscode", ".vs", "TestResults",
    "_snap-output",
    "snapct-output",
    "snapct", ".claude",  # SnapCT's own installed footprint — see repo_map.py's floor
    ".snapct",  # the run log (.snapct/run-log.jsonl) — a different path, same reason
}
SELFTEST_FIXTURES: Path = HERE / "fixtures"

MAX_SCAN_BYTES = 1_000_000        # per file, for the content scans below
DEFAULT_MAX_FILES_PER_AGENT = 1500  # mirrors config.yaml dispatch.max_files_per_agent

# A reported entry-point count this many times smaller than the independent
# evidence is not a shortfall, it is a different question being answered.
UNDERCOUNT_RATIO = 5


# ── Independent entry-point evidence ─────────────────────────────────────────
#
# Deliberately NOT the patterns entry_points.py uses. The whole value of this
# check is that it is a second opinion — if it shared the parsers' blind spots
# it would agree with them and tell us nothing.

GRAPHQL_ROOT_TYPE = re.compile(
    r"\b(?:extend\s+)?type\s+(Query|Mutation|Subscription)\s*\{(.*?)\n\}", re.S)
# Depth-aware rather than an indentation heuristic: a single tab is one
# whitespace character, so `\s{2,}` silently missed tab-indented fields, and a
# wrapped argument list counts as fields unless parens are tracked. Undercounting
# here weakens the very comparison this check exists to make.
GRAPHQL_FIELD = re.compile(r"^([A-Za-z]\w*)\s*[(:]")
SERVERLESS_HANDLER = re.compile(
    r"export\s+(?:const|async\s+function|function)\s+handler\b"
    r"|exports\.handler\s*="
    r"|def\s+lambda_handler\s*\(")
GRPC_SERVICE = re.compile(r"^\s*rpc\s+(\w+)\s*\(", re.M)
CELERY_TASK = re.compile(r"@(?:\w+\.)?(?:task|shared_task)\b")
SIDEKIQ_WORKER = re.compile(r"include\s+Sidekiq::(?:Worker|Job)\b")

EVIDENCE_EXTENSIONS: Dict[str, Tuple[str, ...]] = {
    "graphql": (".graphql", ".gql"),
    "serverless": (".ts", ".js", ".mjs", ".cjs", ".py"),
    "grpc": (".proto",),
    "queue": (".py", ".rb"),
}

# Generated code: real files, but never worth an agent's reading budget. Broader
# than repo_map.py's list on purpose — this script reports what that list misses
# rather than duplicating it.
GENERATED_MARKERS: Tuple[str, ...] = (
    "/generated/", "/__generated__/", "/gen/", ".generated.",
    ".g.cs", ".designer.cs", ".pb.go", "_pb2.py", "_pb2_grpc.py",
    ".pb.cc", ".pb.h", "/migrations/", ".min.js", ".min.css",
)
GENERATED_HEADER = re.compile(
    r"^.{0,80}(?:@generated|DO NOT EDIT|Code generated by|auto-generated|autogenerated)",
    re.I)


# ── Walking ──────────────────────────────────────────────────────────────────

# ── Ignore matching ───────────────────────────────────────────────────────────
#
# A copy of repo_map.py's matcher, duplicated rather than imported for the reason
# every script here is duplicated: each one runs standalone, on a machine that may
# hold only snapct/tools/. Kept byte-identical so a fix lands in one shape.
#
# Added after a self-run pointed SnapCT at its own repository and this tool walked
# straight into snapct/tools/fixtures/ — whole fake projects, whose contents then
# read as the target's own.


def glob_to_regex(pattern: str) -> "re.Pattern[str]":
    """Compile a repo-relative glob into a regex.

    `**/` spans directories (or nothing), `*` and `?` stay within one path
    segment — i.e. the semantics prompts and .gitignore files assume, which
    fnmatch does not provide (its `*` happily eats `/`).
    """
    out: List[str] = []
    i = 0
    n = len(pattern)
    while i < n:
        ch = pattern[i]
        if pattern.startswith("**/", i):
            out.append("(?:[^/]+/)*")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif ch == "*":
            out.append("[^/]*")
            i += 1
        elif ch == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(ch))
            i += 1
    return re.compile("^" + "".join(out) + "$")


class IgnoreRules:
    """A gitignore subset: comments, `dir/`, leading `/` anchor, `!` negation.

    Deliberately not a full gitignore implementation — SnapCT's .snapctignore
    ships with a fixed, simple shape, and the built-in skip floor covers the
    cases a fancier matcher would buy us.
    """

    def __init__(self, patterns: Sequence[str]) -> None:
        self.rules: List[Tuple[bool, bool, "re.Pattern[str]", bool]] = []
        for raw in patterns:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            negated = line.startswith("!")
            if negated:
                line = line[1:].strip()
            if not line:
                continue
            dir_only = line.endswith("/")
            if dir_only:
                line = line.rstrip("/")
            anchored = line.startswith("/")
            if anchored:
                line = line.lstrip("/")
            if not line:
                continue
            # A pattern without a slash matches by basename at any depth;
            # one with a slash matches the repo-relative path.
            has_slash = "/" in line
            regex = glob_to_regex(line)
            self.rules.append((negated, dir_only, regex, has_slash or anchored))

    @classmethod
    def from_file(cls, path: Optional[Path]) -> "IgnoreRules":
        if path is None or not path.is_file():
            return cls([])
        try:
            return cls(path.read_text(encoding="utf-8", errors="ignore").splitlines())
        except OSError:
            return cls([])

    def matches(self, rel_path: str, is_dir: bool) -> bool:
        """Last matching rule wins, so `!keep-me` after a broad pattern works."""
        basename = rel_path.rsplit("/", 1)[-1]
        decision = False
        for negated, dir_only, regex, path_scoped in self.rules:
            if dir_only and not is_dir:
                continue
            target = rel_path if path_scoped else basename
            if regex.match(target):
                decision = not negated
        return decision


def walk(root: Path, ignore: Optional["IgnoreRules"] = None) -> List[str]:
    """Repo-relative paths, pruned by the same floor repo_map.py uses, then by
    `.snapctignore`.

    Three guards, and each one covers what the others cannot. DEFAULT_SKIP_DIRS is
    the floor that works with no configuration. SELFTEST_FIXTURES stops this script
    reading its OWN fixtures — but it compares resolved paths, so it does nothing
    about a *different* checkout's copy, which is exactly what a self-run walks
    into. `.snapctignore` is the only one of the three the target itself controls,
    and it is what the other scanners have always read.

    That gap was not theoretical: pointed at the SnapCT repository, recon counted
    28 GraphQL operations and 5 serverless handlers out of snapct/tools/fixtures/,
    called them independent evidence against entry_points.py's honest zero, and
    raised a blocking entry-point undercount on data that was entirely fake."""
    rules = ignore or IgnoreRules([])
    found: List[str] = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        rel_dir = os.path.relpath(dirpath, root)
        rel_dir = "" if rel_dir == "." else rel_dir.replace(os.sep, "/")
        keep = []
        for name in dirnames:
            if name in DEFAULT_SKIP_DIRS:
                continue
            if name == SELFTEST_FIXTURES.name and \
                    (Path(dirpath) / name).resolve() == SELFTEST_FIXTURES:
                continue
            if rules.matches(f"{rel_dir}/{name}" if rel_dir else name, True):
                continue
            keep.append(name)
        dirnames[:] = keep
        for name in filenames:
            rel = f"{rel_dir}/{name}" if rel_dir else name
            if rules.matches(rel, False):
                continue
            found.append(rel)
    return found


def read(root: Path, rel: str) -> str:
    path = root / rel
    try:
        if path.stat().st_size > MAX_SCAN_BYTES:
            return ""
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


# ── Running the sibling tools ────────────────────────────────────────────────

def run_tool(name: str, args: Sequence[str], out_path: Path) -> Optional[Dict[str, Any]]:
    """Invoke a sibling tool as a subprocess and read its JSON.

    A subprocess rather than an import, so each tool keeps running standalone and
    a failure in one does not take recon down with it.
    """
    script = HERE / f"{name}.py"
    if not script.is_file():
        return None
    try:
        proc = subprocess.run(
            [sys.executable, str(script), *args, "--output", str(out_path), "--quiet"],
            capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode not in (0, 1) or not out_path.is_file():
        return None
    try:
        return json.loads(out_path.read_text(encoding="utf-8"))
    except ValueError:
        return None


# ── Checks ───────────────────────────────────────────────────────────────────

def shard_plan(repo_map: Dict[str, Any], limit: int) -> Dict[str, Any]:
    """How SNAPCT.md's scan-scope budget would cut this tree.

    Mirrors the documented rule: walk the dirs tree top-down and cut at the
    shallowest level whose children each fall under the threshold.
    """
    total = repo_map["totals"]["files"]
    if total <= limit:
        return {"needed": False, "shards": [], "deepest_cut": 0, "over": []}

    shards: List[Dict[str, Any]] = []
    over: List[str] = []
    depth = 1
    for node in repo_map.get("dirs", []):
        if node["files"] == 0:
            continue
        if node["files"] <= limit:
            shards.append({"path": node["path"], "files": node["files"], "loc": node["loc"]})
            continue
        depth = max(depth, 2)
        for child in node.get("children", []):
            shards.append({"path": child["path"], "files": child["files"], "loc": child["loc"]})
            if child["files"] > limit:
                over.append(child["path"])
    shards.sort(key=lambda s: -s["files"])
    return {"needed": True, "shards": shards, "deepest_cut": depth, "over": over}


def find_dir_node(dirs: List[Dict[str, Any]], target_path: str) -> Optional[Dict[str, Any]]:
    """Depth-first search for a `dirs` tree node by path, at any nesting level.

    `dirs` is only the top-level directories; every real subdirectory beyond
    that lives in some ancestor's `children`. A module-pattern parent like
    "src/modules" is almost never a top-level entry — it is nested under
    "src" — so a search that only scans `dirs` itself silently finds nothing
    for the layout this is most often run against.
    """
    for node in dirs:
        if node["path"] == target_path:
            return node
        found = find_dir_node(node.get("children", []), target_path)
        if found is not None:
            return found
    return None


def boundary_count(repo_map: Dict[str, Any]) -> Dict[str, int]:
    """Phase 3's scope: one deep-dive per module boundary, unless deselected."""
    by_parent: Dict[str, int] = {}
    for glob in repo_map.get("module_pattern_candidates", []):
        parent = glob[:-2] if glob.endswith("/*") else glob
        node = find_dir_node(repo_map.get("dirs", []), parent)
        by_parent[glob] = len(node.get("children", [])) if node else 0
    return by_parent


def _count_root_fields(body: str) -> int:
    """Fields of a GraphQL root type, ignoring wrapped argument lines."""
    total = depth = 0
    for line in body.split("\n"):
        stripped = line.strip()
        if depth == 0 and stripped and not stripped.startswith(("#", '"')):
            if GRAPHQL_FIELD.match(stripped):
                total += 1
        depth += line.count("(") - line.count(")")
    return total


def count_resolver_backed(root: Path, files: Sequence[str]) -> int:
    """Handlers that are the implementation of a GraphQL operation, not a peer.

    recon counts GraphQL operations and serverless handlers in separate buckets —
    the same two buckets entry_points.py uses. On a repo where a Lambda implements
    an AppSync resolver, both tools therefore count one endpoint twice, and recon's
    "independent evidence" agrees with an inflated report instead of catching it.
    A second opinion that shares the first one's model of the world is not one.
    """
    import importlib.util

    script = HERE / "entry_points.py"
    if not script.is_file():
        return 0
    try:
        spec = importlib.util.spec_from_file_location("_snapct_ep_wiring", script)
        if spec is None or spec.loader is None:
            return 0
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        loader = getattr(module, "load_resolver_wiring", None)
        if loader is None:
            return 0          # a build predating cross-surface reconciliation
        return len(loader(root, files))
    except Exception:         # noqa: BLE001 — a capability probe never fails the run
        return 0


def entry_point_evidence(root: Path, files: Sequence[str]) -> Dict[str, int]:
    """Count entry points a second way, from signals the parsers do not read."""
    counts = {"graphql_operations": 0, "serverless_handlers": 0,
              "grpc_methods": 0, "queue_workers": 0}

    for rel in files:
        ext = "." + rel.rsplit(".", 1)[-1] if "." in rel else ""

        if ext in EVIDENCE_EXTENSIONS["graphql"]:
            text = read(root, rel)
            for _kind, body in GRAPHQL_ROOT_TYPE.findall(text):
                counts["graphql_operations"] += _count_root_fields(body)

        if ext in EVIDENCE_EXTENSIONS["grpc"]:
            counts["grpc_methods"] += len(GRPC_SERVICE.findall(read(root, rel)))

        if ext in EVIDENCE_EXTENSIONS["serverless"]:
            text = read(root, rel)
            if SERVERLESS_HANDLER.search(text):
                counts["serverless_handlers"] += 1
            if ext in EVIDENCE_EXTENSIONS["queue"] and (
                    CELERY_TASK.search(text) or SIDEKIQ_WORKER.search(text)):
                counts["queue_workers"] += 1

    # Subtract the handlers that are resolver implementations of operations
    # already counted above, so the evidence total is comparable to a
    # reconciled report rather than to an inflated one.
    backed = count_resolver_backed(root, files)
    if backed and counts["serverless_handlers"]:
        counts["serverless_handlers_resolver_backed"] = min(
            backed, counts["serverless_handlers"])
        counts["serverless_handlers"] -= counts["serverless_handlers_resolver_backed"]
    return counts


def reading_budget(repo_map: Dict[str, Any], root: Path) -> Dict[str, Any]:
    """How much of the ranked reading list is machine-generated."""
    largest = repo_map.get("largest_files", [])
    generated: List[Dict[str, Any]] = []
    for entry in largest:
        rel = entry["path"]
        marked = any(m in "/" + rel for m in GENERATED_MARKERS)
        if not marked:
            head = read(root, rel)[:400]
            marked = bool(GENERATED_HEADER.search(head))
        if marked:
            generated.append(entry)
    gen_loc = sum(e["loc"] for e in generated)
    all_loc = sum(e["loc"] for e in largest) or 1
    return {
        "ranked_files": len(largest),
        "generated_files": len(generated),
        "generated_loc": gen_loc,
        "generated_share": gen_loc / all_loc,
        "examples": [e["path"] for e in generated[:5]],
    }


def _blast_radius_module():
    """The sibling blast-radius scanner, loaded by path, or None.

    Every question recon asks it is a question about another tool's capability,
    so each one degrades to a cautious answer rather than crashing the gate.
    """
    import importlib.util

    script = HERE / "blast_radius_refresh.py"
    if not script.is_file():
        return None
    try:
        spec = importlib.util.spec_from_file_location("_snapct_br", script)
        if spec is None or spec.loader is None:
            return None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    except Exception:             # noqa: BLE001 — a capability probe never fails the run
        return None


def _resolver_handles_workspaces(root: Path) -> bool:
    """Does the sibling blast-radius scanner resolve workspace packages here?"""
    module = _blast_radius_module()
    if module is None:
        return False
    loader = getattr(module, "load_workspace_packages", None)
    if loader is None:
        return False              # a build predating workspace support
    try:
        return bool(loader(root))
    except Exception:             # noqa: BLE001
        return False


def _edge_resolution_degraded(root: Path) -> Optional[str]:
    """Why deterministic edge resolution will not work here, or None if it will.

    Asked, never assumed. Until this existed, recon inferred blindness from one
    TypeScript-shaped signal — more than fifty imports resolving through
    workspace package names with no root tsconfig — and every stack that
    resolution cannot read for a completely different reason came out the other
    side being told "import resolution works here".

    On a .NET repo that is not a missing warning, it is the opposite of the
    truth: `blast_radius_refresh.py` detects the .csproj files and declines the
    edge pass, while the gate that runs first has already recommended it. The
    same held for Rails, Spring, Django and Laravel.
    """
    module = _blast_radius_module()
    if module is None:
        return None
    check = getattr(module, "check_unsupported_stack", None)
    if check is None:
        return None               # a build predating degraded-mode detection
    import contextlib, io
    try:
        # check_unsupported_stack narrates to stderr for the benefit of a refresh
        # that is about to degrade. Recon is not running one, and printing "this
        # run skips edge refresh" from a read-only gate would describe something
        # that is not happening.
        with contextlib.redirect_stderr(io.StringIO()):
            reason = check(root)
    except Exception:             # noqa: BLE001
        return None
    return reason if isinstance(reason, str) and reason else None


def blast_radius_fit(root: Path, files: Sequence[str]) -> Dict[str, Any]:
    """Will import resolution find the coupling, or only part of it?"""
    result: Dict[str, Any] = {
        "root_tsconfig": (root / "tsconfig.json").is_file()
                         or (root / "tsconfig.base.json").is_file(),
        "workspace_packages": [],
        "unresolvable_workspace_imports": 0,
    }

    # Workspace packages are imported by NAME — a bare specifier. Whether that
    # is a blind spot depends on what blast_radius_refresh can actually resolve
    # today, so this asks it rather than assuming. Assuming is how a gate starts
    # reporting problems that were fixed two releases ago, which trains the
    # reader to skip it.
    names: List[str] = []
    for rel in files:
        if not rel.endswith("package.json") or rel == "package.json":
            continue
        try:
            data = json.loads(read(root, rel) or "{}")
        except ValueError:
            continue
        name = data.get("name")
        if isinstance(name, str) and name:
            names.append(name)
    result["workspace_packages"] = sorted(set(names))[:40]

    result["resolver_handles_workspaces"] = _resolver_handles_workspaces(root)
    # Asked of the scanner itself, for every stack it declines — not inferred from
    # one TypeScript-shaped signal, which is what left .NET, Rails, Spring, Django
    # and Laravel being told that import resolution works here.
    result["degraded_reason"] = _edge_resolution_degraded(root)

    if names:
        wanted = set(names)
        pattern = re.compile(
            r"""['"]((?:%s)(?:/[^'"]*)?)['"]""" % "|".join(re.escape(n) for n in wanted))
        hits: Dict[str, int] = {}
        for rel in files:
            if not rel.endswith((".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs")):
                continue
            for m in pattern.finditer(read(root, rel)):
                base = m.group(1)
                hits[base] = hits.get(base, 0) + 1
        result["unresolvable_workspace_imports"] = sum(hits.values())
        result["top_workspace_imports"] = sorted(
            hits.items(), key=lambda kv: -kv[1])[:8]
    return result


# ── Run strategy ─────────────────────────────────────────────────────────────

# Above this many files, a single uninterrupted build is a long unsupervised run
# whose first checkpoint is the end of Phase 1. Below it, one go is fine.
ONE_GO_MAX_FILES = 800
PHASE_3_SELECTIVE_ABOVE = 12


def run_strategy(repo_map: Optional[Dict[str, Any]], shards: Dict[str, Any],
                 boundaries: Dict[str, int], br: Dict[str, Any],
                 findings: Sequence["Finding"]) -> Dict[str, Any]:
    """How to actually run this build — the question a verdict alone leaves open.

    "Fix first" and "go" say whether to start. They do not say whether to run all
    four phases in one sitting, how many module deep-dives to commit to, or
    whether the blast-radius script is worth running at all on this stack. Those
    follow from the same facts, so they are answered here rather than left to the
    reader to infer.
    """
    total_files = repo_map["totals"]["files"] if repo_map else 0
    total_boundaries = sum(boundaries.values())
    blocking = [f for f in findings if f.severity == "blocking"]

    if blocking:
        sequence = ("fix the blocking findings, then run phase by phase — the first "
                    "build on a repo this shape is also a test of the tooling")
    elif total_files <= ONE_GO_MAX_FILES and total_boundaries <= PHASE_3_SELECTIVE_ABOVE:
        sequence = "one go — small enough that a single run is reviewable end to end"
    else:
        sequence = ("phase by phase, reviewing the lake between each — at "
                    f"{total_files:,} files a single run's first checkpoint is the "
                    "end of Phase 1, which is a long way to go before seeing whether "
                    "the output is any good")

    if total_boundaries > PHASE_3_SELECTIVE_ABOVE:
        groups = rank_boundaries(repo_map, boundaries) if repo_map else {}
        lines = []
        for glob, members in groups.items():
            top = ", ".join(f"{p.rsplit('/', 1)[-1]} ({loc:,})" for p, loc in members[:3])
            lines.append(f"{glob} — {len(members)} boundaries, largest: {top}")
        phase_3 = {
            "mode": "selective",
            "reason": f"{total_boundaries} boundaries is too many to deep-dive blind",
            "suggestion": "these are separate populations; pick a batch within one "
                          "rather than across all of them — " + " | ".join(lines),
            "warning": "record every skipped boundary as an explicit skip with a "
                       "skip_reason, or step-04's CC-B06 reports each as a coverage gap",
            "groups": {g: [p for p, _ in m] for g, m in groups.items()},
            "candidates": [p for m in groups.values() for p, _ in m],
        }
    else:
        phase_3 = {"mode": "all", "reason": f"{total_boundaries} boundaries is tractable",
                   "suggestion": "", "warning": "", "groups": {}, "candidates": []}

    blind = any(f.code == "blast-radius-blind" for f in findings)
    degraded = any(f.code == "blast-radius-degraded" for f in findings)
    if degraded:
        blast = ("run blast_radius_refresh.py --discover for boundaries and test globs, "
                 "then Carter's LLM edge tracing (step-05) for the edges — the script "
                 "cannot resolve coupling on this stack and will decline that pass")
    elif blind:
        blast = ("skip the script and use Carter's LLM edge tracing (step-05) — import "
                 "resolution cannot see this codebase's coupling")
    else:
        blast = "run blast_radius_refresh.py --discover; import resolution works here"

    return {"sequence": sequence, "phase_3": phase_3, "blast_radius": blast}


def rank_boundaries(repo_map: Dict[str, Any],
                    boundaries: Dict[str, int]) -> "collections.OrderedDict[str, List[Tuple[str, int]]]":
    """Phase 3 candidates grouped by their parent glob, ranked by LOC within each.

    One flat list ranked by size reads as though every boundary is the same kind
    of thing. They are usually not: a repo's parent directories separate
    populations that differ in what a deep-dive is worth — two generations of
    service, or services against the shared libraries they all depend on. On the
    repo that prompted this, `modules/` is the legacy way of writing a service
    and `services/` the current one, and a batch that silently mixes them is a
    worse batch than one that does not.

    The grouping is the repo's own structure, not a guess: whatever
    module_pattern_candidates found. Naming what each group MEANS stays a human
    judgement — this only keeps them apart so the judgement can be made.
    """
    groups: "collections.OrderedDict[str, List[Tuple[str, int]]]" = collections.OrderedDict()
    for glob in boundaries:
        parent = glob[:-2] if glob.endswith("/*") else glob
        node = find_dir_node(repo_map.get("dirs", []), parent)
        members = [(c["path"], c["loc"]) for c in node.get("children", [])] if node else []
        members.sort(key=lambda kv: -kv[1])
        if members:
            groups[glob] = members
    return groups


# ── Findings ─────────────────────────────────────────────────────────────────

class Finding:
    """A finding, and — the part that matters — whose problem it is.

    `owner` separates "this repo needs a change before a build will go well"
    from "SnapCT itself is missing something and will keep getting this wrong on
    every repo of this shape". The second kind is the one that otherwise gets
    quietly worked around per project and never fixed upstream, so recon reports
    it as its own section rather than mixing it in with project chores.
    """

    def __init__(self, code: str, severity: str, owner: str, detail: str,
                 hint: str, snapct_change: str = "") -> None:
        self.code, self.severity, self.owner = code, severity, owner
        self.detail, self.hint, self.snapct_change = detail, hint, snapct_change

    def to_dict(self) -> Dict[str, str]:
        d = {"code": self.code, "severity": self.severity, "owner": self.owner,
             "detail": self.detail, "hint": self.hint}
        if self.snapct_change:
            d["snapct_change"] = self.snapct_change
        return d


def assess(repo_map: Optional[Dict[str, Any]], entries: Optional[Dict[str, Any]],
           evidence: Dict[str, int], budget: Dict[str, Any],
           br: Dict[str, Any], shards: Dict[str, Any],
           boundaries: Dict[str, int]) -> List[Finding]:
    out: List[Finding] = []

    if repo_map is None:
        out.append(Finding(
            "repo-map-failed", "blocking", "snapct",
            "repo_map.py did not produce a map for this root",
            "every phase reads repo-map.json; fix this before running a build"))
        return out

    # ── The undercount check: the reason this script exists ──────────────────
    evidence_total = sum(evidence.values())
    reported = (entries or {}).get("counts", {}).get("total", 0)
    confidence = (entries or {}).get("confidence")
    if entries is None:
        out.append(Finding(
            "entry-points-failed", "warning", "snapct",
            "entry_points.py did not produce a result",
            "Phase 1 falls back to scanning by hand — slower, but not wrong"))
    elif evidence_total and reported * UNDERCOUNT_RATIO < evidence_total:
        kinds = ", ".join(f"{k.replace('_', ' ')}={v}"
                          for k, v in evidence.items() if v)
        out.append(Finding(
            "entry-point-undercount", "blocking", "snapct",
            f"entry_points.py reported {reported} entries at confidence "
            f"'{confidence}', but independent evidence finds {evidence_total} "
            f"({kinds})",
            "Phase 1's controller inventory would start from the smaller number and "
            "believe it; add a parser for this stack, or run Phase 1 with the "
            "entry-point inventory sourced by hand",
            snapct_change="entry_points.py — no parser covers this stack's entry "
                          "points. The thin-result diagnostic already stops it being "
                          "reported confidently, but a parser is what would make "
                          "Phase 1's inventory complete rather than merely honest"))
    elif entries and not entries.get("entries") and evidence_total:
        out.append(Finding(
            "entry-points-empty", "warning", "snapct",
            f"entry_points.py found nothing, independent evidence finds {evidence_total}",
            "expected for a stack with no parser — Phase 1 scans by hand, which is "
            "the documented fallback"))

    # ── Reading budget ──────────────────────────────────────────────────────
    if budget["generated_files"]:
        out.append(Finding(
            "reading-budget-generated", "warning", "snapct",
            f"{budget['generated_files']} of the top {budget['ranked_files']} files by "
            f"LOC are generated ({budget['generated_loc']:,} LOC, "
            f"{budget['generated_share']:.0%} of the ranked list)",
            "sub-agents read largest_files first; add these paths to .snapctignore "
            "so the budget goes to code a human wrote",
            snapct_change="repo_map.py — UNREADABLE_BY_INTENT_* knows .pb.go and .g.cs "
                          "but not generated/ directories or an @generated header, so "
                          "codegen tops the ranked reading list"))

    # ── Scale ───────────────────────────────────────────────────────────────
    if shards["needed"]:
        out.append(Finding(
            "sharding-required", "info", "none",
            f"{repo_map['totals']['files']} files exceeds the per-agent budget; "
            f"{len(shards['shards'])} shards, cut at depth {shards['deepest_cut']}",
            "expected on a repo this size — SNAPCT.md's scan-scope budget handles it "
            "without configuration"))
    if shards["over"]:
        out.append(Finding(
            "shard-still-oversized", "warning", "project",
            f"{len(shards['over'])} shard(s) remain over the budget after the cut: "
            f"{', '.join(shards['over'][:4])}",
            "these need a deeper cut or a lower dispatch.max_files_per_agent"))

    total_boundaries = sum(boundaries.values())
    if total_boundaries > 20:
        listing = ", ".join(f"{g} ({n})" for g, n in boundaries.items())
        out.append(Finding(
            "phase-3-scope", "warning", "project",
            f"{total_boundaries} module boundaries — {listing}",
            "Phase 3 writes one deep-dive per boundary; choose a subset deliberately "
            "and record the skipped ones, or step-04 CC-B06 flags each as a gap"))

    # ── Blast radius ────────────────────────────────────────────────────────
    unresolvable = br.get("unresolvable_workspace_imports", 0)
    degraded_reason = br.get("degraded_reason")
    if degraded_reason:
        out.append(Finding(
            "blast-radius-degraded", "warning", "snapct",
            f"deterministic edge resolution does not work on this stack "
            f"({degraded_reason}) — blast_radius_refresh.py detects it and skips the "
            f"edge pass, preserving whatever edges are already in the map",
            "boundary discovery and test globs still run; the edges have to come from "
            "Carter's LLM edge tracing (step-05, \"refresh blast radius\"). Ask for it "
            "before Phase 3 if you want the batch proposal ordered by dependency "
            "rather than by size",
            snapct_change="recon reports this because the script already knew it and "
                          "nothing asked. Coupling here lives in DI registration, "
                          "annotations or autoloading rather than imports, so a parser "
                          "is a large piece of work — LLM tracing is the supported path, "
                          "not a workaround"))

    if unresolvable > 50 and not br["root_tsconfig"] \
            and not br.get("resolver_handles_workspaces"):
        top = ", ".join(f"{n} ({c})" for n, c in br.get("top_workspace_imports", [])[:3])
        out.append(Finding(
            "blast-radius-blind", "warning", "snapct",
            f"{unresolvable} imports resolve through workspace package names that "
            f"import resolution drops as npm packages ({top}); no root tsconfig "
            f"defines paths for them",
            "the blast-radius map would show boundaries with almost no edges between "
            "them — add root tsconfig paths, or use Carter's LLM edge tracing (step-05)",
            snapct_change="blast_radius_refresh.py — load_ts_aliases reads only a ROOT "
                          "tsconfig; in a workspace monorepo it should also map package "
                          "names to their directories from package.json workspaces"))

    return out


# ── Reporting ────────────────────────────────────────────────────────────────

SEVERITY_ORDER = {"blocking": 0, "warning": 1, "info": 2}


def render(report: Dict[str, Any]) -> None:
    rm, ep = report["repo_map"], report["entry_points"]
    print("recon: is this codebase ready for a SnapCT build?")
    print(f"  root          : {report['root']}")
    if rm:
        t = rm["totals"]
        print(f"  size          : {t['files']:,} files, {t['loc']:,} LOC, {t['dirs']:,} dirs")
        print(f"  framework     : {rm['entry_point_candidates'].get('framework') or 'not recognised'}")
    if ep:
        print(f"  entry points  : {ep['counts']['total']} parsed "
              f"(strategy {ep['strategy']}, confidence {ep['confidence']})")
    ev = report["evidence"]
    if any(ev.values()):
        print("  independent   : " + ", ".join(
            f"{k.replace('_', ' ')}={v}" for k, v in ev.items() if v))
    s = report["shards"]
    if s["needed"]:
        print(f"  shard plan    : {len(s['shards'])} shards, largest "
              f"{max(x['files'] for x in s['shards']):,} files")
    b = report["boundaries"]
    if b:
        print(f"  phase 3 scope : {sum(b.values())} module boundaries "
              f"({', '.join(f'{g}={n}' for g, n in b.items())})")
    print()

    findings = report["findings"]
    if not findings:
        print("  no findings — a plain `snapct build` should be safe here")
    for f in sorted(findings, key=lambda f: SEVERITY_ORDER[f["severity"]]):
        print(f"  [{f['severity']}] {f['code']}  (owner: {f['owner']})")
        print(f"      {f['detail']}")
        print(f"      → {f['hint']}")

    upstream = report["snapct_changes"]
    if upstream:
        print()
        print("  CHANGES NEEDED IN SNAPCT ITSELF")
        print("  These recur on every repo of this shape until fixed upstream. Working")
        print("  around them per project is how a tooling gap becomes permanent.")
        for u in upstream:
            print(f"    - {u['snapct_change']}")

    st = report["strategy"]
    print()
    print("  HOW TO RUN THIS BUILD")
    print(f"    sequence     : {st['sequence']}")
    p3 = st["phase_3"]
    print(f"    phase 3      : {p3['mode']} — {p3['reason']}")
    if p3["suggestion"]:
        print(f"                   {p3['suggestion']}")
    if p3["warning"]:
        print(f"                   ! {p3['warning']}")
    print(f"    blast radius : {st['blast_radius']}")

    print()
    print(f"recon: {report['verdict']}")
    if report["blocking"]:
        print("  A fresh `snapct build` must NOT proceed until these are cleared, or a")
        print("  human explicitly approves running anyway — in which case record the")
        print("  approval and its reason in state-manifest.md § Tooling gaps.")


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Pre-flight recon: can SnapCT handle this repo, and do its "
                    "tools understand this stack?")
    parser.add_argument("--root", default=".", help="project root to assess")
    parser.add_argument("--max-files-per-agent", type=int,
                        default=DEFAULT_MAX_FILES_PER_AGENT,
                        help=f"dispatch budget to shard against "
                             f"(default: {DEFAULT_MAX_FILES_PER_AGENT})")
    parser.add_argument("--ignore", default=None,
                        help="ignore file in gitignore syntax "
                             "(default: <root>/.snapctignore)")
    parser.add_argument("--json", action="store_true", help="emit the report as JSON")
    parser.add_argument("--self-test", action="store_true",
                        help="run this script's own assertions and exit")
    args = parser.parse_args(argv)

    if args.self_test:
        return _run_self_test()

    root = Path(args.root)
    if not root.is_dir():
        print(f"recon: {root} does not exist or is not a directory", file=sys.stderr)
        return 2
    root = root.resolve()

    with tempfile.TemporaryDirectory(prefix="snapct-recon-") as holder:
        scratch = Path(holder)
        repo_map = run_tool("repo_map", ["--root", str(root)], scratch / "repo-map.json")
        entries = run_tool(
            "entry_points",
            ["--root", str(root), "--repo-map", str(scratch / "repo-map.json")],
            scratch / "entry-points.json")

        ignore = IgnoreRules.from_file(
            Path(args.ignore) if args.ignore else root / ".snapctignore")
        files = walk(root, ignore)
        evidence = entry_point_evidence(root, files)
        budget = reading_budget(repo_map, root) if repo_map else {
            "ranked_files": 0, "generated_files": 0, "generated_loc": 0,
            "generated_share": 0.0, "examples": []}
        br = blast_radius_fit(root, files)
        shards = shard_plan(repo_map, args.max_files_per_agent) if repo_map else {
            "needed": False, "shards": [], "deepest_cut": 0, "over": []}
        boundaries = boundary_count(repo_map) if repo_map else {}

    findings = assess(repo_map, entries, evidence, budget, br, shards, boundaries)
    blocking = [f for f in findings if f.severity == "blocking"]
    strategy = run_strategy(repo_map, shards, boundaries, br, findings)
    verdict = ("fix first — " + ", ".join(f.code for f in blocking)) if blocking else (
        "go, with caveats" if findings else "go")

    report = {
        "tool_version": TOOL_VERSION,
        "root": str(root),
        "repo_map": repo_map,
        "entry_points": entries,
        "evidence": evidence,
        "reading_budget": budget,
        "blast_radius": br,
        "shards": shards,
        "boundaries": boundaries,
        "findings": [f.to_dict() for f in findings],
        "blocking": [f.code for f in blocking],
        "snapct_changes": [f.to_dict() for f in findings if f.snapct_change],
        "strategy": strategy,
        "verdict": verdict,
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        render(report)
    return 1 if blocking else 0


def _run_self_test() -> int:
    """Delegate to selftest.py — the assertions that ship beside this script."""
    import importlib.util

    path = HERE / "selftest.py"
    if not path.is_file():
        print(f"recon: --self-test needs selftest.py and fixtures/, which "
              f"`snapct init` deliberately does not scaffold. Run it from the "
              f"installed package instead:\n"
              f"  python node_modules/@snap/snapct/snapct/tools/selftest.py "
              f"--tool recon", file=sys.stderr)
        return 2
    spec = importlib.util.spec_from_file_location("_snapct_selftest", path)
    if spec is None or spec.loader is None:
        print(f"recon: could not load {path}", file=sys.stderr)
        return 2
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.main(["--tool", "recon", "--verbose"])


if __name__ == "__main__":
    sys.exit(main())
