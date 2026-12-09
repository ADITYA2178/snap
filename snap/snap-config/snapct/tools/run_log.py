#!/usr/bin/env python3
"""
run_log.py — the run log: an append-only record of what a build actually did.

`state.yaml` says where a run IS. Nothing said what it DID. The CMS3 engagement
recovered its most useful findings — a scan agent writing into the target repo, a
refresher deleting edges it could not compute, three endpoints missing from a
[VERIFIED] inventory — by reading prose after the fact, because no structured
record existed. This is that record.

Not an extension of state.yaml. That file is parsed by the CLI and by hooks on
every invocation: it must stay small, must stay valid YAML, and a parse error
there breaks resume for the whole run. An audit stream is append-only, unbounded,
and never wants to be loaded whole. Different files.

    .snapct/run-log.jsonl        one JSON object per line, append-only, never rewritten

WHO WRITES IT

This script, and nothing else. Carter accumulates events and calls `append` at
task boundaries — where he is already writing state.yaml — so a CMS3-shaped run
costs a handful of calls rather than a hundred. An LLM emitting structured records
straight into an append-only file is the "deterministic work living in a prompt"
pattern 3.0.0 spent its cycle removing, and a malformed line here is permanent.

Two exceptions flush immediately rather than waiting for the boundary: anything
exceptional (a fallback, a gate, a check_lake critical, an invalidated
confirmation) and anything before a risky operation. Those are the events you
cannot afford to lose to a crash, and they are rare enough to cost nothing.

WHAT A RUN IS

One build of one lake — `init` (or `reset`) through to a verified lake, stable
across every session in between. Every event carries two ids:

    run_id       stable for the whole build; what sizing aggregates over
    session_id   new each session; what lets a report say "this happened in
                 session 7, after a two-day gap"

One log file per lake. A `reset` and rebuild starts a NEW run_id in the SAME
file: the discarded work stays in the record, correctly, and readers filter to
the current run rather than claiming a phase ran twice.

THE ENVELOPE IS NOT THE CALLER'S TO WRITE

Callers supply `kind` and that kind's fields. This script stamps `ts`, `run_id`
and `session_id` itself. A caller cannot backdate an event, attribute it to
another run, or omit the ids — which is most of what would make a log
unaggregatable, removed mechanically rather than by instruction.

SCHEMA — version 1

Every log opens with a schema record, written by `start-run`:

    {"ts":"…","kind":"schema","version":1,"snapct_version":"3.0.0","run_id":"…"}

Rules, so a year of logs stays readable together:

  - Additive changes only within a version. A new optional field is fine;
    renaming or removing one is a version bump.
  - `kind` is a closed set. An unknown kind is refused, never written.
  - Fields are a closed set per kind. An undeclared field is refused — a field
    whose value is "whatever seemed relevant" cannot be aggregated later, which
    is the whole reason for fixing this now.
  - Every event carries enough context to be read cold. Runs happen about
    monthly; nobody reviewing one remembers it. A fallback event saying only
    {"tool":"entry_points.py"} is useless a month later, so `reason` and `took`
    are required rather than optional.

CLIENT-SAFE BY CONSTRUCTION

Events carry identifiers, paths, counts and reasons. Never file contents, code
excerpts, or the text of a conversation — the same rule pii-log.md already
follows, applied to the run record. Two mechanical guards, because "don't paste
code in here" is an instruction and instructions drift:

  - No string value may contain a newline or control character. A multi-line
    string is a blob, and a blob is where an excerpt hides.
  - No string value may exceed 500 characters. Identifiers, paths and reasons
    fit comfortably; a function body does not.

Neither is a security boundary. They are the shape of the data, enforced.

KINDS

    schema     version, snapct_version, run_id
    session    event(started|ended)                    [+ snapct_version, agent]
    phase      phase, event(started|completed|skipped)          [+ tasks, note]
    task       id, event(started|completed|failed|skipped|resumed)   [+ metrics,
                                                                       name, track]
    dispatch   agent                       [+ model, shard, files, tokens, elapsed_ms]
    gate       at, asked, answered                            [+ kept, skipped]
    decision   question, answer, who(operator|carter)
    fallback   tool, reason, took
    skipped    id, reason
    script     cmd, exit                    [+ critical, warnings, findings, took_ms]

`skipped`, `fallback` and `gate` carry as much diagnostic value as `completed`,
and they are exactly what is missing today. What did not happen is a first-class
event kind here.

USAGE

    python run_log.py start-run --root . [--reason init|reset]   # prints run_id
    python run_log.py start-session --root .                     # prints session_id
    python run_log.py append --root . --session <id>             # events on stdin
    python run_log.py read --root . [--run <id>|--all] [--kind task,gate] [--limit N]
    python run_log.py runs --root .
    python run_log.py --self-test

`append` reads a JSON array or JSONL from stdin and validates every event before
opening the file. One bad event writes nothing at all: a partial batch is worse
than a rejected one, because the rejection is visible.

    echo '[{"kind":"task","id":"arch-2d","event":"completed"}]' \\
        | python run_log.py append --root . --session s-20260905-1a2b3c

Requirements: Python 3.8+, no external dependencies — the same floor the rest of
snapct/tools/ holds to.

Exit codes:
    0  wrote (or read) cleanly
    1  an event was refused, or the log is missing where one was required
    2  could not run (no log directory could be made, unreadable file)
"""

