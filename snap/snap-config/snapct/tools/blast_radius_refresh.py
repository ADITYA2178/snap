#!/usr/bin/env python3
"""
blast_radius_refresh.py — Standalone blast-radius-map.json refresher.

Rescans cross-module import dependencies and rewrites imports_from_shared
and imports_from_modules in <lake>/blast-radius-map.json without an LLM.

Module boundary globs (owns_files) are read from the existing map and never
modified — those require a deliberate LLM-assisted step-02 re-run if the
project structure changes significantly.

Also refreshes test_files globs by scanning for test file conventions.

Boundary discovery (--discover) expands module_patterns globs (from config.yaml
or --patterns) into boundary entries so coverage is complete by construction —
see the "Module boundary discovery" section below.

Every refresh writes a top-level `analysis` block (edge strategy, files
scanned/resolved, language coverage, boundary coverage) and tags every edge
it computes with `evidence: "import"`, so consumers can see how trustworthy
the map is instead of treating every map as equally authoritative.

Supported languages: TypeScript, JavaScript, Python, Go, Ruby, Java/Kotlin.

Requirements: Python 3.8+, no external dependencies.

Usage:
    python blast_radius_refresh.py [options]

Options:
    --map PATH       Path to blast-radius-map.json
                     (default: <lake>/blast-radius-map.json)
    --root PATH      Project root directory (default: current working directory)
    --dry-run        Print the updated map without writing to disk
    --discover       Expand project.module_patterns (config.yaml or --patterns)
                     into boundary entries before refreshing edges. Curated
                     (existing) entries always win on type/annotations —
                     discovery only adds missing boundaries, never removes.
    --patterns GLOBS Comma-separated module directory globs, e.g.
                     "src/modules/*,src/bg-modules/*". Overrides
                     project.module_patterns from --config. Only used with
                     --discover; handy when config.yaml isn't reachable.
    --config PATH    Path to config.yaml (default: <this-script's-dir>/../
                     config.yaml — i.e. snapct/config.yaml, a sibling of
                     tools/). Read for project.module_patterns and
                     project.module_exclusions when --discover is used.
    --self-test      Run this script's own assertions against
                     snapct/tools/fixtures/ and exit (see selftest.py).
                     Exits 1 if an assertion fails.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


# ─── Stack compatibility warning ──────────────────────────────────────────────
#
# This script only works reliably for TypeScript / JavaScript projects.
#
# Stacks where the script produces useful output:
#   TypeScript / JavaScript  — full support (relative imports + tsconfig path aliases)
#   Go                       — partial (import detection only, no path resolution)
#   Pre-Rails-6 Ruby         — partial (require/require_relative only)
#
# Stacks where the script is NOT effective (runs in degraded mode — see below):
#   Rails 6+         — Zeitwerk autoloading wires classes by file-path convention,
#                       not require statements. Models, controllers, helpers, and
#                       concerns almost never use require. The map will be empty.
#   Django / FastAPI — Python's import system is resolvable by the extractor,
#                       but Django's apps framework and FastAPI's DI mean the
#                       real coupling is in settings, not import statements.
#   Laravel / Symfony — PHP autoloading (PSR-4) via composer; no require calls.
#   Spring Boot      — annotation-driven wiring (@Autowired, @Bean); imports only
#                       show class names, not module coupling.
#   ASP.NET Core     — DI container registration; coupling is in Startup.cs, not imports.
#
# Degraded mode: rather than hard-exiting, the script warns, sets
# analysis.edge_strategy to "declared", and skips the edge-refresh pass —
# existing imports_from_shared / imports_from_modules are left exactly as
# they were (never replaced with a near-empty scan result). Boundary
# discovery (--discover) and test_files globs still run normally, since
# those don't depend on import resolution.
#
# For unsupported stacks, use Carter (LLM step-05) instead:
#   Tell your agent: "refresh blast radius"  — or run /snapct-build → "refresh blast radius"
#   Carter can trace ActiveRecord associations, annotations, DI registrations, and
#   partial rendering chains that this script cannot.
#
# ──────────────────────────────────────────────────────────────────────────────


# ─── Constants ────────────────────────────────────────────────────────────────

UNIT_TEST_SUFFIXES: List[str] = [
    ".spec.ts", ".test.ts", ".spec.tsx", ".test.tsx",
    ".spec.js", ".test.js", ".spec.jsx", ".test.jsx",
    "_test.go", "_spec.rb", "_test.py",
    # .NET and JVM name the file after the class under test, not the framework.
    # Degraded mode still refreshes test globs — it only skips the edge pass — so
    # without these a .NET repo had its globs refreshed to nothing while the run
    # reported success.
    "Tests.cs", "Test.cs", "Spec.cs", "Tests.fs", "Tests.vb",
    "Test.java", "Tests.java", "IT.java", "Test.kt", "Tests.kt",
]
UNIT_TEST_PREFIXES: List[str] = ["test_"]
E2E_DIR_NAMES: List[str] = ["e2e", "test", "tests", "cypress", "playwright",
                            # .NET keeps tests in a sibling project directory
                            # named for what it tests: Ordering.Tests, not tests/.
                            "IntegrationTests", "FunctionalTests"]

SKIP_DIRS: Set[str] = {
    "node_modules", "dist", "build", ".git", "vendor",
    "__pycache__", ".next", ".nuxt", "coverage", ".turbo", ".cache",
    "_snap-output", "snapct-output", "snapct", ".claude", ".snapct",  # see repo_map.py's floor
}

PARSEABLE_EXTENSIONS: Set[str] = {
    ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".py", ".go", ".rb", ".java", ".kt",
}

# Language label used in analysis.languages_resolved, keyed by file extension.
LANGUAGE_LABELS: Dict[str, str] = {
    ".ts": "ts", ".tsx": "ts",
    ".js": "js", ".jsx": "js", ".mjs": "js", ".cjs": "js",
    ".py": "py", ".go": "go", ".rb": "rb", ".java": "java", ".kt": "kt",
}

DEFAULT_CONFIG_RELATIVE_TO_SCRIPT: str = "../config.yaml"

# This script's own demo projects (see fixtures/README.md). They are whole fake
# repos — one of them a real ASP.NET project, .csproj and all — so a scan that
# walks into them reads SnapCT's test data as the user's stack. Excluded by
# absolute path rather than by name, so a directory the user happens to call
# "fixtures" is still scanned as the source it is.
SELFTEST_FIXTURES: Path = Path(__file__).resolve().parent / "fixtures"


# ─── Language-specific import extractors ──────────────────────────────────────

def _extract_ts_js(content: str) -> List[str]:
    """Extract module specifiers from TypeScript/JavaScript source."""
    hits: List[str] = []
    # static import / re-export: import X from '...', import '...', export X from '...'
    hits += re.findall(
        r"""(?:import|export)\s+(?:[\s\S]*?\s+from\s+)?['"](\.{1,2}/[^'"]+|@[^'"]+)['"]\s*;?""",
        content,
    )
    # require('...')
    hits += re.findall(r"""require\s*\(\s*['"]([^'"]+)['"]\s*\)""", content)
    # dynamic import('...')
    hits += re.findall(r"""import\s*\(\s*['"]([^'"]+)['"]\s*\)""", content)
    return hits


