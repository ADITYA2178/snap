"""Cases for intake into an existing lake (spec Part S): `plan:`, the change list, the decision
answers in resolve.py, and the git baseline check.

Loaded by selftest.py, which registers every selftest_*.py beside it.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess

from selftest import case, check, equal, tool, quiet, temp_dir, LAKES, FIXTURES

STARTER = LAKES / "starter"
MERGED = LAKES / "starter-merged"
AUTH = "features/authentication.md"
PLAN_12 = "A password has at least 12 characters (F-01.2, plan rev 1)"


def _read(path):
    return path.read_text(encoding="utf-8")


def _block(lake, rel, ident):
    return re.search(r"^- %s .*?(?=^\n|\Z)" % ident, _read(lake / rel), re.M | re.S).group(0)


def _decide(rs, lake, *decisions):
    path = lake.parent / "decisions.json"
    path.write_text(json.dumps(list(decisions)), encoding="utf-8")
    with quiet() as out:
        code = rs.main(["--output-dir", str(lake), "--decisions", str(path)])
    return code, json.loads(out.getvalue())


# ══ check_lake: the three forms of plan: ═══════════════════════════════════════

@case("check_lake", "the starter lake and the merged fixture have no finding above info; plan: is counted")
def _st_fixtures_clean() -> None:
    cl = tool("check_lake")
    for lake in (STARTER, MERGED):
        findings, stats = cl.check_lake(lake, None, None, budgets=True, deps=True, coverage=True, signoff=True)
        equal([f.to_dict() for f in findings if f.severity != "info"], [], f"{lake.name} is clean")
    equal(stats["coverage"]["authentication"]["plan"], 1, "coverage counts the plan: line")
    kinds = sorted((i["kind"], i.get("id", "")) for i in stats["signoff"])
    equal(kinds, [("page-plan", ""), ("plan", "BR-1")], "sign-off lists the line and the persona page")


@case("check_lake", "plan: in its three forms passes: change, rename, remove (line and page frontmatter)")
def _st_plan_forms() -> None:
    cl = tool("check_lake")
    for value, kind in ((PLAN_12, "change"), ("rename to Catalogue Manager (F-01, plan rev 1)", "rename"),
                        ("remove (not in F-01, plan rev 2)", "remove")):
        equal(cl.plan_kind(value), kind, value)
    with temp_dir() as tmp:
        lake = tmp / "lake"
        shutil.copytree(MERGED, lake)
        page = lake / AUTH
        text = _read(page).replace(PLAN_12, "remove (not in F-01, plan rev 1)")
        page.write_text(text.replace("owner: needs-confirmation\n",
                                     "owner: needs-confirmation\nplan: remove (not in F-01, plan rev 1)\n", 1),
                        encoding="utf-8")
        findings, _ = cl.check_lake(lake, None, None)
        equal([f.to_dict() for f in findings if f.severity != "info" and f.check != "page-status"], [],
              "line and page forms raise nothing")


@case("check_lake", "plan: on a planned line or in a wrong form is a warning; an empty plan: is critical")
def _st_plan_misuse() -> None:
    cl = tool("check_lake")
    with temp_dir() as tmp:
        lake = tmp / "lake"
        shutil.copytree(MERGED, lake)
        room = lake / "features" / "room-setup.md"
        room.write_text(_read(room).replace("  confirmed: needs-confirmation\n",
                                            "  confirmed: needs-confirmation\n  plan: A code is unique (F-02.1, plan rev 1)\n", 1),
                        encoding="utf-8")
        findings, _ = cl.check_lake(lake, None, None)
        check(any(f.check == "line-plan" and "planned line" in f.message for f in findings), "on a planned line")
        auth = lake / AUTH
        auth.write_text(_read(auth).replace(PLAN_12, "twelve characters"), encoding="utf-8")
        findings, _ = cl.check_lake(lake, None, None)
        check(any(f.check == "line-plan" and "plan rev" in f.message for f in findings), "wrong form")
        auth.write_text(_read(auth).replace("  plan: twelve characters", "  plan:"), encoding="utf-8")
        findings, _ = cl.check_lake(lake, None, None)
        check(any(f.check == "line-fields" and f.severity == "critical" and "`plan`" in f.message
                  for f in findings), "an empty plan: is critical")


@case("page_status", "a built line with plan: counts as planned; plan: remove on a page keeps it in-progress")
def _st_page_status() -> None:
    ps = tool("page_status")
    with temp_dir() as tmp:
        lake = tmp / "lake"
        shutil.copytree(MERGED, lake)
        rows = ps.features(lake)
        equal((rows["authentication"]["derived"], rows["user-profile"]["derived"], rows["room-setup"]["derived"]),
              ("in-progress", "verified", "proposed"), "starter feature with a plan, one without, a new one")
        note = lake / "features" / "notifications.md"
        note.write_text(_read(note).replace("owner: needs-confirmation\n",
                                            "owner: needs-confirmation\nplan: remove (not in F-01, plan rev 1)\n", 1),
                        encoding="utf-8")
        equal(ps.features(lake)["notifications"]["derived"], "in-progress", "a page marked for removal")


# ══ source_register: the change list ═══════════════════════════════════════════

def _changes(sr, lake, run=None):
    args = ["changes", "--lake", str(lake)]
    if run is not None:
        path = lake.parent / "run.json"
        path.write_text(json.dumps(run), encoding="utf-8")
        args += ["--run", str(path)]
    with quiet():
        equal(sr.main(args), 0, "exit code")
    return _read(lake / "prd" / "intake-changes.md")


@case("source_register", "the change list keeps every plan: entry across two runs with no FSD change")
def _st_changes_keep() -> None:
    sr = tool("source_register")
    with temp_dir() as tmp:
        lake = tmp / "lake"
        shutil.copytree(MERGED, lake)
        first = _read(lake / "prd" / "intake-changes.md")
        check("| matched | BR-2 |" in first and "| added | FR-22 |" in first, "the fixture list has the run's rows")
        second = _changes(sr, lake)
        check("| change-needed | BR-1 | F-01.2 | A password has at least 8 characters | "
              "A password has at least 12 characters |" in second, "the line entry is still listed")
        check("| change-needed | — | F-01 | Admin (prd/personas/admin.md) | rename to Catalogue Manager |" in second,
              "and the persona rename")
        check("matched" not in second and "added" not in second, "rows from the earlier run are not repeated")
        equal(_changes(sr, lake), second, "a third run changes nothing")


@case("source_register", "remove is removed-from-plan; this run's decisions and covering specs are listed once")
def _st_changes_remove() -> None:
    sr = tool("source_register")
    with temp_dir() as tmp:
        lake = tmp / "lake"
        shutil.copytree(MERGED, lake)
        note = lake / "features" / "notifications.md"
        note.write_text(_read(note).replace("owner: needs-confirmation\n",
                                            "owner: needs-confirmation\nplan: remove (not in F-01, plan rev 1)\n", 1),
                        encoding="utf-8")
        auth = lake / AUTH
        auth.write_text(_read(auth).replace(PLAN_12, "remove (not in F-01, plan rev 1)"), encoding="utf-8")
        specs = tmp / "specs" / "spec-password"
        specs.mkdir(parents=True)
        (specs / "SPEC.md").write_text("---\ncovers: [BR-1]\n---\n", encoding="utf-8")
        with quiet():
            sr.main(["changes", "--lake", str(lake), "--specs", str(tmp / "specs")])
        text = _read(lake / "prd" / "intake-changes.md")
        check("| removed-from-plan | BR-1 | F-01 | A password has at least 8 characters |  | spec-password |" in text,
              "a line with plan: remove, with its covering spec")
        check("| removed-from-plan | — | F-01 | page notifications | remove |" in text, "and a page")
        text = _changes(sr, lake, run={"entries": [{"outcome": "kept-as-built", "line": "BR-11", "ref": "F-03.1",
                                                    "old": "a", "new": "b"}]})
        check("| kept-as-built | BR-11 |" in text, "this run's kept-as-built")
        with quiet():
            code = sr.main(["changes", "--lake", str(lake), "--run", str(lake.parent / "run.json")])
        equal(code, 0, "re-run")
        (lake.parent / "run.json").write_text(json.dumps({"entries": [{"outcome": "nope"}]}), encoding="utf-8")
        with quiet():
            equal(sr.main(["changes", "--lake", str(lake), "--run", str(lake.parent / "run.json")]), 2,
                  "an unknown outcome is refused")


@case("source_register", "the ID map holds built IDs, and the register matches the planning-starter fixture")
def _st_register() -> None:
    sr = tool("source_register")
    reg = sr.load_register(MERGED / "prd" / "sources.md")
    equal((reg["id_map"]["BR-2"], reg["id_map"]["BR-11"], reg["id_map"]["BR-31"]),
          ("F-01.1", "F-03.1", "F-01.3"), "built and planned IDs map to refs")
    diff = sr.diff_register(reg, tool("planning_scan").scan(FIXTURES / "planning-starter"), None)
    equal(diff["changed"], False, "nothing changed in the planning folder")


# ══ resolve: the decision checkpoint's answers ═════════════════════════════════

@case("resolve", "plan wins: the sentence, source and verified are unchanged, plan: is written, the person is stamped")
def _st_decide_plan() -> None:
    rs = tool("resolve")
    with temp_dir() as tmp:
        lake = tmp / "lake"
        shutil.copytree(STARTER, lake)
        before = _block(lake, AUTH, "BR-1")
        code, out = _decide(rs, lake, {"file": AUTH, "id": "BR-1", "pick": "plan", "plan": PLAN_12,
                                       "who": "Sam Example", "date": "2026-11-18"})
        equal(code, 0, "exit code")
        after = _block(lake, AUTH, "BR-1")
        for field in ("- BR-1 A password has at least 8 characters", "source: services/auth/password.ts:11",
                      "verified: 9f8e7d6 by Initial build"):
            check(field in after, f"unchanged: {field}")
        check("confirmed: Sam Example, 2026-11-18" in after and f"plan: {PLAN_12}" in after, "stamped, plan: written")
        equal(out["entries"], [], "no entry of its own: the list reads plan: from the lake")
        cl = tool("check_lake")
        findings, _ = cl.check_lake(lake, None, None)
        equal([f.to_dict() for f in findings if f.severity != "info" and f.check != "page-status"], [], "lake is clean")
        check(before != after, "the line did change")


@case("resolve", "code wins: no plan:, the person is stamped, and the entry is kept-as-built or not-in-plan")
def _st_decide_code() -> None:
    rs = tool("resolve")
    with temp_dir() as tmp:
        lake = tmp / "lake"
        shutil.copytree(MERGED, lake)
        code, out = _decide(
            rs, lake,
            {"file": AUTH, "id": "BR-1", "pick": "code", "plan": PLAN_12, "who": "Sam Example", "date": "2026-11-19"},
            {"file": AUTH, "id": "BR-2", "pick": "match", "ref": "F-01.1", "who": "Sam Example", "date": "2026-11-19"},
            {"file": AUTH, "id": "VAL-1", "pick": "code", "who": "Sam Example", "date": "2026-11-19"})
        equal(code, 0, "exit code")
        block = _block(lake, AUTH, "BR-1")
        check("plan:" not in block and "confirmed: Sam Example, 2026-11-19" in block, "a new decision replaces plan:")
        equal([(e["outcome"], e["line"]) for e in out["entries"]],
              [("kept-as-built", "BR-1"), ("matched", "BR-2"), ("not-in-plan", "VAL-1")], "entries")
        check(out["entries"][0]["new"] == "A password has at least 12 characters", "kept-as-built carries the plan's text")


@case("resolve", "a whole page: pick plan writes plan: into its frontmatter and stamps nothing")
def _st_decide_page() -> None:
    rs = tool("resolve")
    with temp_dir() as tmp:
        lake = tmp / "lake"
        shutil.copytree(STARTER, lake)
        before = _read(lake / "features" / "notifications.md")
        code, _ = _decide(rs, lake, {"file": "features/notifications.md", "id": "", "pick": "plan",
                                     "plan": "remove (not in F-01, plan rev 1)", "who": "Sam Example",
                                     "date": "2026-11-18"})
        equal(code, 0, "exit code")
        after = _read(lake / "features" / "notifications.md")
        check("plan: remove (not in F-01, plan rev 1)" in after.split("\n---", 1)[0], "in the frontmatter")
        equal(after.replace("plan: remove (not in F-01, plan rev 1)\n", ""), before, "nothing else changed")
        code, out = _decide(rs, lake, {"file": "features/nope.md", "id": "", "pick": "plan", "plan": "x",
                                       "who": "a", "date": "d"})
        equal(code, 1, "a missing file is reported")


@case("resolve", "a plan: line's question shows both sides; \"keep the code\" removes plan: and adds kept-as-built")
def _st_keep_code() -> None:
    rs = tool("resolve")
    with temp_dir() as tmp:
        lake = tmp / "lake"
        shutil.copytree(MERGED, lake)
        # the person confirmed the plan earlier; now the line is open again for a second look
        page = lake / AUTH
        page.write_text(_read(page).replace("confirmed: Sam Example, 2026-11-18\n  plan:",
                                            "confirmed: needs-confirmation\n  plan:", 1), encoding="utf-8")
        qs = [q for q in rs.collect_questions(lake)["questions"] if q["claim"].startswith("BR-1 ")]
        equal(len(qs), 1, "one question")
        claim = qs[0]["claim"]
        check("The plan says: A password has at least 12 characters." in claim
              and "Build the plan, or keep the code?" in claim, "both sentences and the question")
        with quiet():
            rs.main(["--output-dir", str(lake), "--emit-questions", "--commit", "4d2e8a1"])
            rs.main(["--output-dir", str(lake), "--record", qs[0]["id"], "Keep the code, 8 is enough",
                     "Sam Example", "2026-11-20", "from memory"])
            equal(rs.main(["--output-dir", str(lake), "--apply"]), 0, "apply")
        block = _block(lake, AUTH, "BR-1")
        check("plan:" not in block and "confirmed: Sam Example, 2026-11-20" in block, "plan: gone, person stamped")
        check("A password has at least 8 characters" in block, "the sentence stands")
        check("| kept-as-built | BR-1 | F-01.2 | A password has at least 8 characters | "
              "A password has at least 12 characters |" in _read(lake / "prd" / "intake-changes.md"),
              "kept-as-built is in the change list")


# ══ lake_yaml: the git baseline check ══════════════════════════════════════════

def _git(root, *args):
    return subprocess.run(["git", "-C", str(root), "-c", "user.email=t@example.test", "-c", "user.name=t", *args],
                          capture_output=True, text=True).stdout.strip()


@case("lake_yaml", "baseline: reachable when the commit is in the repo, not when it is missing, 2 when none is recorded")
def _st_baseline() -> None:
    ly = tool("lake_yaml")
    with temp_dir() as tmp:
        repo = tmp / "repo"
        repo.mkdir()
        (repo / "a.txt").write_text("x", encoding="utf-8")
        _git(repo, "init", "-q")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-qm", "init")
        sha = _git(repo, "rev-parse", "HEAD")
        lake = tmp / "lake"
        shutil.copytree(STARTER, lake)
        text = _read(lake / "lake.yaml")
        (lake / "lake.yaml").write_text(text.replace('starter: "9f8e7d6"', f'starter: "{sha}"'), encoding="utf-8")
        with quiet() as out:
            code = ly.main(["baseline", "--lake", str(lake), "--repo", f"app={repo}", "--json"])
        equal(code, 0, "a commit that exists")
        check(json.loads(out.getvalue())["reachable"], "reachable")
        (lake / "lake.yaml").write_text(text, encoding="utf-8")      # 9f8e7d6 is not in this repo
        with quiet() as out:
            code = ly.main(["baseline", "--lake", str(lake), "--repo", f"app={repo}", "--json"])
        equal(code, 1, "a commit that is not in the repo")
        equal(json.loads(out.getvalue())["commits"][0]["reachable"], False, "named in the result")
        (lake / "lake.yaml").write_text(text.replace('  starter: "9f8e7d6"\n', "").replace("source_commits:", "source_commits: {}"),
                                        encoding="utf-8")
        with quiet():
            equal(ly.main(["baseline", "--lake", str(lake), "--repo", f"app={repo}"]), 2, "no commit recorded")