from __future__ import annotations

import argparse
import json
import os
import secrets
import sys
import tempfile
import time
from typing import Any, Dict, Iterator, List, Optional, Set, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))

SCHEMA_VERSION = 1
LOG_DIR = ".snapct"
LOG_NAME = "run-log.jsonl"

# The envelope. Stamped by this script on every event, never accepted from a caller.
ENVELOPE = ("ts", "run_id", "session_id")

# A string long enough to hold a path, an id or a sentence of reasoning, and short
# enough that a pasted function body will not fit. See CLIENT-SAFE above.
MAX_STR = 500

TRACKS = ("discovery", "intake", "prd", "architecture", "modules", "verification", "how-tos")

# kind -> (required fields, optional fields), each field mapped to its type.
# Types: "str", "int", "obj". Adding an optional field here is an additive change;
# renaming or removing one is a schema version bump.
KINDS: Dict[str, Tuple[Dict[str, str], Dict[str, str]]] = {
    "schema": (
        {"version": "int", "snapct_version": "str", "run_id": "str"},
        {"reason": "str"},
    ),
    "session": (
        {"event": "str"},
        {"snapct_version": "str", "agent": "str"},
    ),
    "phase": (
        {"phase": "str", "event": "str"},
        {"tasks": "int", "note": "str"},
    ),
    "task": (
        {"id": "str", "event": "str"},
        {"metrics": "obj", "name": "str", "track": "str"},
    ),
    "dispatch": (
        {"agent": "str"},
        {"model": "str", "shard": "str", "files": "int",
         "tokens": "obj", "elapsed_ms": "int"},
    ),
    "gate": (
        {"at": "str", "asked": "str", "answered": "str"},
        {"kept": "int", "skipped": "int"},
    ),
    "decision": (
        {"question": "str", "answer": "str", "who": "str"},
        {},
    ),
    "fallback": (
        {"tool": "str", "reason": "str", "took": "str"},
        {},
    ),
    "skipped": (
        {"id": "str", "reason": "str"},
        {},
    ),
    "script": (
        {"cmd": "str", "exit": "int"},
        {"critical": "int", "warnings": "int", "findings": "int", "took_ms": "int"},
    ),
}