def _extract_python(content: str) -> List[str]:
    """Extract module names from Python source."""
    from_imports = re.findall(r"^\s*from\s+([\w.]+)\s+import", content, re.MULTILINE)
    bare_imports  = re.findall(r"^\s*import\s+([\w.]+)", content, re.MULTILINE)
    return from_imports + bare_imports


def _extract_go(content: str) -> List[str]:
    """Extract import paths from Go source."""
    single = re.findall(r'import\s+"([^"]+)"', content)
    blocks = re.findall(r"import\s*\(([^)]+)\)", content, re.DOTALL)
    multi  = [m for block in blocks for m in re.findall(r'"([^"]+)"', block)]
    return single + multi


def _extract_ruby(content: str) -> List[str]:
    """Extract require paths from Ruby source."""
    return re.findall(r"""require(?:_relative)?\s+['"]([^'"]+)['"]""", content)


def _extract_java(content: str) -> List[str]:
    """Extract import statements from Java/Kotlin source."""
    return re.findall(r"^\s*import\s+([\w.]+)", content, re.MULTILINE)


EXTRACTORS = {
    ".ts":   _extract_ts_js,
    ".tsx":  _extract_ts_js,
    ".js":   _extract_ts_js,
    ".jsx":  _extract_ts_js,
    ".mjs":  _extract_ts_js,
    ".cjs":  _extract_ts_js,
    ".py":   _extract_python,
    ".go":   _extract_go,
    ".rb":   _extract_ruby,
    ".java": _extract_java,
    ".kt":   _extract_java,
}


# ─── TypeScript path alias loader ─────────────────────────────────────────────

def load_ts_aliases(root: Path) -> Dict[str, str]:
    """
    Load TypeScript compilerOptions.paths from tsconfig.json or tsconfig.base.json.
    Returns a dict of alias-prefix → resolved-directory (absolute posix string).
    """
    aliases: Dict[str, str] = {}
    for name in ("tsconfig.json", "tsconfig.base.json"):
        tsconfig = root / name
        if not tsconfig.exists():
            continue
        try:
            data = json.loads(tsconfig.read_text(encoding="utf-8", errors="ignore"))
        except (json.JSONDecodeError, OSError):
            continue
        opts      = data.get("compilerOptions", {})
        base_url  = opts.get("baseUrl", ".")
        base      = (root / base_url).resolve()
        for alias, targets in opts.get("paths", {}).items():
            key = alias.rstrip("/*")
            if targets:
                val = str((base / targets[0].rstrip("/*")).resolve())
                aliases[key] = val
        break  # use first tsconfig found
    return aliases


# ─── Workspace packages (monorepo) ────────────────────────────────────────────

def _exports_target(value: object) -> Optional[str]:
    """One relative path out of an `exports` entry, which may be nested.

    The spec allows a string, or a condition map ({"import": …, "require": …,
    "default": …}), nested arbitrarily. Any of them point at the same source
    file for our purposes — we want the module's location, not the build
    variant — so take the first concrete string, preferring the conditions a
    type-checker would follow.
    """
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        for key in ("types", "import", "require", "node", "default"):
            if key in value:
                found = _exports_target(value[key])
                if found:
                    return found
        for nested in value.values():
            found = _exports_target(nested)
            if found:
                return found
    if isinstance(value, list):
        for item in value:
            found = _exports_target(item)
            if found:
                return found
    return None


