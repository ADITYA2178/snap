#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# ///
"""Resolve which context-lake files a Snap skill should load for a job.

The lake is written by SnapCT and read in place by Snap (contract 2.0.0 or 2.1.0; any other
contract is a warning, not an error). This script
reads `context_lake` from the merged central config, reads the lake's `lake.yaml`, and
prints a JSON description of the files to load for one load profile:

    resolve_artifacts.py -p <project-root> --profile rules
    resolve_artifacts.py -p <project-root> --profile overview
    resolve_artifacts.py -p <project-root> --profile requirements
    resolve_artifacts.py -p <project-root> --profile feature=refunds
    resolve_artifacts.py -p <project-root> --profile feature --paths services/refunds/validate.ts

    resolve_artifacts.py -p <project-root> --ref F-01.4            # = --profile feature --ref F-01.4
    resolve_artifacts.py -p <project-root> --profile feature --ref F-01
    resolve_artifacts.py -p <project-root> --profile feature --spec _snap-output/specs/spec-x
    resolve_artifacts.py -p <project-root> --list-features

`--ref <F-ref>` reads the source register `prd/sources.md` (contract 2.1.0), finds the feature
page whose frontmatter `ref:` owns the reference, and returns that page plus `ref`, `fr_ids`
(FR IDs) and `line_ids` (every other ID: BR, VAL, SC, ST, Q, UJ ...) mapped to the reference in
the register's ID map. `F-01.4` returns the IDs mapped to F-01.4 only; `F-01` returns every
ID mapped to F-01 or F-01.* plus every ID defined on the page. No register, or no page for the
reference, gives the same warning and empty result as an unknown slug.

`--list-features` prints `features`: one entry per feature page and per `no-fsd` register row
with `slug`, `name`, `ref`, `release`, `status`, `fsd`, `has_page`, `promoted`, `planned_count`,
`built_count`, `origin_count`, `was_count`, `fr_count`, `token_estimate`. A promoted page
(`features/{slug}/index.md` plus parts) is one entry and its token estimate counts every file.

Every profile result carries `planned_count` (lines whose `verified` is `planned by <tool>`),
`built_count` (`verified` is a commit), `origin_count` (lines with `origin: snap-build`) and
`was_count` (lines with `was:`), counted over the feature pages the result returns. Planned lines
are never stale.

`--profile feature` with `--paths` derives the feature from the touched paths: first from the
`source:` paths cited on each feature page, then from the modules the page links, then from a
path segment that matches the feature slug. With `--spec <folder>` the spec's `SPEC.md`
frontmatter `feature:` (or `refs:`) picks the feature first; `--paths` is the fallback.

A lake with no `lake.yaml` is a legacy lake: the flat `prd.md`, `architecture.md` and
`modules/index.md` are returned with `contract: "legacy"` and a warning. No lake at all
returns an empty list and exit code 0, so skills carry on without grounding.

Standard library only. Exit codes: 0 ok (including "no lake") · 1 config or usage error.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True

try:
    from config_utils import ConfigError, load_central_config
except ModuleNotFoundError as error:
    if error.name != "tomllib":
        raise
    sys.stderr.write("error: Python 3.11+ is required (stdlib `tomllib` not found).\n")
    raise SystemExit(3) from None

DEFAULT_LAKE = "{project-root}/_snap-output/context"
CHARS_PER_TOKEN = 4
DEFAULT_BUDGETS = {"rules": 1500, "feature": 10000, "overview": 10000}
DEFAULT_OVERVIEW = ["prd/index.md", "prd/personas/", "prd/product-journeys/",
                    "prd/product-rules.md", "prd/nfr.md"]
RULE_ID = re.compile(r"\b(?:BR|VAL)-\d+\b")
LINE_START = re.compile(r"^- ((?:FR|UJ|NFR|SM|BR|VAL|SC|ST|Q|D)-\d+)\b")
VERIFIED = re.compile(r"^([0-9a-f]{4,40})\s+by\s+\S")
PLANNED = re.compile(r"^planned by\s+\S")
SUPPORTED_CONTRACTS = ("2.0.0", "2.1.0")
COUNT_KEYS = ("planned_count", "built_count", "origin_count", "was_count", "signoff_count")
ANY_ID = r"(?:FR|UJ|NFR|SM|BR|VAL|SC|ST|Q|D)-\d+"


# ── lake.yaml ────────────────────────────────────────────────────────────────

def _unquote(value: str) -> str:
    value = value.split(" #", 1)[0].strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def read_lake_yaml(lake: Path) -> dict | None:
    """The slice of lake.yaml the resolver needs: contract, source_commits, profiles."""
    lake_yaml = lake / "lake.yaml"
    if not lake_yaml.is_file():
        return None  # a legacy lake has no lake.yaml; the caller reports that
    text = lake_yaml.read_text(encoding="utf-8")
    out: dict = {"contract": "", "source_commits": {}, "profiles": {}}
    block = None
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith((" ", "\t")):
            match = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", line)
            if not match:
                continue
            key, value = match.group(1), match.group(2)
            block = key if key in ("source_commits", "profiles") else None
            if key == "contract":
                out["contract"] = _unquote(value)
            continue
        if block == "source_commits":
            match = re.match(r"^\s+([^\s:]+)\s*:\s*(.*)$", line)
            if match:
                out["source_commits"][_unquote(match.group(1))] = _unquote(match.group(2))
        elif block == "profiles":
            match = re.match(r"^\s+(\w+)\s*:\s*\{(.*)\}\s*$", line)
            if match:
                out["profiles"][match.group(1)] = _parse_profile(match.group(2))
    return out


def _parse_profile(body: str) -> dict:
    profile: dict = {}
    budget = re.search(r"budget\s*:\s*(\d+)", body)
    if budget:
        profile["budget"] = int(budget.group(1))
    files = re.search(r"files\s*:\s*\[(.*?)\]", body)
    if files:
        profile["files"] = [f.strip().strip("\"'") for f in files.group(1).split(",") if f.strip()]
    return profile


# ── config ───────────────────────────────────────────────────────────────────

def lake_root(project_root: Path) -> Path:
    merged = load_central_config(project_root)
    configured = (merged.get("core") or {}).get("context_lake") or DEFAULT_LAKE
    configured = configured.replace("{project-root}", str(project_root))
    path = Path(configured)
    if not path.is_absolute():
        path = project_root / path
    return path.resolve()


# ── file helpers ─────────────────────────────────────────────────────────────

def tokens(text: str) -> int:
    return -(-len(text) // CHARS_PER_TOKEN)


def read(path: Path) -> str:
    """A file the index names but the disk no longer holds contributes nothing; any other read error is real."""
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8")


def expand(lake: Path, entries: list[str]) -> list[Path]:
    """Profile entries are files or folders; a folder contributes its markdown, sorted."""
    out: list[Path] = []
    for entry in entries:
        path = lake / entry
        if entry.endswith("/") or path.is_dir():
            out.extend(sorted(p for p in path.rglob("*.md") if p.is_file()))
        elif path.is_file():
            out.append(path)
    return out


def feature_pages(lake: Path) -> dict[str, list[Path]]:
    """slug -> pages. features/x.md and features/x/index.md are the same feature; a
    promoted folder contributes all its markdown, index first."""
    pages: dict[str, list[Path]] = {}
    features = lake / "features"
    if not features.is_dir():
        return pages
    for entry in sorted(features.iterdir()):
        if entry.name.startswith(("_", ".")):
            continue
        if entry.is_file() and entry.suffix == ".md":
            pages[entry.stem] = [entry]
        elif entry.is_dir() and (entry / "index.md").is_file():
            parts = [entry / "index.md"] + sorted(
                p for p in entry.rglob("*.md") if p != entry / "index.md")
            pages[entry.name] = parts
    return pages


# ── line counts, frontmatter, register ───────────────────────────────────────

def _field(block: str, name: str) -> str | None:
    match = re.search(rf"^[ \t]+{name}:[ \t]*(.+)$", block, re.M)
    return match.group(1).strip() if match else None


def live_text(text: str) -> str:
    return text.split("\n## Retired", 1)[0]


def line_blocks(text: str) -> list[tuple[str, str]]:
    """(id, block) for every live line: a `- ID ...` bullet that carries a `verified` field."""
    out = []
    for block in re.split(r"\n(?=- (?:[A-Z]+-\d+)\b)", live_text(text)):
        block = block.lstrip("\n")
        match = LINE_START.match(block)
        if match and _field(block, "verified") is not None:
            out.append((match.group(1), block))
    return out


def count_lines(files: list[Path]) -> dict[str, int]:
    """planned / built / origin / was / signoff over the lines in `files`. A line is planned when
    `verified` is `planned by <tool>`, built when it is a commit. `signoff` counts a line once
    when it has `origin: snap-build` or `was:`."""
    counts = {"planned_count": 0, "built_count": 0, "origin_count": 0, "was_count": 0,
              "signoff_count": 0}
    for file in files:
        for _, block in line_blocks(read(file)):
            verified = _field(block, "verified") or ""
            if PLANNED.match(verified):
                counts["planned_count"] += 1
            elif VERIFIED.match(verified):
                counts["built_count"] += 1
            origin = (_field(block, "origin") or "").startswith("snap-build")
            was = _field(block, "was") is not None
            counts["origin_count"] += origin
            counts["was_count"] += was
            counts["signoff_count"] += origin or was
    return counts


def ids_defined(text: str) -> list[str]:
    """IDs a page defines: `#### FR-1:` headings and `- BR-1` lines."""
    found = set(re.findall(rf"^#### ({ANY_ID})\b", live_text(text), re.M))
    found.update(i for i, _ in line_blocks(text))
    return sorted(found, key=id_key)


def id_key(value: str) -> tuple[str, int]:
    prefix, _, number = value.rpartition("-")
    return prefix, int(number) if number.isdigit() else 0


def fr_count(text: str) -> int:
    return len({i for i in ids_defined(text) if i.startswith("FR-")})


def frontmatter(text: str) -> dict:
    """Top-level `key: value` pairs; inline `[a, b]` and `- a` block lists become lists."""
    match = re.match(r"\A---\r?\n(.*?)\r?\n---", text, re.S)
    if not match:
        return {}
    out: dict = {}
    key = None
    for line in match.group(1).splitlines():
        top = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", line)
        if top:
            key, value = top.group(1), top.group(2).strip()
            if value.startswith("["):
                out[key] = [_unquote(v) for v in value.strip("[]").split(",") if v.strip()]
            else:
                out[key] = _unquote(value) if value else ""
        elif key and re.match(r"^\s+- ", line):
            if not isinstance(out.get(key), list):
                out[key] = []
            out[key].append(_unquote(line.strip()[2:]))
    return out


def tables(text: str) -> list[list[dict]]:
    """Every markdown table in `text` as a list of header-keyed row dicts."""
    out: list[list[dict]] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith("|") and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            header = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            rows = []
            i += 2
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                rows.append(dict(zip(header, cells)))
                i += 1
            out.append(rows)
        else:
            i += 1
    return out


def read_register(lake: Path) -> dict | None:
    """prd/sources.md: `id_map` (ID, ref) pairs and `features` (Ref, Feature, FSD rows)."""
    path = lake / "prd" / "sources.md"
    if not path.is_file():
        return None
    register: dict = {"id_map": [], "features": []}
    for section in re.split(r"(?m)^## ", read(path))[1:]:
        title = section.splitlines()[0].strip().lower()
        for rows in tables(section):
            if title == "id map":
                register["id_map"] += [(r.get("ID", ""), r.get("Ref", "")) for r in rows if r.get("ID")]
            elif title == "feature map status":
                register["features"] += [r for r in rows if r.get("Ref")]
    return register


def page_ref(files: list[Path]) -> str | None:
    return frontmatter(read(files[0])).get("ref") or None


def owning_slug(pages: dict[str, list[Path]], ref: str) -> str | None:
    """The page whose frontmatter `ref:` is the F-nn at the start of `ref`."""
    match = re.match(r"F-\d+", ref.strip())
    if not match:
        return None
    for slug, files in pages.items():
        if page_ref(files) == match.group(0):
            return slug
    return None


def ids_for_ref(register: dict, pages: dict[str, list[Path]], slug: str, ref: str) -> tuple[list[str], list[str]]:
    """(fr_ids, line_ids) for `ref`. `F-01.4` is exact; `F-01` is the whole feature: every ID
    mapped to F-01 or F-01.* plus every ID defined on the page. line_ids is every ID that is not
    an FR."""
    ref = ref.strip()
    whole = re.fullmatch(r"F-\d+", ref) is not None
    ids = {i for i, r in register["id_map"] if r == ref or r.startswith(ref + ".")}
    if whole:
        ids.update(ids_defined("\n".join(read(p) for p in pages[slug])))
    ordered = sorted(ids, key=id_key)
    return ([i for i in ordered if i.startswith("FR-")],
            [i for i in ordered if not i.startswith("FR-")])


def feature_from_spec(project_root: Path, lake: Path, pages: dict[str, list[Path]],
                      spec: str) -> tuple[str | None, str | None]:
    """(slug, problem) from a spec folder's SPEC.md frontmatter `feature:` or `refs:`."""
    folder = Path(spec)
    if not folder.is_absolute():
        folder = project_root / folder
    file = folder if folder.is_file() else folder / "SPEC.md"
    if not file.is_file():
        return None, f"no SPEC.md in '{spec}'"
    meta = frontmatter(read(file))
    if meta.get("feature") in pages:
        return meta["feature"], None
    for ref in meta.get("refs") or []:
        slug = owning_slug(pages, ref)
        if slug:
            return slug, None
    return None, f"spec '{spec}' names no feature page (feature: {meta.get('feature') or '-'}, refs: {meta.get('refs') or '-'})"


