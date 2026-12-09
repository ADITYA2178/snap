#!/usr/bin/env python3
"""
check_lake.py — the mechanical half of step-04 verification.

Establishes the facts about a context lake that a script can settle without
judgment, so step-04's sub-agents spend their budget on the half that genuinely
needs reading comprehension (semantic contradictions between documents) rather
than on re-deriving what a directory walk already knows.

Same split as blast_radius_refresh.py: the script computes facts, Carter renders
them into the verification report. This script never writes into the lake
and never decides whether a lake "passes" — it reports, and step-04 judges.

What it checks (all of CC-C04, plus the mechanical parts of CC-C02/CC-C03 and
the orphan-ID half of CC-A01/CC-A02):

  index-missing    every lake-index `file:` exists on disk
  index-orphan     every indexed concept file carries non-empty frontmatter
                   `type`, and that type matches its lake-index category
  disk-orphan      every concept .md under the lake root (excluding .cache/,
                   .scratch/, and the companion docs) has a lake-index entry
  todo             [TODO] markers left in concept files (critical in prd/ and
                   architecture/, warning elsewhere — matching CC-C02)
  assumed          unresolved [ASSUMED] markers (CC-C01's mechanical half; the
                   script counts them, the agent still checks the assumptions log)
  mermaid          a ```mermaid block that will not render: an unknown diagram
                   type, an unclosed erDiagram entity block, unbalanced brackets
                   or quotes. A broken diagram is invisible in a diff and obvious
                   to whoever opens the document
  frontmatter      a frontmatter block that opens but never closes, or a quoted
                   scalar that does not terminate — the failure mode that makes a
                   file invisible to every downstream consumer, this script's own
                   type check included
  commit-drift     concept files whose frontmatter snapct.source_commit differs
                   from the lake index's (CC-C03)
  orphan-ids       ids referenced in prose that no lake-index entry or page
                   declares, and declared ids that appear in no phase index

Contract v2 (feature pages — `type: Feature` and `type: Product Rules`):

  line-fields      every rule line in sections 5-10 has an ID, `feature`, `source`,
                   `verified` (`<commit> by <tool>` for a built line, or
                   `planned by <tool>` for a line intake wrote from a planning
                   document) and `confirmed` (`needs-confirmation` or
                   `<person>, <date>`). Two sparse fields are accepted: `was:`
                   (the planned sentence a build replaced) and `origin:` (a line
                   `snap-build` created)
  line-plan        `plan:` on a line that is still planned, or a `plan:` that is not one of
                   its three forms (change it, `rename to ...`, `remove (not in ...)`, each
                   ending `(<ref>, plan rev N)`). It is written on a built line, or in a
                   page's frontmatter, after a person picked the plan over the code
  line-was         `was:` on a line that is still planned — there is nothing to
                   have changed yet
  page-frontmatter a feature page's `ref`, `release` or `origin` is malformed
  page-status      a feature page's `status` is not proposed | in-progress | built |
                   verified, or disagrees with its lines (fix: page_status.py apply)
  line-prefix      a line's ID prefix matches its section (BR in 5, VAL in 6 ...)
  fr-shape         every FR names its rules, every rule it names exists, and
                   every BR and VAL is named by at least one FR
  sections         a feature page has the sections the template requires
  ownership        every entry point in prd/entry-point-inventory.md is listed in
                   section 11 of exactly one feature page
  rule-duplicate   the same rule sentence on two lines (a rule has one owner)

Opt-in checks:

  --stale          list lines whose `verified` commit is older than the last commit
                   that touched their `source` file
  --budgets        fail when a load profile in lake.yaml is over its token budget,
                   naming the page to split
  --deps           check the "Feature dependencies" table in prd/index.md: an
                   unknown F-nn, a cycle, a feature with an FSD that depends on a
                   feature with no FSD (warnings; no table means no findings;
                   releases play no part)
  --coverage       per feature page: lines total / planned / built / with `was:` /
                   with `origin:` / with `plan:` (statistics and info, never a failure)
  --signoff        list what is waiting for a person: lines with
                   `origin: snap-build`, lines with `was:` or `plan:`, pages
                   whose frontmatter says `origin: snap-build` or has `plan:`

Exit codes:
    0  no findings at critical severity
    1  at least one critical finding
    2  could not run (no lake, no index, unreadable files)

Requirements: Python 3.8+, no external dependencies. The lake index is parsed
with a small purpose-built reader (same "zero mandatory deps" principle the rest
of snapct/tools/ follows) — it only ever has to read the shape SNAPCT.md
§ Lake index defines, not arbitrary YAML.

Usage:
    python check_lake.py [options]

Options:
    --output-dir PATH   Lake root (default: preferences.output_root in config.yaml)
    --stale             also list stale lines (needs git and the target repo)
    --root PATH         target repo for --stale (repeatable; default: project.target_root)
    --budgets           also check the load-profile token budgets in lake.yaml
    --deps              also check the feature dependency table in prd/index.md
    --coverage          also report planned/built/was/origin counts per feature page
    --signoff           also list lines and pages waiting for sign-off
    --json              Emit findings as JSON instead of the text report
    --quiet             Only print the summary line
    --self-test         Run this script's own assertions against
                        snapct/tools/fixtures/lakes/ and exit (see selftest.py);
                        exits 1 if an assertion fails
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

# ── Lake shape ────────────────────────────────────────────────────────────────

# Directories holding concept files that belong in the lake index.
CONCEPT_DIRS = ("prd", "features", "architecture", "data-model", "api", "modules")

# Companion documents: real lake output, but deliberately not concept files and
# never indexed. Listing them explicitly is what keeps "disk-orphan" meaningful —
# an unlisted file at the lake root is a genuine finding, not noise.
COMPANION_DOCS = {
    "assessment-report.md",
    "pii-log.md",
    "verification-report.md",
    "lake.yaml",
    "prd/entry-point-inventory.md",
    # Greenfield intake (contract 2.1.0): the source register and the change list.
    # Both are operational documents about the whole planning set, not concepts.
    "prd/sources.md",
    "prd/intake-changes.md",
    # resolve.py --emit-questions writes this into the lake. It is an operational
    # round-trip file, not a concept file, and there is no index category it could
    # honestly live under — so it reported as a critical disk-orphan on every lake
    # that had ever emitted questions. A permanent false positive trains the reader
    # to skim the critical list, which is the opposite of what it is for.
    "prd/open-questions.md",
    # Contract v2: pages that are one document about the whole product, not one concept
    # among many.
    "prd/product-rules.md",
    "prd/glossary.md",
    "agents-candidates.md",
    # Consolidated set files. Each is a single document about the whole phase rather
    # than one concept among many, and SNAPCT.md's lake-index schema has no category
    # to list them under — so requiring them to be indexed made disk-orphan fire on
    # every complete lake, so indexing them is not required.
    "prd/nfr.md",
    "prd/edge-cases.md",
    "prd/integrations.md",
    "prd/constraints.md",
    "prd/assumptions-log.md",
    "architecture/patterns.md",
    "architecture/deployment.md",
    "architecture/coding-conventions.md",
}

# Directories whose contents are indexed under a category the schema does define.
# journeys/ is listed here rather than in COMPANION_DOCS because a journey IS a
# concept file — the schema simply lacked a category for it until S13.
INDEXED_CONCEPT_DIRS = ("prd/journeys", "prd/product-journeys", "features")

# Working/derived trees, never indexed and never reported.
EXCLUDED_DIRS = {".cache", ".scratch"}

# lake-index category → the frontmatter `type` its files must carry.
# Sourced from the templates, not invented here.
# A category may accept more than one type: a lake in the old layout stays readable until
# `snapct migrate` has run, so the old types are accepted beside the new ones.
CATEGORY_TYPES = {
    "functional_requirements": {"Feature", "Feature Requirement Group"},
    "features": {"Feature"},
    "user_roles": {"User Role"},
    "business_rule_ids": {"Feature", "Product Rules", "Business Rule Group"},
    "product_journeys": {"Product Journey"},
    "api_endpoints": {"API Endpoint"},
    "entity_names": {"Data Entity"},
}

# Every prefix the lake and Snap share (contract v2 § A3). The lookbehind keeps FR from
# matching inside NFR; the lookahead keeps an old dotted ID (FR-3.1.2) and a hash (Q-1a2b)
# out. Legacy three-digit IDs (FR-001) still match.
ID_PATTERN = re.compile(r"(?<![A-Za-z0-9-])((?:FR|UJ|NFR|SM|BR|VAL|SC|ST|Q|D)-\d+)(?![\w]|\.\d)")

# Where step-03 records what Phase 3 was asked to cover. Outside the lake, so it
# is only read when --state points at it.
DEFAULT_STATE_PATH = "snapct/state.yaml"
DEFAULT_CONFIG_PATH = "snapct/config.yaml"


# ── Minimal YAML reading ──────────────────────────────────────────────────────

def _strip_comment(raw: str) -> str:
    """Drop a trailing `# comment` from a scalar, the way YAML actually defines one:
    a `#` starts a comment only at the start or after whitespace, and never inside
    quotes. Written when config.yaml became the first file read through this parser
    that carries inline comments — the lake index and OKF frontmatter do not, so
    until then `include_assessment` reading back as `'true   # SA-5 writes ...'`
    cost nothing and was invisible.
    """
    quote = None
    for i, ch in enumerate(raw):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "#" and (i == 0 or raw[i - 1] in " \t"):
            return raw[:i]
    return raw


def _scalar(raw: str) -> Any:
    v = _strip_comment(raw).strip()
    if not v or v in ("null", "~"):
        return None
    if v[0] in "\"'" and v[-1] == v[0] and len(v) > 1:
        return v[1:-1]
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        if not inner:
            return []
        return [_scalar(p) for p in _split_flow(inner)]
    if v in ("true", "false"):
        return v == "true"
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    return v


def _split_flow(s: str) -> List[str]:
    """Split a flow sequence on commas that aren't inside quotes."""
    parts, buf, quote = [], [], None
    for ch in s:
        if quote:
            if ch == quote:
                quote = None
            buf.append(ch)
        elif ch in "\"'":
            quote = ch
            buf.append(ch)
        elif ch == ",":
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    if buf:
        parts.append("".join(buf))
    return [p for p in (p.strip() for p in parts) if p]