# Closed vocabularies, checked by (kind, field). A typo in an event verb is
# invisible in aggregate — "complete" and "completed" simply split a count in two.
ENUMS: Dict[Tuple[str, str], Set[str]] = {
    ("session", "event"): {"started", "ended"},
    ("phase", "event"): {"started", "completed", "skipped"},
    ("phase", "phase"): set(TRACKS),
    ("task", "event"): {"started", "completed", "failed", "skipped", "resumed"},
    ("task", "track"): set(TRACKS),
    ("decision", "who"): {"operator", "carter"},
}

# `metrics` mirrors the state.yaml block, which is contractual as of the
# instrumentation fix — same field names, same shapes, so the two records agree.
METRICS_FIELDS = {
    "started_at": "str", "finished_at": "str",
    "dispatches": "int", "scratch_bytes": "int", "tokens": "obj",
}
TOKEN_FIELDS = {"in": "int", "out": "int", "total": "int"}


class Refused(ValueError):
    """An event did not match the schema. Nothing is written when this is raised."""


# ── Paths and ids ─────────────────────────────────────────────────────────────

def log_path(root: str) -> str:
    return os.path.join(root, LOG_DIR, LOG_NAME)


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _new_id(prefix: str) -> str:
    """`r-20260905-9f3a1c` — sortable by eye, unique enough for one project's logs."""
    return f"{prefix}-{time.strftime('%Y%m%d', time.gmtime())}-{secrets.token_hex(3)}"


# ── Validation ────────────────────────────────────────────────────────────────

def _check_scalar(value: Any, want: str, where: str) -> None:
    if want == "int":
        # bool is an int in Python and never what anyone meant by a count.
        if isinstance(value, bool) or not isinstance(value, int):
            raise Refused(f"{where}: expected a whole number, got {value!r}")
        return
    if want == "str":
        if not isinstance(value, str):
            raise Refused(f"{where}: expected a string, got {value!r}")
        if len(value) > MAX_STR:
            raise Refused(f"{where}: {len(value)} characters, over the {MAX_STR} limit — "
                          "the run log holds identifiers, paths and reasons, never content")
        if any(ord(c) < 32 or ord(c) == 127 for c in value):
            raise Refused(f"{where}: contains a newline or control character — "
                          "a multi-line value is a blob, and blobs cannot be aggregated")
        return
    raise Refused(f"{where}: unknown field type {want!r}")


def _check_obj(value: Any, fields: Dict[str, str], where: str) -> None:
    if not isinstance(value, dict):
        raise Refused(f"{where}: expected an object, got {value!r}")
    for key, item in value.items():
        if key not in fields:
            raise Refused(f"{where}.{key}: not a field of this object — "
                          f"known: {', '.join(sorted(fields))}")
        if fields[key] == "obj":
            if key == "tokens":
                _check_obj(item, TOKEN_FIELDS, f"{where}.{key}")
            else:
                raise Refused(f"{where}.{key}: nested objects are not open-ended")
        else:
            _check_scalar(item, fields[key], f"{where}.{key}")


def validate(event: Any, index: int = 0) -> Dict[str, Any]:
    """Return the event, unchanged, or raise Refused saying exactly what is wrong."""
    where = f"event {index}"
    if not isinstance(event, dict):
        raise Refused(f"{where}: expected a JSON object, got {type(event).__name__}")

    kind = event.get("kind")
    if kind is None:
        raise Refused(f"{where}: no `kind` — every event declares what it is")
    if kind not in KINDS:
        raise Refused(f"{where}: unknown kind {kind!r}. The set is closed: "
                      f"{', '.join(sorted(KINDS))}")

    for key in ENVELOPE:
        if key in event:
            raise Refused(f"{where}: `{key}` is stamped by run_log.py, not supplied — "
                          "an event a caller can backdate or reattribute is not evidence")

    required, optional = KINDS[kind]
    known = set(required) | set(optional) | {"kind"}

    for key in event:
        if key not in known:
            raise Refused(f"{where}: `{key}` is not a field of kind {kind!r}. "
                          f"Known: {', '.join(sorted(known - {'kind'}))}")

    for key in required:
        if key not in event:
            raise Refused(f"{where}: kind {kind!r} requires `{key}`")

    for key, want in list(required.items()) + list(optional.items()):
        if key not in event:
            continue
        if want == "obj":
            if key == "metrics":
                _check_obj(event[key], METRICS_FIELDS, f"{where}.{key}")
            elif key == "tokens":
                _check_obj(event[key], TOKEN_FIELDS, f"{where}.{key}")
            else:
                raise Refused(f"{where}.{key}: no shape declared for this object")
        else:
            _check_scalar(event[key], want, f"{where}.{key}")
        allowed = ENUMS.get((kind, key))
        if allowed is not None and event[key] not in allowed:
            raise Refused(f"{where}.{key}: {event[key]!r} is not one of "
                          f"{', '.join(sorted(allowed))}")

    return event


