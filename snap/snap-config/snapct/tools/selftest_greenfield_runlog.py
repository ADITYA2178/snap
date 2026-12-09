"""
selftest_greenfield_runlog.py — cases for the greenfield track in run_log.py and the
state.yaml template. Registered through selftest.py's `case` decorator.
"""

from __future__ import annotations

import re

from selftest import HERE, case, check, equal, tool

STATE_TEMPLATE = HERE.parent / "state.yaml"
INTAKE_TASKS = ["intake-0", "intake-1a", "intake-1b", "intake-1c", "intake-1e",
                "intake-2-cov", "intake-2c", "intake-2f", "intake-2d", "intake-2e", "intake-3", "intake-4"]


def _track_block(text: str, track: str) -> str:
    """The lines of one top-level track in state.yaml (no YAML library in the stdlib)."""
    match = re.search(r"^%s:\n(.*?)(?=^\S)" % re.escape(track), text, re.M | re.S)
    check(match is not None, f"state.yaml has no `{track}:` track")
    return match.group(1)


@case("run_log", "the intake track is accepted for phase and task events")
def _rl_intake_track() -> None:
    rl = tool("run_log")
    for event in ("started", "completed", "skipped"):
        rl.validate({"kind": "phase", "phase": "intake", "event": event})
    for task_id in INTAKE_TASKS:
        rl.validate({"kind": "task", "id": task_id, "event": "completed", "track": "intake"})


@case("run_log", "an intake task event with a track outside the vocabulary is still refused")
def _rl_intake_unknown_track() -> None:
    rl = tool("run_log")
    try:
        rl.validate({"kind": "task", "id": "intake-0", "event": "started", "track": "planning"})
    except rl.Refused:
        return
    raise AssertionError("an unknown track name must be refused")


@case("run_log", "state.yaml ships the intake track with its twelve tasks in order")
def _state_intake_track() -> None:
    text = STATE_TEMPLATE.read_text(encoding="utf-8")
    block = _track_block(text, "intake")
    ids = re.findall(r'- id: "([^"]+)"', block)
    equal(ids, INTAKE_TASKS, "intake task ids")
    known = set(re.findall(r'- id: "([^"]+)"', text))
    for dep_list in re.findall(r"depends_on: \[([^\]]*)\]", block):
        for dep in re.findall(r'"([^"]+)"', dep_list):
            check(dep in known, f"intake depends_on names a task that does not exist: {dep}")


@case("run_log", "verification waits on intake-4, so a greenfield lake cannot verify before intake")
def _state_verify_waits_on_intake() -> None:
    text = STATE_TEMPLATE.read_text(encoding="utf-8")
    block = _track_block(text, "verification")
    first = re.search(r'id: "verify-1".*?depends_on: \[([^\]]*)\]', block, re.S)
    check(first is not None and "intake-4" in first.group(1),
          "verify-1 must depend on intake-4; prd-4 and arch-4 are skipped in greenfield")


@case("run_log", "config.yaml defines planning_root with no default value")
def _config_planning_root() -> None:
    cfg = (HERE.parent / "config.yaml").read_text(encoding="utf-8")
    match = re.search(r'^\s*planning_root:\s*(.*)$', cfg, re.M)
    check(match is not None, "planning_root is not defined")
    equal(match.group(1).split("#")[0].strip(), '""', "planning_root must ship empty")
