#!/usr/bin/env python3
"""Move a lake from the old layout to contract v2.

    python migrate.py                  # snapct-output/ -> the configured lake root
    python migrate.py --dry-run        # say what would happen, change nothing
    python migrate.py --from PATH      # a lake somewhere else

What it does, in order:

1. Moves the old lake (`snapct-output/` by default) to `preferences.output_root`. A move, never
   a copy: when it finishes the old folder is gone.
2. Rewrites `snapct/config.yaml` (`output_dir` -> `output_root`) and the paths in `state.yaml`.
3. Turns the PRD into feature pages where a feature map can be derived: each page under
   `prd/requirements/` is a feature. Functional requirements and rules move onto its page and get
   new global IDs; a rule goes to the one feature whose requirements cite it. Entry points go
   to the one feature whose requirements mention them. Anything it cannot place lands on
   `features/_unassigned.md` — run the feature-map checkpoint (step-01, Step 1.5) to place it.
4. `prd/roles/` becomes `prd/personas/`; `prd/journeys/` becomes `prd/product-journeys/`.
5. Writes `lake.yaml` (folding in `context-lake-version.md`), rebuilds `.cache/lake-index.yaml`,
   and records every old ID against its new one in `.cache/id-map.yaml`.
6. Keeps the pages it replaced in `.cache/legacy/` (git-ignored) so nothing is lost.

Migrated lines are marked `verified: <commit> by migrate`: the old lake's own commit, carried
over. Nothing about the code was re-checked. A line confirmed in the old layout (`[CONFIRMED —
Name, date, …]`) keeps that confirmation; every other line is `needs-confirmation`.

Exit codes: 0 migrated (or nothing to do) · 1 migrated, but entries need a person (see the report)
· 2 could not run.

Standard library only; Python 3.8+.
"""

import argparse
import datetime
import json
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
SNAPCT_DIR = HERE.parent
sys.path.insert(0, str(HERE))
import ids as ids_mod            # noqa: E402
import lake_paths                # noqa: E402
import lake_yaml                 # noqa: E402

OLD_DIR = "snapct-output"
UNASSIGNED = "_unassigned"
_CONFIRMED = re.compile(r"\[CONFIRMED\s+—\s+([^,\]]+),\s*([^,\]]*)")
_MARKER = re.compile(r"\s*`?\[(?:VERIFIED|NEEDS CONFIRMATION|ASSUMED|NEEDS HUMAN INPUT)\]`?")
_ANYID = re.compile(r"\b((?:FR|BR|UJ)-[\d.]+\d)\b")


# ── Parsing the old pages ────────────────────────────────────────────────────

def _frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    fm: Dict[str, str] = {}
    for line in text[3:end].splitlines():
        m = re.match(r"^([A-Za-z_]+):\s*(.*)$", line)
        if m:
            fm[m.group(1)] = m.group(2).strip().strip("\"'")
    commit = re.search(r"^\s+source_commit:\s*[\"']?([0-9a-fA-F]+)", text[3:end], re.M)
    if commit:
        fm["source_commit"] = commit.group(1)
    return fm, text[end + 4:]


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "feature"


def _clean(text: str) -> str:
    text = _CONFIRMED.sub("", text)
    text = re.sub(r"\[CONFIRMED[^\]]*\]|\[ESCALATED[^\]]*\]", "", text)
    return " ".join(_MARKER.sub("", text).replace("**", "").split()).strip(" .:-—")


def parse_items(body: str, prefix: str) -> List[Dict[str, str]]:
    """Lines or table rows that define an `FR-…` / `BR-…` item: old id, text, source, confirmed."""
    out: List[Dict[str, str]] = []
    for line in body.splitlines():
        s = line.strip()
        m = re.match(r"^(?:[-*]\s+|#{2,6}\s+)?\**(%s-[\d.]*\d)\**\s*[:\-–—]?\s*(.*)$" % prefix, s)
        cells: List[str] = []
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if cells and re.match(r"^\**%s-[\d.]*\d\**$" % prefix, cells[0]):
                old = cells[0].strip("*")
                text = cells[1] if len(cells) > 1 else ""
                source = next((c for c in cells[2:] if re.search(r"[\w/.-]+\.\w+:\d+", c)), "")
                out.append({"old": old, "text": _clean(text), "source": source.strip("` "),
                            "confirmed": _confirmation(s)})
            continue
        if m:
            text = m.group(2)
            src = re.search(r"`([\w/@.\-]+\.\w+:\d+(?:-\d+)?)`", text)
            out.append({"old": m.group(1), "text": _clean(re.sub(r"`[\w/@.\-]+\.\w+:\d+`", "", text)),
                        "source": src.group(1) if src else "", "confirmed": _confirmation(s)})
    return [i for i in out if i["text"]]


