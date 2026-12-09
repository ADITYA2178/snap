#!/usr/bin/env python3
"""Cases for contract 2.1.0: lake_yaml, ids, resolve (greenfield intake, Part A).

Loaded by selftest.py, which runs every sibling selftest_*.py.
"""

import subprocess

from selftest import case, check, equal, tool, quiet, temp_dir


def _write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _cfg(tmp, body):
    return _write(tmp / "snapct" / "config.yaml", body)


# ══ lake_yaml ═════════════════════════════════════════════════════════════════

@case("lake_yaml", "contract 2.1.0 writes use_case, plan_revision and planning.root; no commit needed")
def _gc_write_greenfield() -> None:
    ly = tool("lake_yaml")
    with temp_dir() as tmp:
        cfg = _cfg(tmp, 'project:\n  use_case: greenfield\npreferences:\n  planning_root: "../planning"\n')
        lake = tmp / "_snap-output" / "context"
        _write(lake / "prd" / "sources.md", "---\ntype: Source Register\nplan_revision: 3\n---\n")
        repo = tmp / "empty"            # a git repo with no commit
        repo.mkdir()
        subprocess.run(["git", "-C", str(repo), "init", "-q"], capture_output=True, check=True)
        with quiet() as out:
            code = ly.main(["write", "--lake", str(lake), "--repo", f"empty={repo}",
                            "--config", str(cfg)])
        equal(code, 0, "no commit is not an error")
        check("warning" not in out.getvalue(), "and greenfield gets no missing-commit warning")
        data = ly.load(lake)
        equal(data["contract"], "2.1.0", "contract")
        equal(data["use_case"], "greenfield", "use_case from config")
        equal(data["plan_revision"], "3", "plan_revision from prd/sources.md")
        equal(data["planning"], {"root": "planning"}, "planning.root relative to the workspace root")
        equal(data["source_commits"], {}, "empty source_commits")
        equal(data["branch"], "unknown", "branch unknown without a commit")
        text = (lake / "lake.yaml").read_text(encoding="utf-8")
        check("source_commits: {}" in text and "feature: { budget: 10000 }" in text, "written shape")


@case("lake_yaml", "plan_revision is read from a frontmatter key or a plain line; planning.root outside the workspace is omitted")
def _gc_plan_revision_forms() -> None:
    ly = tool("lake_yaml")
    with temp_dir() as tmp:
        lake = tmp / "lake"
        _write(lake / "prd" / "sources.md", "# Sources\n\nplan_revision: 7\n")
        equal(ly.plan_revision_from(lake), "7", "a plain line")
        _write(lake / "prd" / "sources.md", "# Sources\n")
        equal(ly.plan_revision_from(lake), "", "none recorded")
        cfg = _cfg(tmp, 'preferences:\n  planning_root: "/somewhere/else/entirely"\n')
        equal(ly.config_planning_root(cfg), "", "outside the workspace: omitted")
        cfg = _cfg(tmp, 'preferences:\n  planning_root: "../docs/plan"\n')
        equal(ly.config_planning_root(cfg), "docs/plan", "inside: relative to the workspace root")
        with quiet():
            ly.main(["write", "--lake", str(lake), "--config", str(cfg), "--use-case", "brownfield"])
        data = ly.load(lake)
        equal(data["use_case"], "brownfield", "--use-case wins")
        check(not data.get("plan_revision"), "no register, no plan_revision")