# ── Reading ───────────────────────────────────────────────────────────────────

def iter_events(root: str) -> Iterator[Dict[str, Any]]:
    """Stream the log. A line that will not parse is skipped, never fatal — a
    corrupt tail must not cost a reader the whole history in front of it."""
    path = log_path(root)
    if not os.path.isfile(path):
        return
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if isinstance(event, dict):
                yield event


def runs(root: str) -> List[Dict[str, Any]]:
    """Every run in the file, oldest first, from its schema record plus a count."""
    found: List[Dict[str, Any]] = []
    by_id: Dict[str, Dict[str, Any]] = {}
    for event in iter_events(root):
        if event.get("kind") == "schema":
            entry = {
                "run_id": event.get("run_id"),
                "started_at": event.get("ts"),
                "schema_version": event.get("version"),
                "snapct_version": event.get("snapct_version"),
                "reason": event.get("reason"),
                "events": 0,
                "last_ts": event.get("ts"),
            }
            found.append(entry)
            by_id[entry["run_id"]] = entry
        entry = by_id.get(event.get("run_id"))
        if entry is not None:
            entry["events"] += 1
            if event.get("ts"):
                entry["last_ts"] = event["ts"]
    return found


def current_run(root: str) -> Optional[str]:
    """The run a fresh event belongs to: the last one started."""
    seen = runs(root)
    return seen[-1]["run_id"] if seen else None


def read(root: str, run: Optional[str] = None, kinds: Optional[Set[str]] = None,
         limit: Optional[int] = None) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for event in iter_events(root):
        if run is not None and event.get("run_id") != run:
            continue
        if kinds is not None and event.get("kind") not in kinds:
            continue
        out.append(event)
    if limit is not None and limit >= 0:
        out = out[-limit:] if limit else []
    return out


# ── Writing ───────────────────────────────────────────────────────────────────

def _append_lines(root: str, events: List[Dict[str, Any]]) -> None:
    """One write, one flush, one fsync. The batch lands whole or not at all — a
    half-written batch is exactly the permanent corruption this file cannot take."""
    path = log_path(root)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    payload = "".join(
        json.dumps(e, ensure_ascii=False, separators=(",", ":"), sort_keys=False) + "\n"
        for e in events)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(payload)
        fh.flush()
        os.fsync(fh.fileno())


def start_run(root: str, snapct_version: str, reason: Optional[str] = None) -> str:
    """Open a new run in the same file. A reset does not erase what came before;
    the discarded work stays in the record and readers filter it out by run_id."""
    run_id = _new_id("r")
    record: Dict[str, Any] = {
        "ts": _now(), "kind": "schema", "version": SCHEMA_VERSION,
        "snapct_version": snapct_version, "run_id": run_id,
    }
    if reason:
        record["reason"] = reason
    _append_lines(root, [record])
    return run_id


def start_session(root: str, snapct_version: Optional[str] = None,
                  agent: Optional[str] = None) -> str:
    run_id = current_run(root)
    if run_id is None:
        raise Refused("no run has been started — run `run_log.py start-run` first")
    session_id = _new_id("s")
    event: Dict[str, Any] = {"kind": "session", "event": "started"}
    if snapct_version:
        event["snapct_version"] = snapct_version
    if agent:
        event["agent"] = agent
    append(root, [event], session_id)
    return session_id


