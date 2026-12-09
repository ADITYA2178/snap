#!/usr/bin/env python3
"""Read, write and diff the source register, `prd/sources.md` (spec A5, B2, B7).

The register records what intake read: each planning document with its hash, each section
with its hash, the ID -> PM ref map, the external links and the feature map status. Update
mode compares a fresh `planning_scan.py` result with it, so only the changed sub-features
are read again. This script only writes `prd/sources.md`.

    source_register.py read       --lake DIR [--json]
    source_register.py write      --lake DIR --scan SCAN.json [--input INTAKE.json]
    source_register.py diff DOC   --lake DIR (--root PLANNING_ROOT | --scan SCAN.json)
    source_register.py diff --all --lake DIR (--root PLANNING_ROOT | --scan SCAN.json)
    source_register.py bump       --lake DIR
    source_register.py ids-for REF [--children] --lake DIR
    source_register.py ref-for ID...            --lake DIR
    source_register.py covering-specs ID... --specs DIR
    source_register.py changes --lake DIR [--run RUN.json] [--specs DIR] [--dry-run]

`--lake DIR` is the context lake root; the register is DIR/prd/sources.md. `--register FILE`
names the file directly. `--scan -` reads the scan from stdin.

`write` takes the scan (planning_scan.py output) and one optional intake JSON file:

    {"documents": {"fsd-f01.md": {"doc_id": "DOC-3", "type": "fsd", "rank": 1}},
     "id_map": {"FR-1": "F-01.1", "BR-2": "F-01.2"},
     "feature_map": [{"ref": "F-01", "feature": "Room setup", "fsd": "has-fsd"}],
     "links": {"https://...": {"status": "not-ingested", "label": "..."}}}

- `documents` maps a path to its classification. `type` is brief | fsd-overview | fsd |
  supporting | note. `rank` is the precedence (1 is highest). A file with no entry gets a
  `doc_id` in scan order and type `supporting`.
- `id_map` is merged into the existing map. An ID is never dropped.
- `feature_map` replaces the old one when given; otherwise the old one is kept.
- Links come from the scan. `links` only overrides `label` or `status`.
- `plan_revision` is kept on write (1 for a new register). `bump` raises it. Use
  `--revision N` to set it on write.
- `first_ingested` is kept from the old row for the same path; `last_ingested` is the
  current revision.

`changes` writes `prd/intake-changes.md` (A9, S4). The list is built from this run's decisions
plus every line or page that carries `plan:`, so a `change-needed` or `removed-from-plan` entry
stays until the code matches the plan, even when its FSD section is not edited again. `--run`
gives this run's decisions:

    {"entries": [{"outcome": "matched", "line": "BR-40", "ref": "F-01.2", "old": "...", "new": "..."}]}

Outcomes: updated | change-needed | added | retired | removed-from-plan | not-in-plan | matched |
kept-as-built. A built line with `plan:` is `change-needed`, or `removed-from-plan` when its
`plan:` says `remove`. `plan:` in a page's frontmatter is read the same way (Line `—`).

JSON shapes
  read:      {"plan_revision": N, "documents": [{doc_id, path, type, version, date,
              file_hash, rank, first_ingested, last_ingested}], "sections": [{doc_id,
              ref, section_hash}], "id_map": {"FR-1": "F-01.1"}, "links": [{url, label,
              found_in, status}], "feature_map": [{ref, feature, fsd}]}
  diff:      {"plan_revision": N, "changed": bool, "documents": [{doc_id, path,
              status: unchanged|changed|added|removed, level: section|file,
              file_changed: bool, changed: [ref], added: [ref], removed: [ref]}]}
  ids-for:   {"ref": "F-01.4", "ids": ["FR-4", "BR-7"]}
  ref-for:   {"FR-4": "F-01.4", "FR-99": null}
  covering-specs: {"FR-4": ["spec-room-limits"], "BR-9": []}
  changes:   {"written": PATH, "plan_revision": N, "rows": N, "by_outcome": {"change-needed": N}}

Standard library only. Python 3.8+.
Exit codes: 0 ok · 1 register not found · 2 usage or write error.
"""