def parse_simple_yaml(text: str) -> Dict[str, Any]:
    """Reads the block-mapping / block-sequence subset the lake index and OKF
    frontmatter actually use. Not a general YAML parser, and deliberately not
    trying to be one — anything it can't represent it omits rather than guessing,
    and every caller here treats a missing key as 'not stated'.

    A key with no inline value opens either a mapping or a sequence; which one is
    only knowable from the next non-blank line, so materialisation is deferred
    until that line arrives.
    """
    root: Dict[str, Any] = {}
    stack: List[Tuple[int, Any]] = [(-1, root)]
    pending: Optional[Tuple[int, Dict[str, Any], str]] = None  # (indent, parent, key)

    for raw_line in text.splitlines():
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip())
        line = raw_line.strip()
        is_item = line.startswith("- ") or line == "-"

        # Materialise a deferred key now that we can see what kind of child follows.
        if pending is not None:
            p_indent, p_parent, p_key = pending
            # A block sequence may sit at its key's own indentation — PyYAML's
            # yaml.safe_dump writes it that way by default, so any lake index
            # written with PyYAML lands here. Accepting only the indented form
            # silently produced a flattened dict and an empty index, which is
            # worse than refusing to parse it.
            if indent > p_indent or (is_item and indent >= p_indent):
                child: Any = [] if is_item else {}
                p_parent[p_key] = child
                stack.append((p_indent if is_item else indent - 1, child))
            pending = None

        while len(stack) > 1 and indent <= stack[-1][0]:
            # A sequence written at its key's own indentation (PyYAML's default)
            # puts its items at exactly the list's level. An ITEM line there is
            # still inside the list; only a KEY line at that level closes it.
            if is_item and indent == stack[-1][0] and isinstance(stack[-1][1], list):
                break
            stack.pop()
        container = stack[-1][1]

        if is_item:
            if not isinstance(container, list):
                continue
            item_text = line[2:].strip() if len(line) > 1 else ""
            if item_text and ":" in item_text and not item_text[0] in "\"'":
                key, _, rest = item_text.partition(":")
                item: Dict[str, Any] = {}
                container.append(item)
                # The item's own keys sit at the column where its text begins.
                stack.append((indent + 1, item))
                if rest.strip():
                    item[key.strip()] = _scalar(rest)
                else:
                    pending = (indent + 2, item, key.strip())
            elif item_text:
                container.append(_scalar(item_text))
            continue

        if ":" not in line or not isinstance(container, dict):
            continue
        key, _, rest = line.partition(":")
        key, rest = key.strip(), rest.strip()
        if rest:
            container[key] = _scalar(rest)
        else:
            pending = (indent, container, key)

    return root


# A marker may carry an annotation naming who owes it and why — "[TODO — arch-2e, from
# SA-2]" is the form the fill-in-place workflow produces whenever a section is left for a
# later task or another session. Counting only the bare "[TODO]" made exactly those
# markers invisible: measured on a real lake mid-phase, 11 markers on disk and 5 reported,
# where the 6 missed were every marker that meant unfinished work. Separator may be an em
# or en dash, a hyphen or a colon; the annotation runs to the closing bracket.
_ANNOTATION = r"(?:\s*[—–:-][^\]]*)?"
MARKER_PATTERNS = {
    "TODO": re.compile(r"\[TODO" + _ANNOTATION + r"\]"),
    "ASSUMED": re.compile(r"\[ASSUMED" + _ANNOTATION + r"\]"),
}

# A marker inside backticks is a *reference* to the marker, not a use of it. The
# confidence-marker legend ships in prd-index.template.md, so counting it made every
# OKF lake report a phantom critical [TODO] and warning [ASSUMED].
BACKTICKED_MARKER = re.compile(
    r"`\[(?:TODO|ASSUMED|VERIFIED|NEEDS [A-Z ]+)" + r"(?:\s*[—–:-][^\]`]*)?" + r"\]`"
)


def strip_marker_legend(body: str) -> str:
    """Remove backticked marker references so only real markers are counted."""
    return BACKTICKED_MARKER.sub("", body)


def count_marker(body: str, marker: str) -> int:
    """How many real uses of `marker` the body carries, annotations included.

    `body` is expected to have been through strip_marker_legend() already.
    """
    return len(MARKER_PATTERNS[marker].findall(body))