def append(root: str, events: List[Any], session_id: str) -> List[Dict[str, Any]]:
    """Validate everything, then write everything. Nothing is opened for append
    until the last event has passed — a rejected batch is visible, a partial one
    is a corrupt log that looks fine."""
    run_id = current_run(root)
    if run_id is None:
        raise Refused("no run has been started — run `run_log.py start-run` first")
    _check_scalar(session_id, "str", "session_id")

    validated = [validate(event, i) for i, event in enumerate(events)]

    stamped = []
    for event in validated:
        record = {"ts": _now(), "kind": event["kind"], "run_id": run_id,
                  "session_id": session_id}
        for key, value in event.items():
            if key != "kind":
                record[key] = value
        stamped.append(record)

    _append_lines(root, stamped)
    return stamped


# ── Input ─────────────────────────────────────────────────────────────────────

def parse_input(text: str) -> List[Any]:
    """A JSON array or JSONL, whichever the caller finds easier to emit."""
    text = text.strip()
    if not text:
        return []
    if text[0] == "[":
        loaded = json.loads(text)
        if not isinstance(loaded, list):
            raise Refused("a JSON array was expected")
        return loaded
    events = []
    for number, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            events.append(json.loads(line))
        except ValueError as exc:
            raise Refused(f"line {number} is not valid JSON: {exc}")
    return events


# ── Self-test ─────────────────────────────────────────────────────────────────

def self_test() -> int:
    """A smoke pass against a real temp log. The full case set is in selftest.py."""
    failures: List[str] = []

    def expect(cond: bool, msg: str) -> None:
        if not cond:
            failures.append(msg)

    def refuses(event: Any, because: str) -> None:
        try:
            validate(event)
        except Refused:
            return
        failures.append(f"should have refused ({because}): {event!r}")

    with tempfile.TemporaryDirectory() as tmp:
        run_id = start_run(tmp, "3.0.0", reason="init")
        expect(current_run(tmp) == run_id, "the run just started is the current one")

        session_id = start_session(tmp, snapct_version="3.0.0")
        append(tmp, [
            {"kind": "task", "id": "arch-2d", "event": "completed",
             "metrics": {"dispatches": 2, "tokens": {"total": 134500}}},
            {"kind": "fallback", "tool": "entry_points.py",
             "reason": "unsupported stack", "took": "LLM path"},
        ], session_id)

        events = read(tmp, run=run_id)
        expect(len(events) == 4, f"schema + session + 2 appended, got {len(events)}")
        expect(all(e.get("run_id") == run_id for e in events),
               "every event carries the run it belongs to")
        expect(all("session_id" in e for e in events if e["kind"] != "schema"),
               "every non-schema event carries its session")

        # A second run in the same file, as a reset would open.
        second = start_run(tmp, "3.0.0", reason="reset")
        expect(current_run(tmp) == second, "the newer run becomes current")
        expect(len(read(tmp, run=run_id)) == 4,
               "and the first run's events are still there, untouched")
        expect([r["run_id"] for r in runs(tmp)] == [run_id, second],
               "both runs are listed, oldest first")

        # A refused batch writes nothing.
        before = len(read(tmp))
        try:
            append(tmp, [{"kind": "task", "id": "ok", "event": "completed"},
                         {"kind": "nonsense"}], session_id)
        except Refused:
            pass
        expect(len(read(tmp)) == before,
               "a batch with one bad event must write none of it")

    refuses({"kind": "wat"}, "unknown kind")
    refuses({"kind": "task", "id": "x"}, "missing required event")
    refuses({"kind": "task", "id": "x", "event": "complete"}, "not in the enum")
    refuses({"kind": "task", "id": "x", "event": "completed", "extra": 1}, "undeclared field")
    refuses({"kind": "task", "id": "x", "event": "completed", "ts": "2026-01-01"},
            "envelope supplied by the caller")
    refuses({"kind": "skipped", "id": "m", "reason": "a\nb"}, "newline in a string")
    refuses({"kind": "skipped", "id": "m", "reason": "x" * (MAX_STR + 1)}, "over the length cap")
    refuses({"kind": "script", "cmd": "check_lake.py", "exit": True}, "bool is not a count")
    refuses({"kind": "task", "id": "x", "event": "completed",
             "metrics": {"whatever": 1}}, "undeclared metrics field")

    for f in failures:
        print(f"  FAIL  {f}")
    if failures:
        print(f"run_log: self-test FAILED ({len(failures)})")
        return 1
    print("run_log: self-test passed")
    return 0


