"""Cases for planning_scan.py and source_register.py (greenfield intake, spec B2, B7, B11).

Loaded by selftest.py. They run against fixtures/planning (the "before" documents),
fixtures/planning-update (the same documents with one sentence changed in F-01.4 and one
in F-01.6) and fixtures/lakes/greenfield (the lake intake produces from them).
"""

import json
from pathlib import Path

from selftest import case, check, equal, tool, quiet, temp_copy, temp_dir, LAKES, FIXTURES

PLANNING = FIXTURES / "planning"
PLANNING_UPDATE = FIXTURES / "planning-update"
GREENFIELD = LAKES / "greenfield"


def _scan(root: Path) -> dict:
    return tool("planning_scan").scan(root)


def _doc(scan: dict, path: str) -> dict:
    return next(d for d in scan["documents"] if d["path"] == path)


def _sr(*argv: str):
    """Run source_register.main; return (exit code, parsed JSON stdout or None)."""
    with quiet() as out:
        code = tool("source_register").main(list(argv))
    text = out.getvalue()
    try:
        return code, json.loads(text)
    except ValueError:
        return code, None


def _register_in(lake: Path, scan: dict, extra: dict = None) -> Path:
    lake.mkdir(parents=True, exist_ok=True)
    scan_file = lake / "scan.json"
    scan_file.write_text(json.dumps(scan), encoding="utf-8")
    args = ["write", "--lake", str(lake), "--scan", str(scan_file)]
    if extra is not None:
        intake = lake / "intake.json"
        intake.write_text(json.dumps(extra), encoding="utf-8")
        args += ["--input", str(intake)]
    code, _ = _sr(*args)
    equal(code, 0, "write exits 0")
    return lake / "prd" / "sources.md"


# ── planning_scan ─────────────────────────────────────────────────────────────

@case("planning_scan", "three fixture documents: F-01.1 to F-01.7 with hashes, MQ refs, links")
def _scan_fixture() -> None:
    scan = _scan(PLANNING)
    equal(sorted(d["path"] for d in scan["documents"]),
          ["brief.md", "fsd-f01-room-setup.md", "fsd-overview.md"], "three documents")
    fsd = _doc(scan, "fsd-f01-room-setup.md")
    refs = [s["ref"] for s in fsd["sections"]]
    for n in range(1, 8):
        check("F-01.%d" % n in refs, "section F-01.%d present" % n)
    for s in fsd["sections"]:
        check(len(s["section_hash"]) == 16, "section %s has a hash" % s["ref"])
    equal(len(fsd["file_hash"]), 16, "file hash")
    equal(_doc(scan, "brief.md")["mq_refs"], ["MQ-01", "MQ-02"], "brief MQ refs")
    check("MQ-01" in _doc(scan, "fsd-overview.md")["mq_refs"], "overview MQ ref")
    check("MQ-01" in [s["ref"] for s in _doc(scan, "fsd-overview.md")["sections"]],
          "an MQ heading is a section")
    links = fsd["links"]
    equal(len(links), 1, "one external link")
    check(links[0]["url"].startswith("https://docs.google.com/spreadsheets/"), "sheet url")
    equal(links[0]["heading"], "Actors and permissions", "link heading")
    equal(links[0]["ref"], "F-01", "link belongs to the F-01 section")


@case("planning_scan", "stated version and date come from the header block")
def _scan_header() -> None:
    scan = _scan(PLANNING)
    equal((_doc(scan, "brief.md")["version"], _doc(scan, "brief.md")["date"]),
          ("1.0", "3 Nov 2026"), "brief header")
    equal(_doc(scan, "fsd-f01-room-setup.md")["version"], "1.2", "fsd version")
    equal(_doc(scan, "fsd-overview.md")["version"], "0.9", "overview version")


@case("planning_scan", "a sub-feature section holds its nested headings; hash ignores markup")
def _scan_nesting() -> None:
    scan = _scan(PLANNING)
    refs = [s["ref"] for s in _doc(scan, "fsd-f01-room-setup.md")["sections"]]
    check(not any(r.startswith("functional-details") for r in refs),
          "child headings do not become sections")
    n = tool("planning_scan").normalize
    equal(n("A **bold**  word\n\n| a | b |"), n("A bold word\n| a | b |"), "markup and spacing")
    check(n("limit is 2 hours") != n("limit is 3 hours"), "a wording change is kept")