import argparse
import datetime
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

REGISTER_REL = "prd/sources.md"
DOC_TYPES = ("brief", "fsd-overview", "fsd", "supporting", "note")
DEFAULT_RANK = {"fsd": 1, "fsd-overview": 2, "brief": 3, "supporting": 4, "note": 5}
LINK_STATUS = "not-ingested"

DOC_COLS = ["doc_id", "path", "type", "version", "date", "file_hash", "rank",
            "first_ingested", "last_ingested"]
SECTION_COLS = ["doc_id", "ref", "section_hash"]
IDMAP_COLS = ["ID", "Ref"]
LINK_COLS = ["url", "label", "found_in", "status"]
FEATURE_COLS = ["Ref", "Feature", "FSD"]

CHANGES_REL = "prd/intake-changes.md"
CHANGE_COLS = ["Outcome", "Line", "Ref", "Old text", "New text", "Covering specs"]
OUTCOMES = ("updated", "change-needed", "added", "retired", "removed-from-plan", "not-in-plan",
            "matched", "kept-as-built")
_PLAN_TAIL = re.compile(r"\s*\(([^()]+?),\s*plan rev (\d+)\)\s*$")

# IDs a spec can cover: the lake prefixes (ids.py PREFIXES) and the PM sub-feature refs.
COVER_ID_RE = re.compile(
    r"(?<![A-Za-z0-9-])((?:FR|UJ|NFR|SM|BR|VAL|SC|ST|Q|D)-\d+|F-\d+(?:\.\d+)?)(?![\w]|\.\d)")


class RegisterError(Exception):
    pass


# ── Table helpers ────────────────────────────────────────────────────────────

def esc(value: Any) -> str:
    text = "" if value is None else str(value)
    return text.replace("|", "\\|").replace("\n", " ").strip()


def split_row(line: str) -> List[str]:
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    cells = re.split(r"(?<!\\)\|", line)
    return [c.replace("\\|", "|").strip() for c in cells]


def render_table(cols: List[str], rows: List[List[Any]]) -> str:
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for row in rows:
        out.append("| " + " | ".join(esc(c) for c in row) + " |")
    return "\n".join(out)


def parse_tables(text: str) -> Dict[str, List[Dict[str, str]]]:
    """Heading text (lower-case) -> rows as dicts, for each `## ` section's first table."""
    tables = {}             # type: Dict[str, List[Dict[str, str]]]
    heading = None          # type: Optional[str]
    header = None           # type: Optional[List[str]]
    for line in text.splitlines():
        if line.startswith("## "):
            heading, header = line[3:].strip().lower(), None
            tables.setdefault(heading, [])
            continue
        if heading is None or not line.lstrip().startswith("|"):
            if header is not None and not line.strip():
                header = None
            continue
        cells = split_row(line)
        if header is None:
            header = cells
            continue
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        tables[heading].append(dict(zip(header, cells + [""] * (len(header) - len(cells)))))
    return tables


# ── Register read / write ────────────────────────────────────────────────────

def register_path(args: argparse.Namespace) -> Path:
    if getattr(args, "register", None):
        return Path(args.register)
    if getattr(args, "lake", None):
        return Path(args.lake) / REGISTER_REL
    raise RegisterError("give --lake DIR or --register FILE")


def read_frontmatter(text: str) -> Dict[str, str]:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    out = {}                # type: Dict[str, str]
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                out[k.strip()] = v.strip().strip('"')
    return out


def parse_register(text: str) -> Dict[str, Any]:
    front = read_frontmatter(text)
    t = parse_tables(text)
    try:
        revision = int(front.get("plan_revision", "0"))
    except ValueError:
        revision = 0

    def num(v: str) -> Any:
        return int(v) if v.isdigit() else v

    return {
        "plan_revision": revision,
        "title": front.get("title", ""),
        "documents": [dict(r, rank=num(r.get("rank", "")),
                           first_ingested=num(r.get("first_ingested", "")),
                           last_ingested=num(r.get("last_ingested", "")))
                      for r in t.get("documents", [])],
        "sections": t.get("sections", []),
        "id_map": {r["ID"]: r["Ref"] for r in t.get("id map", []) if r.get("ID")},
        "links": t.get("external links", []),
        "feature_map": [{"ref": r.get("Ref", ""), "feature": r.get("Feature", ""),
                         "fsd": r.get("FSD", "")} for r in t.get("feature map status", [])],
    }