# ── CLI ───────────────────────────────────────────────────────────────────────

def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description="The SnapCT run log — append and read.")
    p.add_argument("command", nargs="?", default=None,
                   choices=["start-run", "start-session", "append", "read", "runs"])
    p.add_argument("--root", default=".", help="project root holding .snapct/ (default: .)")
    p.add_argument("--session", default=None, help="session id, from `start-session`")
    p.add_argument("--snapct-version", default=None, help="stamped on schema/session records")
    p.add_argument("--agent", default=None, help="the agent driving this session")
    p.add_argument("--reason", default=None, choices=["init", "reset"],
                   help="why a new run was opened")
    p.add_argument("--run", default=None, help="read one run (default: the current one)")
    p.add_argument("--all", action="store_true", help="read every run, not just the current")
    p.add_argument("--kind", default=None, help="comma-separated kinds to keep")
    p.add_argument("--limit", type=int, default=None, help="keep only the last N events")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    p.add_argument("--self-test", action="store_true",
                   help="run this script's own assertions and exit")
    a = p.parse_args(argv)

    if a.self_test:
        return self_test()
    if a.command is None:
        p.print_help()
        return 2

    try:
        if a.command == "start-run":
            print(start_run(a.root, a.snapct_version or "unknown", a.reason))
            return 0

        if a.command == "start-session":
            print(start_session(a.root, a.snapct_version, a.agent))
            return 0

        if a.command == "append":
            if not a.session:
                print("  ✗ --session is required; get one from `run_log.py start-session`",
                      file=sys.stderr)
                return 1
            events = parse_input(sys.stdin.read())
            if not events:
                return 0
            written = append(a.root, events, a.session)
            if a.json:
                print(json.dumps({"appended": len(written)}))
            else:
                print(f"  ✓ appended {len(written)} event(s) to {log_path(a.root)}")
            return 0

        if a.command == "runs":
            seen = runs(a.root)
            if a.json:
                print(json.dumps(seen, indent=2))
            elif not seen:
                print("  No runs recorded yet.")
            else:
                for entry in seen:
                    marker = "→" if entry is seen[-1] else " "
                    print(f"  {marker} {entry['run_id']}  {entry['started_at']}  "
                          f"{entry['events']} events"
                          + (f"  ({entry['reason']})" if entry.get("reason") else ""))
            return 0

        if a.command == "read":
            run = None if a.all else (a.run or current_run(a.root))
            if run is None and not a.all:
                print("  No runs recorded yet.", file=sys.stderr)
                return 1
            kinds = set(a.kind.split(",")) if a.kind else None
            if kinds:
                unknown = kinds - set(KINDS)
                if unknown:
                    print(f"  ✗ unknown kind(s): {', '.join(sorted(unknown))}", file=sys.stderr)
                    return 1
            events = read(a.root, run=run, kinds=kinds, limit=a.limit)
            for event in events:
                print(json.dumps(event, ensure_ascii=False, separators=(",", ":")))
            return 0

    except Refused as exc:
        print(f"  ✗ {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"  ✗ could not reach the log: {exc}", file=sys.stderr)
        return 2

    return 2


if __name__ == "__main__":
    sys.exit(main())
