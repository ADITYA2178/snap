#!/usr/bin/env python3
"""
entry_points.py — deterministic entry-point extraction, with locations.

repo_map.py answers "which files probably declare entry points" by globbing
convention paths. This script answers the next question — "which entry points,
declared where" — by actually reading the route/controller declarations, so
Phase 1's controller inventory starts from a list of real endpoints with
file:line locations instead of a list of files to go read.

Same split as the rest of snapct/tools/: the script computes facts, Carter
verifies and renders them. What comes back is explicitly *candidates with
locations*, never an inventory:

  - Parsing is regex-level, not a real parser for any of these languages. A
    route built by a loop, a metaprogrammed controller, or a path assembled from
    constants will be missed, and nothing here knows about runtime mounting.
  - Convention-derived entries (Rails `resources`, ABP application-service
    methods) are inferences from a naming convention, not declarations that were
    read. They carry confidence "medium" and say so.
  - An unsupported or undetected framework returns strategy "unsupported" with
    an empty `entries` list, and every caller falls back to scanning as it did
    before this script existed.

Output schema (this docstring is the contract):

    {
      "generated": "2026-08-31T12:00:00Z",
      "source_commit": "a1b2c3d…" | null,
      "root": "/abs/path/to/target",
      "tool_version": "1.0",

      // "declaration:<framework>" when a framework's parsers ran;
      // "unsupported" when no framework was detected or none has a parser.
      "strategy": "declaration:rails",
      "framework": "rails" | null,

      // Overall confidence in the extraction as a whole:
      //   high   — explicit route declarations were parsed
      //   medium — the framework's surface is partly convention-derived
      //   low    — many files were read and almost nothing was found; the
      //            detected framework is probably not where this system's entry
      //            points live. A fragment, not an inventory.
      //   none   — nothing was extracted
      "confidence": "high",

      "entries": [
        {
          "method": "GET" | "POST" | … | "resources" | null,
          "path": "/api/orders" | null,
          "file": "config/routes.rb",     // repo-relative
          "line": 42,                      // 1-indexed
          "symbol": "OrdersController#index" | null,
          "confidence": "high" | "medium",
          "kind": "route" | "controller-action" | "resource" | "service-method",
          "raw": "get '/api/orders' => 'orders#index'"   // the matched source line, trimmed
        }
      ],

      "counts": {"total": 12, "by_method": {"GET": 7, …}, "by_file": {…}},
      "files_parsed": 3,

      // Same spirit as repo_map.py's diagnostics: where this script's own
      // coverage came up short, so a gap is visible instead of silent.
      "diagnostics": [{"code": "…", "severity": "warning", "detail": "…", "hint": "…"}]
    }

Frameworks with parsers: rails, express, nest, next, django, flask, fastapi,
spring, laravel, aspnet, abp, go. Everything else → "unsupported".

Requirements: Python 3.8+, no external dependencies.

Usage:
    python entry_points.py [options]

Options:
    --root PATH        Project root (default: current directory)
    --output PATH      Output path, or "-" for stdout
                       (default: <lake>/.cache/entry-points.json)
    --repo-map PATH    repo-map.json to read the detected framework from
                       (default: <lake>/.cache/repo-map.json). Optional —
                       without it this script fingerprints the stack itself.
    --framework NAME   Force a framework, skipping detection entirely.
    --ignore PATH      Ignore file, gitignore subset
                       (default: <root>/.snapctignore)
    --max-file-bytes N Skip files larger than this (default: 2000000)
    --quiet            Suppress the summary on stderr
    --self-test        Run this script's own assertions against
                       snapct/tools/fixtures/ and exit — every parser above,
                       checked end to end on a real tree. See selftest.py.

Exit codes:
    0  ran (including a clean "unsupported" result — that is not a failure)
    1  --self-test only: an assertion failed
    2  could not run (root missing, output not writable)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

TOOL_VERSION = "1.0"

# This script's own demo projects (see fixtures/README.md). They are whole fake
# repos — a Gemfile, a dozen package.json files, an abp.json — so a walk that
# descends into them fingerprints SnapCT's test data as the user's stack. The
# always-prune floor above is matched by name; this one is matched by resolved
# absolute path, so a directory the user happens to call "fixtures" is still
# walked as the source it is. `snapct init` does not scaffold them and
# .snapctignore lists them, but neither guard is present when someone copies
# this directory somewhere by hand — hence the floor.
SELFTEST_FIXTURES: Path = Path(__file__).resolve().parent / "fixtures"

# Kept in step with repo_map.py's floor. Duplicated rather than imported on
# purpose: every script in snapct/tools/ runs standalone, with no cross-imports
# to break when a user copies one somewhere.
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
DOTNET_BUILD_DIRS: Set[str] = {"bin", "obj"}
DOTNET_PROJECT_SUFFIXES: Tuple[str, ...] = (".csproj", ".fsproj", ".vbproj")

MAX_ENTRIES = 2000          # a cap so a generated-routes file cannot flood the JSON

# A *thin* result — many files read, almost nothing found — is the dangerous
# case. An empty result already reports strategy "unsupported" and a diagnostic;
# a nearly-empty one reported "confidence: high" with no diagnostic at all,
# which is indistinguishable from a correct answer. Two express routes in a
# 398-operation GraphQL monorepo is what this catches.
#
# Deliberately not a bare ratio. A framework whose parse targets are broad
# (flask and fastapi glob **/*.py) legitimately reads thousands of files for a
# few hundred routes, and must not trip this. Both conditions must hold: enough
# files read for the sample to mean anything, AND a yield far below even a
# sparse-but-real codebase. Measured against the fixture corpus, whose ratios
# run 1.33–4.00; the repo that prompted this sat at 0.0011.
THIN_MIN_FILES_PARSED = 100
THIN_ENTRIES_PER_FILE = 0.02        # fewer than one entry per fifty files read

# Test files declare routes too — against a test client, not the running app.
# Counting them would inflate the inventory with endpoints that do not exist in
# production, so they are excluded from every framework's parse set.
TEST_PATH = re.compile(
    r"(^|/)(tests?|spec|specs|__tests__|e2e|cypress|playwright)/"
    r"|(^|/)test_[^/]*$"
    r"|[._-](test|spec)\.[a-z]+$"
    r"|(^|/)[^/]*_(test|spec)\.[a-z]+$",
    re.IGNORECASE,
)
HTTP_METHODS = ("GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS")


# ── Framework detection (only used when repo-map.json is absent) ──────────────

FRAMEWORK_FINGERPRINTS: Tuple[Tuple[str, str, Optional[str]], ...] = (
    ("rails", "Gemfile", "rails"),
    ("nest", "package.json", "@nestjs/core"),
    ("next", "package.json", '"next"'),
    ("express", "package.json", '"express"'),
    ("fastify", "package.json", '"fastify"'),
    ("django", "requirements.txt", "django"),
    ("django", "pyproject.toml", "django"),
    ("fastapi", "requirements.txt", "fastapi"),
    ("fastapi", "pyproject.toml", "fastapi"),
    ("flask", "requirements.txt", "flask"),
    ("flask", "pyproject.toml", "flask"),
    ("spring", "pom.xml", "spring-boot"),
    ("spring", "build.gradle", "spring-boot"),
    ("laravel", "composer.json", "laravel/framework"),
    ("go", "go.mod", None),
)

# Which files each framework's parsers want to read. Matched against
# repo-relative paths; `**/` spans directories.
PARSE_TARGETS: Dict[str, Tuple[str, ...]] = {
    "rails":   ("config/routes.rb", "**/config/routes.rb", "config/routes/**/*.rb"),
    "express": ("**/*.js", "**/*.ts", "**/*.mjs", "**/*.cjs"),
    "nest":    ("**/*.controller.ts", "**/*.resolver.ts", "**/*.gateway.ts"),
    "next":    ("pages/api/**/*.ts", "pages/api/**/*.js",
                "**/app/api/**/route.ts", "**/app/api/**/route.js"),
    "django":  ("**/urls.py",),
    "flask":   ("**/*.py",),
    "fastapi": ("**/*.py",),
    "spring":  ("**/*.java", "**/*.kt"),
    "laravel": ("routes/*.php", "**/routes/*.php", "app/Http/Controllers/**/*.php"),
    "aspnet":  ("**/*.cs",),
    "abp":     ("**/*.cs",),
    "go":      ("**/*.go",),
}

# express/fastify share a parser; fastify is detected but routed to it.
FRAMEWORK_ALIASES: Dict[str, str] = {"fastify": "express"}

# Entry-point surfaces that are NOT alternatives to a web framework — they sit
# alongside one. A repo can be Express AND expose 400 GraphQL operations AND
# deploy 493 Lambda handlers; the first real codebase this script met was all
# three at once, and picking a single "framework" for it meant reporting 2 of
# 893 entry points. So these run in addition to whatever framework was detected,
# whenever their target files exist, and never instead of it.
SUPPLEMENTARY_TARGETS: Dict[str, Tuple[str, ...]] = {
    "graphql": ("**/*.graphql", "**/*.gql"),
    "serverless": ("**/*.ts", "**/*.js", "**/*.mjs", "**/*.py"),
}


# ── Glob and ignore matching (same subset repo_map.py implements) ─────────────


def glob_to_regex(pattern: str) -> "re.Pattern[str]":
    out: List[str] = []
    i, n = 0, len(pattern)
    while i < n:
        if pattern.startswith("**/", i):
            out.append("(?:[^/]+/)*")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("^" + "".join(out) + "$")


class IgnoreRules:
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
            line = line.rstrip("/")
            anchored = line.startswith("/")
            line = line.lstrip("/")
            if not line:
                continue
            self.rules.append(
                (negated, dir_only, glob_to_regex(line), "/" in line or anchored)
            )

    @classmethod
    def from_file(cls, path: Optional[Path]) -> "IgnoreRules":
        if path is None or not path.is_file():
            return cls([])
        try:
            return cls(path.read_text(encoding="utf-8", errors="ignore").splitlines())
        except OSError:
            return cls([])

    def matches(self, rel_path: str, is_dir: bool) -> bool:
        basename = rel_path.rsplit("/", 1)[-1]
        decision = False
        for negated, dir_only, regex, path_scoped in self.rules:
            if dir_only and not is_dir:
                continue
            if regex.match(rel_path if path_scoped else basename):
                decision = not negated
        return decision


def walk_files(root: Path, ignore: IgnoreRules) -> List[str]:
    """Every non-ignored file, repo-relative. Same pruning floor as repo_map.py."""
    found: List[str] = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        rel_dir = os.path.relpath(dirpath, root)
        rel_dir = "" if rel_dir == "." else rel_dir.replace(os.sep, "/")
        is_dotnet = any(f.endswith(DOTNET_PROJECT_SUFFIXES) for f in filenames)
        kept = []
        for name in dirnames:
            if name in DEFAULT_SKIP_DIRS:
                continue
            if is_dotnet and name in DOTNET_BUILD_DIRS:
                continue
            if name == SELFTEST_FIXTURES.name and \
                    (Path(dirpath) / name).resolve() == SELFTEST_FIXTURES:
                continue
            child = f"{rel_dir}/{name}" if rel_dir else name
            if ignore.matches(child, is_dir=True):
                continue
            kept.append(name)
        dirnames[:] = kept
        for name in filenames:
            rel = f"{rel_dir}/{name}" if rel_dir else name
            if not ignore.matches(rel, is_dir=False):
                found.append(rel)
    return found


# ── Per-framework parsers ─────────────────────────────────────────────────────
#
# Each parser takes (rel_path, lines) and yields entry dicts. They are
# deliberately shallow: one regex per declaration form, matched line by line.
# Anything a regex cannot see is a documented miss, not a silent one — the
# caller is told to verify and fill gaps, and diagnostics flag empty results.

RAILS_VERB = re.compile(
    r"^\s*(get|post|put|patch|delete|match|root)\s+(.+?)\s*$", re.IGNORECASE)
RAILS_PATH = re.compile(r"""['"]([^'"]+)['"]""")
RAILS_TO = re.compile(r"""(?:=>|to:)\s*['"]([^'"]+)['"]""")
RAILS_RESOURCES = re.compile(r"^\s*(resources?|namespace|scope)\s+:?([\w/]+)")


def parse_rails(rel: str, lines: List[str]) -> List[Dict[str, Any]]:
    out = []
    for i, line in enumerate(lines, 1):
        if line.lstrip().startswith("#"):
            continue
        m = RAILS_VERB.match(line)
        if m:
            verb, rest = m.group(1).lower(), m.group(2)
            path_m = RAILS_PATH.search(rest)
            to_m = RAILS_TO.search(rest)
            out.append(_entry(
                method="GET" if verb == "root" else verb.upper(),
                path="/" if verb == "root" else (path_m.group(1) if path_m else None),
                file=rel, line=i,
                symbol=to_m.group(1) if to_m else None,
                confidence="high", kind="route", raw=line))
            continue
        m = RAILS_RESOURCES.match(line)
        if m and m.group(1).startswith("resource"):
            # Expands to the seven RESTful routes at runtime; a convention, not
            # a declaration we read, so it is reported as one medium-confidence
            # entry for the LLM to expand rather than seven invented ones.
            out.append(_entry(
                method="resources", path=f"/{m.group(2)}", file=rel, line=i,
                symbol=m.group(2), confidence="medium", kind="resource", raw=line))
    return out


EXPRESS_ROUTE = re.compile(
    r"""\b(?:app|router|server|api|[a-zA-Z_$][\w$]*Router)\."""
    r"""(get|post|put|patch|delete|all|head|options)\s*\(\s*['"`]([^'"`]+)['"`]""")


def parse_express(rel: str, lines: List[str]) -> List[Dict[str, Any]]:
    out = []
    for i, line in enumerate(lines, 1):
        stripped = line.lstrip()
        if stripped.startswith("//") or stripped.startswith("*"):
            continue
        for m in EXPRESS_ROUTE.finditer(line):
            out.append(_entry(
                method=m.group(1).upper(), path=m.group(2), file=rel, line=i,
                symbol=None, confidence="high", kind="route", raw=line))
    return out


NEST_CONTROLLER = re.compile(r"""@Controller\s*\(\s*['"`]?([^'"`)]*)['"`]?\s*\)""")
NEST_METHOD = re.compile(
    r"""@(Get|Post|Put|Patch|Delete|All|Head|Options)\s*\(\s*['"`]?([^'"`)]*)['"`]?\s*\)""")
NEST_FN = re.compile(r"^\s*(?:public\s+|private\s+|protected\s+)?(?:async\s+)?(\w+)\s*\(")


def parse_nest(rel: str, lines: List[str]) -> List[Dict[str, Any]]:
    out = []
    prefix = ""
    for i, line in enumerate(lines, 1):
        c = NEST_CONTROLLER.search(line)
        if c:
            prefix = "/" + c.group(1).strip("/") if c.group(1).strip() else ""
            continue
        m = NEST_METHOD.search(line)
        if not m:
            continue
        sub = m.group(2).strip()
        path = prefix + ("/" + sub.strip("/") if sub else "")
        # The handler name is on one of the next few lines, after any other
        # decorators stacked on the same method.
        symbol = None
        for ahead in lines[i:i + 6]:
            if ahead.lstrip().startswith("@"):
                continue
            fm = NEST_FN.match(ahead)
            if fm and fm.group(1) not in ("if", "for", "while", "switch", "return"):
                symbol = fm.group(1)
            break
        out.append(_entry(
            method=m.group(1).upper(), path=path or "/", file=rel, line=i,
            symbol=symbol, confidence="high", kind="route", raw=line))
    return out


def parse_next(rel: str, lines: List[str]) -> List[Dict[str, Any]]:
    """Next.js routes ARE the file path; handlers are the exported verbs."""
    out = []
    route = "/" + re.sub(r"^(?:src/)?(?:pages|app)/", "", rel)
    route = re.sub(r"/route\.(ts|js)$|\.(ts|js)$", "", route)
    exported = re.compile(
        r"export\s+(?:async\s+)?function\s+(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\b")
    found = False
    for i, line in enumerate(lines, 1):
        m = exported.search(line)
        if m:
            found = True
            out.append(_entry(method=m.group(1), path=route, file=rel, line=i,
                              symbol=m.group(1), confidence="high", kind="route", raw=line))
    if not found:
        # Pages-router default export: one handler for every method.
        out.append(_entry(method=None, path=route, file=rel, line=1, symbol="default",
                          confidence="medium", kind="route",
                          raw="(file-path route, default export handler)"))
    return out


DJANGO_PATH = re.compile(
    r"""\b(?:re_path|path|url)\s*\(\s*[frbu]*['"]([^'"]*)['"]\s*,\s*([\w.]+)""")


def parse_django(rel: str, lines: List[str]) -> List[Dict[str, Any]]:
    out = []
    for i, line in enumerate(lines, 1):
        if line.lstrip().startswith("#"):
            continue
        for m in DJANGO_PATH.finditer(line):
            out.append(_entry(method=None, path="/" + m.group(1).lstrip("^/"),
                              file=rel, line=i, symbol=m.group(2),
                              confidence="high", kind="route", raw=line))
    return out


FLASK_ROUTE = re.compile(
    r"""@(?:\w+)\.(route|get|post|put|patch|delete)\s*\(\s*['"]([^'"]+)['"](.*)""")
FLASK_METHODS = re.compile(r"""methods\s*=\s*\[([^\]]+)\]""")
# Flask-RESTful registers resources with a call that is routinely wrapped across
# several lines, so this one is matched against the whole file with DOTALL rather
# than line by line.
FLASK_ADD_RESOURCE = re.compile(
    r"""\.add_resource\s*\(\s*(\w+)\s*,\s*[frbu]*['"]([^'"]+)['"]""", re.DOTALL)
# A Flask-RESTful Resource subclass declares its HTTP verbs as methods, so the
# verbs live in the class body, not at the registration site.
FLASK_RESOURCE_CLASS = re.compile(r"^class\s+(\w+)\s*\([^)]*\bResource\b[^)]*\)\s*:")
FLASK_VERB_METHOD = re.compile(
    r"^\s{1,8}def\s+(get|post|put|patch|delete|head|options)\s*\(", re.IGNORECASE)
PY_DEF = re.compile(r"^\s*(?:async\s+)?def\s+(\w+)")


def parse_flask(rel: str, lines: List[str]) -> List[Dict[str, Any]]:
    out = []
    for i, line in enumerate(lines, 1):
        m = FLASK_ROUTE.search(line)
        if m:
            decorator, path, rest = m.group(1), m.group(2), m.group(3)
            methods = [decorator.upper()]
            if decorator == "route":
                mm = FLASK_METHODS.search(rest) or FLASK_METHODS.search(
                    "".join(lines[i - 1:i + 2]))
                methods = ([v.strip().strip("'\"").upper()
                            for v in mm.group(1).split(",")] if mm else ["GET"])
            symbol = None
            for ahead in lines[i:i + 6]:
                if ahead.lstrip().startswith("@"):
                    continue
                dm = PY_DEF.match(ahead)
                if dm:
                    symbol = dm.group(1)
                break
            for verb in methods:
                out.append(_entry(method=verb, path=path, file=rel, line=i,
                                  symbol=symbol, confidence="high", kind="route",
                                  raw=line))
            continue
    # Flask-RESTful, pass 2: registrations (often wrapped across lines) and the
    # verb methods on each Resource subclass.
    text = "\n".join(lines)
    for m in FLASK_ADD_RESOURCE.finditer(text):
        line_no = text.count("\n", 0, m.start()) + 1
        out.append(_entry(method=None, path=m.group(2), file=rel, line=line_no,
                          symbol=m.group(1), confidence="medium",
                          kind="route", raw=m.group(0)))
    current_class = None
    for i, line in enumerate(lines, 1):
        cm = FLASK_RESOURCE_CLASS.match(line)
        if cm:
            current_class = cm.group(1)
            continue
        if line and not line[0].isspace() and not line.startswith(("@", ")")):
            current_class = None      # left the class body
        if current_class:
            vm = FLASK_VERB_METHOD.match(line)
            if vm:
                out.append(_entry(
                    method=vm.group(1).upper(), path=None, file=rel, line=i,
                    symbol=f"{current_class}.{vm.group(1)}", confidence="medium",
                    kind="controller-action", raw=line))
    return out


FASTAPI_ROUTE = re.compile(
    r"""@(?:\w+)\.(get|post|put|patch|delete|head|options)\s*\(\s*['"]([^'"]+)['"]""")


def parse_fastapi(rel: str, lines: List[str]) -> List[Dict[str, Any]]:
    out = []
    for i, line in enumerate(lines, 1):
        m = FASTAPI_ROUTE.search(line)
        if not m:
            continue
        symbol = None
        for ahead in lines[i:i + 6]:
            if ahead.lstrip().startswith("@"):
                continue
            dm = PY_DEF.match(ahead)
            if dm:
                symbol = dm.group(1)
            break
        out.append(_entry(method=m.group(1).upper(), path=m.group(2), file=rel,
                          line=i, symbol=symbol, confidence="high", kind="route",
                          raw=line))
    return out


SPRING_CLASS_MAP = re.compile(
    r"""@RequestMapping\s*\(\s*(?:value\s*=\s*)?['"]([^'"]*)['"]""")
SPRING_METHOD_MAP = re.compile(
    r"""@(Get|Post|Put|Patch|Delete)Mapping\s*\(?\s*(?:value\s*=\s*)?['"]?([^'")]*)['"]?""")
JAVA_METHOD = re.compile(
    r"^\s*(?:public|protected|private)\s+[\w<>\[\],\s?]+\s+(\w+)\s*\(")


def parse_spring(rel: str, lines: List[str]) -> List[Dict[str, Any]]:
    out = []
    class_prefix = ""
    seen_class_map = False
    for i, line in enumerate(lines, 1):
        if not seen_class_map:
            cm = SPRING_CLASS_MAP.search(line)
            # A class-level @RequestMapping appears before any handler method.
            if cm and not any(v in line for v in ("Get", "Post", "Put", "Patch", "Delete")):
                class_prefix = "/" + cm.group(1).strip("/")
                seen_class_map = True
                continue
        m = SPRING_METHOD_MAP.search(line)
        if not m:
            continue
        sub = m.group(2).strip()
        path = (class_prefix + ("/" + sub.strip("/") if sub else "")) or "/"
        symbol = None
        for ahead in lines[i:i + 6]:
            if ahead.lstrip().startswith("@"):
                continue
            jm = JAVA_METHOD.match(ahead)
            if jm:
                symbol = jm.group(1)
            break
        out.append(_entry(method=m.group(1).upper(), path=path, file=rel, line=i,
                          symbol=symbol, confidence="high", kind="route", raw=line))
    return out


LARAVEL_ROUTE = re.compile(
    r"""Route::(get|post|put|patch|delete|any|match|resource|apiResource)\s*\(\s*['"]([^'"]+)['"](?:\s*,\s*(.+))?""")


def parse_laravel(rel: str, lines: List[str]) -> List[Dict[str, Any]]:
    out = []
    for i, line in enumerate(lines, 1):
        if line.lstrip().startswith("//"):
            continue
        m = LARAVEL_ROUTE.search(line)
        if not m:
            continue
        verb = m.group(1)
        is_resource = verb in ("resource", "apiResource")
        handler = (m.group(3) or "").strip().rstrip(");").strip("'\" ")
        out.append(_entry(
            method=verb if is_resource else verb.upper(),
            path="/" + m.group(2).lstrip("/"), file=rel, line=i,
            symbol=handler or None,
            confidence="medium" if is_resource else "high",
            kind="resource" if is_resource else "route", raw=line))
    return out


ASPNET_ATTR = re.compile(
    r"""\[Http(Get|Post|Put|Patch|Delete|Head|Options)(?:\s*\(\s*['"]([^'"]*)['"]\s*\))?\]""")
ASPNET_ROUTE_ATTR = re.compile(r"""\[Route\s*\(\s*['"]([^'"]*)['"]\s*\)\]""")
CS_METHOD = re.compile(
    r"^\s*public\s+(?:async\s+)?[\w<>\[\],\s?]+\s+(\w+)\s*\(")
CS_CLASS = re.compile(r"^\s*public\s+(?:sealed\s+|abstract\s+)?class\s+(\w+)")

# ABP maps application-service method names onto HTTP verbs by convention.
ABP_VERB_BY_PREFIX: Tuple[Tuple[str, str], ...] = (
    ("GetList", "GET"), ("GetAll", "GET"), ("Get", "GET"),
    ("Create", "POST"), ("Add", "POST"), ("Insert", "POST"),
    ("Update", "PUT"), ("Edit", "PUT"),
    ("Delete", "DELETE"), ("Remove", "DELETE"),
)


def parse_aspnet(rel: str, lines: List[str], abp: bool = False) -> List[Dict[str, Any]]:
    out = []
    route_prefix = ""
    class_name = ""
    for i, line in enumerate(lines, 1):
        r = ASPNET_ROUTE_ATTR.search(line)
        if r and not ASPNET_ATTR.search(line):
            route_prefix = "/" + r.group(1).strip("/")
            continue
        c = CS_CLASS.match(line)
        if c:
            class_name = c.group(1)
        m = ASPNET_ATTR.search(line)
        if m:
            sub = (m.group(2) or "").strip()
            path = (route_prefix + ("/" + sub.strip("/") if sub else "")) or "/"
            symbol = None
            for ahead in lines[i:i + 6]:
                if ahead.lstrip().startswith("["):
                    continue
                cm = CS_METHOD.match(ahead)
                if cm:
                    symbol = f"{class_name}.{cm.group(1)}" if class_name else cm.group(1)
                break
            out.append(_entry(method=m.group(1).upper(), path=path, file=rel, line=i,
                              symbol=symbol, confidence="high", kind="route", raw=line))
            continue
        if abp and class_name.endswith("AppService"):
            cm = CS_METHOD.match(line)
            if cm:
                name = cm.group(1)
                if name in ("Task", "ValueTask") or name.startswith("_"):
                    continue
                base = name[:-5] if name.endswith("Async") else name
                verb = next((v for p, v in ABP_VERB_BY_PREFIX if base.startswith(p)), "POST")
                out.append(_entry(
                    method=verb, path=None, file=rel, line=i,
                    symbol=f"{class_name}.{name}", confidence="medium",
                    kind="service-method", raw=line.strip()))
    return out


GO_ROUTE = re.compile(
    r"""\.(?:HandleFunc|Handle|GET|POST|PUT|PATCH|DELETE|Get|Post|Put|Patch|Delete)"""
    r"""\s*\(\s*['"`]([^'"`]+)['"`](?:\s*,\s*([\w.]+))?""")
GO_METHOD_ARG = re.compile(r"""["'`](GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)["'`]""")


def parse_go(rel: str, lines: List[str]) -> List[Dict[str, Any]]:
    out = []
    for i, line in enumerate(lines, 1):
        if line.lstrip().startswith("//"):
            continue
        m = GO_ROUTE.search(line)
        if not m:
            continue
        verb_m = GO_METHOD_ARG.search(line)
        explicit = re.search(r"\.(GET|POST|PUT|PATCH|DELETE)\s*\(", line)
        method = (verb_m.group(1) if verb_m
                  else explicit.group(1) if explicit else None)
        out.append(_entry(method=method, path=m.group(1), file=rel, line=i,
                          symbol=m.group(2), confidence="high" if method else "medium",
                          kind="route", raw=line))
    return out


GQL_ROOT_TYPE = re.compile(
    r"^\s*(?:extend\s+)?type\s+(Query|Mutation|Subscription)\b[^{]*\{")
GQL_FIELD = re.compile(r"^([A-Za-z]\w*)\s*[(:]")


def parse_graphql(rel: str, lines: List[str]) -> List[Dict[str, Any]]:
    """Root operations from a schema — the entry points of a GraphQL API.

    A schema field on Query/Mutation/Subscription is a declaration, read here
    directly, so these are high confidence. What is NOT resolved is which
    function implements each one: resolvers are wired at runtime by a resolver
    map, and matching them by name is a guess this parser does not make. The
    operation is the entry point; the handler behind it is the LLM's job.

    Tracks brace depth (to find the block) and paren depth (so a multi-line
    argument list is not mistaken for more fields — a real schema wraps them
    routinely, and counting `input: FooInput` as an operation inflates the
    inventory with things that do not exist).
    """
    out: List[Dict[str, Any]] = []
    kind: Optional[str] = None
    brace = paren = 0

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if kind is None:
            m = GQL_ROOT_TYPE.match(line)
            if m:
                kind = m.group(1)
                brace = line.count("{") - line.count("}")
            continue

        # Inside a root type block.
        if paren == 0 and not stripped.startswith(("#", '"')):
            fm = GQL_FIELD.match(stripped)
            if fm:
                out.append(_entry(
                    method=kind.upper(), path=fm.group(1), file=rel, line=i,
                    symbol=None, confidence="high", kind="graphql-operation",
                    raw=line))
        paren += line.count("(") - line.count(")")
        brace += line.count("{") - line.count("}")
        if brace <= 0:
            kind, brace, paren = None, 0, 0
    return out


SERVERLESS_HANDLER = re.compile(
    r"^\s*(?:export\s+(?:const|async\s+function|function)\s+(\w+)"
    r"|exports\.(\w+)\s*="
    r"|module\.exports\.(\w+)\s*="
    r"|def\s+(lambda_handler|handler)\s*\()")
# Only these names are entry points. Every module exports things; a Lambda is
# entered through the function its deployment config names, and `handler` is the
# overwhelming convention.
SERVERLESS_NAMES = {"handler", "lambda_handler", "main"}


def parse_serverless(rel: str, lines: List[str]) -> List[Dict[str, Any]]:
    """Exported Lambda/function handlers.

    The handler is genuinely an entry point — it is how the system is invoked —
    but the file never says what invokes it. An HTTP route, an SQS queue, a cron
    schedule and an S3 event all look identical here; that lives in
    serverless.yml, a SAM template or CDK code. So the path is left null rather
    than invented, and confidence is medium: the handler was read, its trigger
    was not.
    """
    out: List[Dict[str, Any]] = []
    for i, line in enumerate(lines, 1):
        m = SERVERLESS_HANDLER.match(line)
        if not m:
            continue
        name = next((g for g in m.groups() if g), None)
        if name is None or name.lower() not in SERVERLESS_NAMES:
            continue
        out.append(_entry(
            method=None, path=None, file=rel, line=i, symbol=name,
            confidence="medium", kind="serverless-handler", raw=line))
    return out


SUPPLEMENTARY_PARSERS = {
    "graphql": parse_graphql,
    "serverless": parse_serverless,
}


PARSERS = {
    "rails": parse_rails,
    "express": parse_express,
    "nest": parse_nest,
    "next": parse_next,
    "django": parse_django,
    "flask": parse_flask,
    "fastapi": parse_fastapi,
    "spring": parse_spring,
    "laravel": parse_laravel,
    "aspnet": parse_aspnet,
    "abp": lambda rel, lines: parse_aspnet(rel, lines, abp=True),
    "go": parse_go,
}

# Frameworks whose extracted surface is partly convention-derived rather than
# entirely read from explicit declarations.
PARTLY_CONVENTIONAL = {"abp", "laravel", "rails", "flask", "next"}


def is_thin(entry_count: int, files_parsed: int) -> bool:
    """Many files read, almost nothing found — see THIN_MIN_FILES_PARSED."""
    return (files_parsed >= THIN_MIN_FILES_PARSED
            and entry_count < files_parsed * THIN_ENTRIES_PER_FILE)


def thin_surfaces(per_surface: Dict[str, Dict[str, int]]) -> List[str]:
    """Surfaces that read a lot and found almost nothing.

    Judged per surface, never on the total: the serverless parser globs **/*.js,
    so a healthy Express repo with thousands of JS files would look thin if the
    file counts were pooled. A surface that found nothing at all is not thin —
    that is the ordinary "this repo has no GraphQL" case, and saying so would
    make the diagnostic meaningless.
    """
    return [name for name, stats in per_surface.items()
            if not name.startswith("_")
            and stats["entries"] and is_thin(stats["entries"], stats["files"])]


def _entry(method, path, file, line, symbol, confidence, kind, raw) -> Dict[str, Any]:
    return {
        "method": method,
        "path": path,
        "file": file,
        "line": line,
        "symbol": symbol,
        "confidence": confidence,
        "kind": kind,
        "raw": raw.strip()[:200],
    }


def _run_self_test() -> int:
    """Delegate to selftest.py — the assertions that ship beside this script.

    Loaded lazily and by path rather than imported at module scope: every script
    in snapct/tools/ runs standalone, so a copy taken without selftest.py must
    still work. It just cannot self-test, and says so.
    """
    import importlib.util

    path = Path(__file__).resolve().parent / "selftest.py"
    if not path.is_file():
        print(f"entry_points: --self-test needs selftest.py and fixtures/, which "
              f"`snapct init` deliberately does not scaffold (the fixtures are "
              f"whole fake projects and would poison a scan of this repo). Run "
              f"it from the installed package instead:\n"
              f"  python node_modules/@snap/snapct/snapct/tools/selftest.py "
              f"--tool entry_points", file=sys.stderr)
        return 2
    spec = importlib.util.spec_from_file_location("_snapct_selftest", path)
    if spec is None or spec.loader is None:
        print(f"entry_points: could not load {path}", file=sys.stderr)
        return 2
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.main(["--tool", "entry_points", "--verbose"])


# ── Detection, extraction, reporting ──────────────────────────────────────────


def framework_from_repo_map(path: Path) -> Optional[str]:
    """repo_map.py already fingerprinted the stack — reuse its answer."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    candidates = data.get("entry_point_candidates") or {}
    fw = candidates.get("framework")
    return fw if isinstance(fw, str) else None


def detect_framework(root: Path, files: Sequence[str]) -> Optional[str]:
    by_name: Dict[str, List[str]] = {}
    for rel in files:
        by_name.setdefault(rel.rsplit("/", 1)[-1], []).append(rel)

    if any(n in by_name for n in ("abp.json", "abp-studio.json")) or \
            any(f.endswith((".abpsln", ".abpmdl")) for f in files):
        return "abp"
    projects = [f for f in files if f.endswith(DOTNET_PROJECT_SUFFIXES + (".sln",))]
    saw_aspnet = False
    for rel in projects[:60]:
        try:
            text = (root / rel).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if "Volo.Abp" in text:
            return "abp"
        if "Microsoft.AspNetCore" in text or "Microsoft.NET.Sdk.Web" in text:
            saw_aspnet = True
    if saw_aspnet:
        return "aspnet"

    for framework, manifest, marker in FRAMEWORK_FINGERPRINTS:
        for rel in by_name.get(manifest, []):
            if marker is None:
                return framework
            try:
                text = (root / rel).read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if marker.lower() in text.lower():
                return framework
    return None


def extract_with(parser, targets: Sequence[str], root: Path,
                 files: Sequence[str], max_file_bytes: int,
                 budget: int) -> Tuple[List[Dict[str, Any]], int, List[str]]:
    """Run one parser over the files its globs match."""
    matchers = [glob_to_regex(g) for g in targets]
    matched = [f for f in files
               if any(m.match(f) for m in matchers) and not TEST_PATH.search(f)]

    entries: List[Dict[str, Any]] = []
    parsed = 0
    touched: List[str] = []
    for rel in sorted(matched):
        full = root / rel
        try:
            if full.stat().st_size > max_file_bytes:
                continue
            lines = full.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        parsed += 1
        touched.append(rel)
        entries.extend(parser(rel, lines))
        if len(entries) >= budget:
            entries = entries[:budget]
            break
    return entries, parsed, touched


def extract(root: Path, framework: Optional[str], files: Sequence[str],
            max_file_bytes: int) -> Tuple[List[Dict[str, Any]], int, Dict[str, Dict[str, int]]]:
    """Every entry-point surface this repo has, not just its web framework.

    Returns (entries, files_parsed, per_surface). `per_surface` carries each
    surface's own entry and file counts, which is what thinness has to be judged
    on: the serverless parser globs **/*.js, so folding its file count into one
    total would make a healthy Express repo with many JS files look thin. Each
    surface is only thin relative to what IT read.
    """
    entries: List[Dict[str, Any]] = []
    per_surface: Dict[str, Dict[str, int]] = {}
    seen_files: Set[str] = set()

    def run(name: str, parser, targets: Sequence[str]) -> None:
        if len(entries) >= MAX_ENTRIES:
            return
        found, count, touched = extract_with(
            parser, targets, root, files, max_file_bytes, MAX_ENTRIES - len(entries))
        per_surface[name] = {"entries": len(found), "files": count}
        entries.extend(found)
        seen_files.update(touched)

    if framework in PARSERS:
        run(framework, PARSERS[framework], PARSE_TARGETS.get(framework, ()))
    for name, parser in SUPPLEMENTARY_PARSERS.items():
        run(name, parser, SUPPLEMENTARY_TARGETS[name])

    # The deployment config knows what invokes each handler (S11).
    promoted = apply_function_triggers(entries, load_function_triggers(root, files))
    if promoted:
        per_surface.setdefault("_triggers", {})["entries"] = promoted
        per_surface["_triggers"]["files"] = 0

    # Two surfaces may have found the same endpoint from opposite ends.
    wiring = load_resolver_wiring(root, files)
    entries, collapsed = reconcile_surfaces(entries, wiring)
    if collapsed:
        per_surface.setdefault("_reconciliation", {})["entries"] = collapsed
        per_surface["_reconciliation"]["files"] = 0

    return entries[:MAX_ENTRIES], len(seen_files), per_surface


def collect_diagnostics(framework: Optional[str], entries: Sequence[Dict[str, Any]],
                        files_parsed: int,
                        per_surface: Optional[Dict[str, Dict[str, int]]] = None
                        ) -> List[Dict[str, str]]:
    thin = thin_surfaces(per_surface or {})
    out: List[Dict[str, str]] = []
    if framework is None:
        out.append({
            "code": "framework-undetected", "severity": "warning",
            "detail": "no framework fingerprint matched, so no parser could run",
            "hint": "either a stack this script has no parser for, or a project with no "
                    "web framework — the caller falls back to scanning by hand",
        })
    elif framework not in PARSERS:
        out.append({
            "code": "framework-unsupported", "severity": "warning",
            "detail": f"framework '{framework}' was detected but has no parser here",
            "hint": "worth adding a parser for this stack; the caller falls back to "
                    "scanning by hand meanwhile",
        })
    elif files_parsed == 0:
        out.append({
            "code": "no-files-matched", "severity": "warning",
            "detail": f"framework '{framework}' detected, but none of its parse-target "
                      f"globs matched any file",
            "hint": "this project does not put its routes where the framework's "
                    "conventions expect — PARSE_TARGETS needs a case for this layout",
        })
    elif thin:
        named = ", ".join(f"{n} ({per_surface[n]['entries']} from "
                          f"{per_surface[n]['files']} files)" for n in thin)
        out.append({
            "code": "thin-result", "severity": "warning",
            "detail": f"a surface read many files and matched almost nothing: {named}",
            "hint": "the detected framework is probably not where this system's entry "
                    "points actually live (a different framework, GraphQL, serverless "
                    "handlers, or RPC); treat the list as a fragment, not an inventory, "
                    "and confirm the real surface before building on it",
        })
    elif not entries:
        out.append({
            "code": "no-entries-parsed", "severity": "warning",
            "detail": f"parsed {files_parsed} file(s) for '{framework}' but matched no "
                      f"route declarations",
            "hint": "the routes are likely declared in a form the regexes do not cover "
                    "(built in a loop, metaprogrammed, or assembled from constants)",
        })
    if len(entries) >= MAX_ENTRIES:
        out.append({
            "code": "entries-truncated", "severity": "info",
            "detail": f"hit the {MAX_ENTRIES}-entry cap; there are more",
            "hint": "not a defect — treat the list as a sample, not a census",
        })
    return out


def git_head(root: Path) -> Optional[str]:
    try:
        proc = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"],
                              capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    return proc.stdout.strip() or None if proc.returncode == 0 else None


# ── Cross-surface reconciliation (S10) ───────────────────────────────────────

RESOLVER_DATASOURCE = re.compile(r"dataSource:\s*(\S+)")
YAML_FN_KEY = re.compile(r"^(\w+):\s*$", re.M)
# A function block's keys sit one level in from the function name — but YAML does not
# say how wide a level is. Requiring exactly two spaces silently loses every function
# in a config written with four, which is a whole service's entry points gone with no
# warning. Observed live: three REST endpoints in one 4-space module were missing from
# an inventory that was otherwise verified.
YAML_HANDLER = re.compile(r"^[ \t]+handler:\s*(\S+)", re.M)
YAML_DESCRIPTION = re.compile(r"^[ \t]+description:\s*(.+?)\s*$", re.M)


def load_resolver_wiring(root: Path, files: Sequence[str]) -> Dict[str, str]:
    """Map a handler SOURCE file to the GraphQL field it implements.

    A GraphQL operation and the function that implements it are one entry point
    seen from two ends, not two entry points. Some stacks make the link
    readable: AWS AppSync declares `Type.field -> dataSource -> function ->
    handler path` across its deployment config. Where that chain is readable we
    follow it; where it is not we leave both entries alone and say so, because
    guessing the join from a filename would collapse endpoints that are
    genuinely distinct.

    Returns {handler-source-stem: "Type.field"}.
    """
    wiring: Dict[str, str] = {}
    by_service: Dict[str, Dict[str, str]] = {}     # svc -> {fn: "Type.field"}
    fn_handlers: Dict[str, Dict[str, str]] = {}    # svc -> {fn: handler path}

    for rel in files:
        name = rel.rsplit("/", 1)[-1]
        if name not in ("resolvers.yml", "appsync.yml", "functions.yml"):
            continue
        if "/serverless_config/" not in "/" + rel:
            continue
        # The owning service is the PARENT of serverless_config/ — "" when the
        # config sits at the repo root, as it does in a single-service repo.
        svc = rel.rsplit("serverless_config/", 1)[0].rstrip("/")
        try:
            text = (root / rel).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if name == "functions.yml":
            store = fn_handlers.setdefault(svc, {})
            for blk in re.split(r"\n(?=\w+:\s*\n)", "\n" + text):
                m = re.match(r"(\w+):\s*\n", blk)
                h = YAML_HANDLER.search(blk)
                if m and h:
                    store[m.group(1)] = h.group(1)
        else:
            store = by_service.setdefault(svc, {})
            # `Type.field:` opens a block; its `dataSource:` names the function.
            # Scanned line by line rather than with a block regex — the block's
            # own lines are indented, so any "next key" lookahead matches them.
            current: Optional[str] = None
            for line in text.splitlines():
                key = re.match(r"^\s*(\w+\.\w+):\s*$", line)
                if key:
                    current = key.group(1)
                    continue
                if current:
                    ds = RESOLVER_DATASOURCE.search(line)
                    if ds:
                        store[ds.group(1)] = current
                        current = None
                    elif line.strip() and not line[:1].isspace():
                        current = None      # left the block without a dataSource

    for svc, fns in fn_handlers.items():
        fields = by_service.get(svc, {})
        for fn, handler_path in fns.items():
            field = fields.get(fn)
            if not field:
                continue
            # dist/mutations/create-job.handler -> the compiled stem. The source
            # file may sit anywhere under src/, so match on the stem alone.
            stem = handler_path.rsplit(".", 1)[0].rsplit("/", 1)[-1]
            wiring[f"{svc}|{stem}"] = field
    return wiring


TRIGGER_KINDS = ("http", "httpApi", "schedule", "eventBridge", "s3", "sqs", "sns", "stream")


def load_function_triggers(root: Path, files: Sequence[str]) -> Dict[str, Dict[str, Any]]:
    """What actually invokes each handler, from the deployment config (S11).

    parse_serverless reports `path: null` on the honest grounds that a handler
    file never says what invokes it. True of the file — but in a Serverless
    Framework repo the answer is sitting in `functions.yml`, declarative and
    mechanically parseable. Reading it turns a function whose address is unknown
    into a real method and path.

    Returns {service|handler-stem: {"kind": ..., "method": ..., "path": ...}}.
    """
    out: Dict[str, Dict[str, Any]] = {}
    for rel in files:
        if rel.rsplit("/", 1)[-1] != "functions.yml":
            continue
        if "/serverless_config/" not in "/" + rel:
            continue
        svc = rel.rsplit("serverless_config/", 1)[0].rstrip("/")
        try:
            text = (root / rel).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for blk in re.split(r"\n(?=\w+:\s*\n)", "\n" + text):
            m = re.match(r"(\w+):\s*\n", blk)
            if not m:
                continue
            hm = YAML_HANDLER.search(blk)
            # match `events:` at whatever indent this file uses, then take the block
            # of lines indented deeper than it
            evh = re.search(r"^([ \t]+)events:\s*$", blk, re.M)
            ev = None
            if evh:
                depth = len(evh.group(1).expandtabs(2))
                body_lines = []
                for ln in blk[evh.end():].split("\n"):
                    if not ln.strip():
                        body_lines.append(ln)
                        continue
                    if len(ln) - len(ln.lstrip()) <= depth:
                        break
                    body_lines.append(ln)
                ev = "\n".join(body_lines) or None
            if not hm or not ev:
                continue
            stem = hm.group(1).rsplit(".", 1)[0].rsplit("/", 1)[-1]
            body = ev
            dm = YAML_DESCRIPTION.search(blk)
            desc = dm.group(1).strip().strip('"\'') if dm else None
            http = re.search(r"-\s*(http|httpApi):\s*$", body, re.M)
            if http:
                sub = body[http.end():]
                pm = re.search(r"path:\s*(\S+)", sub)
                mm = re.search(r"method:\s*(\w+)", sub)
                # http: declares path before method; httpApi: reverses them, so
                # the two fields are read independently rather than in order.
                if pm and mm:
                    out[f"{svc}|{stem}"] = {"kind": "route",
                                            "method": mm.group(1).upper(),
                                            "path": "/" + pm.group(1).lstrip("/"),
                                            "description": desc,
                                            # `private: true` means an API-Gateway
                                            # usage-plan key is required — auth
                                            # information, free, from the same block
                                            "gateway_key": bool(
                                                re.search(r"private:\s*true", sub)),
                                            "decl_file": rel,
                                            "decl_line": text[:text.find(m.group(0))].count("\n") + 1,
                                            "fn": m.group(1)}
                    continue
            for kind in TRIGGER_KINDS[2:]:
                if re.search(rf"-\s*{kind}:", body):
                    out[f"{svc}|{stem}"] = {
                        "kind": "scheduled-job" if kind == "schedule" else "event-handler",
                        "method": None, "path": None, "trigger": kind,
                        "description": desc,
                        "decl_file": rel,
                        "decl_line": text[:text.find(m.group(0))].count("\n") + 1,
                        "fn": m.group(1)}
                    break
    return out


def apply_function_triggers(entries: List[Dict[str, Any]],
                            triggers: Dict[str, Dict[str, Any]]) -> int:
    """Promote handlers whose trigger is declared in the deployment config."""
    if not triggers:
        return 0
    promoted = 0
    matched: Set[int] = set()
    for e in entries:
        if e["kind"] != "serverless-handler":
            continue
        stem = e["file"].rsplit("/", 1)[-1].rsplit(".", 1)[0]
        parts = e["file"].split("/")
        info = None
        for depth in range(len(parts) - 1, -1, -1):
            info = triggers.get("/".join(parts[:depth]) + f"|{stem}")
            if info:
                break
        if not info:
            continue
        e["kind"] = info["kind"]
        e["method"] = info["method"]
        e["path"] = info["path"]
        # The team's own one-line description of what this function does, straight from
        # the deployment config. Better than anything inferred from a handler filename,
        # and it costs nothing — the block is already open.
        if info.get("description"):
            e["description"] = info["description"]
        if info.get("gateway_key") is not None:
            e["gateway_key"] = info["gateway_key"]
        if info.get("trigger"):
            e["trigger"] = info["trigger"]
        # The trigger was read from config, not guessed — this is now as solid
        # as any route declaration.
        e["confidence"] = "high"
        promoted += 1
        matched.add(id(info))
    # A function declared in functions.yml with a trigger IS a deployed entry
    # point, whether or not its handler export is named "handler". Legacy code
    # routinely exports a bespoke name (lib/createACKPdf.createACKPdf), which
    # parse_serverless cannot see. The config is authoritative about what is
    # deployed, so synthesize from it and cite the declaration itself.
    for info in triggers.values():
        if id(info) in matched or not info.get("decl_file"):
            continue
        entries.append(_entry(
            method=info["method"], path=info["path"],
            file=info["decl_file"], line=info.get("decl_line", 1),
            symbol=info.get("fn"), confidence="high", kind=info["kind"],
            raw=f'{info.get("fn")}: declared in deployment config'))
        if info.get("trigger"):
            entries[-1]["trigger"] = info["trigger"]
        promoted += 1
    return promoted


def reconcile_surfaces(entries: List[Dict[str, Any]],
                       wiring: Dict[str, str]) -> Tuple[List[Dict[str, Any]], int]:
    """Collapse a handler that implements an already-counted GraphQL operation.

    The GraphQL entry survives and gains `implemented_by`; the handler entry is
    dropped. A handler with no readable wiring is left exactly as it was — it may
    be a REST endpoint, a cron target, or simply a stack whose wiring this
    function cannot read.
    """
    if not wiring:
        return entries, 0

    by_field: Dict[str, Dict[str, Any]] = {}
    for e in entries:
        if e["kind"] == "graphql-operation" and e["path"]:
            for key in (f'Query.{e["path"]}', f'Mutation.{e["path"]}',
                        f'Subscription.{e["path"]}'):
                by_field.setdefault(key, e)

    kept: List[Dict[str, Any]] = []
    collapsed = 0
    for e in entries:
        if e["kind"] != "serverless-handler":
            kept.append(e)
            continue
        # The service a handler belongs to is whichever ancestor directory owns
        # the serverless_config that named it. Current-generation services keep
        # sources under src/; legacy modules do not, so walk the path up rather
        # than assuming either layout.
        stem = e["file"].rsplit("/", 1)[-1].rsplit(".", 1)[0]
        parts = e["file"].split("/")
        field = None
        for depth in range(len(parts) - 1, -1, -1):
            field = wiring.get("/".join(parts[:depth]) + f"|{stem}")
            if field:
                break
        target = by_field.get(field) if field else None
        if target is not None:
            target.setdefault("implemented_by", []).append(
                {"file": e["file"], "line": e["line"], "symbol": e["symbol"]})
            collapsed += 1
            continue
        kept.append(e)
    return kept, collapsed


def link_symbols_to_paths(entries: List[Dict[str, Any]]) -> None:
    """Give class-based handlers the path their registration site declared.

    Flask-RESTful (and Flask-RESTX) split one endpoint across two files: the verb
    lives on a Resource subclass, the path lives in an `add_resource` call
    elsewhere. Parsed separately they are 130 methods with no paths plus 130
    paths with no verbs; joined on the class name they are 130 endpoints. The
    join is by symbol only — no guessing — so a class registered under two paths
    keeps the first and a class never registered keeps `path: null`, which is
    itself worth seeing.
    """
    path_by_class: Dict[str, str] = {}
    for e in entries:
        if e["kind"] == "route" and e["symbol"] and e["path"] and e["method"] is None:
            path_by_class.setdefault(e["symbol"], e["path"])
    for e in entries:
        if e["kind"] == "controller-action" and e["path"] is None and e["symbol"]:
            cls = e["symbol"].split(".", 1)[0]
            if cls in path_by_class:
                e["path"] = path_by_class[cls]


def build_result(root: Path, framework: Optional[str], entries: List[Dict[str, Any]],
                 files_parsed: int,
                 per_surface: Optional[Dict[str, Dict[str, int]]] = None) -> Dict[str, Any]:
    link_symbols_to_paths(entries)
    per_surface = per_surface or {}
    contributing = [n for n, st in per_surface.items()
                    if st["entries"] and not n.startswith("_")]
    by_method: Dict[str, int] = {}
    by_file: Dict[str, int] = {}
    for e in entries:
        by_method[e["method"] or "(unspecified)"] = by_method.get(
            e["method"] or "(unspecified)", 0) + 1
        by_file[e["file"]] = by_file.get(e["file"], 0) + 1

    if not entries:
        confidence = "none"
    elif contributing and all(n in thin_surfaces(per_surface) for n in contributing):
        # Framework identity alone used to decide this, so a fragment inherited
        # the confidence of a complete parse. What was actually found, relative
        # to how much was read, has to be able to lower it.
        #
        # Only when EVERY contributing surface is thin, though. A repo whose
        # express parser finds 2 routes while its GraphQL parser finds 400 has a
        # good inventory with one misleading surface — the diagnostic names that
        # surface, and calling the whole result low-confidence would understate
        # 893 entries that were read correctly.
        confidence = "low"
    elif framework in PARTLY_CONVENTIONAL or "serverless" in contributing:
        # A serverless handler is read but its trigger is not, so a result that
        # leans on them is not a full-confidence inventory.
        confidence = "medium"
    else:
        confidence = "high"

    # The strategy names every surface that contributed, so a repo whose entry
    # points are mostly GraphQL does not read as though its express parser found
    # them. A framework detected but silent is not listed.
    if contributing:
        strategy = "declaration:" + "+".join(contributing)
    elif framework in PARSERS:
        strategy = f"declaration:{framework}"
    else:
        strategy = "unsupported"
    return {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_commit": git_head(root),
        "root": str(root.resolve()),
        "tool_version": TOOL_VERSION,
        "strategy": strategy,
        "framework": framework,
        "surfaces": contributing,
        "per_surface": per_surface,
        "confidence": confidence,
        "entries": entries,
        "counts": {
            "total": len(entries),
            "by_method": dict(sorted(by_method.items(), key=lambda kv: -kv[1])),
            "by_file": dict(sorted(by_file.items(), key=lambda kv: -kv[1])[:50]),
        },
        "files_parsed": files_parsed,
        "reconciled": per_surface.get("_reconciliation", {}).get("entries", 0),
        "triggers_resolved": per_surface.get("_triggers", {}).get("entries", 0),
        "diagnostics": collect_diagnostics(framework, entries, files_parsed, per_surface),
    }


def render_summary(result: Dict[str, Any], destination: str) -> None:
    print("entry_points: declaration-level entry-point extraction", file=sys.stderr)
    print(f"  root      : {result['root']}", file=sys.stderr)
    print(f"  strategy  : {result['strategy']} (confidence: {result['confidence']})",
          file=sys.stderr)
    print(f"  entries   : {result['counts']['total']} from {result['files_parsed']} file(s)",
          file=sys.stderr)
    if result["counts"]["by_method"]:
        top = ", ".join(f"{k}={v}" for k, v in
                        list(result["counts"]["by_method"].items())[:6])
        print(f"  by method : {top}", file=sys.stderr)
    print(f"  written to: {destination}", file=sys.stderr)
    for d in result["diagnostics"]:
        print(f"    [{d['severity']}] {d['code']}: {d['detail']}", file=sys.stderr)
        print(f"      → {d['hint']}", file=sys.stderr)


def _lake_default(*parts: str) -> str:
    """Default lake location, from preferences.output_root in config.yaml."""
    import os as _os
    import sys as _sys
    _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
    from lake_paths import lake_root
    return str(lake_root().joinpath(*parts))


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic entry-point extraction with file:line locations "
                    "(candidates for the LLM to verify).")
    parser.add_argument("--root", default=".")
    parser.add_argument("--output", default=None)
    parser.add_argument("--repo-map", default=None)
    parser.add_argument("--framework", default=None)
    parser.add_argument("--ignore", default=None)
    parser.add_argument("--max-file-bytes", type=int, default=2_000_000)
    parser.add_argument("--quiet", action="store_true")
    parser.add_argument("--self-test", action="store_true",
                        help="run this script's own assertions against "
                             "snapct/tools/fixtures/ and exit")
    args = parser.parse_args(argv)
    if args.output is None:
        args.output = _lake_default(".cache", "entry-points.json")
    if args.repo_map is None:
        args.repo_map = _lake_default(".cache", "repo-map.json")

    if args.self_test:
        return _run_self_test()

    root = Path(args.root)
    if not root.is_dir():
        print(f"entry_points: {root} does not exist or is not a directory", file=sys.stderr)
        return 2

    ignore = IgnoreRules.from_file(
        Path(args.ignore) if args.ignore else root / ".snapctignore")
    files = walk_files(root, ignore)

    framework = args.framework
    if framework is None and args.repo_map:
        framework = framework_from_repo_map(Path(args.repo_map))
    if framework is None:
        framework = detect_framework(root, files)
    framework = FRAMEWORK_ALIASES.get(framework, framework)

    entries, parsed, surfaces = extract(root, framework, files, args.max_file_bytes)
    result = build_result(root, framework, entries, parsed, surfaces)

    payload = json.dumps(result, indent=2)
    if args.output == "-":
        print(payload)
        destination = "(stdout)"
    else:
        out_path = Path(args.output)
        try:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(payload + "\n", encoding="utf-8")
        except OSError as exc:
            print(f"entry_points: could not write {out_path}: {exc}", file=sys.stderr)
            return 2
        destination = str(out_path)

    if not args.quiet:
        render_summary(result, destination)
    return 0


if __name__ == "__main__":
    sys.exit(main())