# ── feature from paths ───────────────────────────────────────────────────────

def sources_of(text: str) -> list[str]:
    found = []
    for match in re.finditer(r"^\s+source:\s*(\S+)", text, re.M):
        value = re.split(r":\d", match.group(1), 1)[0]
        if value and not value.startswith("["):
            found.append(value)
    return found


def modules_of(text: str) -> list[str]:
    match = re.search(r"\*\*Modules\*\*\s*\n((?:- .*\n?)+)", text)
    if not match:
        return []
    return [m.group(1).strip().lower() for m in re.finditer(r"^- ([^\s—-][^—\n]*?)\s*(?:—|$)", match.group(1), re.M)]


def derive_feature(lake: Path, pages: dict[str, list[Path]], touched: list[str],
                   spec_slug: str | None = None) -> tuple[str | None, list[str]]:
    """Best feature for the touched paths, and every feature that scored. Ownership comes
    from the lake itself: cited sources beat linked modules beat a slug in the path. A feature
    already picked from a spec (`spec_slug`) wins outright."""
    if spec_slug:
        return spec_slug, [spec_slug]
    scores: dict[str, int] = {}
    for slug, files in pages.items():
        text = "\n".join(read(f) for f in files)
        cited = sources_of(text)
        modules = modules_of(text)
        score = 0
        for raw in touched:
            path = raw.strip().lstrip("./")
            parts = [p.lower() for p in Path(path).parts]
            directory = str(Path(path).parent)
            if path in cited:
                score += 10
            elif any(directory and Path(c).parent.as_posix() == directory for c in cited):
                score += 6
            if any(m in parts for m in modules):
                score += 4
            if slug.lower() in parts or slug.lower() in Path(path).stem.lower():
                score += 2
        if score:
            scores[slug] = score
    ranked = sorted(scores, key=lambda s: (-scores[s], s))
    return (ranked[0] if ranked else None), ranked