@case("lake_yaml", "upgrade 2.0.0 to 2.1.0 raises the default feature budget and keeps a custom one")
def _gc_budget_upgrade() -> None:
    ly = tool("lake_yaml")
    old = ('contract: "2.0.0"\nsnapct_version: "3.2.0"\ngenerated: 2026-10-01\nbranch: develop\n'
           'source_commits: {}\nlake_version: "0.1.0"\nstatus: baseline\nlast_verified: "not yet verified"\n'
           'verification_result: "not yet run"\nprofiles:\n  rules: { budget: 1500 }\n'
           '  feature: { budget: %s }\n  overview: { budget: 10000 }\n')
    for before, after in (("6000", "feature: { budget: 10000 }"), ("7500", "feature: { budget: 7500 }")):
        with temp_dir() as tmp:
            lake = tmp / "lake"
            _write(lake / "lake.yaml", old % before)
            with quiet():
                ly.main(["write", "--lake", str(lake), "--config", str(tmp / "none.yaml")])
            data = ly.load(lake)
            equal(data["contract"], "2.1.0", "contract upgraded")
            check(after in data["profiles"], f"budget {before} -> {after}")
            with quiet():                # a second write at 2.1.0 changes nothing
                ly.main(["write", "--lake", str(lake), "--config", str(tmp / "none.yaml")])
            check(after in ly.load(lake)["profiles"], "and a later write leaves it")
    with temp_dir() as tmp:              # a 2.1.0 lake with 6000 chosen by a person is kept
        lake = tmp / "lake"
        _write(lake / "lake.yaml", (old % "6000").replace('"2.0.0"', '"2.1.0"'))
        with quiet():
            ly.main(["write", "--lake", str(lake), "--config", str(tmp / "none.yaml")])
        check("feature: { budget: 6000 }" in ly.load(lake)["profiles"], "only the upgrade rule raises it")


# ══ ids ═══════════════════════════════════════════════════════════════════════

@case("ids", "PM references MQ-12 and F-01.4 are not read as IDs")
def _gc_ids_pm_refs() -> None:
    ids = tool("ids")
    found, _ = ids.scan_text("- Open question MQ-12 is tracked.\n  source: plan:fsd/f-01.md#F-01.4\n"
                             "See F-01.4 and MQ-12.\n")
    equal(found, [], "no IDs found in PM references")
    found, _ = ids.scan_text("- Q-3 stays an ID next to MQ-3 and F-01.4\n")
    equal([f[0] + "-" + str(f[1]) for f in found], ["Q-3"], "a real Q- ID beside them is still found")


# ══ resolve ═══════════════════════════════════════════════════════════════════

_PAGE = """---
type: Feature
---

## 5. Business rules

- BR-112 Refunds are allowed within 30 days of delivery
  feature: refunds
  source: services/refunds/validate.ts:41
  verified: a1b2c3d by snap-build (spec-refund-window)
  confirmed: needs-confirmation
  was: Refunds are allowed within 45 days of delivery
- BR-113 Refunds go to the original payment method
  feature: refunds
  source: plan:fsd/f-01.md#F-01.6
  verified: planned by snapct-intake
  confirmed: needs-confirmation
"""


def _plan_lake(tmp, with_commit=False):
    lake = tmp / "lake"
    _write(lake / "features" / "refunds.md", _PAGE)
    body = ('contract: "2.1.0"\nuse_case: greenfield\nplan_revision: 4\n'
            + ('source_commits:\n  app: "abc1234"\n' if with_commit else "source_commits: {}\n"))
    _write(lake / "lake.yaml", body)
    return lake


@case("resolve", "a line with was: raises a question that shows the old sentence next to the new one")
def _gc_rv_was_question() -> None:
    rv = tool("resolve")
    with temp_dir() as tmp:
        lake = _plan_lake(tmp)
        qs = {q["claim"].split()[0]: q for q in rv.find_open_questions(lake)}
        equal(sorted(qs), ["BR-112", "BR-113"], "planned and built needs-confirmation lines both reach the flow")
        check("30 days" in qs["BR-112"]["claim"] and "was: Refunds are allowed within 45 days" in qs["BR-112"]["claim"],
              "new sentence and was: shown together")
        check("was:" not in qs["BR-113"]["claim"], "a line with no was: shows none")
        text = rv.emit_questions(list(qs.values()), "plan-4")
        check("was: Refunds are allowed within 45 days" in text, "and the question file carries it")
        equal(rv.questions_commit(text), "plan-4", "the file's frontmatter commit reads back as plan-4")
        before = rv.question_id("features/refunds.md", "BR-112 Refunds are allowed within 30 days of delivery")
        equal(qs["BR-112"]["id"], before, "the id does not depend on was:")