def load_register(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(str(path))
    return parse_register(path.read_text(encoding="utf-8"))


def id_sort_key(item: str) -> Any:
    m = re.match(r"([A-Z]+)-(\d+)$", item)
    return (m.group(1), int(m.group(2))) if m else (item, 0)


def ref_sort_key(ref: str) -> Any:
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", ref)]


def render_register(reg: Dict[str, Any]) -> str:
    docs = reg["documents"]
    rows = [[d.get(c, "") for c in DOC_COLS] for d in docs]
    srows = [[s["doc_id"], s["ref"], s["section_hash"]] for s in reg["sections"]]
    idrows = [[k, reg["id_map"][k]] for k in sorted(reg["id_map"], key=id_sort_key)]
    lrows = [[l.get("url", ""), l.get("label", ""), l.get("found_in", ""),
              l.get("status", LINK_STATUS)] for l in reg["links"]]
    frows = [[f["ref"], f.get("feature", ""), f.get("fsd", "")] for f in reg["feature_map"]]
    title = reg.get("title") or "Source Register"
    return "\n".join([
        "---",
        "type: Source Register",
        'title: "%s"' % title.replace('"', "'"),
        "plan_revision: %d" % reg["plan_revision"],
        'timestamp: "%s"' % reg.get("timestamp", datetime.date.today().isoformat()),
        "---",
        "",
        "# Source register",
        "",
        "## Documents",
        "",
        render_table(DOC_COLS, rows),
        "",
        "## Sections",
        "",
        render_table(SECTION_COLS, srows),
        "",
        "## ID map",
        "",
        render_table(IDMAP_COLS, idrows),
        "",
        "## External links",
        "",
        render_table(LINK_COLS, lrows),
        "",
        "## Feature map status",
        "",
        render_table(FEATURE_COLS, frows),
        "",
    ])


def write_register(path: Path, reg: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_register(reg), encoding="utf-8")


# ── Building a register from a scan ──────────────────────────────────────────

def load_json(spec: str) -> Any:
    try:
        raw = sys.stdin.read() if spec == "-" else Path(spec).read_text(encoding="utf-8")
        return json.loads(raw)
    except (OSError, ValueError) as exc:
        raise RegisterError("cannot read JSON from %s: %s" % (spec, exc))


def build_register(scan: Dict[str, Any], intake: Dict[str, Any],
                   old: Optional[Dict[str, Any]], revision: Optional[int]) -> Dict[str, Any]:
    old = old or {"plan_revision": 0, "documents": [], "sections": [], "id_map": {},
                  "links": [], "feature_map": []}
    rev = revision if revision is not None else (old["plan_revision"] or 1)
    classes = intake.get("documents", {})
    old_docs = {d["path"]: d for d in old["documents"]}
    used_ids = {d["doc_id"] for d in old["documents"]}
    counter = 0

    def next_doc_id() -> str:
        nonlocal counter
        while True:
            counter += 1
            cand = "DOC-%d" % counter
            if cand not in used_ids:
                used_ids.add(cand)
                return cand

    documents, sections, links = [], [], []     # type: List[Dict[str, Any]]
    link_overrides = intake.get("links", {})
    old_links = {l["url"]: l for l in old["links"]}
    seen = set()
    for doc in scan["documents"]:
        cls = classes.get(doc["path"], {})
        prior = old_docs.get(doc["path"], {})
        doc_id = cls.get("doc_id") or prior.get("doc_id") or next_doc_id()
        dtype = cls.get("type") or prior.get("type") or "supporting"
        if dtype not in DOC_TYPES:
            raise RegisterError("%s: type %r is not one of %s" %
                                (doc["path"], dtype, ", ".join(DOC_TYPES)))
        rank = cls.get("rank") or prior.get("rank") or DEFAULT_RANK[dtype]
        documents.append({
            "doc_id": doc_id, "path": doc["path"], "type": dtype,
            "version": doc.get("version") or "", "date": doc.get("date") or "",
            "file_hash": doc["file_hash"], "rank": rank,
            "first_ingested": prior.get("first_ingested") or rev,
            "last_ingested": rev})
        if isinstance(doc["sections"], list):
            for s in doc["sections"]:
                sections.append({"doc_id": doc_id, "ref": s["ref"],
                                 "section_hash": s["section_hash"]})
        for link in doc.get("links", []):
            if link["url"] in seen:
                continue
            seen.add(link["url"])
            over = link_overrides.get(link["url"], {})
            prev = old_links.get(link["url"], {})
            found = "%s#%s" % (doc_id, link["ref"]) if link.get("ref") else doc_id
            links.append({"url": link["url"],
                          "label": over.get("label") or prev.get("label") or link.get("label") or "",
                          "found_in": found,
                          "status": over.get("status") or prev.get("status") or LINK_STATUS})
    documents.sort(key=lambda d: ref_sort_key(d["doc_id"]))
    order = {d["doc_id"]: n for n, d in enumerate(documents)}
    sections.sort(key=lambda s: order[s["doc_id"]])     # stable: scan order inside a document
    id_map = dict(old["id_map"])
    id_map.update(intake.get("id_map", {}))
    return {"plan_revision": rev, "title": old.get("title", ""), "documents": documents,
            "sections": sections, "id_map": id_map, "links": links,
            "feature_map": intake.get("feature_map") or old["feature_map"]}


# ── Diff ─────────────────────────────────────────────────────────────────────

def diff_document(reg: Dict[str, Any], doc: Dict[str, Any], row: Dict[str, Any]) -> Dict[str, Any]:
    """Compare one scanned document with its register row."""
    old_sections = {s["ref"]: s["section_hash"] for s in reg["sections"]
                    if s["doc_id"] == row["doc_id"]}
    file_changed = doc["file_hash"] != row["file_hash"]
    result = {"doc_id": row["doc_id"], "path": row["path"], "file_changed": file_changed,
              "changed": [], "added": [], "removed": []}    # type: Dict[str, Any]
    if not isinstance(doc["sections"], list):
        result["level"] = "file"
        result["status"] = "changed" if file_changed else "unchanged"
        return result
    result["level"] = "section"
    new = {s["ref"]: s["section_hash"] for s in doc["sections"]}
    result["changed"] = sorted((r for r in new if r in old_sections and new[r] != old_sections[r]),
                               key=ref_sort_key)
    result["added"] = sorted((r for r in new if r not in old_sections), key=ref_sort_key)
    result["removed"] = sorted((r for r in old_sections if r not in new), key=ref_sort_key)
    moved = bool(result["changed"] or result["added"] or result["removed"])
    result["status"] = "changed" if moved else "unchanged"
    return result


def diff_register(reg: Dict[str, Any], scan: Dict[str, Any], doc_key: Optional[str]) -> Dict[str, Any]:
    scanned = {d["path"]: d for d in scan["documents"]}
    by_path = {r["path"]: r for r in reg["documents"]}
    out = []                # type: List[Dict[str, Any]]
    if doc_key is not None:
        row = next((r for r in reg["documents"] if doc_key in (r["doc_id"], r["path"])), None)
        if row is None:
            if doc_key in scanned:
                out.append({"doc_id": None, "path": doc_key, "status": "added",
                            "level": "file", "file_changed": True,
                            "changed": [], "added": [], "removed": []})
            else:
                raise RegisterError("no document %r in the register or the scan" % doc_key)
        elif row["path"] not in scanned:
            out.append({"doc_id": row["doc_id"], "path": row["path"], "status": "removed",
                        "level": "file", "file_changed": True,
                        "changed": [], "added": [], "removed": []})
        else:
            out.append(diff_document(reg, scanned[row["path"]], row))
    else:
        for row in reg["documents"]:
            if row["path"] in scanned:
                out.append(diff_document(reg, scanned[row["path"]], row))
            else:
                out.append({"doc_id": row["doc_id"], "path": row["path"], "status": "removed",
                            "level": "file", "file_changed": True,
                            "changed": [], "added": [], "removed": []})
        for path, doc in scanned.items():
            if path not in by_path:
                refs = ([s["ref"] for s in doc["sections"]]
                        if isinstance(doc["sections"], list) else [])
                out.append({"doc_id": None, "path": path, "status": "added",
                            "level": "section" if refs else "file", "file_changed": True,
                            "changed": [], "added": refs, "removed": []})
    return {"plan_revision": reg["plan_revision"],
            "changed": any(d["status"] != "unchanged" for d in out),
            "documents": out}


def get_scan(args: argparse.Namespace) -> Dict[str, Any]:
    if getattr(args, "scan", None):
        return load_json(args.scan)
    if getattr(args, "root", None):
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import planning_scan
        root = Path(args.root).expanduser()
        if not root.is_dir():
            raise RegisterError("planning folder not found: %s" % root)
        return planning_scan.scan(root.resolve())
    raise RegisterError("diff needs --root PLANNING_ROOT or --scan SCAN.json")


# ── Specs that cover IDs ─────────────────────────────────────────────────────

def covers_of(spec_file: Path) -> List[str]:
    """IDs on a `covers:` line of a SPEC.md: inline (`covers: FR-1, FR-2` or a YAML flow
    list) or as the list items that follow it."""
    ids = []                # type: List[str]
    try:
        lines = spec_file.read_text(encoding="utf-8").splitlines()
    except OSError:
        return ids
    collecting = False
    for line in lines:
        m = re.match(r"^\s*(?:[-*]\s+)?\**covers\**\s*:\s*(.*)$", line, re.I)
        if m:
            collecting = True
            ids.extend(COVER_ID_RE.findall(m.group(1)))
            continue
        if collecting:
            if re.match(r"^\s+\S", line) or re.match(r"^\s*[-*]\s+", line):
                ids.extend(COVER_ID_RE.findall(line))
            else:
                collecting = False
    return ids


def covering_specs(ids: List[str], specs_dir: Optional[Path]) -> Dict[str, List[str]]:
    result = {i: [] for i in ids}   # type: Dict[str, List[str]]
    if specs_dir is None or not specs_dir.is_dir():
        return result
    for spec_file in sorted(specs_dir.glob("spec-*/SPEC.md")):
        slug = spec_file.parent.name
        covered = set(covers_of(spec_file))
        for i in ids:
            if i in covered and slug not in result[i]:
                result[i].append(slug)
    return result


# ── The change list (A9, S4) ─────────────────────────────────────────────────

def _check_lake():
    import importlib.util
    spec = importlib.util.spec_from_file_location("_snapct_check_lake_sr",
                                                  Path(__file__).resolve().parent / "check_lake.py")
    module = importlib.util.module_from_spec(spec)          # type: ignore[arg-type]
    spec.loader.exec_module(module)                         # type: ignore[union-attr]
    return module


def split_plan(value: str) -> Dict[str, str]:
    """`plan:` value -> {"kind": change|rename|remove, "text": ..., "ref": ...}."""
    tail = _PLAN_TAIL.search(value)
    head = value[:tail.start()].strip() if tail else value.strip()
    ref = tail.group(1).replace("not in ", "").strip() if tail else ""
    if value.strip().startswith("remove"):
        return {"kind": "remove", "text": "remove", "ref": ref}
    return {"kind": "rename" if head.startswith("rename to ") else "change", "text": head, "ref": ref}


def plan_rows(lake: Path) -> List[Dict[str, str]]:
    """Every built line, feature page or other prd page that carries `plan:`."""
    cl = _check_lake()
    rows = []               # type: List[Dict[str, str]]

    def outcome(kind: str) -> str:
        return "removed-from-plan" if kind == "remove" else "change-needed"

    seen_pages = set()      # type: set
    for page in cl.v2_pages(lake):
        seen_pages.add(page.rel)
        if page.fm.get("plan"):
            p = split_plan(str(page.fm["plan"]))
            rows.append({"outcome": outcome(p["kind"]), "line": "—", "ref": p["ref"],
                         "old": "page %s" % page.slug, "new": p["text"]})
        for line in page.lines:
            if line.fields.get("plan") and not line.retired and line.section != 12 and line.built:
                p = split_plan(line.fields["plan"])
                rows.append({"outcome": outcome(p["kind"]), "line": line.ident, "ref": p["ref"],
                             "old": line.text, "new": "" if p["kind"] == "remove" else p["text"]})
    prd = lake / "prd"
    for path in sorted(prd.rglob("*.md")) if prd.is_dir() else []:     # personas and other pages
        rel = path.relative_to(lake).as_posix()
        fm = cl.read_frontmatter(path)
        if rel in seen_pages or not fm.get("plan"):
            continue
        p = split_plan(str(fm["plan"]))
        rows.append({"outcome": outcome(p["kind"]), "line": "—", "ref": p["ref"],
                     "old": "%s (%s)" % (fm.get("title", path.stem), rel), "new": p["text"]})
    return rows


def render_changes(title: str, revision: int, rows: List[Dict[str, str]]) -> str:
    body = [[r["outcome"], r["line"], r["ref"], r["old"], r["new"], r.get("specs", "")] for r in rows]
    return "\n".join([
        "---", "type: Intake Change List",
        'title: "%s"' % (title or "Intake Changes").replace('"', "'"),
        "plan_revision: %d" % revision,
        'timestamp: "%s"' % datetime.date.today().isoformat(),
        "---", "", "# Intake changes: revision %d" % revision, "",
        render_table(CHANGE_COLS, body), ""])


def build_changes(lake: Path, run: Dict[str, Any], specs_dir: Optional[Path]) -> Dict[str, Any]:
    reg_path = lake / REGISTER_REL
    reg = load_register(reg_path) if reg_path.is_file() else {"plan_revision": 0, "title": ""}
    rows = plan_rows(lake)
    have = {(r["outcome"], r["line"], r["old"]) for r in rows}
    for e in run.get("entries", []):
        if e.get("outcome") not in OUTCOMES:
            raise RegisterError("outcome %r is not one of %s" % (e.get("outcome"), ", ".join(OUTCOMES)))
        row = {"outcome": e["outcome"], "line": e.get("line", "—") or "—", "ref": e.get("ref", ""),
               "old": e.get("old", ""), "new": e.get("new", "")}
        if (row["outcome"], row["line"], row["old"]) not in have:
            rows.append(row)
    ids = sorted({r["line"] for r in rows if re.match(r"^[A-Z]+-\d+$", r["line"])}, key=id_sort_key)
    specs = covering_specs(ids, specs_dir)
    order = {o: n for n, o in enumerate(OUTCOMES)}
    for r in rows:
        r["specs"] = ", ".join(specs.get(r["line"], []))
    rows.sort(key=lambda r: (order[r["outcome"]], id_sort_key(r["line"]), r["old"]))
    title = re.sub(r"Source Register", "Intake Changes", reg.get("title", ""))
    return {"title": title, "plan_revision": reg["plan_revision"], "rows": rows}


# ── CLI ──────────────────────────────────────────────────────────────────────

def emit(data: Any) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))


