"""Cases for the greenfield (contract 2.1.0) additions to check_lake.py.

Loaded by selftest.py, which registers every selftest_*.py beside it.
"""
from __future__ import annotations

import json
from pathlib import Path

from selftest import case, check, equal, tool, quiet, temp_copy, temp_dir, LAKES, FIXTURES  # noqa: F401

PLANNED = "planned by snapct-intake"
BUILT = "a1b2c3d by snap-build (spec-refund-window)"


def _line(ident, text, source, verified, confirmed="needs-confirmation", extra=()):
    out = [f"- {ident} {text}", "  feature: refunds", f"  source: {source}",
           f"  verified: {verified}", f"  confirmed: {confirmed}"]
    out += [f"  {e}" for e in extra]
    return "\n".join(out)


def _page(lines5="", lines6="", fm_extra="", sec4_extra="", rules="BR-1"):
    return f"""---
type: Feature
title: "Refunds"
slug: refunds
status: proposed
owner: needs-confirmation
{fm_extra}---

# Refunds

## 1. Purpose and scope

Refunds.

## 2. Who uses it

| Persona | What |
|---|---|
| Buyer | Ask |

## 3. Feature journeys

None recorded.

## 4. Functional requirements

#### FR-1: Refund an order
A buyer can ask for a refund.

**Consequences (testable):**
- The refund is recorded.

{sec4_extra}
Rules: {rules}

## 5. Business rules this feature owns

{lines5}

## 6. Critical validations

{lines6}

## 7. Critical scenarios

None recorded.

## 9. Exceptions and error handling

None recorded.

## 11. Entry points and modules

None recorded — not built yet.

## 12. Open questions

None recorded.
"""


def _lake(tmp: Path, page: str, index: str = "", lake_yaml: str = "") -> Path:
    lake = tmp / "lake"
    (lake / "features").mkdir(parents=True)
    (lake / "prd").mkdir()
    (lake / "features" / "refunds.md").write_text(page, encoding="utf-8")
    if index:
        (lake / "prd" / "index.md").write_text(index, encoding="utf-8")
    if lake_yaml:
        (lake / "lake.yaml").write_text(lake_yaml, encoding="utf-8")
    return lake


def _run(lake: Path, kind: str, **kw):
    findings, stats = tool("check_lake").check_lake(lake, None, None, **kw)
    return [f for f in findings if f.check == kind], findings, stats


BR_PLANNED = _line("BR-1", "Refunds are allowed within 45 days.", "plan:fsd/f-01.md#F-01.4", PLANNED)


# ── A1: planned lines ─────────────────────────────────────────────────────────

@case("check_lake", "a planned line (`verified: planned by <tool>`) passes line-fields")
def _gf_planned_ok() -> None:
    with temp_dir() as tmp:
        lake = _lake(tmp, _page(BR_PLANNED))
        bad, _, stats = _run(lake, "line-fields")
        equal([f.message for f in bad], [], "no line-fields finding")
        equal(stats["rule_lines"], 1, "the line was read")


@case("check_lake", "a malformed verified value still fails, and the message names both forms")
def _gf_verified_still_checked() -> None:
    with temp_dir() as tmp:
        lake = _lake(tmp, _page(_line("BR-1", "x.", "a.js:1", "planned")))
        bad, _, _ = _run(lake, "line-fields")
        equal(len(bad), 1, "one finding")
        equal(bad[0].severity, "critical", "critical")
        check("planned by" in bad[0].message, bad[0].message)


@case("check_lake", "--stale skips planned lines: no finding, not counted as checked")
def _gf_stale_skips_planned() -> None:
    import subprocess
    with temp_dir() as tmp:
        repo = tmp / "repo"
        repo.mkdir()
        (repo / "a.js").write_text("x\n")
        for cmd in (["init", "-q"], ["add", "."], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "i"]):
            subprocess.run(["git", "-C", str(repo), *cmd], check=True, capture_output=True)
        page = _page(BR_PLANNED + "\n\n" + _line(
            "BR-2", "Built rule.", "a.js:1", "deadbee by snap-build (spec-x)"), rules="BR-1 BR-2")
        lake = _lake(tmp, page)
        stale, _, stats = _run(lake, "stale", stale=True, roots=[repo])
        equal(stats["stale_checked"], 1, "only the built line is checked")
        equal(len(stale), 1, "and it is stale (commit unknown)")
        check("BR-2" in stale[0].message and "BR-1" not in stale[0].message, stale[0].message)


# ── A4: was / origin ──────────────────────────────────────────────────────────