def load_workspace_packages(root: Path) -> Dict[str, Dict[str, object]]:
    """Map every workspace package NAME to its directory and exports map.

    In a workspace monorepo this is where cross-boundary coupling actually
    travels: services import `@scope/schema`, not `../../packages/schema`. A
    bare specifier is indistinguishable from an npm dependency without this
    map, so resolve_ts_js dropped all of it — on one real repo, 4,022 imports
    across three packages, which is the difference between a coupling graph and
    an empty one.
    """
    packages: Dict[str, Dict[str, object]] = {}
    globs: List[str] = []

    manifest = root / "package.json"
    if manifest.is_file():
        try:
            data = json.loads(manifest.read_text(encoding="utf-8", errors="ignore"))
        except (json.JSONDecodeError, OSError):
            data = {}
        workspaces = data.get("workspaces")
        if isinstance(workspaces, dict):
            workspaces = workspaces.get("packages")
        if isinstance(workspaces, list):
            globs += [w for w in workspaces if isinstance(w, str)]

    # pnpm keeps the same list in its own file, in a shape simple enough to read
    # without a YAML parser: a `packages:` block of `- "glob"` lines.
    pnpm = root / "pnpm-workspace.yaml"
    if pnpm.is_file():
        try:
            in_block = False
            for line in pnpm.read_text(encoding="utf-8", errors="ignore").splitlines():
                stripped = line.strip()
                if stripped.startswith("packages:"):
                    in_block = True
                    continue
                if in_block:
                    if stripped.startswith("- "):
                        globs.append(stripped[2:].strip().strip("\"'"))
                    elif stripped and not stripped.startswith("#"):
                        break
        except OSError:
            pass

    for glob in globs:
        for candidate in sorted(root.glob(glob)):
            pkg_json = candidate / "package.json"
            if not candidate.is_dir() or not pkg_json.is_file():
                continue
            try:
                meta = json.loads(pkg_json.read_text(encoding="utf-8", errors="ignore"))
            except (json.JSONDecodeError, OSError):
                continue
            name = meta.get("name")
            if isinstance(name, str) and name:
                packages[name] = {
                    "dir": candidate.resolve(),
                    "exports": meta.get("exports") if isinstance(meta.get("exports"), dict) else None,
                    "main": meta.get("main") if isinstance(meta.get("main"), str) else None,
                }
    return packages


def resolve_workspace(specifier: str,
                      packages: Dict[str, Dict[str, object]]) -> Optional[Path]:
    """Resolve `@scope/pkg` or `@scope/pkg/subpath` to a file in the workspace."""
    name = None
    if specifier in packages:
        name = specifier
    else:
        # Longest match wins: `@acme/schema/job` must not match a package
        # literally named `@acme/schema/job` before `@acme/schema`.
        for candidate in sorted(packages, key=len, reverse=True):
            if specifier.startswith(candidate + "/"):
                name = candidate
                break
    if name is None:
        return None

    entry = packages[name]
    base = entry["dir"]
    assert isinstance(base, Path)
    subpath = specifier[len(name):].lstrip("/")
    exports = entry.get("exports")

    if isinstance(exports, dict):
        key = "." if not subpath else f"./{subpath}"
        target = _exports_target(exports.get(key))
        if target:
            resolved = _try_extensions((base / target.lstrip("./")).resolve())
            if resolved:
                return resolved

    if not subpath:
        main = entry.get("main")
        if isinstance(main, str):
            resolved = _try_extensions((base / main.lstrip("./")).resolve())
            if resolved:
                return resolved
        return _try_extensions(base) or _try_extensions(base / "src")

    # No exports entry: fall back to the path as written, then the src/ layout
    # nearly every TypeScript package uses.
    return (_try_extensions((base / subpath).resolve())
            or _try_extensions((base / "src" / subpath).resolve()))


# ─── Import resolution (TypeScript/JavaScript) ────────────────────────────────

def _try_extensions(candidate: Path) -> Optional[Path]:
    """Probe a path with common extensions to find an existing file."""
    if candidate.is_file():
        return candidate
    # Append extension rather than replace — handles dotted stems like auth.service
    for ext in (".ts", ".tsx", ".js", ".jsx", ".mjs"):
        p = Path(str(candidate) + ext)
        if p.is_file():
            return p
    for ext in (".ts", ".tsx", ".js", ".jsx"):
        idx = candidate / ("index" + ext)
        if idx.is_file():
            return idx
    return None


def resolve_ts_js(specifier: str, importer: Path, aliases: Dict[str, str],
                  packages: Optional[Dict[str, Dict[str, object]]] = None) -> Optional[Path]:
    """
    Resolve a TS/JS import specifier to an absolute Path.
    Returns None if it is a bare npm package (unresolvable without node_modules).

    `packages` is the workspace map from load_workspace_packages. Without it a
    workspace import is indistinguishable from an npm dependency and is dropped.
    """
    # Relative import
    if specifier.startswith("."):
        return _try_extensions((importer.parent / specifier).resolve())

    # tsconfig path alias
    for prefix, target_dir in aliases.items():
        if specifier == prefix or specifier.startswith(prefix + "/"):
            rest      = specifier[len(prefix):].lstrip("/")
            candidate = Path(target_dir) / rest if rest else Path(target_dir)
            return _try_extensions(candidate.resolve())

    # A workspace package is a bare specifier that IS in this repo.
    if packages:
        resolved = resolve_workspace(specifier, packages)
        if resolved is not None:
            return resolved

    # Genuine bare package (e.g. 'lodash', '@nestjs/common') — skip
    return None


# ─── Module boundary helpers ──────────────────────────────────────────────────

def glob_to_base_dir(glob_pattern: str, root: Path) -> Path:
    """
    Extract the stable base directory from a glob pattern.
    'src/modules/auth/**' → root / 'src/modules/auth'
    """
    parts = glob_pattern.replace("\\", "/").split("/")
    stable: List[str] = []
    for part in parts:
        if any(c in part for c in ("*", "?", "[")):
            break
        stable.append(part)
    return (root / "/".join(stable)).resolve() if stable else root


def is_inside(file_path: Path, base_dir: Path) -> bool:
    """True if file_path is inside base_dir (inclusive of base_dir itself)."""
    try:
        file_path.relative_to(base_dir)
        return True
    except ValueError:
        return False


def classify(
    resolved: Path,
    owner: str,
    module_dirs: Dict[str, Path],
) -> Tuple[str, Optional[str]]:
    """
    Classify a resolved import.
    Returns one of:
      ('self', None)           — same module, skip
      ('module', other_name)   — cross-module import
      ('shared', None)         — shared/common utility
    """
    for name, base in module_dirs.items():
        if is_inside(resolved, base):
            return ("self", None) if name == owner else ("module", name)
    return "shared", None


# ─── Module boundary discovery (--discover) ───────────────────────────────────
#
# Curated (LLM-authored) boundaries always win. Discovery only fills gaps —
# it never overwrites `type`/annotations on an existing entry and never
# removes one. See spec §3.2.