@case("resolve", "applying a sign-off removes was:, and a line without was: is untouched")
def _gc_rv_was_removed() -> None:
    rv = tool("resolve")
    with temp_dir() as tmp:
        lake = _plan_lake(tmp)
        qfile = lake / "prd" / "open-questions.md"
        qs = rv.find_open_questions(lake)
        qfile.parent.mkdir(parents=True, exist_ok=True)
        qfile.write_text(rv.emit_questions(qs, "plan-4"), encoding="utf-8")
        for q in qs:
            rv.record_answer(qfile, q["id"], "Yes.", "Priya Nair", "2026-11-13", "from memory")
        with quiet() as out:
            code = rv.main(["--output-dir", str(lake), "--apply"])
        equal(code, 0, "exit code")
        page = (lake / "features" / "refunds.md").read_text(encoding="utf-8")
        check("was:" not in page, "was: removed")
        equal(page.count("confirmed: Priya Nair, 2026-11-13"), 2, "both lines signed off")
        check("BR-112 Refunds are allowed within 30 days of delivery" in page, "the sentence is left as it was")
        check("BR-113" in page and "  verified: planned by snapct-intake" in page, "the other line keeps its fields")


@case("resolve", "@plan-N stamps: accepted, stamped when the lake has no commit, skipped by --check-stale")
def _gc_rv_plan_stamp() -> None:
    rv = tool("resolve")
    ans = {"confirmed_by": "Sam Okafor", "date": "2026-11-13", "strength": "on authority"}
    equal(rv.confirmation_tag(ans, "plan-3"), "[CONFIRMED — Sam Okafor, 2026-11-13, @plan-3, on authority]",
          "stamp format")
    equal(rv.confirmation_tag(ans, "@plan-3"), "[CONFIRMED — Sam Okafor, 2026-11-13, @plan-3, on authority]",
          "an @ in front is not doubled")
    try:
        rv.confirmation_tag(ans, "")
        raise AssertionError("an empty commit must still be refused")
    except ValueError:
        pass
    with temp_dir() as tmp:
        lake = _plan_lake(tmp)
        equal(rv.default_commit(lake), "plan-4", "no lake commit: plan_revision from lake.yaml")
        equal(rv.default_commit(_plan_lake(tmp / "b", with_commit=True)), "",
              "a lake with a commit does not fall back")
        _write(lake / "features" / "x.md",
               "- FR-1 Something\n  [CONFIRMED — Sam, 2026-11-13, @plan-3, on authority]\n"
               "[CONFIRMED — Sam, 2026-11-13, @0adf6a5, on authority]\n")
        found = [c["commit"] for c in rv.find_confirmations(lake) if c["file"] == "features/x.md"]
        equal(found, ["plan-3", "0adf6a5"], "the stamp parses")
        stale = rv.check_stale(lake, "ffff999")
        equal([c["commit"] for c in stale], ["0adf6a5"], "only the commit stamp can be stale")
        # marker flow end to end with no --commit
        _write(lake / "features" / "y.md", "- A thing is true [NEEDS HUMAN INPUT]\n")
        qfile = lake / "prd" / "open-questions.md"
        with quiet():
            rv.main(["--output-dir", str(lake), "--emit-questions"])
        text = qfile.read_text(encoding="utf-8")
        check('source_commit: "plan-4"' in text, "emit stamps plan-4 when the lake has no commit")
        qid = next(q["id"] for q in rv.find_open_questions(lake) if q["file"] == "features/y.md")
        rv.record_answer(qfile, qid, "Yes", "Sam Okafor", "2026-11-13", "from memory")
        with quiet():
            code = rv.main(["--output-dir", str(lake), "--apply"])
        equal(code, 0, "apply does not refuse")
        check("[CONFIRMED — Sam Okafor, 2026-11-13, @plan-4, on authority]" in
              (lake / "features" / "y.md").read_text(encoding="utf-8"), "stamped with @plan-4")