@case("check_lake", "`was:` and `origin:` are accepted on a built line")
def _gf_was_origin_ok() -> None:
    with temp_dir() as tmp:
        lines = _line("BR-1", "Refunds within 30 days.", "services/r.ts:41", BUILT,
                      extra=["was: Refunds are allowed within 45 days.", "origin: snap-build (spec-refund-window)"])
        lake = _lake(tmp, _page(lines))
        findings = _run(lake, "x")[1]
        equal([f.message for f in findings if f.check in ("line-fields", "line-was")], [], "quiet")


@case("check_lake", "`was:` on a planned line is a finding; `origin:` on a planned line is not")
def _gf_was_on_planned() -> None:
    with temp_dir() as tmp:
        lines = _line("BR-1", "x.", "plan:a.md#F-01.1", PLANNED, extra=["was: old sentence"])
        lake = _lake(tmp, _page(lines))
        bad, _, _ = _run(lake, "line-was")
        equal(len(bad), 1, "one finding")
        equal(bad[0].severity, "warning", "warning")
        check("BR-1" in bad[0].message and "planned" in bad[0].message, bad[0].message)
        lines = _line("BR-1", "x.", "plan:a.md#F-01.1", PLANNED, extra=["origin: snap-build (spec-y)"])
        lake2 = _lake(tmp / "..", _page(lines)) if False else None
    with temp_dir() as tmp:
        lines = _line("BR-1", "x.", "plan:a.md#F-01.1", PLANNED, extra=["origin: snap-build (spec-y)"])
        bad, _, _ = _run(_lake(tmp, _page(lines)), "line-was")
        equal(bad, [], "origin alone is fine")


@case("check_lake", "an empty `was:` or `origin:` value is a critical line-fields finding")
def _gf_empty_fields() -> None:
    with temp_dir() as tmp:
        lines = _line("BR-1", "x.", "a.js:1", BUILT, extra=["was:", "origin:"])
        bad, _, _ = _run(_lake(tmp, _page(lines)), "line-fields")
        equal(len(bad), 2, "both flagged")


# ── A4a: frontmatter ──────────────────────────────────────────────────────────

@case("check_lake", "page frontmatter `ref`, `release`, `origin` are accepted; a malformed one warns")
def _gf_frontmatter() -> None:
    with temp_dir() as tmp:
        fm = "ref: F-01\nrelease: Release 1\norigin: snapct-intake\n"
        _, findings, _ = _run(_lake(tmp, _page(BR_PLANNED, fm_extra=fm)), "x")
        equal([f.message for f in findings if f.check in ("page-frontmatter", "line-fields", "frontmatter")], [], "quiet")
    with temp_dir() as tmp:
        fm = "ref: feature one\norigin: somebody\n"
        bad, _, _ = _run(_lake(tmp, _page(BR_PLANNED, fm_extra=fm)), "page-frontmatter")
        equal(len(bad), 2, "ref and origin")
        equal({f.severity for f in bad}, {"warning"}, "warnings, never critical")


# ── Companion docs ────────────────────────────────────────────────────────────

@case("check_lake", "prd/sources.md and prd/intake-changes.md are companion docs, not disk-orphans")
def _gf_companions() -> None:
    cl = tool("check_lake")
    check("prd/sources.md" in cl.COMPANION_DOCS and "prd/intake-changes.md" in cl.COMPANION_DOCS, "listed")
    with temp_copy(LAKES / "v2") as lake:
        for name in ("sources.md", "intake-changes.md"):
            (lake / "prd" / name).write_text("---\ntype: Source Register\n---\n\n# x\n", encoding="utf-8")
        bad, _, _ = _run(lake, "disk-orphan")
        equal(bad, [], "no orphan finding")


# ── A6: budget ────────────────────────────────────────────────────────────────

@case("check_lake", "the feature budget default is 10,000 when lake.yaml names none")
def _gf_budget_default() -> None:
    cl = tool("check_lake")
    equal(cl.DEFAULT_BUDGETS["feature"], 10000, "default")
    with temp_dir() as tmp:
        filler = "\n".join(f"Sentence number {i} of filler text for sizing." for i in range(260))
        big = _page(BR_PLANNED, sec4_extra="\n".join([filler] * 2))
        lake = _lake(tmp, big)
        bad, _, stats = _run(lake, "budget", budgets=True)
        check(stats["feature_profile_max_tokens"] > 6000, f"page is over the old budget ({stats['feature_profile_max_tokens']})")
        equal(bad, [], "but inside the new one")


# ── A8: --deps ────────────────────────────────────────────────────────────────

HEAD = "| Feature | Ref | Release | FSD | Depends on | Used by |\n|---|---|---|---|---|---|\n"


def _index(rows: str) -> str:
    return ("---\ntype: PRD Index\ntitle: x\n---\n\n# Requirements\n\n## Feature dependencies\n\n" + HEAD + rows + "\n")


def _deps(rows: str):
    with temp_dir() as tmp:
        lake = _lake(tmp, _page(BR_PLANNED), index=_index(rows))
        _, findings, stats = _run(lake, "x", deps=True)
        return [f for f in findings if f.check.startswith("deps-")], stats