def _strip_inline_comment(s: str) -> str:
    """Strip a trailing '# ...' comment from a YAML scalar line, respecting simple quoting."""
    in_quote: Optional[str] = None
    for i, ch in enumerate(s):
        if in_quote:
            if ch == in_quote:
                in_quote = None
        elif ch in ('"', "'"):
            in_quote = ch
        elif ch == "#":
            return s[:i].rstrip()
    return s.rstrip()


def _parse_inline_list(value: str) -> List[str]:
    """Parse a YAML flow-style list on a single line, e.g. '["a", "b"]' or '[a, b]'."""
    inner = value.strip()
    if inner.startswith("[") and inner.endswith("]"):
        inner = inner[1:-1]
    items: List[str] = []
    for part in inner.split(","):
        part = part.strip().strip('"').strip("'")
        if part:
            items.append(part)
    return items


def load_module_config(config_path: Path) -> Tuple[List[str], List[Dict[str, str]]]:
    """
    Parse `project.module_patterns` and `project.module_exclusions` out of
    config.yaml.

    This is a minimal, template-specific YAML subset parser (stdlib only —
    no PyYAML dependency). It understands exactly the two shapes the SnapCT
    config.yaml template uses:

        module_patterns:
          - "src/modules/*"
          - "src/bg-modules/*"

        module_exclusions:
          - pattern: "src/modules/__generated__/*"
            reason: "auto-generated code"

    ...plus the empty inline form (`module_patterns: []`). It is not a
    general-purpose YAML parser and will not handle arbitrary nesting.
    """
    patterns: List[str] = []
    exclusions: List[Dict[str, str]] = []
    if not config_path.exists():
        return patterns, exclusions
    try:
        lines = config_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return patterns, exclusions

    section: Optional[str] = None  # "patterns" | "exclusions" | None
    current_exclusion: Dict[str, str] = {}

    def flush_exclusion() -> None:
        if current_exclusion:
            exclusions.append(dict(current_exclusion))
            current_exclusion.clear()

    for raw in lines:
        raw_stripped = raw.strip()
        indent = len(raw) - len(raw.lstrip(" "))
        if not raw_stripped or raw_stripped.startswith("#"):
            continue
        stripped = _strip_inline_comment(raw_stripped)
        if not stripped:
            continue

        if stripped.startswith("module_patterns:"):
            flush_exclusion()
            rest = stripped.split(":", 1)[1].strip()
            if rest == "[]":
                section = None
            elif rest:
                patterns.extend(_parse_inline_list(rest))
                section = None
            else:
                section = "patterns"
            continue

        if stripped.startswith("module_exclusions:"):
            flush_exclusion()
            rest = stripped.split(":", 1)[1].strip()
            section = None if rest == "[]" else "exclusions"
            continue

        # Any sibling key at shallow indent ends the current block section.
        if section is not None and indent <= 2 and not stripped.startswith("-") and ":" in stripped:
            flush_exclusion()
            section = None

        if section == "patterns" and stripped.startswith("-"):
            val = stripped[1:].strip().strip('"').strip("'")
            if val:
                patterns.append(val)
        elif section == "exclusions":
            if stripped.startswith("- pattern:") or stripped.startswith("-pattern:"):
                flush_exclusion()
                current_exclusion["pattern"] = stripped.split(":", 1)[1].strip().strip('"').strip("'")
            elif stripped.startswith("pattern:"):
                current_exclusion["pattern"] = stripped.split(":", 1)[1].strip().strip('"').strip("'")
            elif stripped.startswith("reason:"):
                current_exclusion["reason"] = stripped.split(":", 1)[1].strip().strip('"').strip("'")

    flush_exclusion()
    return patterns, exclusions


def module_name_from_dir(rel_dir: str) -> str:
    """
    Derive a boundary name from a discovered directory's relative path.
      'src/modules/auth'                    -> 'auth'
      'src/bg-modules/notification-handler' -> 'bg-modules/notification-handler'

    The immediate parent folder is used as a disambiguating prefix unless it
    is literally named 'modules' (the common case) — this matches the naming
    convention already used for curated bg-modules entries.
    """
    parts = rel_dir.split("/")
    if len(parts) >= 2 and parts[-2] != "modules":
        return f"{parts[-2]}/{parts[-1]}"
    return parts[-1]


def _match_exclusion(rel_dir: str, exclusions: List[Dict[str, str]]) -> Optional[str]:
    """Return the reason string if rel_dir matches an exclusion pattern, else None."""
    for item in exclusions:
        pattern = item.get("pattern", "")
        if pattern and fnmatch.fnmatch(rel_dir, pattern):
            return item.get("reason") or "excluded"
    return None


def discover_boundaries(
    root: Path,
    patterns: List[str],
    exclusions: List[Dict[str, str]],
    existing: Dict[str, dict],
) -> Tuple[Dict[str, dict], List[Dict[str, str]]]:
    """
    Expand module_patterns globs into directory-based boundary entries.

    Returns (added, excluded):
      added    — {module_name: boundary_entry} for directories not already
                 curated and not matching a module_exclusions pattern.
      excluded — [{"module": name, "reason": reason}] for directories that
                 matched an exclusion pattern.

    Curated entries in `existing` are never touched: a directory that
    already backs a curated boundary is skipped, and a discovered name that
    collides with a curated or already-discovered name is skipped silently
    (curated/first-seen wins).
    """
    existing_dirs = {
        glob_to_base_dir(data.get("owns_files", {}).get("glob", ""), root)
        for data in existing.values()
    }
    added: Dict[str, dict] = {}
    excluded: List[Dict[str, str]] = []
    seen_rel: Set[str] = set()

    for pattern in patterns:
        for candidate in sorted(root.glob(pattern)):
            if not candidate.is_dir():
                continue
            rel_dir = _relpath(candidate.resolve(), root).replace("\\", "/")
            if rel_dir in seen_rel:
                continue
            seen_rel.add(rel_dir)

            if candidate.resolve() in existing_dirs:
                continue  # already a curated boundary — discovery never touches it

            reason = _match_exclusion(rel_dir, exclusions)
            if reason is not None:
                excluded.append({"module": module_name_from_dir(rel_dir), "reason": reason})
                continue

            name = module_name_from_dir(rel_dir)
            if name in existing or name in added:
                continue  # name collision with a curated/discovered entry

            added[name] = {"owns_files": {"glob": f"{rel_dir}/**", "type": "unclassified"}}

    return added, excluded