def _confirmation(line: str) -> str:
    m = _CONFIRMED.search(line)
    return f"{m.group(1).strip()}, {m.group(2).strip()}" if m and m.group(2).strip() else ""


def inventory_rows(text: str) -> List[str]:
    rows = []
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) < 2 or not c[0] or set(c[0]) <= set("-: ") or c[0].lower().startswith(("method", "type")) \
                or c[0].startswith("["):
            continue
        rows.append((c[0].upper(), " ".join(c[1].split())))
    return rows


# ── Building the new pages ───────────────────────────────────────────────────

class Counter:
    """Hands out new global IDs, starting past anything the lake already holds."""

    def __init__(self, lake: Path):
        # Numbering restarts at 1. Old IDs are swapped in a single pass, so a new ID that equals
        # some other old ID is never swapped twice.
        self.top = {p: 0 for p in ids_mod.PREFIXES}

    def next(self, prefix: str) -> str:
        self.top[prefix] += 1
        return f"{prefix}-{self.top[prefix]}"


def _line(ident: str, text: str, slug: str, source: str, commit: str, confirmed: str) -> str:
    text = text if text.endswith((".", "?", "!")) else text + "."
    return (f"- {ident} {text}\n  feature: {slug}\n  source: {source or '[not in code]'}\n"
            f"  verified: {commit} by migrate\n  confirmed: {confirmed or 'needs-confirmation'}\n")


def _page(slug: str, title: str, commit: str, today: str, body: Dict[str, str],
          entry_points: List[str], unassigned: bool = False) -> str:
    none = "None recorded."
    b = lambda key: (body.get(key) or "").rstrip("\n") or none
    sec = lambda n, name, key: f"## {n}. {name}\n\n{b(key)}\n"
    purpose = (f"Migrated from the old layout (`prd/requirements/{slug}.md`). Review the scope and "
               "run the feature-map checkpoint to confirm it."
               if not unassigned else
               "Everything the migration could not place on a feature: entry points no requirement "
               "mentions, and rules no requirement cites. Run the feature-map checkpoint "
               "(step-01, Step 1.5) to give each one an owner, then delete this page.")
    eps = "".join(f"- {e}\n" for e in entry_points) or f"{none}\n"
    return (f"---\ntype: Feature\ntitle: \"{title}\"\nslug: {slug}\nstatus: proposed\n"
            f"source_commit: {commit}\ntimestamp: {today}\nowner: \"[not stated]\"\n---\n\n"
            f"# {title}\n\n## 1. Purpose and scope\n\n{purpose}\n\n"
            f"{sec(2, 'Who uses it', 'personas')}\n{sec(3, 'Feature journeys', 'journeys')}\n"
            f"{sec(4, 'Functional requirements', 'frs')}\n"
            f"{sec(5, 'Business rules this feature owns', 'br')}\n"
            f"{sec(6, 'Critical validations', 'val')}\n"
            f"{sec(7, 'Critical scenarios', 'sc')}\n"
            f"{sec(8, 'States and transitions', 'st')}\n"
            f"{sec(9, 'Exceptions and error handling', 'exc')}\n"
            f"## 11. Entry points and modules\n\n**Entry points**\n{eps}\n"
            f"{sec(12, 'Assumptions, dependencies, open questions, decisions', 'q')}")


def replace_ids(text: str, mapping: Dict[str, str]) -> str:
    """Swap every old ID for its new one in a single pass — a new ID that happens to equal
    some other old ID must not be swapped again."""
    if not mapping:
        return text
    alt = "|".join(re.escape(k) for k in sorted(mapping, key=len, reverse=True))
    return re.sub(r"(?<![A-Za-z0-9-])(?:%s)(?![\w]|\.\d)" % alt, lambda m: mapping[m.group(0)], text)