@case("planning_scan", "a .pdf is listed with a file hash and sections: not-available")
def _scan_pdf() -> None:
    with temp_dir() as root:
        (root / "notes.md").write_text("# Notes\n\nA line.\n", encoding="utf-8")
        (root / "scope.pdf").write_bytes(b"%PDF-1.4\n% not a real document\n")
        scan = _scan(root)
        pdf = _doc(scan, "scope.pdf")
        equal(pdf["sections"], "not-available", "sections")
        equal(len(pdf["file_hash"]), 16, "file hash")
        equal(pdf["format"], "pdf", "format")
        check(isinstance(_doc(scan, "notes.md")["sections"], list), "markdown still split")


@case("planning_scan", "missing folder exits 2; a folder with only odd files exits 0")
def _scan_exit_codes() -> None:
    ps = tool("planning_scan")
    with temp_dir() as root:
        with quiet():
            equal(ps.main([str(root / "nope")]), 2, "missing folder")
        (root / ".hidden").write_text("x", encoding="utf-8")
        (root / "a.docx").write_bytes(b"PK")
        with quiet() as out:
            equal(ps.main([str(root)]), 0, "present folder")
        equal([d["path"] for d in json.loads(out.getvalue())["documents"]], ["a.docx"],
              "hidden files skipped")


# ── source_register ───────────────────────────────────────────────────────────

@case("source_register", "the greenfield fixture lake's register matches a fresh scan of the planning fixtures")
def _register_matches_fixture() -> None:
    code, result = _sr("diff", "--all", "--lake", str(GREENFIELD), "--root", str(PLANNING))
    equal(code, 0, "exit")
    equal(result["changed"], False, "nothing changed")
    equal(len(result["documents"]), 3, "three documents")


@case("source_register", "write then read round-trips; first_ingested is kept on a later write")
def _register_roundtrip() -> None:
    scan = _scan(PLANNING)
    with temp_dir() as lake:
        path = _register_in(lake, scan, {
            "documents": {"fsd-f01-room-setup.md": {"doc_id": "DOC-3", "type": "fsd", "rank": 1}},
            "id_map": {"FR-1": "F-01.1", "BR-2": "F-01.4"},
            "feature_map": [{"ref": "F-01", "feature": "Room setup", "fsd": "has-fsd"}]})
        text = path.read_text(encoding="utf-8")
        check(text.startswith("---\ntype: Source Register\n"), "frontmatter type")
        check("plan_revision: 1\n" in text, "plan_revision 1")
        code, reg = _sr("read", "--lake", str(lake))
        equal(code, 0, "read exits 0")
        equal(reg["id_map"], {"FR-1": "F-01.1", "BR-2": "F-01.4"}, "id map")
        equal(len(reg["documents"]), 3, "documents")
        fsd = next(d for d in reg["documents"] if d["path"] == "fsd-f01-room-setup.md")
        equal((fsd["doc_id"], fsd["type"], fsd["rank"], fsd["version"]), ("DOC-3", "fsd", 1, "1.2"),
              "classification and version")
        equal(len(reg["links"]), 1, "one link")
        equal(reg["links"][0]["status"], "not-ingested", "link status")
        equal(reg["feature_map"][0]["fsd"], "has-fsd", "feature map")
        _sr("bump", "--lake", str(lake))
        _register_in(lake, scan, {"id_map": {"SC-1": "F-01.2"}})
        _, again = _sr("read", "--lake", str(lake))
        equal(again["plan_revision"], 2, "write keeps the bumped revision")
        equal(sorted(again["id_map"]), ["BR-2", "FR-1", "SC-1"], "ids are merged, never dropped")
        fsd = next(d for d in again["documents"] if d["path"] == "fsd-f01-room-setup.md")
        equal((fsd["first_ingested"], fsd["last_ingested"]), (1, 2), "ingest revisions")
        equal(fsd["doc_id"], "DOC-3", "doc_id kept")