# ─── Source file scanner ──────────────────────────────────────────────────────

def scan_files(base_dir: Path) -> List[Path]:
    """Walk base_dir and return all parseable source files."""
    results: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(base_dir):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fname in filenames:
            p = Path(dirpath) / fname
            if p.suffix in PARSEABLE_EXTENSIONS:
                results.append(p)
    return results


# ─── Test file discovery ──────────────────────────────────────────────────────

def find_test_files(base_dir: Path, root: Path) -> Dict[str, str]:
    """
    Detect unit and e2e test patterns actually present in base_dir.
    Returns {'unit': glob_str, 'unit_file_count': N} and optionally an 'e2e' pair.
    Paths are relative to project root so the JSON stays portable.

    Two things this deliberately does NOT do, both learned from a real map:

    - It does not pick the first suffix it stumbles on. A module with 39 `.test.ts`
      files and one stray `.spec.ts` should be described by the majority, not by
      whichever the walk happened to reach first.
    - It does not invent a default suffix for a module with no tests. Writing
      `**/*.spec.ts` for a module that has no tests at all states a convention the
      repository may not use, and a glob matching nothing is worse than an absent
      one: absent invites a question, empty looks like an answer.

    `unit_file_count` is what makes that distinction visible to a reader — test
    mapping is the half of a blast-radius map you use to decide what to re-run, so
    "zero" has to be legible rather than inferred from a glob that quietly matches
    nothing.
    """
    rel = _relpath(base_dir, root)
    counts: Dict[str, int] = {}

    for _root, dirs, files in os.walk(base_dir):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            matched = next((sfx for sfx in UNIT_TEST_SUFFIXES if f.endswith(sfx)), None)
            if matched is None and any(f.startswith(p) for p in UNIT_TEST_PREFIXES):
                matched = ".py"
            if matched:
                counts[matched] = counts.get(matched, 0) + 1

    result: Dict[str, str] = {}
    if counts:
        # majority wins; ties broken by the declared order in UNIT_TEST_SUFFIXES so
        # the result is stable across runs rather than dependent on walk order
        best = max(counts, key=lambda sfx: (counts[sfx], -UNIT_TEST_SUFFIXES.index(sfx)
                                            if sfx in UNIT_TEST_SUFFIXES else 0))
        result["unit"] = f"{rel}/**/*{best}"
        result["unit_file_count"] = sum(counts.values())
    else:
        result["unit"] = None
        result["unit_file_count"] = 0

    for e2e_name in E2E_DIR_NAMES:
        candidate = base_dir / e2e_name
        if candidate.is_dir():
            result["e2e"] = f"{_relpath(candidate, root)}/**/*"
            result["e2e_dir"] = e2e_name
            break

    return result


# ─── Stack compatibility check ────────────────────────────────────────────────

def find_dotnet_projects(root: Path, limit: int = 1) -> List[Path]:
    """.csproj files under root, pruning what scan_files already prunes.

    `root.glob("**/*.csproj")` walks everything — node_modules, every build
    tree, and this script's own fixtures. None of those are the user's stack,
    and any one of them flipping the run into degraded mode silently costs the
    caller a real edge refresh, so all three are pruned here. Stops at `limit`,
    since every caller only asks whether any exist.
    """
    found: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        here = Path(dirpath)
        dirnames[:] = [
            d for d in dirnames
            if d not in SKIP_DIRS
            and not (d == SELFTEST_FIXTURES.name and (here / d).resolve() == SELFTEST_FIXTURES)
        ]
        for name in sorted(filenames):
            if name.endswith(".csproj"):
                found.append(here / name)
                if len(found) >= limit:
                    return found
    return found