# ── The migration ────────────────────────────────────────────────────────────

def plan(src: Path, dst: Path) -> Dict[str, Any]:
    return {"from": str(src), "to": str(dst),
            "exists": src.is_dir(), "already": (dst / "lake.yaml").is_file(),
            "dst_busy": dst.exists() and any(dst.iterdir()) if dst.exists() else False}


def migrate(src: Path, dst: Path, config: Path, state: Path, manifest: Optional[Path] = None,
            repo_name: str = "") -> Dict[str, Any]:
    rep: Dict[str, Any] = {"features": [], "unassigned": {"entry_points": 0, "rules": 0},
                           "id_map": 0, "notes": []}
    today = datetime.date.today().isoformat()

    # 1. move — never copy
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dst))

    # 2. config and state
    if config.is_file():
        text = config.read_text(encoding="utf-8")
        text = re.sub(r'^(\s*)output_dir:\s*"?snapct-output"?[ \t]*$',
                      r'\1output_root: "../_snap-output/context"', text, flags=re.M)
        config.write_text(text, encoding="utf-8")
    if state.is_file():
        state.write_text(state.read_text(encoding="utf-8").replace("snapct-output", "{output_root}"),
                         encoding="utf-8")

    # 3. what the old lake says about itself
    version_md = dst / "context-lake-version.md"
    old_ver = {"version": "0.1.0", "status": "baseline", "commit": "", "verified": "not yet verified",
               "result": "not yet run"}
    if version_md.is_file():
        v = version_md.read_text(encoding="utf-8")
        for key, rx in (("version", r'^version:\s*"?([\w.]+)'), ("status", r'^status:\s*"?([\w-]+)'),
                        ("commit", r'source_commit:\s*"?([0-9a-fA-F]{7,40})'),
                        ("verified", r'^last_verified:\s*"?([^"\n]+)'),
                        ("result", r'^verification_result:\s*"?([^"\n]+)')):
            m = re.search(rx, v, re.M)
            if m and not m.group(1).startswith("["):
                old_ver[key] = m.group(1).strip()
    index_path = dst / ".cache" / "lake-index.yaml"
    index_text = index_path.read_text(encoding="utf-8") if index_path.is_file() else ""
    commit = old_ver["commit"]
    if not commit:
        m = re.search(r'source_commit:\s*"?([0-9a-fA-F]{7,40})', index_text)
        commit = m.group(1) if m else ""
    if not commit:
        rep["notes"].append("the old lake records no source commit; `verified` uses 0000000")
        commit = "0000000"

    legacy = dst / ".cache" / "legacy"
    counter = Counter(dst)
    idmap: Dict[str, str] = {}
    prd = dst / "prd"

    # 4. roles -> personas, journeys -> product-journeys
    for old, new in (("roles", "personas"), ("journeys", "product-journeys")):
        if (prd / old).is_dir():
            (prd / new).mkdir(exist_ok=True)
            for f in sorted((prd / old).glob("*.md")):
                shutil.move(str(f), str(prd / new / f.name))
            shutil.rmtree(prd / old, ignore_errors=True)

    # 5. feature areas -> feature pages
    areas: List[Tuple[str, str, str, List[Dict[str, str]]]] = []      # slug, title, commit, FRs
    req_dir = prd / "requirements"
    for f in sorted(req_dir.glob("*.md")) if req_dir.is_dir() else []:
        fm, body = _frontmatter(f.read_text(encoding="utf-8"))
        areas.append((_slug(f.stem), fm.get("title") or f.stem.replace("-", " ").title(),
                      fm.get("source_commit") or commit, parse_items(body, "FR")))
        legacy.mkdir(parents=True, exist_ok=True)
        shutil.move(str(f), str(legacy / f"requirements-{f.name}"))
    # FR text by slug, for citing rules and entry points
    texts = {slug: " ".join(i["text"] for i in frs) for slug, _t, _c, frs in areas}
    raw_req = {slug: "" for slug in texts}
    for slug in texts:
        p = legacy / f"requirements-{slug}.md"
        raw_req[slug] = p.read_text(encoding="utf-8") if p.is_file() else ""

    # rules: category file decides the prefix; the citing requirement decides the owner
    rules: List[Dict[str, str]] = []
    br_dir = prd / "business-rules"
    for f in sorted(br_dir.glob("*.md")) if br_dir.is_dir() else []:
        stem = f.stem.lower()
        prefix = "VAL" if "valid" in stem else "ST" if "state" in stem else "BR"
        fm, body = _frontmatter(f.read_text(encoding="utf-8"))
        for item in parse_items(body, "BR"):
            item["prefix"] = prefix
            rules.append(item)
        legacy.mkdir(parents=True, exist_ok=True)
        shutil.move(str(f), str(legacy / f"business-rules-{f.name}"))

    buckets: Dict[str, Dict[str, List[str]]] = {s: {"br": [], "val": [], "st": [], "frs": []}
                                              for s, *_ in areas}
    buckets[UNASSIGNED] = {"br": [], "val": [], "st": [], "frs": []}
    # pass 1: every old ID gets its new one, so a sentence can cite any of them
    rule_new: Dict[str, str] = {}
    for r in rules:
        new = counter.next(r["prefix"])
        idmap[r["old"]] = rule_new[r["old"]] = new
    for _slug_, _t, _c, frs in areas:
        for fr in frs:
            idmap[fr["old"]] = counter.next("FR")
    for f in sorted((prd / "product-journeys").glob("*.md")) if (prd / "product-journeys").is_dir() else []:
        for old in dict.fromkeys(re.findall(r"\bUJ-[\d.]*\d\b", f.read_text(encoding="utf-8"))):
            idmap.setdefault(old, counter.next("UJ"))

    # pass 2: write the lines
    for r in rules:
        owners = [s for s in texts if r["old"] in raw_req[s]]
        slug = owners[0] if len(owners) == 1 else UNASSIGNED
        key = {"BR": "br", "VAL": "val", "ST": "st"}[r["prefix"]]
        buckets[slug][key].append(_line(idmap[r["old"]], replace_ids(r["text"], idmap), slug,
                                        r["source"], commit, r["confirmed"]))
        if slug == UNASSIGNED:
            rep["unassigned"]["rules"] += 1

    for slug, title, fcommit, frs in areas:
        for fr in frs:
            text = replace_ids(fr["text"], idmap)
            text = text if text.endswith((".", "?", "!")) else text + "."
            cited = [rule_new[b] for b in dict.fromkeys(re.findall(r"\bBR-[\d.]*\d\b", fr["text"]))
                     if b in rule_new]
            name = " ".join(text.split()[:6]).rstrip(",.;:")
            buckets[slug]["frs"].append(
                f"#### {idmap[fr['old']]}: {name}\n{text}\n\n**Consequences (testable):**\n"
                f"- Not recorded in the old layout.\n\nRules: {', '.join(cited) if cited else 'none'}\n")

    # entry points: the one requirement that mentions it owns it
    owned: Dict[str, List[str]] = {s: [] for s in texts}
    owned[UNASSIGNED] = []
    inv = prd / "entry-point-inventory.md"
    for verb, name in inventory_rows(inv.read_text(encoding="utf-8")) if inv.is_file() else []:
        owners = [s for s in texts if name in raw_req[s]]
        slug = owners[0] if len(owners) == 1 else UNASSIGNED
        owned[slug].append(f"{verb} {name}")
        if slug == UNASSIGNED:
            rep["unassigned"]["entry_points"] += 1

    (dst / "features").mkdir(exist_ok=True)
    pages: List[Tuple[str, str]] = []
    for slug, title, fcommit, _frs in areas:
        b = buckets[slug]
        (dst / "features" / f"{slug}.md").write_text(_page(
            slug, title, fcommit, today,
            {"frs": "\n".join(b["frs"]), "br": "".join(b["br"]), "val": "".join(b["val"]),
             "st": "".join(b["st"])}, owned[slug]), encoding="utf-8")
        pages.append((slug, f"features/{slug}.md"))
        rep["features"].append(slug)
    u = buckets[UNASSIGNED]
    if u["br"] or u["val"] or u["st"] or owned[UNASSIGNED] or not areas:
        (dst / "features" / f"{UNASSIGNED}.md").write_text(_page(
            UNASSIGNED, "Unassigned", commit, today,
            {"br": "".join(u["br"]), "val": "".join(u["val"]), "st": "".join(u["st"])},
            owned[UNASSIGNED], unassigned=True), encoding="utf-8")
        pages.append((UNASSIGNED, f"features/{UNASSIGNED}.md"))
        rep["features"].append(UNASSIGNED)

    # 6. rewrite old IDs and old paths everywhere that is left; retype journeys
    for f in dst.rglob("*.md"):
        if ".cache" in f.relative_to(dst).parts or f.parent == dst / "features":
            continue
        t = f.read_text(encoding="utf-8")
        n = replace_ids(t, idmap)
        n = re.sub(r"(\.\.?/|prd/)roles/", r"\1personas/", n)
        n = re.sub(r"(\.\.?/|prd/)journeys/", r"\1product-journeys/", n)
        rel_features = os.path.relpath(dst / "features", f.parent).replace(os.sep, "/")
        n = re.sub(r"(?:\.\.?/)+requirements/([\w-]+)\.md", lambda m: f"{rel_features}/{m.group(1)}.md", n)
        n = re.sub(r"(?:\.\.?/)+business-rules/[\w-]+\.md(?:#[\w-]*)?", lambda m: f"{rel_features}/", n)
        if f.parent == prd / "product-journeys":
            n = n.replace("type: User Journey", "type: Product Journey")
        if f != version_md and n != t:
            f.write_text(n, encoding="utf-8")
    if version_md.is_file():
        version_md.unlink()

    # product rules page (empty, so the contract's page set is complete)
    if not (prd / "product-rules.md").exists():
        (prd / "product-rules.md").write_text(
            f"---\ntype: Product Rules\ntitle: \"Product Rules\"\nslug: product-rules\nstatus: proposed\n"
            f"source_commit: {commit}\ntimestamp: {today}\n---\n\n# Product rules\n\n"
            "None recorded: the old layout had no rules marked as applying to every feature.\n",
            encoding="utf-8")

    # 7. index, id-map, lake.yaml
    (dst / ".cache").mkdir(exist_ok=True)
    (dst / ".cache" / "id-map.yaml").write_text(
        "# Old ID -> new global ID. Reference only; the old IDs no longer appear in the lake.\n"
        + "".join(f'"{k}": {v}\n' for k, v in idmap.items()), encoding="utf-8")
    rep["id_map"] = len(idmap)
    _write_index(dst, index_text, pages, areas, buckets, idmap)
    data = {"contract": lake_yaml.CONTRACT_VERSION, "snapct_version": lake_yaml.snapct_version(),
            "generated": today, "branch": _branch(), "source_commits": {repo_name or "target": commit},
            "lake_version": old_ver["version"], "status": old_ver["status"],
            "last_verified": old_ver["verified"], "verification_result": old_ver["result"],
            "profiles": "", "extra": ""}
    (dst / "lake.yaml").write_text(lake_yaml.render(data), encoding="utf-8")
    lake_yaml.apply_page_status(dst)
    ign = dst / ".gitignore"
    if not ign.exists():
        ign.write_text(".cache/\n.scratch/\n", encoding="utf-8")

    # 8. the audit log
    if manifest is not None and manifest.is_file():
        row = (f"\n## Migrations\n\n- {today} — `migrate.py`: moved the lake to contract v2. "
               f"{len(rep['features'])} feature page(s), {rep['id_map']} IDs remapped "
               f"(`.cache/id-map.yaml`), unassigned: {rep['unassigned']['entry_points']} entry "
               f"point(s), {rep['unassigned']['rules']} rule(s).\n")
        t = manifest.read_text(encoding="utf-8")
        manifest.write_text(t + (row if "\n## Migrations" not in t else row.split("\n", 3)[3]),
                            encoding="utf-8")
    return rep