def run(args: argparse.Namespace) -> int:
    cmd = args.command
    if cmd == "covering-specs":
        emit(covering_specs(args.ids, Path(args.specs).expanduser() if args.specs else None))
        return 0
    if cmd == "changes":
        lake = Path(args.lake).expanduser()
        built = build_changes(lake, load_json(args.run) if args.run else {},
                              Path(args.specs).expanduser() if args.specs else None)
        counts = {}     # type: Dict[str, int]
        for r in built["rows"]:
            counts[r["outcome"]] = counts.get(r["outcome"], 0) + 1
        out_path = lake / CHANGES_REL
        if not args.dry_run:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(render_changes(built["title"], built["plan_revision"], built["rows"]),
                                encoding="utf-8")
        emit({"written": None if args.dry_run else str(out_path), "plan_revision": built["plan_revision"],
              "rows": len(built["rows"]), "by_outcome": counts,
              **({"entries": built["rows"]} if args.dry_run else {})})
        return 0
    path = register_path(args)
    if cmd == "write":
        scan = load_json(args.scan)
        intake = load_json(args.input) if args.input else {}
        old = load_register(path) if path.is_file() else None
        reg = build_register(scan, intake, old, args.revision)
        write_register(path, reg)
        emit({"written": str(path), "plan_revision": reg["plan_revision"],
              "documents": len(reg["documents"]), "sections": len(reg["sections"]),
              "ids": len(reg["id_map"]), "links": len(reg["links"])})
        return 0
    try:
        reg = load_register(path)
    except FileNotFoundError:
        print("source_register: no register at %s" % path, file=sys.stderr)
        return 1
    if cmd == "read":
        emit(reg)
    elif cmd == "diff":
        if args.all == bool(args.doc):
            raise RegisterError("give a document (path or doc_id), or --all, not both")
        emit(diff_register(reg, get_scan(args), None if args.all else args.doc))
    elif cmd == "bump":
        reg["plan_revision"] += 1
        write_register(path, reg)
        emit({"plan_revision": reg["plan_revision"]})
    elif cmd == "ids-for":
        wanted = lambda r: (r == args.ref or (args.children and r.startswith(args.ref + ".")))
        emit({"ref": args.ref,
              "ids": sorted((i for i, r in reg["id_map"].items() if wanted(r)), key=id_sort_key)})
    elif cmd == "ref-for":
        emit({i: reg["id_map"].get(i) for i in args.ids})
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Read, write and diff prd/sources.md.")
    sub = p.add_subparsers(dest="command", required=True)

    def common(sp: argparse.ArgumentParser) -> None:
        sp.add_argument("--lake", help="context lake root (register is <lake>/prd/sources.md)")
        sp.add_argument("--register", help="path to the register file instead of --lake")

    sp = sub.add_parser("read", help="print the register as JSON")
    common(sp)
    sp = sub.add_parser("write", help="write the register from a scan and intake input")
    common(sp)
    sp.add_argument("--scan", required=True, help="planning_scan.py JSON (- for stdin)")
    sp.add_argument("--input", help="JSON with documents, id_map, feature_map, links")
    sp.add_argument("--revision", type=int, help="set plan_revision (default: keep, or 1)")
    sp = sub.add_parser("diff", help="changed, added and removed sections against the register")
    common(sp)
    sp.add_argument("doc", nargs="?", help="document path or doc_id")
    sp.add_argument("--all", action="store_true", help="every document, plus added and removed")
    sp.add_argument("--root", help="planning folder to scan now")
    sp.add_argument("--scan", help="a planning_scan.py JSON instead of --root")
    sp = sub.add_parser("bump", help="plan_revision +1")
    common(sp)
    sp = sub.add_parser("ids-for", help="IDs minted for a PM ref")
    common(sp)
    sp.add_argument("ref")
    sp.add_argument("--children", action="store_true", help="also refs under it (F-01 -> F-01.x)")
    sp = sub.add_parser("ref-for", help="the PM ref of each ID")
    common(sp)
    sp.add_argument("ids", nargs="+")
    sp = sub.add_parser("changes", help="write prd/intake-changes.md: this run's decisions plus every "
                                        "`plan:` line and page")
    sp.add_argument("--lake", required=True, help="context lake root")
    sp.add_argument("--run", help="JSON with this run's entries (- for stdin)")
    sp.add_argument("--specs", help="the specs folder ({output_folder}/specs); empty when absent")
    sp.add_argument("--dry-run", action="store_true", help="print the rows, write nothing")
    sp = sub.add_parser("covering-specs", help="specs whose `covers:` lists each ID")
    sp.add_argument("ids", nargs="+")
    sp.add_argument("--specs", help="the specs folder ({output_folder}/specs); empty when absent")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return run(args)
    except RegisterError as exc:
        print("source_register: %s" % exc, file=sys.stderr)
        return 2
    except OSError as exc:
        print("source_register: %s" % exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