def check_unsupported_stack(root: Path) -> Optional[str]:
    """
    Detect stacks where deterministic edge-resolution is not effective.

    Returns None if the stack is supported normally. Otherwise returns a
    short reason string and the caller runs in "degraded" mode: it warns,
    skips the edge-refresh pass (existing imports_from_shared /
    imports_from_modules are preserved untouched rather than replaced with a
    near-empty scan), and still performs boundary discovery and test_files
    refresh, which don't depend on import resolution. This replaces the
    previous hard sys.exit(1) — one unsupported-stack signal should not stop
    the parts of the refresh that remain useful.
    """
    # Rails detection
    gemfile = root / "Gemfile"
    if gemfile.exists():
        try:
            content = gemfile.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            content = ""
        if re.search(r"""gem\s+['"]rails['"]""", content):
            print("─" * 70, file=sys.stderr)
            print("  ⚠  Rails project detected — running in degraded mode.", file=sys.stderr)
            print(file=sys.stderr)
            print("  Rails 6+ uses Zeitwerk autoloading: classes are loaded by file-path", file=sys.stderr)
            print("  convention, not require statements. Scanning for require calls would", file=sys.stderr)
            print("  produce a near-empty map, so this run skips edge refresh entirely —", file=sys.stderr)
            print("  existing imports_from_shared / imports_from_modules are left as-is", file=sys.stderr)
            print("  (analysis.edge_strategy is set to \"declared\").", file=sys.stderr)
            print(file=sys.stderr)
            print("  Recommended: use Carter's LLM edge tracing (step-05 fallback) instead:", file=sys.stderr)
            print("    Tell your agent: \"refresh blast radius\"", file=sys.stderr)
            print("    Or run: /snapct-build → \"refresh blast radius\"", file=sys.stderr)
            print("─" * 70, file=sys.stderr)
            return "rails-zeitwerk-autoloading"

    # composer.json detection (Laravel / Symfony — PSR-4 autoloading)
    composer = root / "composer.json"
    if composer.exists():
        try:
            data = json.loads(composer.read_text(encoding="utf-8", errors="ignore"))
        except (json.JSONDecodeError, OSError):
            data = {}
        deps = {**data.get("require", {}), **data.get("require-dev", {})}
        if "laravel/framework" in deps or "symfony/symfony" in deps or "symfony/http-kernel" in deps:
            framework = "Laravel" if "laravel/framework" in deps else "Symfony"
            print("─" * 70, file=sys.stderr)
            print(f"  ⚠  {framework} (PHP) project detected — running in degraded mode.", file=sys.stderr)
            print(file=sys.stderr)
            print("  PHP projects use PSR-4 autoloading via Composer. The script cannot", file=sys.stderr)
            print("  resolve class dependencies from import statements, so this run skips", file=sys.stderr)
            print("  edge refresh (analysis.edge_strategy is set to \"declared\").", file=sys.stderr)
            print(file=sys.stderr)
            print("  Recommended: use Carter's LLM edge tracing (step-05 fallback):", file=sys.stderr)
            print("    Tell your agent: \"refresh blast radius\"", file=sys.stderr)
            print("─" * 70, file=sys.stderr)
            return f"php-{framework.lower()}-psr4-autoloading"

    # *.csproj detection (.NET — DI container wiring)
    if find_dotnet_projects(root):
        print("─" * 70, file=sys.stderr)
        print("  ⚠  .NET project detected — running in degraded mode.", file=sys.stderr)
        print(file=sys.stderr)
        print("  ASP.NET Core uses DI container registration (Startup.cs / Program.cs).", file=sys.stderr)
        print("  Module coupling is in service registrations, not using/import statements,", file=sys.stderr)
        print("  so this run skips edge refresh (analysis.edge_strategy is set to \"declared\").", file=sys.stderr)
        print(file=sys.stderr)
        print("  Recommended: use Carter's LLM edge tracing (step-05 fallback):", file=sys.stderr)
        print("    Tell your agent: \"refresh blast radius\"", file=sys.stderr)
        print("─" * 70, file=sys.stderr)
        return "dotnet-di-container-wiring"

    return None


# ─── Git helper ───────────────────────────────────────────────────────────────

def git_head(root: Path) -> str:
    try:
        r = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=root, capture_output=True, text=True, timeout=5,
        )
        return r.stdout.strip() if r.returncode == 0 else "unknown"
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return "unknown"


# ─── Core refresh ─────────────────────────────────────────────────────────────