# ── staleness (mirrors snapct check_lake.py --stale) ─────────────────────────

def git(root: Path, *args: str) -> tuple[int, str]:
    try:
        proc = subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                              text=True, timeout=30)
        return proc.returncode, proc.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return 1, ""


def code_roots(project_root: Path, lake_info: dict | None) -> list[Path]:
    """Where `source:` paths resolve: the project root, then a sibling folder per repo the
    lake names in source_commits (multi-repo systems)."""
    roots = [project_root]
    for name in (lake_info or {}).get("source_commits", {}):
        for candidate in (project_root / name, project_root.parent / name):
            if candidate.is_dir() and candidate not in roots:
                roots.append(candidate)
    return [r for r in roots if git(r, "rev-parse", "--git-dir")[0] == 0]


def stale_lines(files: list[Path], roots: list[Path]) -> tuple[int, int]:
    """(stale, checked) over the lines in `files`. Stale: the `verified` commit is older than
    the last commit touching `source`, or no longer exists on the branch."""
    if not roots:
        return 0, 0
    last_touch: dict[tuple[str, str], str] = {}
    stale = checked = 0
    for file in files:
        text = read(file)
        retired_at = text.find("\n## Retired")
        body = text if retired_at < 0 else text[:retired_at]
        for block in re.split(r"\n(?=- (?:[A-Z]+-\d+)\b)", body):
            if not LINE_START.match(block.lstrip("\n")):
                continue
            source = re.search(r"^\s+source:\s*(\S+)", block, re.M)
            verified = re.search(r"^\s+verified:\s*(.+)$", block, re.M)
            if not source or not verified or source.group(1).startswith("["):
                continue
            match = VERIFIED.match(verified.group(1).strip())
            if not match:
                continue
            sha, path = match.group(1), re.split(r":\d", source.group(1), 1)[0]
            checked += 1
            hit = None
            for root in roots:
                key = (str(root), path)
                if key not in last_touch:
                    rc, out = git(root, "log", "-1", "--format=%H", "--", path)
                    last_touch[key] = out if rc == 0 else ""
                if last_touch[key]:
                    hit = (root, last_touch[key])
                    break
            if hit is None:
                checked -= 1
                continue
            root, touched = hit
            if git(root, "cat-file", "-e", f"{sha}^{{commit}}")[0] != 0:
                stale += 1
            elif git(root, "merge-base", "--is-ancestor", touched, sha)[0] != 0:
                stale += 1
    return stale, checked


