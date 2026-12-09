#!/usr/bin/env python3
"""
repo_map.py — one deterministic walk of the target codebase, so no LLM has to
guess its shape.

Step-00 discovery, the scan-scope budget, and every sub-agent's reading list all
need the same facts: how many files there are, where they sit, how big they are,
what manifests exist, which directories look like module boundaries, and where
the framework's entry points probably live. Producing those facts by LLM
exploration costs a directory-walk's worth of tokens every time somebody needs
them. This script produces them once, in seconds, for free.

Same split as blast_radius_refresh.py and check_lake.py: the script computes
facts, Carter interprets them. It never writes into the lake proper (only into
<lake>/.cache/), never edits config.yaml, and never claims completeness
for anything it guessed — `entry_point_candidates` and `module_pattern_candidates`
are named "candidates" because the LLM is expected to verify them.

Output schema (this docstring is the contract — consumers depend on these keys):

    {
      "generated": "2026-08-31T12:00:00Z",   // UTC, ISO 8601
      "source_commit": "a1b2c3d…" | null,    // git HEAD of --root, null if not a repo
      "root": "/abs/path/to/target",
      "tool_version": "1.0",

      "totals": {
        "files": 1234,          // non-ignored files walked
        "loc": 456789,          // summed over files whose LOC could be counted
        "dirs": 210,            // non-ignored directories walked
        "binary_files": 42,     // counted in files, contribute 0 to loc
        "skipped_large": 3,     // > --max-file-bytes, carry "loc": null
        "unreadable": 0         // stat'd but could not be read (permissions, races)
      },

      // Per file extension. "" is the key for extensionless files (Makefile, …).
      "languages": {".py": {"files": 120, "loc": 30400}, …},

      // Directory tree, nested to --max-depth. Top-level entries only at the
      // root of the list. `files`/`loc` are SUBTREE totals (the directory plus
      // everything under it, including levels deeper than --max-depth, which are
      // aggregated into their nearest listed ancestor rather than listed).
      "dirs": [
        {"path": "src", "files": 800, "loc": 210000, "children": [
          {"path": "src/orders", "files": 60, "loc": 14000, "children": []}
        ]}
      ],

      // Dependency/build manifests found (repo-relative), shallowest first.
      "manifests": ["package.json", "packages/api/package.json", …],

      // Framework entry points. `strategy` is "glob:<framework>" when a framework
      // was fingerprinted, "unknown" when none matched. `globs` are the patterns
      // tried — each matched both at the root and at any depth, so an app nested
      // in a monorepo or multi-repo workspace is found; `files` are the
      // repo-relative paths that actually matched during the walk (sorted,
      // capped at 200, `truncated` says whether the cap bit).
      // Candidates only — never a complete inventory, and never a substitute for
      // the LLM confirming that a matched file really is an entry point.
      // Frameworks fingerprinted: rails, sinatra, nest, next, express, fastify,
      // django, fastapi, flask, spring, laravel, symfony, aspnet, abp, go, rust.
      "entry_point_candidates": {
        "strategy": "glob:rails",
        "framework": "rails",
        "globs": ["config/routes.rb", "app/controllers/**/*.rb"],
        "files": ["config/routes.rb", "app/controllers/orders_controller.rb", …],
        "truncated": false
      },

      // Globs suitable for config.yaml project.module_patterns: parents that hold
      // several sibling code directories, matched at any depth so multi-repo
      // workspaces and .NET/ABP microservice solutions are covered. Candidates
      // for step-00 to confirm; shallowest first, capped at 20.
      "module_pattern_candidates": ["services/*", "backend/src/modules/*"],

      // Top 50 files by LOC (descending), excluding lock files and generated
      // code (see UNREADABLE_BY_INTENT_*) — this list feeds sub-agents' ranked
      // reading lists, and a package-lock.json at the top of it is pure waste.
      // Files skipped for size are not ranked here — they are listed in
      // skipped_large_files with their byte size.
      "largest_files": [{"path": "src/legacy/god_object.rb", "loc": 4200, "bytes": 180000}, …],
      "skipped_large_files": [{"path": "db/dump.sql", "loc": null, "bytes": 9400000}, …],

      // Places where THIS SCRIPT's convention tables came up short on THIS repo.
      // Never an error and never a reason to stop: the map is valid and every
      // consumer has a fallback. It exists so a gap in the tables is visible
      // instead of silent — an empty entry_point_candidates.files looks the same
      // whether the repo has no entry points or the glob table does not know its
      // layout, and only the second is worth reporting upstream. Codes:
      // entry-points-empty | entry-points-truncated | framework-unknown |
      // modules-empty. Severity: warning (a table gap) | info (expected, said
      // out loud). Empty array on a repo the tables handle well.
      "diagnostics": [
        {"code": "entry-points-empty", "severity": "warning",
         "detail": "framework 'flask' was fingerprinted, but none of the 11 …",
         "hint": "this project does not follow the conventions in …"}
      ]
    }

Exit code is 0 whether or not diagnostics fired — they are observations about the
script's coverage, not failures of the run.

Ignore handling: a built-in floor (node_modules, .git, dist, build, vendor,
__pycache__, …) is ALWAYS pruned, so the script stays fast even with no ignore
file. `.snapctignore` (gitignore subset: comments, `dir/`, leading `/` anchors,
`*`/`?`/`**` wildcards, `!` negation) is layered on top of that floor.

Requirements: Python 3.8+, no external dependencies.

Usage:
    python repo_map.py [options]

Options:
    --root PATH            Project root to map (default: current directory)
    --output PATH          Where to write the JSON
                           (default: <lake>/.cache/repo-map.json;
                           "-" writes to stdout)
    --ignore PATH          Ignore file, gitignore syntax subset
                           (default: <root>/.snapctignore if present)
    --max-depth N          Directory tree depth in `dirs` (default: 3).
                           Deeper directories still count toward totals.
    --module-patterns GLOBS  Comma-separated globs to test as module boundaries,
                           e.g. "src/modules/*,src/bg-modules/*". Those that
                           match at least one directory are listed first in
                           module_pattern_candidates, ahead of auto-detected ones.
    --max-file-bytes N     Skip line-counting above this size (default: 2000000).
    --quiet                Suppress the human-readable summary on stderr.
    --self-test            Run this script's own assertions against
                           snapct/tools/fixtures/ and exit. See selftest.py.

Exit codes:
    0  map written
    1  --self-test only: an assertion failed
    2  could not run (root missing / not a directory, output not writable)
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

# ── Walk configuration ────────────────────────────────────────────────────────

# Always pruned, ignore file or not. Keeping this floor in the script is what
# lets repo_map run in seconds on a fresh clone that has no .snapctignore.
# Mirrors blast_radius_refresh.SKIP_DIRS, plus the trees that only ever appear
# in large polyglot repos.
DEFAULT_SKIP_DIRS: Set[str] = {
    ".git", ".hg", ".svn",
    "node_modules", "bower_components", "vendor", "third_party",
    "dist", "build", "out", "target", "obj",
    "__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".tox",
    ".venv", "venv", "env", ".env.d",
    ".next", ".nuxt", ".svelte-kit", ".turbo", ".parcel-cache", ".gradle",
    "coverage", ".nyc_output", ".cache",
    ".idea", ".vscode", ".vs", ".DS_Store",
    "TestResults", "packages-lock",
    "_snap-output",
    "snapct-output",
    # SnapCT's own installed footprint in the target repo — never the codebase
    # being analyzed. Without this floor, a freshly-scaffolded project scans
    # its own tooling (snapct/tools/*.py, snapct/steps/*.md) as application
    # code: seen on a real run, ~9,400 LOC of SnapCT's own Python inflating
    # repo-map totals used for scale checks and refresh's threshold math.
    "snapct", ".claude",
    # The run log ("snapct" above is the scaffolding, no dot; this is
    # .snapct/run-log.jsonl, the append-only audit trail — a different path,
    # easy to miss once, and still SnapCT's own footprint, not app code).
    ".snapct",
}

# .NET's build output is `bin/` + `obj/`, but `bin/` also holds real entry points
# in Rails, Node and Go layouts. So `obj/` is in the always-prune floor above and
# `bin/` is pruned only inside a directory that holds a .NET project file — see
# walk_repo. Same reasoning for `Debug`/`Release`, which only mean build output
# when they sit under one of those.
DOTNET_BUILD_DIRS: Set[str] = {"bin", "obj"}

# Never line-counted: reading them is wasted I/O and their "LOC" is meaningless.
# They still count toward totals.files and languages[ext].files.
BINARY_EXTENSIONS: Set[str] = {
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".webp", ".avif", ".tiff",
    ".svgz", ".pdf", ".psd", ".ai", ".sketch",
    ".mp3", ".mp4", ".wav", ".ogg", ".webm", ".mov", ".avi", ".mkv",
    ".zip", ".gz", ".tgz", ".bz2", ".xz", ".7z", ".rar", ".jar", ".war",
    ".woff", ".woff2", ".ttf", ".eot", ".otf",
    ".so", ".dylib", ".dll", ".exe", ".bin", ".o", ".a", ".class", ".pyc",
    ".db", ".sqlite", ".sqlite3", ".mo", ".pack", ".idx",
}

# Dependency/build manifests worth reporting, and worth fingerprinting a stack from.
MANIFEST_NAMES: Set[str] = {
    "package.json", "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
    "Gemfile", "Gemfile.lock", "gems.rb",
    "requirements.txt", "pyproject.toml", "setup.py", "setup.cfg", "Pipfile",
    "go.mod", "go.sum",
    "pom.xml", "build.gradle", "build.gradle.kts", "settings.gradle",
    "composer.json", "composer.lock",
    "Cargo.toml", "Cargo.lock",
    "Dockerfile", "docker-compose.yml", "docker-compose.yaml",
    "Makefile", "CMakeLists.txt",
    "mix.exs", "pubspec.yaml", "Package.swift", "build.sbt",
    # .NET / ABP: the solution-wide files an LLM needs to read to understand how
    # a multi-project solution is wired, not just the per-project .csproj files.
    "Directory.Build.props", "Directory.Build.targets", "Directory.Packages.props",
    "global.json", "nuget.config", "NuGet.Config", "NuGet.config",
    "abp.json", "abp-studio.json", "common.props",
}
MANIFEST_SUFFIXES: Tuple[str, ...] = (
    ".csproj", ".sln", ".slnx", ".slnf", ".fsproj", ".vbproj",
    ".abpsln", ".abpmdl",   # ABP Studio solution / module descriptors
)

# .NET project files, used both as manifests and as the signal that a sibling
# `bin/` is build output rather than source.
DOTNET_PROJECT_SUFFIXES: Tuple[str, ...] = (".csproj", ".fsproj", ".vbproj")

# Directory NAMES whose immediate children are conventionally module boundaries.
# Matched at any depth, so a multi-repo workspace
# (backend/src/modules/*, frontend/src/features/*) and a .NET microservice
# solution (services/*, apps/*, gateways/*) are found as readily as a
# single-repo src/modules/*. Only emitted when the parent actually holds
# several code-bearing subdirectories — see collect_module_pattern_candidates.
#
# STRONG names mean "module boundary" on their own and are always emitted.
STRONG_MODULE_PARENTS: Set[str] = {
    "modules", "bg-modules", "background", "jobs", "features", "domains",
    "packages", "apps", "services", "libs", "plugins", "bounded-contexts",
    "gateways", "microservices",   # ABP / .NET microservice solution templates
}
# WEAK names are container directories that only sometimes hold boundaries
# (src/*, app/*). They are emitted only when no STRONG match sits above or below
# them — so `backend/src/modules/*` wins over `backend/src/*`, while a Rails
# `app/*` or a flat `src/*` still gets suggested when nothing stronger exists.
WEAK_MODULE_PARENTS: Set[str] = {
    "src", "app", "lib", "internal", "cmd", "components", "aspnet-core",
}
MODULE_PARENT_MIN_CHILDREN = 2
MODULE_PARENT_MAX_DEPTH = 4      # path segments; keeps deep vendored trees out
MAX_MODULE_PATTERN_CANDIDATES = 20

# ── Framework fingerprints and entry-point candidate globs ────────────────────
#
# Candidates only. A framework matches on a marker found in a manifest's text;
# the globs are where that framework conventionally puts request/job entry
# points. The LLM verifies what the globs actually turned up — this table never
# claims to be complete, and several frameworks legitimately place entry points
# outside it.
#
# (framework, manifest filename, marker substring or None for "file exists")
FRAMEWORK_FINGERPRINTS: Tuple[Tuple[str, str, Optional[str]], ...] = (
    ("rails", "Gemfile", "rails"),
    ("sinatra", "Gemfile", "sinatra"),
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
    ("spring", "build.gradle.kts", "spring-boot"),
    ("laravel", "composer.json", "laravel/framework"),
    ("symfony", "composer.json", "symfony/"),
    ("go", "go.mod", None),
    ("rust", "Cargo.toml", None),
)

ENTRY_POINT_GLOBS: Dict[str, Tuple[str, ...]] = {
    "rails": ("config/routes.rb", "app/controllers/**/*.rb", "app/jobs/**/*.rb",
              "app/channels/**/*.rb", "app/mailers/**/*.rb"),
    "sinatra": ("app.rb", "config.ru", "routes/**/*.rb"),
    "nest": ("**/*.controller.ts", "**/*.gateway.ts", "**/*.resolver.ts",
             "**/main.ts"),
    "next": ("pages/api/**/*.ts", "pages/api/**/*.js", "app/api/**/route.ts",
             "app/api/**/route.js"),
    "express": ("**/routes/**/*.ts", "**/routes/**/*.js", "**/router*.ts",
                "**/router*.js", "app.ts", "app.js", "server.ts", "server.js",
                "index.ts", "index.js"),
    "fastify": ("**/routes/**/*.ts", "**/routes/**/*.js", "app.ts", "app.js",
                "server.ts", "server.js"),
    "django": ("**/urls.py", "**/views.py", "**/admin.py", "**/consumers.py"),
    "fastapi": ("main.py", "server.py", "app.py", "**/routers/**/*.py",
                "**/api/**/*.py", "**/endpoints/**/*.py", "**/routes.py"),
    # Flask has no single convention: the app factory lands in app.py, server.py,
    # main.py or application.py depending on the project, and Flask-RESTful puts
    # the API surface in per-feature resources.py rather than a routes/ package.
    # Globbing only app.py + routes/ finds nothing on a real Flask-RESTful repo.
    "flask": ("app.py", "wsgi.py", "main.py", "server.py", "application.py",
              "api.py", "**/routes.py", "**/routes/**/*.py", "**/resources.py",
              "**/views.py", "**/blueprints/**/*.py"),
    "spring": ("**/*Controller.java", "**/*Controller.kt", "**/*Resource.java",
               "**/*RestController.java", "**/*Listener.java"),
    "laravel": ("routes/*.php", "app/Http/Controllers/**/*.php",
                "app/Console/Commands/**/*.php"),
    "symfony": ("src/Controller/**/*.php", "config/routes.yaml",
                "config/routes/**/*.yaml"),
    "aspnet": ("**/Controllers/**/*.cs", "**/*Controller.cs", "**/Program.cs",
               "**/Startup.cs", "**/*Hub.cs", "**/*Endpoints.cs",
               "**/*MinimalApi*.cs"),
    # ABP exposes application services as REST endpoints automatically, so
    # *AppService.cs is where most of an ABP system's API surface actually lives
    # — a controller-only sweep finds a fraction of it. *Module.cs classes are
    # the [DependsOn] wiring: not endpoints, but the map of how a microservice
    # is assembled, which is the first thing to read in an ABP solution.
    "abp": ("**/*AppService.cs", "**/*Controller.cs", "**/*Module.cs",
            "**/Program.cs", "**/Startup.cs", "**/*Hub.cs",
            "**/*BackgroundWorker.cs", "**/*DistributedEventHandler.cs",
            "**/*DbMigrator*.cs"),
    "go": ("main.go", "cmd/**/*.go", "**/router*.go", "**/handler*.go",
           "**/handlers/**/*.go"),
    "rust": ("src/main.rs", "src/routes/**/*.rs", "src/handlers/**/*.rs"),
}

# Files that are large but never worth an LLM's reading budget. Excluded from
# largest_files (which feeds sub-agents' ranked reading lists) but still counted
# in totals and languages — they are real files, just not ones to read.
UNREADABLE_BY_INTENT_NAMES: Set[str] = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "npm-shrinkwrap.json",
    "Gemfile.lock", "composer.lock", "poetry.lock", "Pipfile.lock",
    "Cargo.lock", "go.sum", "packages.lock.json", "pubspec.lock",
}
UNREADABLE_BY_INTENT_SUFFIXES: Tuple[str, ...] = (
    ".min.js", ".min.css", ".map", ".snap", ".lock",
    ".g.cs", ".designer.cs", ".generated.cs", ".feature.cs",   # .NET codegen
    ".pb.go", "_pb2.py", "_pb2_grpc.py", ".pb.cc", ".pb.h",    # protobuf codegen
    ".tfstate", ".tfstate.backup",                             # terraform state
)
# Codegen that is named by its DIRECTORY rather than its extension. The suffix
# list above covers protobuf and .NET, whose generators stamp the filename; most
# other generators (GraphQL codegen, OpenAPI clients, ORM clients) write an
# ordinary .ts/.py into a conventional directory instead. Without these, a
# GraphQL monorepo hands sub-agents tens of thousands of lines of generated
# types as the most important files in the repo.
UNREADABLE_BY_INTENT_DIRS: Tuple[str, ...] = (
    "generated", "__generated__", "gen", "codegen", "autogen",
)


def is_generated_or_lock(rel_path: str) -> bool:
    """Path-only test: cheap enough to run on every file during the walk."""
    parts = rel_path.split("/")
    name = parts[-1]
    lowered = name.lower()
    if any(segment.lower() in UNREADABLE_BY_INTENT_DIRS for segment in parts[:-1]):
        return True
    return name in UNREADABLE_BY_INTENT_NAMES or lowered.endswith(
        tuple(suffix.lower() for suffix in UNREADABLE_BY_INTENT_SUFFIXES)
    )


# Generators that stamp a banner instead of using a conventional path. Checking
# this needs the file's first bytes, so it runs ONLY on the handful of files that
# already rank for largest_files — never on every file in the walk.
GENERATED_HEADER = re.compile(
    r"@generated\b|DO NOT EDIT|Code generated by|autogenerated by|@auto-generated",
    re.IGNORECASE)
GENERATED_HEADER_BYTES = 512


def has_generated_header(path: Path) -> bool:
    try:
        with open(path, "rb") as handle:
            head = handle.read(GENERATED_HEADER_BYTES)
    except OSError:
        return False
    return bool(GENERATED_HEADER.search(head.decode("utf-8", errors="ignore")))


# Extensions that count as "source" when reporting what a repo is mostly made of.
# Only used for diagnostics detail text, never for totals.
CODE_EXTENSIONS: Set[str] = {
    ".py", ".rb", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".go", ".java",
    ".kt", ".kts", ".cs", ".fs", ".vb", ".php", ".rs", ".swift", ".m", ".mm",
    ".c", ".h", ".cc", ".cpp", ".hpp", ".scala", ".ex", ".exs", ".erl", ".clj",
    ".dart", ".pl", ".pm", ".r", ".jl", ".lua", ".sh", ".bash", ".ps1", ".sql",
    ".vue", ".svelte",
}

# Diagnostics thresholds — a tree smaller than this has too little shape for an
# empty module_pattern_candidates to mean anything is wrong.
MODULES_EMPTY_MIN_DIRS = 10
MODULES_EMPTY_MIN_TOP_LEVEL = 3

MAX_ENTRY_POINT_FILES = 200
DOTNET_SCAN_LIMIT = 60           # project files read when fingerprinting .NET
MAX_MANIFESTS = 100
LARGEST_FILES_COUNT = 50


# ── Glob and ignore matching ──────────────────────────────────────────────────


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


# ── Line counting ─────────────────────────────────────────────────────────────


def count_lines(path: Path, size: int, max_bytes: int) -> Tuple[Optional[int], str]:
    """Return (loc, status) where status is ok | binary | too_large | unreadable.

    Counts newlines in 1 MiB chunks and adds one for a final line with no
    trailing newline — the same count `wc -l` would report, plus that last line.
    A NUL byte in the first chunk means binary: stop reading, report 0. Only
    "too_large" yields loc None; the other non-ok statuses report 0 so a
    permissions problem never inflates skipped_large.
    """
    if size > max_bytes:
        return None, "too_large"
    if size == 0:
        return 0, "ok"
    lines = 0
    last_byte = b""
    try:
        with open(path, "rb") as handle:
            first = True
            while True:
                chunk = handle.read(1 << 20)
                if not chunk:
                    break
                if first:
                    first = False
                    if b"\x00" in chunk:
                        return 0, "binary"
                lines += chunk.count(b"\n")
                last_byte = chunk[-1:]
    except OSError:
        return 0, "unreadable"
    if last_byte and last_byte != b"\n":
        lines += 1
    return lines, "ok"


# ── The walk ──────────────────────────────────────────────────────────────────


class WalkResult:
    def __init__(self) -> None:
        self.files = 0
        self.loc = 0
        self.dirs = 0
        self.binary_files = 0
        self.skipped_large = 0
        self.unreadable = 0
        self.languages: Dict[str, Dict[str, int]] = {}
        # repo-relative dir path → [direct files, direct loc]
        self.dir_direct: Dict[str, List[int]] = {}
        self.dir_children: Dict[str, Set[str]] = {}
        self.manifests: List[str] = []
        self.rel_files: List[str] = []
        self.file_loc: List[Tuple[str, int, int]] = []      # (path, loc, bytes)
        self.skipped_large_files: List[Tuple[str, int]] = []  # (path, bytes)


def walk_repo(root: Path, ignore: IgnoreRules, max_file_bytes: int) -> WalkResult:
    result = WalkResult()
    result.dir_direct[""] = [0, 0]
    result.dir_children[""] = set()

    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        rel_dir = os.path.relpath(dirpath, root)
        rel_dir = "" if rel_dir == "." else rel_dir.replace(os.sep, "/")

        # Prune before descending: the built-in floor first (cheap set lookup),
        # then the ignore file. Pruning here is what keeps 100k-file trees fast.
        # A directory holding a .csproj/.fsproj/.vbproj is a .NET project dir, so
        # its bin/ and obj/ are build output — in every other layout bin/ may
        # hold real entry points (Rails bin/rails, Node bin/cli.js), so it is
        # pruned here and nowhere else.
        is_dotnet_project_dir = any(f.endswith(DOTNET_PROJECT_SUFFIXES) for f in filenames)
        kept: List[str] = []
        for name in dirnames:
            if name in DEFAULT_SKIP_DIRS:
                continue
            if is_dotnet_project_dir and name in DOTNET_BUILD_DIRS:
                continue
            if name == SELFTEST_FIXTURES.name and \
                    (Path(dirpath) / name).resolve() == SELFTEST_FIXTURES:
                continue
            child_rel = f"{rel_dir}/{name}" if rel_dir else name
            if ignore.matches(child_rel, is_dir=True):
                continue
            kept.append(name)
            result.dirs += 1
            result.dir_direct.setdefault(child_rel, [0, 0])
            result.dir_children.setdefault(child_rel, set())
            result.dir_children.setdefault(rel_dir, set()).add(child_rel)
        dirnames[:] = kept

        direct = result.dir_direct.setdefault(rel_dir, [0, 0])

        for name in filenames:
            rel_file = f"{rel_dir}/{name}" if rel_dir else name
            if ignore.matches(rel_file, is_dir=False):
                continue
            full = Path(dirpath) / name
            try:
                size = full.stat().st_size
            except OSError:
                continue

            result.files += 1
            direct[0] += 1
            result.rel_files.append(rel_file)

            ext = os.path.splitext(name)[1].lower()
            lang = result.languages.setdefault(ext, {"files": 0, "loc": 0})
            lang["files"] += 1

            if ext in BINARY_EXTENSIONS:
                result.binary_files += 1
                loc: Optional[int] = 0
            else:
                loc, status = count_lines(full, size, max_file_bytes)
                if status == "binary":
                    result.binary_files += 1
                elif status == "too_large":
                    result.skipped_large += 1
                    result.skipped_large_files.append((rel_file, size))
                elif status == "unreadable":
                    result.unreadable += 1

            if loc:
                result.loc += loc
                direct[1] += loc
                lang["loc"] += loc
            if loc is not None and loc > 0 and not is_generated_or_lock(rel_file):
                result.file_loc.append((rel_file, loc, size))

            if name in MANIFEST_NAMES or name.endswith(MANIFEST_SUFFIXES):
                result.manifests.append(rel_file)

    return result


# ── Derived views ─────────────────────────────────────────────────────────────


def build_dir_tree(result: WalkResult, max_depth: int) -> List[Dict[str, Any]]:
    """Aggregate direct counts into subtree totals, then emit down to max_depth.

    Directories deeper than max_depth are not listed but their files still count
    toward the nearest listed ancestor — so summing the top-level `dirs` entries
    plus root-level files always reconciles with `totals`.
    """
    subtotal: Dict[str, List[int]] = {}
    # Deepest first, so a directory's children are already summed when we reach it.
    for path in sorted(result.dir_direct, key=lambda p: p.count("/") if p else -1, reverse=True):
        files, loc = result.dir_direct[path]
        for child in result.dir_children.get(path, ()):
            child_files, child_loc = subtotal.get(child, [0, 0])
            files += child_files
            loc += child_loc
        subtotal[path] = [files, loc]

    def node(path: str, depth: int) -> Dict[str, Any]:
        files, loc = subtotal.get(path, [0, 0])
        children: List[Dict[str, Any]] = []
        if depth < max_depth:
            for child in sorted(result.dir_children.get(path, ())):
                children.append(node(child, depth + 1))
        return {"path": path, "files": files, "loc": loc, "children": children}

    return [node(child, 1) for child in sorted(result.dir_children.get("", ()))]


def detect_framework(root: Path, manifests: Sequence[str]) -> Optional[str]:
    """Fingerprint the framework from manifest contents. First match wins.

    Ordered by specificity in FRAMEWORK_FINGERPRINTS (nest before express,
    rails before sinatra), matching step-00's detection table.
    """
    by_name: Dict[str, List[str]] = {}
    for rel in manifests:
        by_name.setdefault(rel.rsplit("/", 1)[-1], []).append(rel)

    # .NET has no fixed manifest filename — any project file counts, and a
    # microservice solution has dozens. Read up to DOTNET_SCAN_LIMIT of them and
    # let ABP win over plain ASP.NET: an ABP project references Volo.Abp.* and
    # frequently never names Microsoft.AspNetCore in its .csproj at all, so
    # checking only for the latter mis-detects most ABP solutions as "unknown".
    if any(name in by_name for name in ("abp.json", "abp-studio.json")) or \
            any(m.endswith((".abpsln", ".abpmdl")) for m in manifests):
        return "abp"
    dotnet_projects = [m for m in manifests
                       if m.endswith(DOTNET_PROJECT_SUFFIXES + (".sln", ".slnx"))]
    saw_aspnet = False
    for rel in dotnet_projects[:DOTNET_SCAN_LIMIT]:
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

    for framework, manifest_name, marker in FRAMEWORK_FINGERPRINTS:
        for rel in by_name.get(manifest_name, []):
            if marker is None:
                return framework
            try:
                text = (root / rel).read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if marker.lower() in text.lower():
                return framework
    return None


def collect_entry_point_candidates(
    root: Path, result: WalkResult
) -> Dict[str, Any]:
    framework = detect_framework(root, result.manifests)
    if framework is None or framework not in ENTRY_POINT_GLOBS:
        return {"strategy": "unknown", "framework": framework,
                "globs": [], "files": [], "truncated": False}

    globs = ENTRY_POINT_GLOBS[framework]
    # Match each glob both anchored at the map root and at any depth below it.
    # Half the framework tables are naturally root-anchored (`config/routes.rb`,
    # `main.py`, `routes/*.php`), which silently matches nothing the moment the
    # app is not at the root — a monorepo, a multi-repo workspace, or a plain
    # `RoR/recipe_app/` subdirectory. Framework detection already handles that
    # case (manifests carry full paths), so entry points must too.
    matchers = [glob_to_regex(g) for g in globs]
    matchers += [glob_to_regex("**/" + g) for g in globs if not g.startswith("**/")]
    matched = sorted(
        rel for rel in result.rel_files if any(m.match(rel) for m in matchers)
    )
    truncated = len(matched) > MAX_ENTRY_POINT_FILES
    matched = matched[:MAX_ENTRY_POINT_FILES]
    return {
        "strategy": f"glob:{framework}",
        "framework": framework,
        "globs": list(globs),
        "files": matched,
        "truncated": truncated,
    }


def collect_module_pattern_candidates(
    result: WalkResult, requested: Sequence[str]
) -> List[str]:
    """Globs whose parent directory actually holds several code subdirectories.

    Requested globs (--module-patterns) are validated the same way and listed
    first, so a caller can confirm what config.yaml already claims before
    trusting the auto-detected suggestions.

    STRONG parents (see STRONG_MODULE_PARENTS) are always emitted. WEAK ones are
    suppressed when a STRONG match sits above or below them, which is what makes
    `backend/src/modules/*` win over `backend/src/*` in a multi-repo workspace,
    and `services/*` win over `services/identity/src/*` in an ABP microservice
    solution — without losing `app/*` on a Rails app that has neither.
    """
    dir_paths = set(result.dir_direct) - {""}

    def child_dirs_with_code(parent: str) -> int:
        count = 0
        for child in result.dir_children.get(parent, ()):
            files, _loc = result.dir_direct.get(child, [0, 0])
            if files or result.dir_children.get(child):
                count += 1
        return count

    def eligible(path: str) -> bool:
        return (path.count("/") + 1 <= MODULE_PARENT_MAX_DEPTH
                and child_dirs_with_code(path) >= MODULE_PARENT_MIN_CHILDREN)

    strong: List[str] = []
    weak: List[str] = []
    for path in dir_paths:
        name = path.rsplit("/", 1)[-1]
        if name in STRONG_MODULE_PARENTS and eligible(path):
            strong.append(path)
        elif name in WEAK_MODULE_PARENTS and eligible(path):
            weak.append(path)

    def related_to_strong(path: str) -> bool:
        return any(s == path or s.startswith(path + "/") or path.startswith(s + "/")
                   for s in strong)

    selected = strong + [w for w in weak if not related_to_strong(w)]
    # Shallowest first: the broadest boundary a human would name comes first.
    selected.sort(key=lambda p: (p.count("/"), p))

    candidates: List[str] = []

    for glob in requested:
        glob = glob.strip()
        if not glob:
            continue
        matcher = glob_to_regex(glob)
        if any(matcher.match(d) for d in dir_paths) and glob not in candidates:
            candidates.append(glob)

    for parent in selected:
        glob = f"{parent}/*"
        if glob not in candidates:
            candidates.append(glob)

    return candidates[:MAX_MODULE_PATTERN_CANDIDATES]


def collect_diagnostics(
    result: WalkResult,
    entry_points: Dict[str, Any],
    module_patterns: Sequence[str],
    dir_tree: Sequence[Dict[str, Any]],
) -> List[Dict[str, str]]:
    """Places where this script's own convention tables came up short.

    Every check is a contradiction visible in the script's own output — a
    framework fingerprinted but no entry point matched, manifests present but no
    framework recognized — so nothing here is a judgment call, and nothing here
    is an error: the map is still valid and every consumer already has a
    fallback. The point is that a gap in the tables stops being SILENT. An empty
    `entry_point_candidates.files` looks identical whether the repo genuinely has
    no entry points or the glob table simply does not know this project's
    layout, and only the second case is worth a bug report upstream.

    Each entry: {code, severity, detail, hint}. `severity` is warning (a table
    gap worth reporting) or info (expected, stated so a reader is not surprised).
    """
    diagnostics: List[Dict[str, str]] = []

    def top_code_extension() -> Optional[Tuple[str, Dict[str, int]]]:
        ranked = [(ext, counts) for ext, counts in result.languages.items()
                  if ext in CODE_EXTENSIONS]
        ranked.sort(key=lambda kv: (-kv[1]["loc"], -kv[1]["files"]))
        return ranked[0] if ranked else None

    framework = entry_points.get("framework")
    strategy = entry_points.get("strategy")

    if strategy != "unknown" and not entry_points.get("files"):
        diagnostics.append({
            "code": "entry-points-empty",
            "severity": "warning",
            "detail": (f"framework '{framework}' was fingerprinted, but none of the "
                       f"{len(entry_points.get('globs') or [])} entry-point globs matched "
                       f"any file"),
            "hint": ("this project does not follow the conventions in ENTRY_POINT_GLOBS "
                     "for its framework — the glob table needs a case for this layout"),
        })

    if entry_points.get("truncated"):
        diagnostics.append({
            "code": "entry-points-truncated",
            "severity": "info",
            "detail": f"more than {MAX_ENTRY_POINT_FILES} files matched; the list is capped",
            "hint": "not a defect — treat entry_point_candidates.files as a sample, not a census",
        })

    if framework is None:
        top = top_code_extension()
        if result.manifests or top:
            manifest_names = sorted({m.rsplit("/", 1)[-1] for m in result.manifests})[:5]
            detail = "no framework fingerprint matched"
            if manifest_names:
                detail += f"; manifests present: {', '.join(manifest_names)}"
            if top:
                detail += (f"; dominant source extension is {top[0]} "
                           f"({top[1]['files']} files, {top[1]['loc']} loc)")
            diagnostics.append({
                "code": "framework-unknown",
                "severity": "warning",
                "detail": detail,
                "hint": ("either a stack FRAMEWORK_FINGERPRINTS does not cover, or a "
                         "library/CLI/monorepo with no web framework — check which before "
                         "reporting it"),
            })

    if (not module_patterns
            and result.dirs >= MODULES_EMPTY_MIN_DIRS
            and len(dir_tree) >= MODULES_EMPTY_MIN_TOP_LEVEL):
        diagnostics.append({
            "code": "modules-empty",
            "severity": "info",
            "detail": (f"no module-boundary candidates across {result.dirs} directories "
                       f"({len(dir_tree)} top-level)"),
            "hint": ("either a flat layout with no per-module convention, or a convention "
                     "STRONG_MODULE_PARENTS/WEAK_MODULE_PARENTS does not know"),
        })

    return diagnostics


def rank_readable(file_loc: Sequence[Tuple[str, int, int]],
                  root: Path) -> List[Tuple[str, int, int]]:
    """The top files by LOC that are actually worth an agent's reading budget.

    is_generated_or_lock has already dropped everything identifiable by path.
    This walks the remaining ranked candidates in order and skips any that carry
    a generator banner, stopping once the list is full — so the content check
    costs a few hundred bytes per candidate, not a read of the whole repo.
    """
    kept: List[Tuple[str, int, int]] = []
    for entry in file_loc:
        if len(kept) >= LARGEST_FILES_COUNT:
            break
        if has_generated_header(root / entry[0]):
            continue
        kept.append(entry)
    return kept


def build_map(
    root: Path,
    result: WalkResult,
    max_depth: int,
    requested_patterns: Sequence[str],
) -> Dict[str, Any]:
    result.file_loc.sort(key=lambda item: (-item[1], item[0]))
    result.skipped_large_files.sort(key=lambda item: (-item[1], item[0]))

    dir_tree = build_dir_tree(result, max_depth)
    entry_points = collect_entry_point_candidates(root, result)
    module_patterns = collect_module_pattern_candidates(result, requested_patterns)

    return {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_commit": git_head(root),
        "root": str(root.resolve()),
        "tool_version": TOOL_VERSION,
        "totals": {
            "files": result.files,
            "loc": result.loc,
            "dirs": result.dirs,
            "binary_files": result.binary_files,
            "skipped_large": result.skipped_large,
            "unreadable": result.unreadable,
        },
        "languages": {
            ext: counts
            for ext, counts in sorted(
                result.languages.items(), key=lambda kv: (-kv[1]["loc"], -kv[1]["files"], kv[0])
            )
        },
        "dirs": dir_tree,
        "manifests": sorted(result.manifests, key=lambda p: (p.count("/"), p))[:MAX_MANIFESTS],
        "entry_point_candidates": entry_points,
        "module_pattern_candidates": module_patterns,
        "diagnostics": collect_diagnostics(result, entry_points, module_patterns, dir_tree),
        "largest_files": [
            {"path": path, "loc": loc, "bytes": size}
            for path, loc, size in rank_readable(result.file_loc, root)
        ],
        "skipped_large_files": [
            {"path": path, "loc": None, "bytes": size}
            for path, size in result.skipped_large_files[:LARGEST_FILES_COUNT]
        ],
    }


def git_head(root: Path) -> Optional[str]:
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.strip() or None


# ── Reporting ─────────────────────────────────────────────────────────────────


def render_summary(repo_map: Dict[str, Any], destination: str) -> None:
    totals = repo_map["totals"]
    languages = list(repo_map["languages"].items())[:5]
    print("repo_map: deterministic repository map", file=sys.stderr)
    print(f"  root        : {repo_map['root']}", file=sys.stderr)
    print(f"  files / loc : {totals['files']} / {totals['loc']}", file=sys.stderr)
    print(f"  directories : {totals['dirs']} ({len(repo_map['dirs'])} top-level)", file=sys.stderr)
    if languages:
        top = ", ".join(f"{ext or '(none)'}={counts['files']}" for ext, counts in languages)
        print(f"  top exts    : {top}", file=sys.stderr)
    print(f"  manifests   : {len(repo_map['manifests'])}", file=sys.stderr)
    entry = repo_map["entry_point_candidates"]
    print(f"  entry points: {entry['strategy']} ({len(entry['files'])} candidate files)",
          file=sys.stderr)
    print(f"  module globs: {', '.join(repo_map['module_pattern_candidates']) or '(none found)'}",
          file=sys.stderr)
    print(f"  written to  : {destination}", file=sys.stderr)
    diagnostics = repo_map.get("diagnostics") or []
    if diagnostics:
        warnings = sum(1 for d in diagnostics if d["severity"] == "warning")
        print(f"  diagnostics : {len(diagnostics)} ({warnings} warning)", file=sys.stderr)
        for d in diagnostics:
            print(f"    [{d['severity']}] {d['code']}: {d['detail']}", file=sys.stderr)
            print(f"      → {d['hint']}", file=sys.stderr)


def _run_self_test() -> int:
    """Delegate to selftest.py — the assertions that ship beside this script.

    Loaded lazily and by path rather than imported at module scope: every script
    in snapct/tools/ runs standalone, so a copy taken without selftest.py must
    still work. It just cannot self-test, and says so.
    """
    import importlib.util

    path = Path(__file__).resolve().parent / "selftest.py"
    if not path.is_file():
        print(f"repo_map: --self-test needs selftest.py and fixtures/, which "
              f"`snapct init` deliberately does not scaffold (the fixtures are "
              f"whole fake projects and would poison a scan of this repo). Run "
              f"it from the installed package instead:\n"
              f"  python node_modules/@snap/snapct/snapct/tools/selftest.py "
              f"--tool repo_map", file=sys.stderr)
        return 2
    spec = importlib.util.spec_from_file_location("_snapct_selftest", path)
    if spec is None or spec.loader is None:
        print(f"repo_map: could not load {path}", file=sys.stderr)
        return 2
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.main(["--tool", "repo_map", "--verbose"])


def _lake_default(*parts: str) -> str:
    """Default lake location, from preferences.output_root in config.yaml."""
    import os as _os
    import sys as _sys
    _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
    from lake_paths import lake_root
    return str(lake_root().joinpath(*parts))


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic repository map for SnapCT discovery, scan budgeting, "
                    "and sub-agent reading lists."
    )
    parser.add_argument("--root", default=".", help="project root to map (default: .)")
    parser.add_argument("--output", default=None,
                        help="output path, or '-' for stdout "
                             "(default: <lake>/.cache/repo-map.json)")
    parser.add_argument("--ignore", default=None,
                        help="ignore file in gitignore syntax (default: <root>/.snapctignore)")
    parser.add_argument("--max-depth", type=int, default=3,
                        help="directory tree depth in `dirs` (default: 3)")
    parser.add_argument("--module-patterns", default="",
                        help="comma-separated globs to validate as module boundaries")
    parser.add_argument("--max-file-bytes", type=int, default=2_000_000,
                        help="skip line-counting above this size (default: 2000000)")
    parser.add_argument("--quiet", action="store_true",
                        help="suppress the summary on stderr")
    parser.add_argument("--self-test", action="store_true",
                        help="run this script's own assertions against "
                             "snapct/tools/fixtures/ and exit")
    args = parser.parse_args(argv)
    if args.output is None:
        args.output = _lake_default(".cache", "repo-map.json")

    if args.self_test:
        return _run_self_test()

    root = Path(args.root)
    if not root.is_dir():
        print(f"repo_map: {root} does not exist or is not a directory", file=sys.stderr)
        return 2
    if args.max_depth < 1:
        print("repo_map: --max-depth must be at least 1", file=sys.stderr)
        return 2

    ignore_path = Path(args.ignore) if args.ignore else root / ".snapctignore"
    ignore = IgnoreRules.from_file(ignore_path)

    requested = [p for p in args.module_patterns.split(",") if p.strip()]
    result = walk_repo(root, ignore, args.max_file_bytes)
    repo_map = build_map(root, result, args.max_depth, requested)

    payload = json.dumps(repo_map, indent=2)
    if args.output == "-":
        print(payload)
        destination = "(stdout)"
    else:
        out_path = Path(args.output)
        try:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(payload + "\n", encoding="utf-8")
        except OSError as exc:
            print(f"repo_map: could not write {out_path}: {exc}", file=sys.stderr)
            return 2
        destination = str(out_path)

    if not args.quiet:
        render_summary(repo_map, destination)
    return 0


if __name__ == "__main__":
    sys.exit(main())