def read_frontmatter(path: Path) -> Dict[str, Any]:
    """The YAML frontmatter block of an OKF concept file, or {} if absent."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return {}
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    return parse_simple_yaml(text[3:end])


def frontmatter_defects(path: Path) -> List[str]:
    """Structural defects in a file's YAML frontmatter block.

    Not a YAML validator — this script is deliberately zero-dependency, and
    parse_simple_yaml is lenient by design so a lake never fails to check over a
    quirk it could have read past. That leniency is also how a genuinely broken
    block reaches a consumer: read_frontmatter returns {} for "absent" and {} for
    "malformed", and every downstream check then behaves as though the file simply
    had no frontmatter.

    What this catches is the realistic breakage: a block that never closes, and a
    quoted scalar that does not terminate — which is what happens the moment a
    generator wraps a repository-sourced string containing a quote. Observed live:
    a service's own deployment-config description contained a stray double quote,
    two generated concept files shipped with unparseable frontmatter, and every
    existing check passed them.
    """
    defects: List[str] = []
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return defects
    if not text.startswith("---"):
        return defects                      # no frontmatter is legitimate here
    end = text.find("\n---", 3)
    if end == -1:
        return ["frontmatter block opens with --- but never closes"]

    for lineno, raw in enumerate(text[3:end].split("\n"), start=2):
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("- "):
            continue
        if ":" not in line:
            continue                        # block scalars, continuations: not our business
        value = line.split(":", 1)[1].strip()
        if not value or value.startswith("#"):
            continue
        for q in ('"', "'"):
            if not value.startswith(q):
                continue
            # walk the scalar and find where it really ends
            i, closed = 1, False
            while i < len(value):
                c = value[i]
                if q == '"' and c == "\\":
                    i += 2
                    continue
                if c == q:
                    if q == "'" and i + 1 < len(value) and value[i + 1] == "'":
                        i += 2               # '' is an escaped quote in single-quoted YAML
                        continue
                    closed = True
                    break
                i += 1
            if not closed:
                defects.append(f"line {lineno}: quoted value never closes: {line[:60]}")
            else:
                trailing = value[i + 1:].strip()
                if trailing and not trailing.startswith("#"):
                    defects.append(
                        f"line {lineno}: unescaped {q} inside a quoted value: {line[:60]}")
            break
    return defects


MERMAID_BLOCK = re.compile(r"```mermaid\n(.*?)```", re.S)
MERMAID_KINDS = ("flowchart", "graph", "erDiagram", "sequenceDiagram", "classDiagram",
                 "stateDiagram", "stateDiagram-v2", "journey", "gantt", "pie",
                 "gitGraph", "C4Context", "mindmap", "timeline", "quadrantChart")
# `AAA }o--|| BBB : "label"` — the braces here are CARDINALITY, not brackets.
ER_REL = re.compile(r'^[A-Za-z0-9_]+\s+[|}o{a-z\-.]+\s+[A-Za-z0-9_]+\s*:\s*(".*"|\S+)\s*$')
ER_ENTITY_OPEN = re.compile(r"^[A-Za-z0-9_]+\s*\{$")


def mermaid_defects(body: str) -> List[str]:
    """Structural defects in a document's Mermaid blocks.

    Not a Mermaid parser — it checks the things that make a diagram fail to render
    and that nothing else in the pipeline looks at. A broken diagram is invisible
    in a diff and obvious to whoever opens the document, which is the worst place
    to find out.

    Two traps this deliberately encodes, both learned by getting them wrong first:

    - In an erDiagram, `}o--||` is cardinality syntax. Balancing braces per line
      flags every relationship in a valid diagram.
    - An erDiagram entity block spans lines (`JOB {` … `}`), so per-line balancing
      flags both the opening and closing line. Depth has to be tracked instead.
    """
    defects: List[str] = []
    for n, block in enumerate(MERMAID_BLOCK.findall(body), start=1):
        lines = [l for l in block.strip().split("\n") if l.strip()]
        if not lines:
            defects.append(f"block {n}: empty")
            continue
        kind = lines[0].strip().split()[0]
        if kind not in MERMAID_KINDS:
            defects.append(f"block {n}: unknown diagram type {lines[0].strip()[:40]!r}")
            continue

        if kind == "erDiagram":
            depth = 0
            for line in lines[1:]:
                t = line.strip()
                if ER_ENTITY_OPEN.match(t):
                    depth += 1
                elif t == "}":
                    depth -= 1
                    if depth < 0:
                        defects.append(f"block {n}: unmatched }} in an entity block")
                        break
                elif depth == 0 and not ER_REL.match(t):
                    defects.append(f"block {n}: malformed relationship: {t[:50]}")
            if depth > 0:
                defects.append(f"block {n}: an entity block is never closed")
            continue

        for line in lines[1:]:
            t = line.strip()
            if t.startswith("%%"):
                continue
            for open_c, close_c in (("[", "]"), ("(", ")"), ("{", "}")):
                if t.count(open_c) != t.count(close_c):
                    defects.append(f"block {n}: unbalanced {open_c}{close_c}: {t[:50]}")
            if t.count('"') % 2:
                defects.append(f"block {n}: odd number of quotes: {t[:50]}")
    return defects


# ── Findings ──────────────────────────────────────────────────────────────────

class Finding:
    def __init__(self, check: str, severity: str, message: str, path: Optional[str] = None):
        self.check, self.severity, self.message, self.path = check, severity, message, path

    def to_dict(self) -> dict:
        d = {"check": self.check, "severity": self.severity, "message": self.message}
        if self.path:
            d["path"] = self.path
        return d


def index_entries(index: Dict[str, Any]) -> List[Tuple[str, str, Optional[str]]]:
    """Flatten the lake index into (category, id_or_name, file) triples."""
    out: List[Tuple[str, str, Optional[str]]] = []
    for phase in ("prd", "architecture"):
        section = index.get(phase)
        if not isinstance(section, dict):
            continue
        for category, value in section.items():
            if not isinstance(value, list):
                continue
            for entry in value:
                if isinstance(entry, dict):
                    label = entry.get("id") or entry.get("name") or entry.get("path") or "?"
                    out.append((category, str(label), entry.get("file")))
                else:
                    out.append((category, str(entry), None))
    return out


def concept_files_on_disk(lake: Path) -> List[Path]:
    files: List[Path] = []
    for directory in CONCEPT_DIRS:
        base = lake / directory
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*.md")):
            if any(part in EXCLUDED_DIRS for part in p.parts):
                continue
            files.append(p)
    return files


def check_module_coverage(lake: Path, state_path: Optional[Path]) -> List[Finding]:
    """CC-B06's mechanical half: intended Phase 3 coverage vs. what is on disk.

    A deliberately narrow Phase 3 and an incomplete one leave the same trace —
    modules named in the index with no deep-dive behind them. The only thing
    that tells them apart is whether someone recorded a reason, so that is what
    this reports on. Without it, documenting 12 of 56 boundaries on purpose
    produces 44 warnings that are each true and none of them a defect.
    """
    findings: List[Finding] = []
    if state_path is None or not state_path.is_file():
        return findings
    try:
        state = parse_simple_yaml(state_path.read_text(encoding="utf-8"))
    except OSError:
        return findings

    modules = state.get("modules")
    discovered = modules.get("discovered_modules") if isinstance(modules, dict) else None
    if not isinstance(discovered, list) or not discovered:
        return findings          # Phase 3 has not run, or this is a rewrite lake

    for entry in discovered:
        if not isinstance(entry, dict):
            continue
        name = entry.get("name")
        if not name:
            continue
        rel = f"modules/{name}.md"
        if (lake / rel).is_file():
            continue

        selected = entry.get("selected")
        reason = entry.get("skip_reason")
        if selected is False and reason:
            findings.append(Finding(
                "module-skipped", "info",
                f"{name} was deliberately not documented: {reason}", rel))
        elif selected is False:
            findings.append(Finding(
                "module-skipped", "warning",
                f"{name} was skipped with no skip_reason recorded — a scope decision "
                f"and an oversight are indistinguishable without one", rel))
        else:
            findings.append(Finding(
                "module-missing", "warning",
                f"{name} was selected for a deep-dive but {rel} was never written", rel))
    return findings


NAME_TOKEN = re.compile(r"[A-Za-z][A-Za-z'\-]{1,}")


def check_operator_name(lake: Path, config_path: Optional[Path]) -> List[Finding]:
    """The operator's name belongs in config.yaml and in conversation. Nowhere else.

    These documents get forwarded — to a client, to a team that was not in the room,
    to whoever picks the work up next quarter. A PRD that says "as Aashish requested"
    cannot be forwarded, and the sentence reads perfectly well to the person who
    wrote it, which is why a prompt rule alone does not hold.

    Matched case-sensitively and on whole words only, because plenty of names are
    also ordinary words — Bill, Mark, Grace, Will — and a check that fires on "mark
    the record as read" is a check people turn off. That trade is deliberate: this
    is a warning that surfaces a leak, not a gate that blocks a build on a homonym.
    """
    if config_path is None or not config_path.is_file():
        return []
    try:
        config = parse_simple_yaml(config_path.read_text(encoding="utf-8"))
    except OSError:
        return []

    preferences = config.get("preferences")
    name = preferences.get("operator_name") if isinstance(preferences, dict) else None
    if not isinstance(name, str):
        return []
    name = name.strip()
    if not name:
        return []

    # Each word of the name on its own — "Aashish Singla" leaks as either half.
    tokens = sorted({t for t in NAME_TOKEN.findall(name) if len(t) > 2}, key=len, reverse=True)
    if not tokens:
        return []
    pattern = re.compile(r"\b(" + "|".join(re.escape(t) for t in tokens) + r")\b")

    findings: List[Finding] = []
    for path in concept_files_on_disk(lake) + [lake / d for d in COMPANION_DOCS]:
        if not path.is_file():
            continue
        try:
            body = path.read_text(encoding="utf-8")
        except OSError:
            continue
        for number, line in enumerate(body.splitlines(), start=1):
            hit = pattern.search(line)
            if not hit:
                continue
            findings.append(Finding(
                "operator-name", "warning",
                f"line {number} contains {hit.group(1)!r}, the operator name from "
                "config.yaml — these documents are forwarded, and a name in one is "
                "not. Rewrite the sentence without it, or clear "
                "preferences.operator_name if this is a coincidence",
                path.relative_to(lake.parent).as_posix(),
            ))
            break          # one finding per file; the point is the file, not the count
    return findings


# ── Contract v2: feature pages ────────────────────────────────────────────────

V2_TYPES = ("Feature", "Product Rules")

# The ID prefix each numbered section of a feature page may carry (template § sections).
# Exceptions (9) are scenarios and notifications (10) are rules — see feature.template.md.
SECTION_PREFIX = {5: "BR", 6: "VAL", 7: "SC", 8: "ST", 9: "SC", 10: "BR"}
# Sections a feature page may leave out: 8 and 10 say "where applicable".
REQUIRED_SECTIONS = (1, 2, 3, 4, 5, 6, 7, 9, 11, 12)

_SECTION = re.compile(r"^##\s+(\d+)\.\s")
_RETIRED = re.compile(r"^##\s+Retired\b", re.I)
_LINE = re.compile(r"^-\s+((?:FR|UJ|NFR|SM|BR|VAL|SC|ST|Q|D))-(\d+)\b(.*)$")
_FIELD = re.compile(r"^\s{2,}([A-Za-z_]+):\s*(.*?)\s*$")
_FR_HEAD = re.compile(r"^####\s+FR-(\d+)\s*:")
_RULES_LINE = re.compile(r"^Rules:\s*(.*)$")
_ID_ANY = re.compile(r"\b((?:BR|VAL)-\d+)\b")
_VERIFIED = re.compile(r"^([0-9a-f]{7,40})\s+by\s+(\S.*)$")
# A line intake wrote from a planning document: no code, so no commit. --stale and the
# resolver skip it because it does not match _VERIFIED.
_PLANNED = re.compile(r"^planned\s+by\s+(\S.*)$")
_PAGE_REF = re.compile(r"^F-\d+$")
# `plan:` (starter kit, merge mode): what the planning documents want, kept on a built line or
# page until the code matches. Three forms; each ends with the reference and the plan revision.
_PLAN_TAIL = re.compile(r"\(([^()]+?),\s*plan rev (\d+)\)\s*$")


def plan_kind(value: str) -> str:
    """`change` | `rename` | `remove` for a well-formed `plan:` value, else ''."""
    value = value.strip()
    tail = _PLAN_TAIL.search(value)
    if not tail:
        return ""
    head = value[:tail.start()].strip()
    if value.startswith("remove (not in "):
        return "remove"
    if not head:
        return ""
    return "rename" if head.startswith("rename to ") else "change"
_PAGE_ORIGINS = ("snapct-intake", "snap-build")
_CONFIRMED_PERSON = re.compile(r"^\S.*,\s*\d{4}-\d{2}-\d{2}$")


_VERBS = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS", "QUERY", "MUTATION",
          "SUBSCRIPTION", "EVENT", "JOB", "CRON", "CLI", "WEBSOCKET", "WS", "GRAPHQL"}


def normalise_entry_point(text: str) -> str:
    """`GET /api/orders — [page](..)` -> `GET /api/orders`. Verb upper-cased, spaces collapsed."""
    text = re.split(r"\s+[—–]\s+|\s+\[|\s+\(", text.strip(), maxsplit=1)[0]
    text = re.sub(r"[`*]", "", text).strip()
    parts = text.split(None, 1)
    if len(parts) != 2:
        return ""
    return f"{parts[0].upper()} {' '.join(parts[1].split())}"


class PageLine:
    """One rule line on a feature page: `- BR-112 sentence` plus its indented fields."""

    def __init__(self, prefix: str, number: int, text: str, lineno: int, section: Optional[int]):
        self.prefix, self.number, self.text = prefix, number, text.strip()
        self.lineno, self.section = lineno, section
        self.fields: Dict[str, str] = {}
        self.retired = False

    @property
    def ident(self) -> str:
        return f"{self.prefix}-{self.number}"

    @property
    def planned(self) -> bool:
        return bool(_PLANNED.match(self.fields.get("verified", "")))

    @property
    def built(self) -> bool:
        return bool(_VERIFIED.match(self.fields.get("verified", "")))


class Page:
    def __init__(self, rel: str, fm: Dict[str, Any], text: str):
        self.rel, self.fm = rel, fm
        self.lines: List[PageLine] = []
        self.frs: List[Tuple[str, int, List[str]]] = []      # (FR id, line, rules named)
        self.entry_points: List[Tuple[str, int]] = []         # (entry point, line) from section 11
        self.sections: List[int] = []
        self._parse(text)

    @property
    def slug(self) -> str:
        if self.fm.get("type") == "Product Rules":
            return "product"
        slug = self.fm.get("slug")
        return str(slug) if slug else Path(self.rel).stem

    def _parse(self, text: str) -> None:
        body = text
        if text.startswith("---"):
            end = text.find("\n---", 3)
            if end != -1:
                body = text[end + 4:]
        is_rules = self.fm.get("type") == "Product Rules"
        section: Optional[int] = None
        retired = False
        current: Optional[PageLine] = None
        current_fr: Optional[Tuple[str, int, List[str]]] = None
        in_modules = False
        fenced = False
        for lineno, raw in enumerate(body.splitlines(), start=1):
            if raw.lstrip().startswith("```"):
                fenced = not fenced
                continue
            if fenced:
                continue
            m = _SECTION.match(raw)
            if m:
                section, retired, current, in_modules = int(m.group(1)), False, None, False
                self.sections.append(section)
                continue
            if _RETIRED.match(raw):
                section, retired, current = None, True, None
                continue
            if section == 11:
                if raw.strip().lower().startswith("**modules"):
                    in_modules = True
                elif raw.startswith("- ") and not in_modules:
                    entry = normalise_entry_point(raw[2:])
                    if entry:
                        self.entry_points.append((entry, lineno))
            m = _FR_HEAD.match(raw)
            if m:
                current_fr = (f"FR-{m.group(1)}", lineno, [])
                self.frs.append(current_fr)
                current = None
                continue
            m = _RULES_LINE.match(raw)
            if m and current_fr is not None:
                ids = _ID_ANY.findall(m.group(1))
                current_fr[2].extend(ids)
                if not ids and m.group(1).strip().lower().rstrip(".") in ("none", "n/a", "—"):
                    current_fr[2].append("none")        # said so on purpose
                continue
            m = _LINE.match(raw)
            if m:
                scoped = retired or section in SECTION_PREFIX or (is_rules and section is None)
                if scoped or section == 12:
                    current = PageLine(m.group(1), int(m.group(2)), m.group(3), lineno, section)
                    current.retired = retired
                    self.lines.append(current)
                else:
                    current = None
                continue
            m = _FIELD.match(raw)
            if m and current is not None:
                current.fields[m.group(1).lower()] = m.group(2)
                continue
            if not raw.strip():
                current = None


def v2_pages(lake: Path) -> List[Page]:
    pages: List[Page] = []
    for directory in ("features", "prd"):
        base = lake / directory
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*.md")):
            if any(part in EXCLUDED_DIRS for part in path.parts):
                continue
            fm = read_frontmatter(path)
            if str(fm.get("type", "")).strip() not in V2_TYPES:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except OSError:
                continue
            pages.append(Page(path.relative_to(lake).as_posix(), fm, text))
    return pages


def check_v2_pages(pages: List[Page]) -> Tuple[List[Finding], Dict[str, Any], set]:
    """Line fields, prefixes, FR shape, section presence. Returns (findings, stats, defined IDs)."""
    findings: List[Finding] = []
    defined: set = set()
    rule_lines: Dict[str, PageLine] = {}
    named_by_fr: set = set()
    n_lines = n_frs = 0

    for page in pages:
        is_rules = page.fm.get("type") == "Product Rules"

        if not is_rules:
            missing = [n for n in REQUIRED_SECTIONS if n not in page.sections]
            if missing:
                findings.append(Finding(
                    "sections", "warning",
                    f"{page.rel} has no section {', '.join(str(n) for n in missing)} — "
                    "omit only 8 and 10, and only where they do not apply", page.rel))

        if page.fm.get("type") == "Feature":
            ref, origin = page.fm.get("ref"), page.fm.get("origin")
            if ref is not None and not _PAGE_REF.match(str(ref).strip()):
                findings.append(Finding(
                    "page-frontmatter", "warning",
                    f"{page.rel} `ref` is '{ref}' — expected the PM's feature ID, like F-01", page.rel))
            if origin is not None and str(origin).strip() not in _PAGE_ORIGINS:
                findings.append(Finding(
                    "page-frontmatter", "warning",
                    f"{page.rel} `origin` is '{origin}' — expected snapct-intake or snap-build", page.rel))

        if "plan" in page.fm and not plan_kind(str(page.fm["plan"])):
            findings.append(Finding(
                "line-plan", "warning",
                f"{page.rel} frontmatter `plan` is '{page.fm['plan']}' — expected `remove (not in <ref>, "
                "plan rev N)`", page.rel))

        for line in page.lines:
            defined.add(line.ident)
            if line.retired or line.section == 12:
                continue
            n_lines += 1
            where = f"{page.rel}:{line.lineno}"
            expected = "BR" if is_rules else SECTION_PREFIX.get(line.section or 0)
            if expected and line.prefix != expected:
                findings.append(Finding(
                    "line-prefix", "warning",
                    f"{where} {line.ident} is in section {line.section}, which carries {expected}- lines",
                    page.rel))
            rule_lines[line.ident] = line

            def bad(field: str, why: str) -> None:
                findings.append(Finding(
                    "line-fields", "critical",
                    f"{where} {line.ident} — {field} {why}", page.rel))

            feature = line.fields.get("feature")
            if not feature:
                bad("`feature`", "is missing")
            elif feature != page.slug:
                bad("`feature`", f"is '{feature}' but the page is '{page.slug}'")

            source = line.fields.get("source")
            if not source:
                bad("`source`", "is missing (use `path:line`, or `[not in code]` for human input)")
            elif source.startswith("[") and source != "[not in code]":
                bad("`source`", f"is an unfilled placeholder: {source}")

            verified = line.fields.get("verified")
            if not verified:
                bad("`verified`", "is missing")
            else:
                m = _VERIFIED.match(verified) or _PLANNED.match(verified)
                if not m:
                    if re.match(r"^[0-9a-f]{7,40}$", verified):
                        bad("`verified`", f"has no `by` — a commit alone does not say who checked it: {verified}")
                    else:
                        bad("`verified`", f"must read `<commit> by <tool>` or `planned by <tool>`: {verified}")

            if "was" in line.fields:
                if not line.fields["was"]:
                    bad("`was`", "is empty — it holds the planned sentence the build replaced")
                elif line.planned:
                    findings.append(Finding(
                        "line-was", "warning",
                        f"{where} {line.ident} — `was:` on a planned line; it is written only when "
                        "a build changes a line that was planned", page.rel))
            if "origin" in line.fields and not line.fields["origin"]:
                bad("`origin`", "is empty — it names the tool (and spec) that created the line")
            if "plan" in line.fields:
                if not line.fields["plan"]:
                    bad("`plan`", "is empty — it holds what the plan wants this line to say")
                elif line.planned:
                    findings.append(Finding(
                        "line-plan", "warning",
                        f"{where} {line.ident} — `plan:` on a planned line; a planned line is rewritten "
                        "in place, `plan:` goes on built lines only", page.rel))
                elif not plan_kind(line.fields["plan"]):
                    findings.append(Finding(
                        "line-plan", "warning",
                        f"{where} {line.ident} — `plan:` must end `(<ref>, plan rev N)`: "
                        f"{line.fields['plan']}", page.rel))

            confirmed = line.fields.get("confirmed")
            if not confirmed:
                bad("`confirmed`", "is missing (use `needs-confirmation` until a person answers)")
            elif confirmed != "needs-confirmation" and not _CONFIRMED_PERSON.match(confirmed):
                bad("`confirmed`", f"must be `needs-confirmation` or `<person>, <YYYY-MM-DD>`: {confirmed}")

        for fr_id, lineno, rules in page.frs:
            n_frs += 1
            named_by_fr.update(r for r in rules if r != "none")
            if not rules:
                findings.append(Finding(
                    "fr-shape", "warning",
                    f"{page.rel}:{lineno} {fr_id} names no rules in `Rules:` — list every BR and VAL it "
                    "depends on", page.rel))

    all_defined = defined
    for page in pages:
        for fr_id, lineno, rules in page.frs:
            for rid in rules:
                if rid != "none" and rid not in all_defined:
                    findings.append(Finding(
                        "fr-shape", "critical",
                        f"{page.rel}:{lineno} {fr_id} names {rid} in `Rules:`, which no page in the lake defines",
                        page.rel))

    for ident, line in sorted(rule_lines.items()):
        if line.prefix in ("BR", "VAL") and ident not in named_by_fr:
            page = next(pg for pg in pages if line in pg.lines)
            findings.append(Finding(
                "fr-shape", "warning",
                f"{page.rel}:{line.lineno} {ident} is named by no FR — every BR and VAL belongs to a requirement",
                page.rel))

    stats = {"v2_pages": len(pages), "rule_lines": n_lines, "frs": n_frs}
    return findings, stats, defined


def inventory_entry_points(lake: Path) -> List[str]:
    """Every entry point in prd/entry-point-inventory.md, as `VERB path` keys."""
    try:
        text = (lake / "prd" / "entry-point-inventory.md").read_text(encoding="utf-8")
    except OSError:
        return []
    out: List[str] = []
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or not cells[0] or set(cells[0]) <= set("-: "):
            continue
        if cells[0].lower().startswith(("method", "type")) or cells[0].startswith("["):
            continue
        out.append(f"{cells[0].upper()} {' '.join(cells[1].split())}")
    return out


def check_ownership(lake: Path, pages: List[Page]) -> Tuple[List[Finding], Dict[str, Any]]:
    """Every entry point in the inventory is listed on exactly one feature page."""
    findings: List[Finding] = []
    inventory = inventory_entry_points(lake)
    features = [pg for pg in pages if pg.fm.get("type") == "Feature"]
    if not inventory or not features:
        return findings, {}
    owners: Dict[str, List[str]] = {}
    for pg in features:
        for entry, _lineno in pg.entry_points:
            owners.setdefault(entry, []).append(pg.rel)
    known = set(inventory)
    for entry in inventory:
        pages_for = owners.get(entry, [])
        if not pages_for:
            findings.append(Finding(
                "ownership", "critical",
                f"{entry} is in the entry-point inventory but no feature page lists it in section 11",
                "prd/entry-point-inventory.md"))
        elif len(pages_for) > 1:
            findings.append(Finding(
                "ownership", "critical",
                f"{entry} is listed on {len(pages_for)} feature pages ({', '.join(pages_for)}); "
                "an entry point has exactly one owning feature", pages_for[0]))
    for pg in features:
        for entry, lineno in pg.entry_points:
            if entry not in known:
                findings.append(Finding(
                    "ownership", "warning",
                    f"{pg.rel}:{lineno} lists '{entry}', which is not in the entry-point inventory",
                    pg.rel))
    owned_once = sum(1 for e in inventory if len(owners.get(e, [])) == 1)
    return findings, {"entry_points": len(inventory), "entry_points_owned_once": owned_once}


def check_duplicate_rules(pages: List[Page]) -> List[Finding]:
    """A rule has one owner: the same sentence on two lines is a defect. Exact repeats only —
    near-duplicates need a reader (CC-A12 in step-04)."""
    seen: Dict[Tuple[str, str], Tuple[str, PageLine]] = {}
    findings: List[Finding] = []
    for pg in pages:
        for line in pg.lines:
            if line.retired or line.section == 12 or line.prefix not in ("BR", "VAL", "SC", "ST"):
                continue
            key = (line.prefix, re.sub(r"[^a-z0-9 ]", "", " ".join(line.text.lower().split())))
            if not key[1]:
                continue
            if key in seen:
                first_rel, first = seen[key]
                findings.append(Finding(
                    "rule-duplicate", "warning",
                    f"{pg.rel}:{line.lineno} {line.ident} repeats {first.ident} at {first_rel}:{first.lineno} — "
                    "a rule has one owner; keep it in product-rules.md if every feature obeys it, "
                    "otherwise on the one feature that owns it", pg.rel))
            else:
                seen[key] = (pg.rel, line)
    return findings


# ── --stale ───────────────────────────────────────────────────────────────────

def _git(root: Path, *args: str) -> Tuple[int, str]:
    import subprocess
    try:
        proc = subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                              text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return 127, ""
    return proc.returncode, proc.stdout.strip()


def check_stale(pages: List[Page], roots: List[Path]) -> Tuple[List[Finding], Dict[str, Any]]:
    """A line is stale when its `verified` commit is older than the last commit touching its
    `source` file — or when that commit no longer exists on the branch (squash merges rewrite
    hashes). Needs the target repo, since the lake itself has no history of the code."""
    findings: List[Finding] = []
    stale = checked = unknown = 0
    if not roots:
        return [Finding("stale", "warning",
                        "--stale needs the target repo: pass --root PATH, or set "
                        "project.target_root in config.yaml")], {"stale_lines": 0}
    last_touch: Dict[Tuple[str, str], str] = {}

    for page in pages:
        for line in page.lines:
            if line.retired or line.section == 12:
                continue
            verified, source = line.fields.get("verified", ""), line.fields.get("source", "")
            m = _VERIFIED.match(verified)
            if not m or not source or source.startswith("["):
                continue
            sha = m.group(1)
            path = re.split(r":\d", source, 1)[0].strip()
            checked += 1
            where = f"{page.rel}:{line.lineno} {line.ident}"
            hit = None
            for root in roots:
                key = (str(root), path)
                if key not in last_touch:
                    rc, out = _git(root, "log", "-1", "--format=%H", "--", path)
                    last_touch[key] = out if rc == 0 else ""
                if last_touch[key]:
                    hit = (root, last_touch[key])
                    break
            if hit is None:
                unknown += 1
                findings.append(Finding(
                    "stale", "info", f"{where} — {path} has no history in any target repo; cannot tell", page.rel))
                continue
            root, touched = hit
            if _git(root, "cat-file", "-e", f"{sha}^{{commit}}")[0] != 0:
                stale += 1
                findings.append(Finding(
                    "stale", "warning",
                    f"{where} — verified at {sha}, which is not in {root.name}'s history "
                    f"(a rewritten or squashed commit counts as stale)", page.rel))
                continue
            if _git(root, "merge-base", "--is-ancestor", touched, sha)[0] != 0:
                stale += 1
                findings.append(Finding(
                    "stale", "warning",
                    f"{where} — verified at {sha[:7]}, but {path} changed at {touched[:7]}", page.rel))
    return findings, {"stale_lines": stale, "stale_checked": checked, "stale_unknown": unknown}


# ── --deps ────────────────────────────────────────────────────────────────────

_DEPS_COLUMNS = ("feature", "ref", "release", "fsd", "depends on", "used by")
_NO_REFS = {"", "—", "–", "-", "none", "n/a"}


def _cells(raw: str) -> List[str]:
    parts = raw.strip().strip("|").split("|")
    return [re.sub(r"[`*]|\[([^\]]*)\]\([^)]*\)", lambda m: m.group(1) or "", c).strip() for c in parts]


def parse_dependency_table(text: str) -> Optional[List[Dict[str, Any]]]:
    """Rows of the "Feature dependencies" table in prd/index.md, or None when there is none.

    The table is found by its header (Feature | Ref | Release | FSD | Depends on | Used by),
    wherever it sits, so a heading rename does not hide it."""
    lines = text.splitlines()
    for i, raw in enumerate(lines):
        if not raw.lstrip().startswith("|"):
            continue
        head = [c.lower() for c in _cells(raw)]
        if tuple(head[:6]) != _DEPS_COLUMNS:
            continue
        rows: List[Dict[str, Any]] = []
        for j in range(i + 1, len(lines)):
            row = lines[j]
            if not row.lstrip().startswith("|"):
                break
            cells = _cells(row)
            if all(re.fullmatch(r":?-{2,}:?", c) or not c for c in cells):
                continue
            cells += [""] * (6 - len(cells))
            rows.append({
                "feature": cells[0], "ref": cells[1], "release": cells[2],
                "fsd": cells[3].lower(),
                "depends_on": _split_refs(cells[4]), "used_by": _split_refs(cells[5]),
                "lineno": j + 1,
            })
        return rows
    return None


def _split_refs(cell: str) -> List[str]:
    if cell.strip().lower() in _NO_REFS:
        return []
    return [t for t in re.split(r"[,;\s]+", cell.strip()) if t and t.lower() not in _NO_REFS]


def check_deps(lake: Path) -> Tuple[List[Finding], Dict[str, Any]]:
    """Unknown F-nn, cycles, and a feature with an FSD that depends on a feature with no FSD.
    Releases play no part: the table may have no release column values at all."""
    path = lake / "prd" / "index.md"
    try:
        rows = parse_dependency_table(path.read_text(encoding="utf-8"))
    except OSError:
        rows = None
    if rows is None:
        return [], {"deps_table": False}       # brownfield: nothing to check
    rel = "prd/index.md"
    findings: List[Finding] = []
    by_ref = {r["ref"]: r for r in rows if r["ref"]}
    for r in rows:
        where = f"{rel}:{r['lineno']} {r['ref'] or r['feature']}"
        if r["fsd"] not in ("has-fsd", "no-fsd"):
            findings.append(Finding(
                "deps-table", "warning", f"{where} — FSD is '{r['fsd']}', expected has-fsd or no-fsd", rel))
        for column, refs in (("Depends on", r["depends_on"]), ("Used by", r["used_by"])):
            for ref in refs:
                if ref not in by_ref:
                    findings.append(Finding(
                        "deps-unknown", "warning",
                        f"{where} — {column} names {ref}, which is not a row of the table", rel))

    # cycles over "Depends on" (self-reference counts), each reported once
    graph = {ref: [d for d in r["depends_on"] if d in by_ref] for ref, r in by_ref.items()}
    seen_cycles: set = set()
    state: Dict[str, int] = {}

    def walk(node: str, stack: List[str]) -> None:
        state[node] = 1
        stack.append(node)
        for nxt in graph.get(node, []):
            if state.get(nxt) == 1:
                cycle = stack[stack.index(nxt):]
                low = cycle.index(min(cycle))
                key = tuple(cycle[low:] + cycle[:low])
                if key not in seen_cycles:
                    seen_cycles.add(key)
                    findings.append(Finding(
                        "deps-cycle", "warning",
                        f"{rel} — dependency cycle: {' -> '.join(key + (key[0],))}", rel))
            elif state.get(nxt) is None:
                walk(nxt, stack)
        stack.pop()
        state[node] = 2

    for ref in graph:
        if state.get(ref) is None:
            walk(ref, [])

    for ref, r in by_ref.items():
        if r["fsd"] != "has-fsd":
            continue
        for dep in r["depends_on"]:
            target = by_ref.get(dep)
            if target is not None and target["fsd"] == "no-fsd":
                findings.append(Finding(
                    "deps-no-fsd", "warning",
                    f"{rel}:{r['lineno']} {ref} depends on {dep}, which has no FSD", rel))
    return findings, {"deps_table": True, "deps_features": len(rows),
                      "deps_edges": sum(len(v) for v in graph.values())}


# ── --coverage and --signoff ──────────────────────────────────────────────────

def _feature_lines(page: Page) -> Iterable[PageLine]:
    for line in page.lines:
        if not line.retired and line.section != 12:
            yield line


def check_coverage(pages: List[Page]) -> Tuple[List[Finding], Dict[str, Any]]:
    """Per feature: how many lines are planned, built, carry `was:`, carry `origin:`.
    Statistics, not failures. A promoted feature (index plus parts) is one row."""
    rows: Dict[str, Dict[str, int]] = {}
    for page in pages:
        if page.fm.get("type") != "Feature":
            continue
        row = rows.setdefault(page.slug, {"total": 0, "planned": 0, "built": 0, "was": 0, "origin": 0,
                                          "plan": 0})
        row["plan"] += bool(page.fm.get("plan"))
        for line in _feature_lines(page):
            row["total"] += 1
            row["planned"] += line.planned
            row["built"] += line.built
            row["was"] += "was" in line.fields
            row["origin"] += "origin" in line.fields
            row["plan"] += "plan" in line.fields
    findings = [Finding(
        "coverage", "info",
        f"{slug}: {r['total']} lines — {r['planned']} planned, {r['built']} built, "
        f"{r['was']} with was:, {r['origin']} with origin:, {r['plan']} with plan:")
        for slug, r in sorted(rows.items())]
    return findings, {"coverage": rows}


# ── Derived page status ───────────────────────────────────────────────────────
# A feature page's `status` follows from its lines. page_status.py writes it;
# check_lake reports a page whose stored status disagrees.
PAGE_STATUSES = ("proposed", "in-progress", "built", "verified")


def derive_page_status(counts: Dict[str, int]) -> str:
    """proposed: nothing built · in-progress: planned and built lines · built: no planned
    line left, some built lines checked only by snap-build · verified: every built line
    checked by SnapCT itself (Initial build or refresh)."""
    if counts["built"] == 0:
        return "proposed"
    if counts["planned"]:
        return "in-progress"
    return "built" if counts["built_by_snap_build"] else "verified"


def feature_status_rows(pages: List[Page], only: Optional[str] = None) -> Dict[str, Dict[str, Any]]:
    """slug -> {files, stored, counts, derived, stale}. A promoted feature is one row."""
    rows: Dict[str, Dict[str, Any]] = {}
    for page in pages:
        if page.fm.get("type") != "Feature" or not page.rel.startswith("features/"):
            continue
        if only and page.slug != only:
            continue
        row = rows.setdefault(page.slug, {
            "files": [], "stored": [],
            "counts": {"total": 0, "planned": 0, "built": 0, "built_by_snap_build": 0}})
        row["files"].append(page.rel)
        row["stored"].append(str(page.fm.get("status", "")).strip())
        for line in page.lines:
            if line.retired or line.section in (None, 12):
                continue
            c = row["counts"]
            c["total"] += 1
            if line.planned:
                c["planned"] += 1
            elif line.built:
                c["built"] += 1
                m = _VERIFIED.match(line.fields.get("verified", ""))
                if m and m.group(2).strip().startswith("snap-build"):
                    c["built_by_snap_build"] += 1
                if line.fields.get("plan"):
                    c["planned"] += 1       # code exists, but a person chose the plan: not done yet
        if page.fm.get("plan"):
            row["counts"]["planned"] += 1   # `plan: remove` on the page: not done until its lines are retired
    for row in rows.values():
        row["derived"] = derive_page_status(row["counts"])
        row["stale"] = [f for f, s in zip(row["files"], row["stored"]) if s != row["derived"]]
    return rows


def _lake_contract(lake: Path) -> Tuple[int, ...]:
    """The contract in lake.yaml as a tuple; (0,) when there is none."""
    try:
        text = (lake / "lake.yaml").read_text(encoding="utf-8")
    except OSError:
        return (0,)
    m = re.search(r'^contract:\s*"?([0-9.]+)"?', text, re.M)
    if not m:
        return (0,)
    return tuple(int(x) for x in m.group(1).split(".") if x.isdigit())


def check_page_status(pages: List[Page]) -> List[Finding]:
    """A stored status that is not one of PAGE_STATUSES, or that disagrees with the lines."""
    findings: List[Finding] = []
    for slug, row in sorted(feature_status_rows(pages).items()):
        for rel, stored in zip(row["files"], row["stored"]):
            if stored not in PAGE_STATUSES:
                findings.append(Finding(
                    "page-status", "warning",
                    f"{slug}: status '{stored}' is not one of {', '.join(PAGE_STATUSES)}; "
                    f"run page_status.py apply", rel))
            elif stored != row["derived"]:
                findings.append(Finding(
                    "page-status", "warning",
                    f"{slug}: status is '{stored}' but its lines say '{row['derived']}'; "
                    f"run page_status.py apply", rel))
    return findings


def check_signoff(pages: List[Page], lake: Optional[Path] = None) -> Tuple[List[Finding], Dict[str, Any]]:
    """What waits for a person: lines `snap-build` created or changed, and pages it created."""
    items: List[Dict[str, Any]] = []
    for page in pages:
        if page.fm.get("type") != "Feature":
            continue
        if str(page.fm.get("origin", "")).strip().startswith("snap-build"):
            items.append({"kind": "page", "feature": page.slug, "page": page.rel})
        if page.fm.get("plan"):
            items.append({"kind": "page-plan", "feature": page.slug, "page": page.rel,
                          "plan": str(page.fm["plan"])})
        for line in _feature_lines(page):
            origin, was = line.fields.get("origin", ""), line.fields.get("was", "")
            if origin.startswith("snap-build"):
                items.append({"kind": "origin", "feature": page.slug, "page": page.rel,
                              "id": line.ident, "line": line.lineno, "origin": origin})
            if was:
                items.append({"kind": "was", "feature": page.slug, "page": page.rel,
                              "id": line.ident, "line": line.lineno, "was": was})
            if line.fields.get("plan"):
                items.append({"kind": "plan", "feature": page.slug, "page": page.rel,
                              "id": line.ident, "line": line.lineno, "plan": line.fields["plan"]})
    if lake is not None:        # a persona or other page that is not a feature page can carry `plan:` too
        for path in sorted((lake / "prd").rglob("*.md")) if (lake / "prd").is_dir() else []:
            fm = read_frontmatter(path)
            if fm.get("plan") and str(fm.get("type", "")).strip() not in V2_TYPES:
                rel = path.relative_to(lake).as_posix()
                items.append({"kind": "page-plan", "feature": Path(rel).stem, "page": rel,
                              "plan": str(fm["plan"])})
    findings = []
    for it in items:
        if it["kind"] == "page":
            msg = f"{it['page']} — page created by snap-build (frontmatter origin)"
        elif it["kind"] == "page-plan":
            msg = f"{it['page']} — the plan wants: {it['plan']}"
        elif it["kind"] == "plan":
            msg = f"{it['page']}:{it['line']} {it['id']} — the plan wants: {it['plan']}"
        elif it["kind"] == "origin":
            msg = f"{it['page']}:{it['line']} {it['id']} — created by {it['origin']}"
        else:
            msg = f"{it['page']}:{it['line']} {it['id']} — changed from: {it['was']}"
        findings.append(Finding("signoff", "info", f"[{it['feature']}] {msg}", it["page"]))
    return findings, {"signoff": items, "signoff_count": len(items)}


# ── --budgets ─────────────────────────────────────────────────────────────────

DEFAULT_BUDGETS = {"rules": 1500, "feature": 10000, "overview": 10000}
DEFAULT_OVERVIEW = ["prd/index.md", "prd/personas/", "prd/product-journeys/",
                    "prd/product-rules.md", "prd/nfr.md"]
CHARS_PER_TOKEN = 4


def tokens(text: str) -> int:
    """An estimate: four characters to a token. Close enough to say 'this page is too big'."""
    return -(-len(text) // CHARS_PER_TOKEN)


def read_profiles(lake: Path) -> Dict[str, Dict[str, Any]]:
    """{profile: {budget: int, files: [..]}} from lake.yaml, over the A5 defaults."""
    out: Dict[str, Dict[str, Any]] = {k: {"budget": v} for k, v in DEFAULT_BUDGETS.items()}
    out["overview"]["files"] = list(DEFAULT_OVERVIEW)
    try:
        text = (lake / "lake.yaml").read_text(encoding="utf-8")
    except OSError:
        return out
    for m in re.finditer(r"^\s+(\w+):\s*\{(.*)\}\s*$", text, re.M):
        name, body = m.group(1), m.group(2)
        entry = out.setdefault(name, {})
        b = re.search(r"budget:\s*(\d+)", body)
        if b:
            entry["budget"] = int(b.group(1))
        f = re.search(r"files:\s*\[(.*?)\]", body)
        if f and name == "overview":
            entry["files"] = [x.strip() for x in f.group(1).split(",") if x.strip()]
    return out


def _expand(lake: Path, spec: str) -> List[Path]:
    target = lake / spec
    if spec.endswith("/") or target.is_dir():
        return sorted(p for p in target.rglob("*.md")) if target.is_dir() else []
    return [target] if target.is_file() else []


def check_budgets(lake: Path, pages: List[Page]) -> Tuple[List[Finding], Dict[str, Any]]:
    findings: List[Finding] = []
    profiles = read_profiles(lake)
    stats: Dict[str, Any] = {}

    # overview — the files the profile lists, together
    ov = profiles.get("overview", {})
    files: List[Path] = []
    for spec in ov.get("files", []):
        files.extend(_expand(lake, spec))
    sizes = []
    for f in files:
        try:
            sizes.append((tokens(f.read_text(encoding="utf-8")), f))
        except OSError:
            pass
    total = sum(n for n, _ in sizes)
    stats["overview_tokens"] = total
    budget = ov.get("budget")
    if budget and total > budget and sizes:
        n, biggest = max(sizes)
        findings.append(Finding(
            "budget", "critical",
            f"overview profile is ~{total:,} tokens, over its {budget:,} budget — "
            f"split or trim {biggest.relative_to(lake).as_posix()} (~{n:,}, the largest)",
            biggest.relative_to(lake).as_posix()))

    # feature=<slug> — the page, the product rules it names, agents-candidates.md
    fb = profiles.get("feature", {}).get("budget")
    extra = 0
    cand = lake / "agents-candidates.md"
    if cand.is_file():
        extra = tokens(cand.read_text(encoding="utf-8"))
    rules_page = next((p for p in pages if p.fm.get("type") == "Product Rules"), None)
    rule_text: Dict[str, str] = {}
    if rules_page is not None:
        try:
            for raw in (lake / rules_page.rel).read_text(encoding="utf-8").splitlines():
                m = _LINE.match(raw)
                if m:
                    rule_text[f"{m.group(1)}-{m.group(2)}"] = raw
        except OSError:
            pass
    worst = 0
    for page in pages:
        if page.fm.get("type") != "Feature":
            continue
        rel = Path(page.rel)
        if len(rel.parts) > 2 and rel.name != "index.md":
            continue                  # a part of a promoted feature, loaded with its index
        text = (lake / page.rel).read_text(encoding="utf-8")
        referenced = {i for i in _ID_ANY.findall(text) if i in rule_text}
        used = tokens(text) + extra + sum(tokens(rule_text[i]) for i in referenced)
        worst = max(worst, used)
        if fb and used > fb:
            findings.append(Finding(
                "budget", "critical",
                f"feature profile for {page.slug} is ~{used:,} tokens, over its {fb:,} budget — "
                f"split {page.rel} into features/{page.slug}/index.md plus parts", page.rel))
    stats["feature_profile_max_tokens"] = worst
    return findings, stats



def check_lake(lake: Path, state_path: Optional[Path] = None,
               config_path: Optional[Path] = None, stale: bool = False,
               roots: Optional[List[Path]] = None,
               budgets: bool = False, deps: bool = False, coverage: bool = False,
               signoff: bool = False) -> Tuple[List[Finding], Dict[str, Any]]:
    findings: List[Finding] = []
    stats: Dict[str, Any] = {}

    index_path = lake / ".cache" / "lake-index.yaml"
    index: Dict[str, Any] = {}
    if index_path.exists():
        index = parse_simple_yaml(index_path.read_text(encoding="utf-8"))
    else:
        findings.append(Finding(
            "index-missing", "warning",
            f"{index_path.relative_to(lake.parent)} not found — "
            "index-based checks skipped; step-04 falls back to a full document scan",
        ))

    entries = index_entries(index)
    stats["indexed_entries"] = len(entries)

    # An index file that exists but yields nothing means the parser did not
    # understand it — not that the lake is empty. Saying "0 entries" and
    # continuing let every index-based check below skip silently.
    if index_path.exists() and not entries:
        # Path.is_relative_to is 3.9+; the tools promise 3.8+.
        try:
            index_rel = index_path.relative_to(lake).as_posix()
        except ValueError:
            index_rel = None
        findings.append(Finding(
            "index-unreadable", "critical",
            f"{index_path.name} exists but parsed to zero entries — every index-based "
            f"check below was skipped. The file is present and non-empty, so this is a "
            f"parse failure, not an empty lake",
            index_rel,
        ))

    on_disk = concept_files_on_disk(lake)
    stats["concept_files"] = len(on_disk)
    # .as_posix(), not str(): COMPANION_DOCS and every indexed `rel` below are
    # forward-slash literals, and str() renders backslash on Windows — a
    # mismatch here false-positives every companion doc as a disk-orphan.
    disk_rel = {p.relative_to(lake).as_posix() for p in on_disk}

    # 1. Every indexed file exists, and its frontmatter type matches its category.
    indexed_rel = set()
    for category, label, rel in entries:
        if not rel:
            continue
        indexed_rel.add(rel)
        target = lake / rel
        if not target.exists():
            findings.append(Finding(
                "index-missing", "critical",
                f"lake index lists {category} '{label}' at {rel}, which does not exist on disk",
                rel,
            ))
            continue
        fm = read_frontmatter(target)
        declared = fm.get("type")
        if not declared:
            findings.append(Finding(
                "index-orphan", "critical",
                f"{rel} has no frontmatter `type` (indexed as {category})", rel,
            ))
        else:
            expected = CATEGORY_TYPES.get(category)
            if expected and str(declared).strip() not in expected:
                findings.append(Finding(
                    "index-orphan", "critical",
                    f"{rel} declares type '{declared}' but is indexed as {category} "
                    f"(expected {' or '.join(repr(t) for t in sorted(expected))})", rel,
                ))

    # 2. Every concept file on disk is indexed.
    if entries:
        for rel in sorted(disk_rel - indexed_rel):
            if rel in COMPANION_DOCS or Path(rel).name == "index.md":
                continue
            findings.append(Finding(
                "disk-orphan", "critical",
                f"{rel} exists on disk but has no lake-index entry — undiscoverable content",
                rel,
            ))

    # 3. Marker scans and commit drift.
    index_commit = index.get("source_commit")
    todo_count = assumed_count = 0
    commits: Dict[str, int] = {}
    for path in on_disk:
        rel = path.relative_to(lake).as_posix()
        try:
            body = path.read_text(encoding="utf-8")
        except OSError as exc:
            findings.append(Finding("unreadable", "critical", f"{rel}: {exc}", rel))
            continue
        body = strip_marker_legend(body)
        n = count_marker(body, "TODO")
        if n:
            todo_count += n
            top = rel.split("/", 1)[0]
            findings.append(Finding(
                "todo", "critical" if top in ("prd", "architecture") else "warning",
                f"{rel} still has {n} [TODO] marker(s)", rel,
            ))
        n = count_marker(body, "ASSUMED")
        if n:
            assumed_count += n
            findings.append(Finding(
                "assumed", "warning",
                f"{rel} has {n} [ASSUMED] marker(s) — confirm each is resolved in "
                "prd/assumptions-log.md", rel,
            ))
        for defect in mermaid_defects(body):
            findings.append(Finding(
                "mermaid", "warning",
                f"{rel}: {defect}", rel,
            ))
        for defect in frontmatter_defects(path):
            findings.append(Finding(
                "frontmatter", "critical",
                f"{rel}: {defect}", rel,
            ))
        fm = read_frontmatter(path)
        snapct_block = fm.get("snapct")
        commit = snapct_block.get("source_commit") if isinstance(snapct_block, dict) else None
        if commit:
            commits.setdefault(str(commit), []).append(rel)

    stats["todo_markers"] = todo_count
    stats["assumed_markers"] = assumed_count
    stats["distinct_source_commits"] = len(commits)

    # A lake with a completed refresh (step-09) legitimately carries more than one
    # source_commit: every document the diff didn't reach correctly keeps its older
    # stamp, and that is the feature working, not decay. A per-document "commit-drift"
    # warning for each one is exactly the wrong shape here -- one refresh on a
    # 50-document lake produced 44 of them, none of which needed a human to look
    # individually. Roll the distribution into a single finding instead: still visible,
    # no longer noise. Severity is "info" even though index_commit is the newest commit,
    # because "older than newest" is the expected post-refresh state, not a defect --
    # this script has no git access to tell an ancestor commit from a genuinely
    # unreachable one, so it is not in a position to call the difference suspicious.
    # Gate on any commit differing from index_commit, not on len(commits) > 1: a
    # lake where every document shares ONE commit that differs from index_commit
    # (the index was bumped, nothing was actually regenerated) is exactly the
    # drift this check exists to catch, and len(commits) is 1 in that case too.
    off_index = {c: paths for c, paths in commits.items() if c != str(index_commit)}
    if index_commit and off_index:
        by_age = sorted(off_index.items(), key=lambda kv: -len(kv[1]))
        parts = ", ".join(f"{c}: {len(paths)}" for c, paths in by_age)
        findings.append(Finding(
            "commit-drift", "info",
            f"{len(off_index)} source commit(s) differ from index_commit "
            f"({index_commit}): {parts} -- expected after a partial refresh; "
            f"a lake where NO document matches index_commit is worth a second look",
        ))

    # 3b. Contract v2: feature pages carry their rules as lines with fields.
    pages = v2_pages(lake)
    v2_findings, v2_stats, page_ids = check_v2_pages(pages)
    findings.extend(v2_findings)
    stats.update(v2_stats)
    own_findings, own_stats = check_ownership(lake, pages)
    findings.extend(own_findings)
    stats.update(own_stats)
    findings.extend(check_duplicate_rules(pages))
    if _lake_contract(lake) >= (2, 1):        # a 2.0.0 lake keeps its 2.0.0 meaning of status
        findings.extend(check_page_status(pages))
    if stale:
        stale_findings, stale_stats = check_stale(pages, roots or [])
        findings.extend(stale_findings)
        stats.update(stale_stats)
    if budgets:
        budget_findings, budget_stats = check_budgets(lake, pages)
        findings.extend(budget_findings)
        stats.update(budget_stats)
    if deps:
        deps_findings, deps_stats = check_deps(lake)
        findings.extend(deps_findings)
        stats.update(deps_stats)
    if coverage:
        cov_findings, cov_stats = check_coverage(pages)
        findings.extend(cov_findings)
        stats.update(cov_stats)
    if signoff:
        so_findings, so_stats = check_signoff(pages, lake)
        findings.extend(so_findings)
        stats.update(so_stats)

    # 4. Orphan ids: referenced in prose but never declared in the index or on a page.
    declared_ids = {label for category, label, _ in entries if ID_PATTERN.fullmatch(label)}
    declared_ids |= page_ids
    referenced: Dict[str, str] = {}
    for path in on_disk:
        try:
            body = path.read_text(encoding="utf-8")
        except OSError:
            continue
        for match in ID_PATTERN.findall(body):
            referenced.setdefault(match, path.relative_to(lake).as_posix())
    if declared_ids:
        for ident in sorted(set(referenced) - declared_ids):
            findings.append(Finding(
                "orphan-ids", "warning",
                f"{ident} is referenced in {referenced[ident]} but declared nowhere in the lake index",
                referenced[ident],
            ))
    stats["declared_ids"] = len(declared_ids)
    stats["referenced_ids"] = len(referenced)

    # 5. Phase 3 coverage against what step-03 recorded (CC-B06's mechanical half).
    coverage = check_module_coverage(lake, state_path)
    findings.extend(coverage)
    stats["modules_skipped"] = sum(1 for f in coverage if f.check == "module-skipped")
    stats["modules_missing"] = sum(1 for f in coverage if f.check == "module-missing")

    # 6. The operator's name, which belongs in config.yaml and in conversation only.
    leaks = check_operator_name(lake, config_path)
    findings.extend(leaks)
    stats["operator_name_leaks"] = len(leaks)

    return findings, stats


# ── Reporting ─────────────────────────────────────────────────────────────────

SEVERITY_ORDER = {"critical": 0, "warning": 1, "info": 2}


def render(findings: List[Finding], stats: Dict[str, Any], quiet: bool) -> None:
    criticals = [f for f in findings if f.severity == "critical"]
    warnings = [f for f in findings if f.severity == "warning"]

    if not quiet:
        print("check_lake: mechanical lake consistency")
        print(f"  concept files on disk : {stats.get('concept_files', 0)}")
        print(f"  lake-index entries    : {stats.get('indexed_entries', 0)}")
        print(f"  declared / referenced IDs: {stats.get('declared_ids', 0)} / {stats.get('referenced_ids', 0)}")
        print(f"  [TODO] / [ASSUMED]    : {stats.get('todo_markers', 0)} / {stats.get('assumed_markers', 0)}")
        print(f"  distinct source commits: {stats.get('distinct_source_commits', 0)}")
        if stats.get("entry_points"):
            print(f"  entry points owned once: {stats.get('entry_points_owned_once', 0)} of {stats['entry_points']}")
        if stats.get("v2_pages"):
            print(f"  feature pages / rule lines / FRs: {stats['v2_pages']} / "
                  f"{stats.get('rule_lines', 0)} / {stats.get('frs', 0)}")
        if "stale_lines" in stats:
            print(f"  stale lines           : {stats['stale_lines']}"
                  f" of {stats.get('stale_checked', 0)} checked")
        if "deps_table" in stats:
            print(f"  dependency table      : "
                  + (f"{stats['deps_features']} features, {stats['deps_edges']} dependencies"
                     if stats["deps_table"] else "none (brownfield)"))
        if "signoff_count" in stats:
            print(f"  waiting for sign-off  : {stats['signoff_count']}")
        print()

        if findings:
            by_check: Dict[str, List[Finding]] = {}
            for f in sorted(findings, key=lambda f: (SEVERITY_ORDER[f.severity], f.check)):
                by_check.setdefault(f.check, []).append(f)
            for check, group in by_check.items():
                print(f"  {check} ({len(group)}):")
                shown = group if check in ("signoff", "coverage") else group[:20]   # lists, not noise
                for f in shown:
                    print(f"    [{f.severity}] {f.message}")
                if len(group) > len(shown):
                    print(f"    … {len(group) - len(shown)} more")
            print()

    print(f"check_lake: {len(criticals)} critical, {len(warnings)} warning")


def _run_self_test() -> int:
    """Delegate to selftest.py — the assertions that ship beside this script.

    Loaded lazily and by path rather than imported at module scope: every script
    in snapct/tools/ runs standalone, so a copy taken without selftest.py must
    still work. It just cannot self-test, and says so.
    """
    import importlib.util

    path = Path(__file__).resolve().parent / "selftest.py"
    if not path.is_file():
        print(f"check_lake: --self-test needs selftest.py and fixtures/, which "
              f"`snapct init` deliberately does not scaffold (the fixtures are "
              f"whole fake projects and would poison a scan of this repo). Run "
              f"it from the installed package instead:\n"
              f"  python node_modules/@snap/snapct/snapct/tools/selftest.py "
              f"--tool check_lake", file=sys.stderr)
        return 2
    spec = importlib.util.spec_from_file_location("_snapct_selftest", path)
    if spec is None or spec.loader is None:
        print(f"check_lake: could not load {path}", file=sys.stderr)
        return 2
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.main(["--tool", "check_lake", "--verbose"])


def _lake_default(*parts: str) -> str:
    """Default lake location, from preferences.output_root in config.yaml."""
    import os as _os
    import sys as _sys
    _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
    from lake_paths import lake_root
    return str(lake_root().joinpath(*parts))


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Mechanical context-lake consistency checks (the scriptable half of step-04)."
    )
    parser.add_argument("--output-dir", default=None,
                        help="lake root (default: preferences.output_root in config.yaml)")
    parser.add_argument("--json", action="store_true",
                        help="emit findings as JSON instead of the text report")
    parser.add_argument("--state", default=DEFAULT_STATE_PATH,
                        help="state.yaml to read Phase 3's intended module coverage "
                             f"from (default: {DEFAULT_STATE_PATH}); the coverage "
                             "check is skipped when it is absent")
    parser.add_argument("--config", default=DEFAULT_CONFIG_PATH,
                        help="config.yaml to read preferences.operator_name from "
                             f"(default: {DEFAULT_CONFIG_PATH}); the name check is "
                             "skipped when it is absent or the name is unset")
    parser.add_argument("--stale", action="store_true",
                        help="also list lines whose `verified` commit is older than the last "
                             "commit touching their `source` file")
    parser.add_argument("--root", action="append", default=[], metavar="PATH",
                        help="target repo for --stale (repeatable; default: "
                             "project.target_root from config.yaml)")
    parser.add_argument("--budgets", action="store_true",
                        help="also fail when a load profile in lake.yaml is over its token budget")
    parser.add_argument("--deps", action="store_true",
                        help="also check the Feature dependencies table in prd/index.md "
                             "(unknown F-nn, cycles, a feature with an FSD depending on one without)")
    parser.add_argument("--coverage", action="store_true",
                        help="also report lines total / planned / built / with was: / with "
                             "origin: per feature page (statistics, never a failure)")
    parser.add_argument("--signoff", action="store_true",
                        help="also list lines with origin: snap-build, lines with was:, and "
                             "pages created by snap-build")
    parser.add_argument("--quiet", action="store_true",
                        help="print only the summary line")
    parser.add_argument("--self-test", action="store_true",
                        help="run this script's own assertions against "
                             "snapct/tools/fixtures/ and exit")
    args = parser.parse_args(argv)

    if args.self_test:
        return _run_self_test()

    lake = Path(args.output_dir or _lake_default())
    if not lake.is_dir():
        print(f"check_lake: {lake} does not exist — nothing to check", file=sys.stderr)
        return 2

    state_path = Path(args.state) if args.state else None
    config_path = Path(args.config) if args.config else None
    roots = [Path(r) for r in args.root]
    if args.stale and not roots:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from lake_yaml import config_target_roots
        roots = config_target_roots(config_path if config_path and config_path.is_file() else None)
    findings, stats = check_lake(lake, state_path, config_path, stale=args.stale,
                                 roots=roots, budgets=args.budgets,
                                 deps=args.deps, coverage=args.coverage, signoff=args.signoff)

    if args.json:
        print(json.dumps({
            "output_dir": str(lake),
            "stats": stats,
            "findings": [f.to_dict() for f in findings],
            "critical": sum(1 for f in findings if f.severity == "critical"),
            "warning": sum(1 for f in findings if f.severity == "warning"),
        }, indent=2))
    else:
        render(findings, stats, args.quiet)

    return 1 if any(f.severity == "critical" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