# ── profiles ─────────────────────────────────────────────────────────────────

def build(project_root: Path, profile: str, touched: list[str], ref: str | None = None,
          spec: str | None = None) -> dict:
    lake = lake_root(project_root)
    result: dict = {
        "lake": str(lake), "profile": profile, "contract": None, "source_commits": {},
        "stale_count": 0, "planned_count": 0, "built_count": 0, "origin_count": 0,
        "was_count": 0, "signoff_count": 0, "files": [], "feature": None, "rule_ids": [],
        "tokens": 0, "budget": None, "over_budget": False, "warnings": [],
    }
    kind, _, slug = profile.partition("=")
    result["profile"] = kind
    if ref:
        if kind != "feature":
            raise ValueError("--ref needs --profile feature")
        result["ref"], result["fr_ids"], result["line_ids"] = ref, [], []
    if kind not in ("rules", "overview", "feature", "requirements"):
        raise ValueError(f"unknown profile '{profile}' (rules|overview|feature=<slug>|requirements)")

    agents = project_root / "AGENTS.md"
    if kind == "rules":
        result["budget"] = DEFAULT_BUDGETS["rules"]
        if agents.is_file():
            result["files"] = [str(agents)]
            result["tokens"] = tokens(read(agents))
        return finish(result)

    if not lake.is_dir():
        # No lake is a normal setup (Snap works without SnapCT): no warning, nothing to surface.
        for key in COUNT_KEYS:
            result.pop(key)
        return finish(result)

    info = read_lake_yaml(lake)
    if info is None:
        return legacy(result, lake)

    result["contract"] = info["contract"]
    result["source_commits"] = info["source_commits"]
    if info["contract"] not in SUPPORTED_CONTRACTS:
        result["warnings"].append(
            f"lake contract '{info['contract']}' is not 2.0.0 or 2.1.0; reading it as 2.1.0")
    profiles = info["profiles"]
    result["budget"] = (profiles.get(kind) or {}).get("budget", DEFAULT_BUDGETS.get(kind))
    pages = feature_pages(lake)
    chosen: list[Path] = []

    overview = expand(lake, (profiles.get("overview") or {}).get("files") or DEFAULT_OVERVIEW)

    if kind == "overview":
        chosen = overview
        result["tokens"] = sum(tokens(read(p)) for p in chosen)
    elif kind == "requirements":
        chosen = overview + [p for files in pages.values() for p in files]
        result["tokens"] = sum(tokens(read(p)) for p in chosen)
    else:  # feature
        register = None
        if ref:
            register = read_register(lake)
            owner = owning_slug(pages, ref) if register is not None else None
            if owner is None:
                result["warnings"].append(f"no feature page for '{ref}'")
                slug = None
                ref = None
            else:
                if slug and slug != owner:
                    result["warnings"].append(f"'{ref}' belongs to '{owner}', not '{slug}'")
                slug = owner
        elif not slug:
            spec_slug = None
            if spec:
                spec_slug, problem = feature_from_spec(project_root, lake, pages, spec)
                if problem:
                    result["warnings"].append(problem)
            slug, ranked = derive_feature(lake, pages, touched, spec_slug)
            if not touched and not spec:
                result["warnings"].append("--profile feature needs a slug, --ref, --spec or --paths")
            elif slug is None and not touched:
                pass
            elif slug is None:
                result["warnings"].append(
                    "no feature owns the touched paths; load the overview profile instead")
            elif len(ranked) > 1:
                result["warnings"].append("other features matched: " + ", ".join(ranked[1:]))
        if slug and slug not in pages:
            result["warnings"].append(f"no feature page for '{slug}'")
            slug = None
        if slug:
            result["feature"] = slug
            if ref:
                result["ref"] = ref
                result["fr_ids"], result["line_ids"] = ids_for_ref(register, pages, slug, ref)
                if not result["fr_ids"] and not result["line_ids"]:
                    result["warnings"].append(f"the register maps no IDs to '{ref}'")
            page_text = "\n".join(read(p) for p in pages[slug])
            chosen = list(pages[slug])
            used = tokens(page_text)
            rules = lake / "prd" / "product-rules.md"
            live_text = page_text.split("\n## Retired", 1)[0]
            ids = sorted(set(RULE_ID.findall(live_text)), key=lambda i: (i.split("-")[0], int(i.split("-")[1])))
            if rules.is_file():
                result["rule_ids"] = ids
                lines = [ln for ln in read(rules).splitlines() if RULE_ID.search(ln)
                         and any(i in ln for i in ids)]
                if lines:
                    chosen.append(rules)
                    used += tokens("\n".join(lines))
            candidates = lake / "agents-candidates.md"
            if candidates.is_file():
                chosen.append(candidates)
                used += tokens(read(candidates))
            result["tokens"] = used

    result["files"] = [str(p) for p in dict.fromkeys(chosen)]
    page_files = {p for files in pages.values() for p in files}
    result.update(count_lines([p for p in dict.fromkeys(chosen) if p in page_files]))
    roots = code_roots(project_root, info)
    stale_files = [p for files in pages.values() for p in files]
    result["stale_count"] = stale_lines(stale_files, roots)[0]
    if result["budget"] and result["tokens"] > result["budget"]:
        result["over_budget"] = True
        result["warnings"].append(
            f"{kind} profile is about {result['tokens']} tokens, over its {result['budget']} budget")
    return finish(result)


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def list_features(project_root: Path) -> dict:
    """One row per feature page and per `no-fsd` register row, for snap-spec and snap-help."""
    lake = lake_root(project_root)
    result: dict = {"lake": str(lake), "profile": "list-features", "contract": None,
                    "features": [], "warnings": []}
    if not lake.is_dir():
        return result
    info = read_lake_yaml(lake)
    if info is None:
        result["contract"] = "legacy"
        result["warnings"].append(f"no lake.yaml in {lake}: legacy lake, no feature list")
        return result
    result["contract"] = info["contract"]
    if info["contract"] not in SUPPORTED_CONTRACTS:
        result["warnings"].append(
            f"lake contract '{info['contract']}' is not 2.0.0 or 2.1.0; reading it as 2.1.0")
    register = read_register(lake)
    fsd = {r["Ref"]: r.get("FSD") or None for r in (register or {"features": []})["features"]}
    index_text = read(lake / "prd" / "index.md")
    releases = {}
    for rows in tables(index_text):
        for row in rows:
            if row.get("Ref") and row.get("Release") and row["Ref"] not in releases:
                releases[row["Ref"]] = None if row["Release"] in ("—", "-") else row["Release"]
    pages = feature_pages(lake)
    owned = set()
    for slug, files in pages.items():
        meta = frontmatter(read(files[0]))
        text = "\n".join(read(f) for f in files)
        ref = meta.get("ref") or None
        owned.add(ref)
        result["features"].append({
            "slug": slug, "name": meta.get("title") or slug, "ref": ref,
            "release": meta.get("release") or releases.get(ref) if ref else None,
            "status": meta.get("status") or None, "fsd": fsd.get(ref) if ref else None,
            "has_page": True, "promoted": len(files) > 1 or files[0].name == "index.md",
            **count_lines(files), "fr_count": fr_count(text),
            "token_estimate": sum(tokens(read(f)) for f in files),
        })
    for row in (register or {"features": []})["features"]:
        if (row.get("FSD") == "no-fsd") and row["Ref"] not in owned:
            name = row.get("Feature") or row["Ref"]
            result["features"].append({
                "slug": slugify(name), "name": name, "ref": row["Ref"],
                "release": releases.get(row["Ref"]), "status": "no-fsd", "fsd": "no-fsd",
                "has_page": False, "promoted": False, **count_lines([]), "fr_count": 0,
                "token_estimate": 0,
            })
    return result


