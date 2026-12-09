"""Cases for page_status.py: a feature page's status is worked out from its lines."""
from pathlib import Path

from selftest import case, check, equal, tool, quiet, temp_copy, LAKES

GREENFIELD = LAKES / "greenfield"
PAGE = "features/room-setup.md"


def _verified_lines(lake: Path, rel: str, n: int, value: str) -> None:
    """Rewrite the first n `verified: planned by snapct-intake` lines to `value`."""
    path = lake / rel
    text = path.read_text(encoding="utf-8")
    for _ in range(n):
        text = text.replace("verified: planned by snapct-intake", f"verified: {value}", 1)
    path.write_text(text, encoding="utf-8")


def _status(lake: Path, rel: str = PAGE) -> str:
    for line in (lake / rel).read_text(encoding="utf-8").splitlines():
        if line.startswith("status:"):
            return line.split(":", 1)[1].strip()
    return ""


def _planned(lake: Path) -> int:
    return (lake / PAGE).read_text(encoding="utf-8").count("verified: planned by snapct-intake")


@case("page_status", "derive: proposed, in-progress, built, verified")
def _derive() -> None:
    cl = tool("check_lake")
    d = cl.derive_page_status
    equal(d({"planned": 5, "built": 0, "built_by_snap_build": 0}), "proposed", "nothing built")
    equal(d({"planned": 0, "built": 0, "built_by_snap_build": 0}), "proposed", "no state at all")
    equal(d({"planned": 3, "built": 2, "built_by_snap_build": 2}), "in-progress", "part built")
    equal(d({"planned": 0, "built": 4, "built_by_snap_build": 1}), "built", "builder only")
    equal(d({"planned": 0, "built": 4, "built_by_snap_build": 0}), "verified", "SnapCT checked all")


@case("page_status", "an intake lake is proposed and apply changes nothing")
def _intake() -> None:
    ps = tool("page_status")
    with temp_copy(GREENFIELD) as lake:
        result = ps.apply(lake)
        equal(result["features"]["room-setup"]["derived"], "proposed", "every line planned")
        equal(result["changed"], [], "already right")


@case("page_status", "part built by snap-build is in-progress; all built is built; refresh makes it verified")
def _lifecycle() -> None:
    ps, cl = tool("page_status"), tool("check_lake")
    with temp_copy(GREENFIELD) as lake:
        _verified_lines(lake, PAGE, 3, "a1b2c3d by snap-build (spec-room-create)")
        with quiet():
            findings, _ = cl.check_lake(lake, None, None)
        check(any(f.check == "page-status" for f in findings),
              "check_lake warns while the stored status is out of date")
        ps.apply(lake)
        equal(_status(lake), "in-progress", "some built, some planned")
        _verified_lines(lake, PAGE, _planned(lake), "a1b2c3d by snap-build (spec-room-rest)")
        ps.apply(lake)
        equal(_status(lake), "built", "nothing planned, builder only")
        path = lake / PAGE
        path.write_text(path.read_text(encoding="utf-8").replace(
            "by snap-build (spec-room-create)", "by refresh").replace(
            "by snap-build (spec-room-rest)", "by refresh"), encoding="utf-8")
        ps.apply(lake)
        equal(_status(lake), "verified", "refresh checked every line")
        with quiet():
            findings, _ = cl.check_lake(lake, None, None)
        equal([f.message for f in findings if f.check == "page-status"], [], "quiet once applied")


@case("page_status", "a 2.0.0 lake is not checked; lake_yaml write upgrades it and sets the status")
def _upgrade() -> None:
    cl, ly = tool("check_lake"), tool("lake_yaml")
    with temp_copy(LAKES / "v2") as lake:
        with quiet():
            findings, _ = cl.check_lake(lake, None, None)
        equal([f for f in findings if f.check == "page-status"], [], "2.0.0 keeps its old meaning")
        with quiet():
            code = ly.main(["write", "--lake", str(lake), "--use-case", "brownfield"])
        equal(code, 0, "write ok")
        equal(_status(lake, "features/checkout.md"), "verified", "first-build lines were read by SnapCT")
        with quiet():
            findings, _ = cl.check_lake(lake, None, None)
        equal([f.message for f in findings if f.check == "page-status"], [], "and the 2.1.0 lake is quiet")


@case("page_status", "check_lake warns on a status that is not one of the four")
def _unknown_value() -> None:
    cl = tool("check_lake")
    with temp_copy(GREENFIELD) as lake:
        path = lake / PAGE
        path.write_text(path.read_text(encoding="utf-8").replace(
            "status: proposed", "status: done", 1), encoding="utf-8")
        with quiet():
            findings, _ = cl.check_lake(lake, None, None)
        bad = [f for f in findings if f.check == "page-status"]
        check(bad and "not one of" in bad[0].message, f"names the bad value: {bad}")