@case("check_lake", "--deps: a clean table gives no findings; `—` means none")
def _gf_deps_clean() -> None:
    found, stats = _deps("| Products | F-01 | Release 1 | has-fsd | F-02 | — |\n"
                         "| Catalogue | F-02 | Release 1 | has-fsd | — | F-01 |\n")
    equal([f.message for f in found], [], "quiet")
    equal(stats["deps_features"], 2, "two rows")
    equal(stats["deps_edges"], 1, "one dependency")


@case("check_lake", "--deps: a reference to an unknown F-nn warns")
def _gf_deps_unknown() -> None:
    found, _ = _deps("| Products | F-01 | Release 1 | has-fsd | F-02, F-99 | — |\n"
                     "| Catalogue | F-02 | Release 1 | has-fsd | — | F-77 |\n")
    equal(sorted(f.check for f in found), ["deps-unknown", "deps-unknown"], "Depends on and Used by")
    check(all(f.severity == "warning" for f in found), "warnings")
    check(any("F-99" in f.message for f in found) and any("F-77" in f.message for f in found), "named")


@case("check_lake", "--deps: a cycle (and a self-dependency) warns once each")
def _gf_deps_cycle() -> None:
    found, _ = _deps("| A | F-01 | Release 2 | has-fsd | F-02 | — |\n"
                     "| B | F-02 | Release 2 | has-fsd | F-03 | — |\n"
                     "| C | F-03 | Release 2 | has-fsd | F-01 | — |\n"
                     "| D | F-04 | Release 2 | has-fsd | F-04 | — |\n")
    cyc = [f for f in found if f.check == "deps-cycle"]
    equal(len(cyc), 2, "two cycles")
    check(any("F-01 -> F-02 -> F-03 -> F-01" in f.message for f in cyc), [f.message for f in cyc])
    check(any("F-04 -> F-04" in f.message for f in cyc), "self-dependency")


@case("check_lake", "--deps: a feature with an FSD depending on a no-fsd feature warns, whatever the release")
def _gf_deps_no_fsd() -> None:
    found, _ = _deps("| Products | F-01 | Release 1 | has-fsd | F-12 | — |\n"
                     "| Reports | F-02 | — | has-fsd | F-12 | — |\n"
                     "| Exports | F-03 | MVP | no-fsd | F-12 | — |\n"
                     "| Roles | F-12 | — | no-fsd | — | F-01, F-02, F-03 |\n")
    equal([f.check for f in found], ["deps-no-fsd", "deps-no-fsd"], "F-01 and F-02; not F-03")
    check("F-01" in found[0].message and "F-12" in found[0].message, found[0].message)
    check("F-02" in found[1].message, "no release needed")


@case("check_lake", "--deps: no table (brownfield) gives no findings; without the flag nothing runs")
def _gf_deps_absent() -> None:
    with temp_copy(LAKES / "v2") as lake:
        _, findings, stats = _run(lake, "x", deps=True)
        equal([f for f in findings if f.check.startswith("deps-")], [], "none")
        equal(stats["deps_table"], False, "recorded as absent")
    with temp_dir() as tmp:
        lake = _lake(tmp, _page(BR_PLANNED), index=_index("| A | F-01 | Release 1 | has-fsd | F-09 | — |\n"))
        _, findings, stats = _run(lake, "x")
        check("deps_table" not in stats and not [f for f in findings if f.check.startswith("deps-")], "opt-in")


# ── --coverage / --signoff ────────────────────────────────────────────────────

def _mixed_page() -> str:
    lines5 = "\n\n".join([
        BR_PLANNED,
        _line("BR-2", "Built.", "a.ts:1", "a1b2c3d by snap-build (spec-x)"),
        _line("BR-3", "Changed.", "a.ts:9", "a1b2c3d by snap-build (spec-x)", extra=["was: Old."]),
        _line("BR-4", "Created.", "a.ts:20", "a1b2c3d by snap-build (spec-x)", extra=["origin: snap-build (spec-x)"]),
    ])
    return _page(lines5, rules="BR-1 BR-2 BR-3 BR-4")


@case("check_lake", "--coverage counts lines per feature as info, never failures")
def _gf_coverage() -> None:
    with temp_dir() as tmp:
        lake = _lake(tmp, _mixed_page())
        cov, findings, stats = _run(lake, "coverage", coverage=True)
        equal(stats["coverage"]["refunds"], {"total": 4, "planned": 1, "built": 3, "was": 1, "origin": 1, "plan": 0}, "counts")
        equal({f.severity for f in cov}, {"info"}, "info only")
        _, findings2, stats2 = _run(lake, "x")
        check("coverage" not in stats2, "opt-in")