def legacy(result: dict, lake: Path) -> dict:
    result["contract"] = "legacy"
    result["warnings"].append(
        f"no lake.yaml in {lake}: legacy lake, falling back to flat files. Run `snapct migrate`.")
    for name in ("prd.md", "architecture.md", "modules/index.md"):
        path = lake / name
        if path.is_file():
            result["files"].append(str(path))
            result["tokens"] += tokens(read(path))
    return finish(result)


def finish(result: dict) -> dict:
    result["files"] = [str(f) for f in result["files"]]
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Resolve context-lake files for a Snap skill.")
    parser.add_argument("--project-root", "-p", required=True,
                        help="Absolute project root containing _snap/")
    parser.add_argument("--profile",
                        help="rules | overview | requirements | feature=<slug> | feature (with "
                             "--paths, --ref or --spec); implied as feature by --ref")
    parser.add_argument("--ref", help="PM reference, e.g. F-01.4 or F-01 (reads prd/sources.md)")
    parser.add_argument("--spec", help="spec folder whose SPEC.md names the feature (feature: / refs:)")
    parser.add_argument("--list-features", action="store_true",
                        help="list every feature page and no-fsd feature with counts")
    parser.add_argument("--paths", nargs="*", default=[],
                        help="paths the change touches, used to find the owning feature")
    args = parser.parse_args()

    try:
        root = Path(args.project_root).resolve()
        if args.list_features:
            result = list_features(root)
        else:
            profile = args.profile or ("feature" if args.ref else None)
            if not profile:
                raise ValueError("--profile is required (or use --ref / --list-features)")
            result = build(root, profile, args.paths, args.ref, args.spec)
    except (ConfigError, ValueError) as error:
        sys.stderr.write(f"error: {error}\n")
        return 1
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if reconfigure is not None:
        reconfigure(encoding="utf-8")
    sys.stdout.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    for warning in result["warnings"]:
        sys.stderr.write(f"warning: {warning}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