@case("source_register", "diff reports only F-01.4 when one sentence in F-01.4 changes")
def _diff_one_sentence() -> None:
    scan = _scan(PLANNING)
    with temp_dir() as work:
        lake = work / "lake"
        _register_in(lake, scan)
        planning = work / "planning"
        planning.mkdir()
        for src in PLANNING.glob("*.md"):
            (planning / src.name).write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        fsd = planning / "fsd-f01-room-setup.md"
        text = fsd.read_text(encoding="utf-8")
        old = "The default limit is 3 active bookings per member."
        check(old in text, "fixture sentence present")
        fsd.write_text(text.replace(old, "The default limit is 4 active bookings per member."),
                       encoding="utf-8")
        code, result = _sr("diff", "fsd-f01-room-setup.md", "--lake", str(lake),
                           "--root", str(planning))
        equal(code, 0, "exit")
        equal(len(result["documents"]), 1, "one document")
        d = result["documents"][0]
        equal((d["changed"], d["added"], d["removed"], d["level"]), (["F-01.4"], [], [], "section"),
              "only F-01.4")
        code, everything = _sr("diff", "--all", "--lake", str(lake), "--root", str(planning))
        statuses = {x["path"]: x["status"] for x in everything["documents"]}
        equal(statuses, {"brief.md": "unchanged", "fsd-f01-room-setup.md": "changed",
                         "fsd-overview.md": "unchanged"}, "other documents unchanged")


@case("source_register", "the update pair reports F-01.4 and F-01.6 and nothing else")
def _diff_update_pair() -> None:
    code, result = _sr("diff", "--all", "--lake", str(GREENFIELD), "--root", str(PLANNING_UPDATE))
    equal(code, 0, "exit")
    equal(result["changed"], True, "changed")
    moved = {d["path"]: (d["changed"], d["added"], d["removed"])
             for d in result["documents"] if d["status"] != "unchanged"}
    equal(moved, {"fsd-f01-room-setup.md": (["F-01.4", "F-01.6"], [], [])}, "changed sections")


@case("source_register", "diff by doc_id; added and removed sections and documents; not-available docs at file level")
def _diff_added_removed() -> None:
    scan = _scan(PLANNING)
    with temp_dir() as work:
        lake = work / "lake"
        planning = work / "planning"
        planning.mkdir()
        (planning / "a.md").write_text("# F-01 One\n\ntext\n\n## F-01.1 A\n\nx\n\n## F-01.2 B\n\ny\n",
                                       encoding="utf-8")
        (planning / "scope.pdf").write_bytes(b"%PDF-1.4 one")
        (planning / "gone.md").write_text("# Gone\n\nz\n", encoding="utf-8")
        _register_in(lake, _scan(planning))
        (planning / "a.md").write_text("# F-01 One\n\ntext\n\n## F-01.1 A\n\nx\n\n## F-01.3 C\n\nw\n",
                                       encoding="utf-8")
        (planning / "scope.pdf").write_bytes(b"%PDF-1.4 two")
        (planning / "gone.md").unlink()
        (planning / "new.md").write_text("# F-02 New\n\nq\n", encoding="utf-8")
        _, result = _sr("diff", "--all", "--lake", str(lake), "--root", str(planning))
        by = {d["path"]: d for d in result["documents"]}
        equal((by["a.md"]["added"], by["a.md"]["removed"], by["a.md"]["changed"]),
              (["F-01.3"], ["F-01.2"], []), "section added and removed")
        equal((by["scope.pdf"]["level"], by["scope.pdf"]["status"]), ("file", "changed"),
              "a pdf is compared as a whole file")
        equal(by["gone.md"]["status"], "removed", "removed document")
        equal(by["new.md"]["status"], "added", "added document")
        _, one = _sr("diff", "DOC-1", "--lake", str(lake), "--root", str(planning))
        equal(one["documents"][0]["path"], "a.md", "diff by doc_id")
        code, _ = _sr("diff", "nosuch.md", "--lake", str(lake), "--root", str(planning))
        equal(code, 2, "unknown document is a usage error")
        code, _ = _sr("diff", "--lake", str(lake), "--root", str(planning))
        equal(code, 2, "neither a document nor --all")


@case("source_register", "bump adds one to plan_revision and touches nothing else")
def _bump() -> None:
    with temp_copy(GREENFIELD) as lake:
        before = (lake / "prd" / "sources.md").read_text(encoding="utf-8")
        code, result = _sr("bump", "--lake", str(lake))
        equal((code, result["plan_revision"]), (0, 2), "bumped to 2")
        after = (lake / "prd" / "sources.md").read_text(encoding="utf-8")
        def _undated(text: str) -> str:   # bump also stamps today's date
            return "\n".join(ln for ln in text.splitlines() if not ln.startswith("timestamp:"))
        equal(_undated(after.replace("plan_revision: 2", "plan_revision: 1")), _undated(before),
              "only the revision and the timestamp changed")
        _, result = _sr("bump", "--lake", str(lake))
        equal(result["plan_revision"], 3, "bumped again")