def refresh(
    map_path: Path,
    root: Path,
    dry_run: bool,
    discover: bool,
    patterns_override: Optional[List[str]],
    config_path: Path,
    degraded_reason: Optional[str],
) -> None:
    if not map_path.exists():
        _die(
            f"blast-radius-map.json not found at {map_path}\n"
            "  Run step-02 (Architecture) first to generate it, then re-run this script."
        )

    blast_map  = json.loads(map_path.read_text(encoding="utf-8"))
    boundaries = blast_map.get("module_boundaries", {})

    if not boundaries and not discover:
        _die("No module_boundaries found in the map. Nothing to refresh.")

    # ── Boundary discovery (--discover) ────────────────────────────────────────
    # Curated entries are never modified here; discovery only adds directories
    # that aren't already backing a boundary. See spec §3.2.
    excluded_entries: List[Dict[str, str]] = []
    if discover:
        config_patterns, config_exclusions = load_module_config(config_path)
        patterns = patterns_override if patterns_override else config_patterns
        if not patterns:
            print(
                "  ⚠  --discover requested but no module_patterns found "
                f"(checked --patterns and {config_path}) — skipping discovery",
                file=sys.stderr,
            )
        else:
            added, excluded_entries = discover_boundaries(root, patterns, config_exclusions, boundaries)
            for name, entry in added.items():
                boundaries[name] = entry
            blast_map["module_boundaries"] = boundaries
            print(
                f"Discovery: {len(patterns)} pattern(s) scanned — "
                f"{len(added)} boundary(ies) added, {len(excluded_entries)} excluded."
            )

    if not boundaries:
        _die("No module_boundaries found in the map (and --discover found none either). Nothing to refresh.")

    # Pre-compute base directories for every module
    module_dirs: Dict[str, Path] = {
        name: glob_to_base_dir(data.get("owns_files", {}).get("glob", ""), root)
        for name, data in boundaries.items()
    }

    print(f"Blast radius refresh starting.")
    print(f"Loaded {len(module_dirs)} modules from {map_path.name}:")
    for name, d in module_dirs.items():
        label = _relpath(d, root)
        print(f"  {name}: {label}")
    if degraded_reason is not None:
        print(f"Degraded mode ({degraded_reason}): edges preserved as-is, refreshing test_files/boundaries only...\n")
    else:
        print(f"Scanning for cross-boundary imports...\n")

    ts_aliases = load_ts_aliases(root)
    ws_packages = load_workspace_packages(root)
    if ws_packages:
        print(f"Workspace packages: {len(ws_packages)} "
              f"({', '.join(sorted(ws_packages)[:4])}"
              f"{', …' if len(ws_packages) > 4 else ''}) — imports by name resolve")
    total_new = total_removed = unchanged = total_preserved = 0
    files_scanned = files_resolved = 0
    languages_seen: Set[str] = set()

    for mod_name, mod_data in boundaries.items():
        mod_dir = module_dirs[mod_name]

        if not mod_dir.is_dir():
            print(f"  ⚠  {mod_name}: directory not found ({_relpath(mod_dir, root)}) — skipping")
            mod_data.setdefault("imports_from_shared", [])
            mod_data.setdefault("imports_from_modules", [])
            continue

        if degraded_reason is not None:
            # Do not touch existing edges — an unsupported stack means the script
            # cannot verify them, so replacing them would only lose information.
            # Every edge still gets an `evidence` field (§3.3); pre-existing ones
            # that the script never verified are tagged "declared".
            for edge in mod_data.get("imports_from_shared", []):
                edge.setdefault("evidence", "declared")
            for edge in mod_data.get("imports_from_modules", []):
                edge.setdefault("evidence", "declared")
            mod_data.setdefault("imports_from_shared", [])
            mod_data.setdefault("imports_from_modules", [])
            mod_data["test_files"] = find_test_files(mod_dir, root)
            unchanged += 1
            print(f"  ⊘  {mod_name}: degraded mode — edges preserved (declared), test_files refreshed")
            continue

        source_files = scan_files(mod_dir)

        # accumulators: key → set of importer paths (posix strings)
        shared_map: Dict[str, Set[str]]         = {}
        module_map: Dict[Tuple[str, str], Set[str]] = {}

        for src_file in source_files:
            files_scanned += 1
            extractor = EXTRACTORS.get(src_file.suffix)
            if not extractor:
                continue
            try:
                content = src_file.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            files_resolved += 1
            languages_seen.add(LANGUAGE_LABELS.get(src_file.suffix, src_file.suffix.lstrip(".")))

            specifiers = extractor(content)
            src_str    = src_file.as_posix()

            for spec in specifiers:
                # Only resolve TS/JS imports for now; other languages need project-specific context
                if src_file.suffix in {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}:
                    resolved = resolve_ts_js(spec, src_file, ts_aliases, ws_packages)
                else:
                    resolved = None

                if resolved is None:
                    continue

                kind, other = classify(resolved, mod_name, module_dirs)

                if kind == "self":
                    continue

                resolved_str = resolved.as_posix()
                if kind == "shared":
                    shared_map.setdefault(resolved_str, set()).add(src_str)
                elif kind == "module" and other:
                    module_map.setdefault((other, resolved_str), set()).add(src_str)

        # Serialize in stable order; convert absolute paths to root-relative
        def _rel(p: str) -> str:
            return _relpath(Path(p), root)

        new_shared = [
            {"file": _rel(f), "imported_by": sorted(_rel(i) for i in imps), "evidence": "import"}
            for f, imps in sorted(shared_map.items())
        ]
        new_modules = [
            {"module": other, "via": _rel(via), "imported_by": sorted(_rel(i) for i in imps), "evidence": "import"}
            for (other, via), imps in sorted(module_map.items())
        ]

        old_shared  = mod_data.get("imports_from_shared", [])
        old_modules = mod_data.get("imports_from_modules", [])

        # Carry forward every edge NOT tagged evidence:"import". Those are the edges
        # import resolution structurally cannot compute — a runtime require() built
        # from a variable, a cross-stack ARN naming another service's deployed
        # function, a coupling that exists only in deployment config — so treating
        # them as "stale" deletes precisely the knowledge a script could never
        # recover. Observed live: a refresh silently removed 91 hand-traced edges
        # and reset a mixed map to import-only, taking 15 of 20 legacy modules back
        # to zero edges. Re-running the refresher must be safe.
        kept_shared  = [e for e in old_shared  if e.get("evidence") not in (None, "import")]
        kept_modules = [e for e in old_modules if e.get("evidence") not in (None, "import")]
        new_shared  = new_shared  + kept_shared
        new_modules = new_modules + kept_modules

        delta = (len(new_shared) + len(new_modules)) - (len(old_shared) + len(old_modules))

        if delta > 0:
            total_new += delta
        elif delta < 0:
            total_removed += abs(delta)
        else:
            unchanged += 1

        mod_data["imports_from_shared"]  = new_shared
        mod_data["imports_from_modules"] = new_modules
        mod_data["test_files"]           = find_test_files(mod_dir, root)

        total_preserved += len(kept_shared) + len(kept_modules)

        print(
            f"  ✓  {mod_name}: "
            f"{len(new_shared)} shared import(s), "
            f"{len(new_modules)} cross-module import(s)"
        )

    # ── Trust metadata (§3.3) ───────────────────────────────────────────────────
    edge_strategy = "declared" if degraded_reason is not None else "import-resolution"
    # If any non-import edge was carried through, the map is genuinely mixed and must
    # say so — a map whose strategy reads "import-resolution" while it also holds
    # hand-supplied edges misdescribes its own contents to every consumer.
    if degraded_reason is None and total_preserved:
        edge_strategy = "mixed"

    if discover:
        boundary_coverage = {
            "mapped": len(boundaries),
            "total": len(boundaries) + len(excluded_entries),
            "excluded": len(excluded_entries),
        }
        coverage_summary: Dict[str, object] = {
            "modules_mapped": len(boundaries),
            "total": boundary_coverage["total"],
            "unmapped_modules": excluded_entries,
        }
        # Preserve narrative keys the LLM (step-02) wrote that this script doesn't compute.
        old_summary = blast_map.get("coverage_summary", {})
        for key in ("note", "spec_files_on_disk", "e2e_spec_files_on_disk", "test_coverage_note"):
            if key in old_summary:
                coverage_summary[key] = old_summary[key]
        blast_map["coverage_summary"] = coverage_summary
    else:
        prev_coverage = blast_map.get("analysis", {}).get("boundary_coverage", {})
        excluded_prev = prev_coverage.get("excluded", 0)
        boundary_coverage = {
            "mapped": len(boundaries),
            "total": len(boundaries) + excluded_prev,
            "excluded": excluded_prev,
        }
        if "coverage_summary" in blast_map:
            blast_map["coverage_summary"]["modules_mapped"] = len(boundaries)

    prior_note = (blast_map.get("analysis") or {}).get("edge_strategy_note")
    blast_map["analysis"] = {
        "edge_strategy": edge_strategy,
        "languages_resolved": sorted(languages_seen),
        "files_scanned": files_scanned,
        "files_resolved": files_resolved,
        "boundary_coverage": boundary_coverage,
    }
    # The note explains what the non-import edges ARE; it is written by whoever added
    # them and this script has nothing better to say, so carry it rather than drop it.
    if prior_note and edge_strategy == "mixed":
        blast_map["analysis"]["edge_strategy_note"] = prior_note

    blast_map["generated"]     = date.today().isoformat()
    blast_map["source_commit"] = git_head(root)

    print()
    if dry_run:
        print("[dry-run] Would write the following to disk:")
        print(json.dumps(blast_map, indent=2))
    else:
        map_path.write_text(json.dumps(blast_map, indent=2) + "\n", encoding="utf-8")
        print("Blast radius map refreshed.")
        print(f"  {total_new} new cross-module import(s) added")
        print(f"  {total_removed} stale import(s) removed")
        if total_preserved:
            print(f"  {total_preserved} non-import edge(s) preserved "
                  f"(evidence != 'import' — see analysis.edge_strategy_note)")
        print(f"  {unchanged} module(s) had no changes")
        print(f"  edge_strategy: {edge_strategy}")
        print(f"  boundary_coverage: {boundary_coverage['mapped']}/{boundary_coverage['total']} "
              f"({boundary_coverage['excluded']} excluded)")
        print(f"  Updated: {map_path}")