@case("check_lake", "--signoff lists origin: snap-build lines, was: lines and snap-build pages")
def _gf_signoff() -> None:
    with temp_dir() as tmp:
        lake = _lake(tmp, _mixed_page().replace("owner: needs-confirmation\n", "owner: needs-confirmation\norigin: snap-build\n"))
        so, _, stats = _run(lake, "signoff", signoff=True)
        kinds = sorted((i["kind"], i.get("id", "")) for i in stats["signoff"])
        equal(kinds, [("origin", "BR-4"), ("page", ""), ("was", "BR-3")], "the three items")
        equal(stats["signoff_count"], 3, "count")
        check(all(i["feature"] == "refunds" for i in stats["signoff"]), "with their feature")
        check(any("Old." in f.message for f in so), "the was text is shown")
        equal({f.severity for f in so}, {"info"}, "info")
    with temp_dir() as tmp:
        _, _, stats = _run(_lake(tmp, _page(BR_PLANNED)), "x", signoff=True)
        equal(stats["signoff_count"], 0, "nothing waiting")


@case("check_lake", "the CLI flags --deps --coverage --signoff run and --json carries their stats")
def _gf_cli() -> None:
    cl = tool("check_lake")
    with temp_dir() as tmp:
        lake = _lake(tmp, _mixed_page(), index=_index("| A | F-01 | Release 1 | has-fsd | F-02 | — |\n"))
        with quiet() as out:
            code = cl.main(["--output-dir", str(lake), "--deps", "--coverage", "--signoff", "--json"])
        data = json.loads(out.getvalue())
        equal(code, 0, "no critical finding")
        check({"coverage", "signoff", "deps_table"} <= set(data["stats"]), "stats present")
        check(any(f["check"] == "deps-unknown" for f in data["findings"]), "deps finding reported")
        with quiet() as out:
            cl.main(["--output-dir", str(lake), "--deps", "--coverage", "--signoff"])
        check("waiting for sign-off  : 2" in out.getvalue() and "refunds: 4 lines" in out.getvalue(), "text report")


# ── A7: lake.yaml 2.1.0, Open question 3 ──────────────────────────────────────

LAKE_YAML_21 = """contract: "2.1.0"
snapct_version: "3.4.0"
generated: 2026-11-13
branch: unknown
use_case: greenfield
plan_revision: 3
planning:
  root: ../planning
source_commits: {}
lake_version: "0.1.0"
status: baseline
features: features/
profiles:
  rules: { budget: 1500 }
  feature: { budget: 10000 }
  overview: { budget: 10000, files: [prd/index.md, prd/personas/, prd/product-journeys/, prd/product-rules.md, prd/nfr.md] }
  requirements: { files: [overview, features/] }
"""


@case("check_lake", "a 2.1.0 lake.yaml (use_case, plan_revision, planning, empty source_commits) raises nothing; 2.0.0 still passes")
def _gf_lake_yaml_21() -> None:
    cl = tool("check_lake")
    with temp_dir() as tmp:
        lake = _lake(tmp, _page(BR_PLANNED), lake_yaml=LAKE_YAML_21)
        _, findings, stats = _run(lake, "x", budgets=True)
        equal([f.check for f in findings if f.check not in ("index-missing", "orphan-ids")], [], "nothing else")
        check(all("FR-" in f.message for f in findings if f.check == "orphan-ids"), "orphan-ids is the no-index FR heading, as before")
        equal(cl.read_profiles(lake)["feature"]["budget"], 10000, "profiles still read")
    findings, _ = cl.check_lake(LAKES / "v2", None, None, budgets=True, deps=True, coverage=True, signoff=True)
    equal([f.to_dict() for f in findings if f.severity != "info"], [], "the 2.0.0 fixture is unchanged")


@case("check_lake", "tables inside section 4 (and PM refs like F-01.4, MQ-12) are ignored by the line checks")
def _gf_tables_in_section4() -> None:
    table = ("**Validation per field type**\n\n| Field type | Rule |\n|---|---|\n"
             "| Text | at most 200 characters (F-01.4) |\n"
             "|   source: x | MQ-12 to be confirmed |\n"
             "  feature: other\n")
    with temp_dir() as tmp:
        idx = ("---\ntype: PRD Index\ntitle: x\n---\n\n# x\n")
        lake = _lake(tmp, _page(BR_PLANNED, sec4_extra=table), index=idx)
        _, findings, stats = _run(lake, "x")
        bad = [f for f in findings if f.check in ("line-fields", "line-prefix", "fr-shape")
               or (f.check == "orphan-ids" and ("F-01" in f.message or "MQ-12" in f.message or "VAL-" in f.message))]
        equal([f.message for f in bad], [], "tables add no lines and no IDs")
        equal(stats["rule_lines"], 1, "only the real line")