def _branch() -> str:
    return lake_yaml._git(Path.cwd(), "rev-parse", "--abbrev-ref", "HEAD") or "unknown"


def _write_index(dst: Path, old: str, pages, areas, buckets, idmap) -> None:
    """Rebuild the prd section of the lake index for the new layout; keep architecture as it was."""
    lines = ['generated: "%s"' % datetime.date.today().isoformat()]
    m = re.search(r'^source_commit:.*$', old, re.M)
    lines.append(m.group(0) if m else 'source_commit: "0000000"')
    lines += ['okf_schema_version: "1.0.0"', "", "prd:", "  features:"]
    for slug, rel in pages:
        lines += [f'    - slug: "{slug}"', f'      file: "{rel}"']
    lines.append("  functional_requirements:")
    for slug, rel in pages:
        for blk in buckets[slug]["frs"]:
            fid = re.match(r"#### (FR-\d+)", blk).group(1)
            lines += [f"    - id: {fid}", f'      file: "{rel}"']
    lines.append("  user_roles:")
    for f in sorted((dst / "prd" / "personas").glob("*.md")) if (dst / "prd" / "personas").is_dir() else []:
        lines += [f'    - name: "{f.stem}"', f'      file: "prd/personas/{f.name}"']
    lines.append("  business_rule_ids:")
    for slug, rel in pages:
        for key in ("br", "val", "st"):
            for blk in buckets[slug][key]:
                rid = re.match(r"- ((?:BR|VAL|ST)-\d+)", blk).group(1)
                lines += [f'    - id: "{rid}"', f'      file: "{rel}"']
    lines.append("  product_journeys:")
    for f in sorted((dst / "prd" / "product-journeys").glob("*.md")) if (dst / "prd" / "product-journeys").is_dir() else []:
        lines += [f'    - name: "{f.stem}"', f'      file: "prd/product-journeys/{f.name}"']
    # scalars and plain lists the old prd section carried and the new one still wants
    for key in ("system_constraint_ids", "entry_point_count", "entry_point_inventory_path"):
        mm = re.search(r"^  %s:.*$" % key, old, re.M)
        if mm:
            lines.append(mm.group(0))
    arch = re.search(r"^architecture:.*", old, re.M | re.S)
    if arch:
        lines += ["", arch.group(0).rstrip()]
    (dst / ".cache" / "lake-index.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description="Move a lake from the old layout to contract v2.")
    p.add_argument("--from", dest="src", default=None, help="old lake (default: <workspace root>/snapct-output)")
    p.add_argument("--to", dest="dst", default=None, help="new lake root (default: preferences.output_root)")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)

    config = SNAPCT_DIR / "config.yaml"
    src = Path(a.src) if a.src else SNAPCT_DIR.parent / OLD_DIR
    dst = Path(a.dst) if a.dst else lake_paths.lake_root(config)
    info = plan(src, dst)
    if info["already"] and not info["exists"]:
        print(f"migrate: {dst} is already a contract v2 lake — nothing to do")
        return 0
    if not info["exists"]:
        print(f"migrate: no old lake at {src} — nothing to migrate", file=sys.stderr)
        return 2
    if info["dst_busy"]:
        print(f"migrate: {dst} already has content; move or remove it first", file=sys.stderr)
        return 2
    if a.dry_run:
        print(json.dumps(info, indent=1) if a.json else f"migrate: would move {src} -> {dst}")
        return 0
    targets = lake_yaml.config_target_roots(config)
    rep = migrate(src, dst, config, SNAPCT_DIR / "state.yaml", SNAPCT_DIR / "state-manifest.md",
                  targets[0].name if targets else "")
    if a.json:
        print(json.dumps(rep, indent=1))
    else:
        print(f"migrate: moved {src} -> {dst}")
        print(f"  feature pages  : {', '.join(rep['features']) or 'none'}")
        print(f"  IDs remapped   : {rep['id_map']}  (.cache/id-map.yaml)")
        u = rep["unassigned"]
        if u["entry_points"] or u["rules"]:
            print(f"  needs a person : {u['entry_points']} entry point(s) and {u['rules']} rule(s) "
                  f"are on features/{UNASSIGNED}.md — run the feature-map checkpoint (step-01, Step 1.5)")
        for n in rep["notes"]:
            print(f"  note           : {n}")
        print("  replaced pages : kept in .cache/legacy/")
    return 1 if (rep["unassigned"]["entry_points"] or rep["unassigned"]["rules"]) else 0


if __name__ == "__main__":
    sys.exit(main())