# ─── Utilities ────────────────────────────────────────────────────────────────

def _relpath(p: Path, root: Path) -> str:
    # .as_posix(), not str(): LLM-declared edges (evidence: "declared") are
    # always written forward-slash, and str() renders backslash on Windows —
    # the mismatch stops import-computed edges deduping against them for the
    # same file, so a Windows run doubles every edge it can also verify.
    try:
        return p.relative_to(root).as_posix()
    except ValueError:
        return p.as_posix()


def _die(msg: str) -> None:
    print(f"✗ {msg}", file=sys.stderr)
    sys.exit(1)


def _run_self_test() -> int:
    """Delegate to selftest.py — the assertions that ship beside this script.

    Loaded lazily and by path rather than imported at module scope: every script
    in snapct/tools/ runs standalone, so a copy taken without selftest.py must
    still work. It just cannot self-test, and says so.
    """
    import importlib.util

    path = Path(__file__).resolve().parent / "selftest.py"
    if not path.is_file():
        print(f"blast_radius_refresh: --self-test needs selftest.py and fixtures/, which "
              f"`snapct init` deliberately does not scaffold (the fixtures are "
              f"whole fake projects and would poison a scan of this repo). Run "
              f"it from the installed package instead:\n"
              f"  python node_modules/@snap/snapct/snapct/tools/selftest.py "
              f"--tool blast_radius_refresh", file=sys.stderr)
        return 2
    spec = importlib.util.spec_from_file_location("_snapct_selftest", path)
    if spec is None or spec.loader is None:
        print(f"blast_radius_refresh: could not load {path}", file=sys.stderr)
        return 2
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.main(["--tool", "blast_radius_refresh", "--verbose"])


# ─── CLI ──────────────────────────────────────────────────────────────────────

def _lake_default(*parts: str) -> str:
    """Default lake location, from preferences.output_root in config.yaml."""
    import os as _os
    import sys as _sys
    _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
    from lake_paths import lake_root
    return str(lake_root().joinpath(*parts))


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--map",
        default=None,
        metavar="PATH",
        help="Path to blast-radius-map.json (default: <lake>/blast-radius-map.json, "
             "lake from preferences.output_root in config.yaml)",
    )
    parser.add_argument(
        "--root",
        default=".",
        metavar="PATH",
        help="Project root directory (default: current directory)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the updated map without writing to disk",
    )
    parser.add_argument(
        "--discover",
        action="store_true",
        help=(
            "Expand project.module_patterns (config.yaml or --patterns) into "
            "boundary entries before refreshing edges. Curated entries always "
            "win on type/annotations; discovery only adds missing boundaries."
        ),
    )
    parser.add_argument(
        "--patterns",
        default=None,
        metavar="GLOBS",
        help=(
            "Comma-separated module directory globs, e.g. "
            "'src/modules/*,src/bg-modules/*'. Overrides project.module_patterns "
            "from --config. Only used with --discover."
        ),
    )
    parser.add_argument(
        "--config",
        default=None,
        metavar="PATH",
        help=(
            "Path to config.yaml (default: this script's directory /../config.yaml, "
            "i.e. snapct/config.yaml, a sibling of tools/). Read for "
            "project.module_patterns and project.module_exclusions with --discover."
        ),
    )
    parser.add_argument("--self-test", action="store_true",
                        help="run this script's own assertions against "
                             "snapct/tools/fixtures/ and exit")
    args = parser.parse_args()

    if args.self_test:
        sys.exit(_run_self_test())

    root     = Path(args.root).resolve()
    map_arg = args.map or _lake_default("blast-radius-map.json")
    map_path = Path(map_arg) if Path(map_arg).is_absolute() else root / map_arg

    if args.config:
        config_path = Path(args.config)
    else:
        config_path = (Path(__file__).resolve().parent / DEFAULT_CONFIG_RELATIVE_TO_SCRIPT).resolve()

    patterns_override: Optional[List[str]] = None
    if args.patterns:
        patterns_override = [p.strip() for p in args.patterns.split(",") if p.strip()]

    degraded_reason = check_unsupported_stack(root)
    refresh(
        map_path,
        root,
        args.dry_run,
        discover=args.discover,
        patterns_override=patterns_override,
        config_path=config_path,
        degraded_reason=degraded_reason,
    )


if __name__ == "__main__":
    main()