@case("source_register", "no register: read and diff exit 1 and write nothing")
def _no_register() -> None:
    with temp_dir() as lake:
        code, _ = _sr("read", "--lake", str(lake))
        equal(code, 1, "read")
        code, _ = _sr("bump", "--lake", str(lake))
        equal(code, 1, "bump")
        check(not (lake / "prd").exists(), "nothing written")


@case("source_register", "ids-for and ref-for read the ID map")
def _ids_for() -> None:
    _, r = _sr("ids-for", "F-01.6", "--lake", str(GREENFIELD))
    equal(r["ids"], sorted(r["ids"], key=lambda i: (i.split("-")[0], int(i.split("-")[1]))),
          "sorted by prefix and number")
    check(set(r["ids"]) >= {"FR-6", "BR-6", "ST-1"}, "F-01.6 owns FR-6, BR-6, ST-1")
    _, r = _sr("ids-for", "F-01.4", "--lake", str(GREENFIELD))
    check("FR-4" in r["ids"] and "VAL-4" in r["ids"], "F-01.4 ids")
    _, none = _sr("ids-for", "F-09", "--lake", str(GREENFIELD))
    equal(none["ids"], [], "unknown ref has no ids")
    _, parent = _sr("ids-for", "F-01", "--children", "--lake", str(GREENFIELD))
    check({"UJ-1", "FR-1", "FR-7"} <= set(parent["ids"]), "--children includes F-01.x")
    _, exact = _sr("ids-for", "F-01", "--lake", str(GREENFIELD))
    equal(exact["ids"], ["Q-5", "UJ-1"], "without --children, exact ref only")
    _, back = _sr("ref-for", "FR-4", "FR-99", "--lake", str(GREENFIELD))
    equal(back, {"FR-4": "F-01.4", "FR-99": None}, "ref-for")


@case("source_register", "every planned ID in the greenfield lake is in the register's ID map")
def _lake_ids_in_map() -> None:
    import re
    _, reg = _sr("read", "--lake", str(GREENFIELD))
    declared = set()
    for page in list((GREENFIELD / "features").glob("*.md")) + list((GREENFIELD / "prd").glob("*.md")):
        for line in page.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^(?:- |#### )((?:FR|BR|VAL|SC|ST|Q|SM|NFR|UJ)-\d+)\b", line)
            if m:
                declared.add(m.group(1))
    declared |= {"NFR-1", "NFR-2", "UJ-2"}
    check(declared, "found IDs")
    missing = sorted(declared - set(reg["id_map"]))
    equal(missing, [], "IDs with no ref in the register")


@case("source_register", "covering-specs finds specs by their covers: line; empty without a specs folder")
def _covering_specs() -> None:
    with temp_dir() as work:
        specs = work / "specs"
        (specs / "spec-room-limits").mkdir(parents=True)
        (specs / "spec-room-limits" / "SPEC.md").write_text(
            "---\ntitle: Limits\ncovers: [FR-4, BR-5, VAL-4]\n---\n\n# Spec\n", encoding="utf-8")
        (specs / "spec-room-publish").mkdir()
        (specs / "spec-room-publish" / "SPEC.md").write_text(
            "---\ncovers:\n  - FR-6\n  - BR-6\n  - FR-4\n---\n", encoding="utf-8")
        (specs / "spec-no-covers").mkdir()
        (specs / "spec-no-covers" / "SPEC.md").write_text("# nothing\nFR-4 is mentioned here.\n",
                                                           encoding="utf-8")
        (specs / "plan-room-setup.md").write_text("covers: FR-4\n", encoding="utf-8")
        code, found = _sr("covering-specs", "FR-4", "BR-6", "FR-1", "--specs", str(specs))
        equal(code, 0, "exit")
        equal(found, {"FR-4": ["spec-room-limits", "spec-room-publish"],
                      "BR-6": ["spec-room-publish"], "FR-1": []}, "covering specs")
        code, empty = _sr("covering-specs", "FR-4", "--specs", str(work / "missing"))
        equal((code, empty), (0, {"FR-4": []}), "no specs folder gives empty lists")
        code, none = _sr("covering-specs", "FR-4")
        equal((code, none), (0, {"FR-4": []}), "no --specs gives empty lists")
