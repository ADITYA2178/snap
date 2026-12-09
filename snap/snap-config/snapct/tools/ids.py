#!/usr/bin/env python3
"""Global IDs for the context lake: hand them out, and prove there are no duplicates.

Every requirement, rule, validation, scenario, state change, question and decision in the
lake has an ID like `BR-112`. IDs are global, stable, never reused and never renumbered.
The owning feature is a field on the line, not part of the ID.

    FR   functional requirement          BR   business rule
    UJ   user journey                    VAL  critical validation
    NFR  non-functional requirement      SC   critical scenario
    SM   success metric                  ST   state transition
                                         Q    open question
                                         D    decision

There is no counter file. The lake is the counter: the next number is one more than the
highest number the lake already holds, retired lines included.

    python ids.py allocate BR --count 2      # prints BR-113 and BR-114
    python ids.py verify                     # fails on a duplicate definition
    python ids.py verify --renumber-incoming origin/develop
    python ids.py release                    # drop reservations nobody used

Options:
    --lake PATH              lake root (default: preferences.output_root in config.yaml)
    --also DIR               also count IDs under DIR (repeatable) — e.g. the Snap
                             planning-artifacts folder, whose FR and UJ numbers share the sequence
    --count N                how many IDs to allocate (default 1)
    --no-reserve             allocate without recording a reservation
    --renumber-incoming REF  after a merge, give the incoming branch's colliding IDs new
                             numbers. REF is the target branch as it was before the merge.
    --dry-run                with --renumber-incoming: say what would change, change nothing
    --json                   machine-readable output

Parallel agents. Two agents allocating at once, before either has written its page, would
each see the same highest number. `allocate` therefore records what it hands out in
`<lake>/.cache/ids-reserved.json` — a git-ignored scratch file, not a counter of record. It
only ever raises the next number; the lake stays the source of truth, and deleting the file
loses nothing. Write the line straight after allocating, and run `release` when a phase
ends so an ID that was never used does not leave a gap.

Collisions between branches. Two branches can each allocate the same number. CI runs
`verify --renumber-incoming <base>` after the merge. A definition identical to the one the
base branch already holds keeps its number; any other definition of that ID came from the
incoming branch and is renumbered — in every file the incoming branch changed, which is the
lake pages and the branch's own done specs. Nothing outside the branch can refer to the new
IDs yet, so the rewrite is safe.

Exit codes:
    0  ok
    1  verify found a duplicate (or --renumber-incoming left one it could not resolve)
    2  could not run

Standard library only; Python 3.8+.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple

PREFIXES = ("FR", "UJ", "NFR", "SM", "BR", "VAL", "SC", "ST", "Q", "D")
_ALT = "|".join(PREFIXES)

# An ID anywhere in text. The lookbehind keeps `FR-2` from matching inside `NFR-2`, and the
# lookahead keeps an old dotted ID such as `FR-3.1.2` and a hash such as `Q-1a2b3c4d` out.
ID_RE = re.compile(r"(?<![A-Za-z0-9-])(%s)-(\d+)(?![\w]|\.\d)" % _ALT)

# An ID that this line *defines*: the first thing in a list item or heading, as the feature
# template writes it. A table cell or a mention in prose is a reference, not a definition.
DEF_RE = re.compile(r"^\s*(?:[-*+]\s+|#{1,6}\s+)?\**(%s)-(\d+)\**(?=[\s:.,—–-]|$)" % _ALT)

EXCLUDED_DIRS = {".cache", ".scratch", "refresh-staging"}
# Working and report files that mention IDs without defining them.
SKIP_FILES = {"open-questions.md", "verification-report.md", "assessment-report.md",
              "pii-log.md", "refresh-review.md"}

RESERVE_FILE = ".cache/ids-reserved.json"


# ── Reading the lake ─────────────────────────────────────────────────────────

def md_files(root: Path) -> List[Path]:
    out: List[Path] = []
    if not root.is_dir():
        return out
    for p in sorted(root.rglob("*.md")):
        rel = p.relative_to(root).parts
        if any(part in EXCLUDED_DIRS for part in rel[:-1]) or p.name in SKIP_FILES:
            continue
        out.append(p)
    return out


def scan_text(text: str) -> Tuple[List[Tuple[str, int, int, str]], List[Tuple[str, int]]]:
    """(definitions, references) in one document. A definition is (prefix, number, line, text)."""
    defs: List[Tuple[str, int, int, str]] = []
    refs: List[Tuple[str, int]] = []
    fenced = False
    for lineno, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        m = DEF_RE.match(line)
        if m:
            defs.append((m.group(1), int(m.group(2)), lineno, line.rstrip()))
        for r in ID_RE.finditer(line):
            refs.append((r.group(1), int(r.group(2))))
    return defs, refs


def highest(roots: Iterable[Path]) -> Dict[str, int]:
    """Highest number seen per prefix, in definitions and references alike. A reference to
    an ID that no page defines still means the number is taken."""
    top: Dict[str, int] = {p: 0 for p in PREFIXES}
    for root in roots:
        for path in md_files(root):
            try:
                text = path.read_text(encoding="utf-8")
            except OSError:
                continue
            defs, refs = scan_text(text)
            for prefix, n, *_ in defs:
                top[prefix] = max(top[prefix], n)
            for prefix, n in refs:
                top[prefix] = max(top[prefix], n)
    return top


def definitions(root: Path) -> Dict[str, List[Tuple[str, int, str]]]:
    """ID -> [(relative file, line, line text)] for every definition under root."""
    out: Dict[str, List[Tuple[str, int, str]]] = {}
    for path in md_files(root):
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        rel = path.relative_to(root).as_posix()
        for prefix, n, lineno, line in scan_text(text)[0]:
            out.setdefault(f"{prefix}-{n}", []).append((rel, lineno, line))
    return out


# ── Reservations ─────────────────────────────────────────────────────────────

class _Lock:
    """A lock file next to the reservation file, so two agents do not allocate together."""

    def __init__(self, path: Path, timeout: float = 15.0):
        self.path, self.timeout, self.fd = path, timeout, None

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        deadline = time.time() + self.timeout
        while True:
            try:
                self.fd = os.open(str(self.path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                return self
            except FileExistsError:
                # A lock older than the timeout belongs to a process that died.
                try:
                    if time.time() - self.path.stat().st_mtime > self.timeout:
                        self.path.unlink()
                        continue
                except OSError:
                    pass
                if time.time() > deadline:
                    raise TimeoutError(f"could not lock {self.path}")
                time.sleep(0.05)

    def __exit__(self, *exc):
        if self.fd is not None:
            os.close(self.fd)
        try:
            self.path.unlink()
        except OSError:
            pass


def _load_reserved(lake: Path) -> Dict[str, int]:
    try:
        data = json.loads((lake / RESERVE_FILE).read_text(encoding="utf-8"))
        return {k: int(v) for k, v in data.items() if k in PREFIXES}
    except (OSError, ValueError):
        return {}


def allocate(lake: Path, prefix: str, count: int, also: Iterable[Path] = (),
             reserve: bool = True) -> List[str]:
    if prefix not in PREFIXES:
        raise ValueError(f"unknown prefix {prefix!r}; use one of {', '.join(PREFIXES)}")
    if count < 1:
        raise ValueError("--count must be at least 1")
    lock = _Lock(lake / ".cache" / "ids.lock")
    with lock:
        top = highest([lake, *also])[prefix]
        top = max(top, _load_reserved(lake).get(prefix, 0))
        new = [f"{prefix}-{top + i}" for i in range(1, count + 1)]
        if reserve:
            reserved = _load_reserved(lake)
            reserved[prefix] = top + count
            (lake / RESERVE_FILE).parent.mkdir(parents=True, exist_ok=True)
            (lake / RESERVE_FILE).write_text(json.dumps(reserved, indent=1), encoding="utf-8")
    return new


def release(lake: Path) -> bool:
    try:
        (lake / RESERVE_FILE).unlink()
        return True
    except OSError:
        return False


# ── Verify ───────────────────────────────────────────────────────────────────

def duplicates(lake: Path) -> Dict[str, List[Tuple[str, int, str]]]:
    return {i: d for i, d in sorted(definitions(lake).items(), key=_sort_key) if len(d) > 1}


def _sort_key(item):
    ident = item[0]
    prefix, _, n = ident.partition("-")
    return (PREFIXES.index(prefix), int(n))


# ── Renumber the incoming branch ─────────────────────────────────────────────

def _git(cwd: Path, *args: str) -> Optional[str]:
    try:
        proc = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True,
                              timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    return proc.stdout if proc.returncode == 0 else None


def renumber_incoming(lake: Path, base: str, also: Iterable[Path] = (),
                      dry_run: bool = False) -> Dict[str, object]:
    """Resolve duplicate definitions after a merge by renumbering the incoming branch's.

    `base` is the target branch as it stood before the merge. The incoming branch's files
    are the ones that differ from it. For a duplicated ID, a definition whose text matches
    the one base holds keeps its number; every other definition is the incoming branch's.
    """
    result: Dict[str, object] = {"renumbered": {}, "files": [], "unresolved": [], "error": None}
    top = _git(lake, "rev-parse", "--show-toplevel")
    if top is None:
        result["error"] = f"{lake} is not inside a git repository"
        return result
    repo = Path(top.strip())
    changed_out = _git(repo, "diff", "--name-only", base, "--")
    if changed_out is None:
        result["error"] = f"cannot diff against {base!r} — is it a branch or commit in this repository?"
        return result
    changed = {(repo / n).resolve() for n in changed_out.splitlines() if n.endswith(".md")}

    dupes = duplicates(lake)
    if not dupes:
        return result

    # What base holds: ID -> the set of definition lines (text only) it had.
    base_lines: Dict[str, Set[str]] = {}
    lake_rel = lake.resolve().relative_to(repo.resolve()).as_posix()
    listing = _git(repo, "ls-tree", "-r", "--name-only", base, "--", lake_rel) or ""
    for name in listing.splitlines():
        if not name.endswith(".md") or any(part in EXCLUDED_DIRS for part in name.split("/")):
            continue
        if Path(name).name in SKIP_FILES:
            continue
        body = _git(repo, "show", f"{base}:{name}") or ""
        for prefix, n, _line, text in scan_text(body)[0]:
            base_lines.setdefault(f"{prefix}-{n}", set()).add(text.strip())

    top_n = highest([lake, *also])
    plan: List[Tuple[str, str, str, str]] = []     # (old id, new id, file rel, line text)
    for ident, defs in dupes.items():
        prefix = ident.split("-")[0]
        keep = None
        for rel, _ln, text in defs:
            if text.strip() in base_lines.get(ident, set()):
                keep = (rel, text)
                break
        if keep is None:
            # Neither is base's own (both were edited): keep one that sits in a file the
            # incoming branch did not touch, else the first.
            untouched = [d for d in defs if (lake / d[0]).resolve() not in changed]
            keep = (untouched or defs)[0][0::2]
        for rel, _ln, text in defs:
            if (rel, text) == tuple(keep):
                continue
            top_n[prefix] += 1
            plan.append((ident, f"{prefix}-{top_n[prefix]}", rel, text))

    if not plan:
        return result

    mapping: Dict[str, str] = {}
    for old, new, rel, text in plan:
        # An ID duplicated more than twice gets one new number per extra definition; the
        # rewrite below is by (file, line), so the mapping records every pair.
        result["renumbered"][f"{old} @ {rel}"] = new  # type: ignore[index]
        mapping.setdefault(old, new)

    # Rewrite: each incoming definition line gets its new ID, and every reference to the old
    # ID in a file the incoming branch changed follows it, except a line that is base's own.
    by_file: Dict[str, List[Tuple[str, str, str]]] = {}
    for old, new, rel, text in plan:
        by_file.setdefault(rel, []).append((old, new, text))

    old_to_new_in_file: Dict[str, Dict[str, str]] = {}
    for rel, items in by_file.items():
        old_to_new_in_file[rel] = {old: new for old, new, _ in items}

    scope = set(changed)
    for rel in by_file:
        scope.add((lake / rel).resolve())
    scope |= {p.resolve() for root in also for p in md_files(root) if p.resolve() in changed}

    touched: List[str] = []
    all_old = set(mapping)
    for path in sorted(scope):
        if not path.is_file() or path.suffix != ".md":
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        rel_to_lake = path.relative_to(lake.resolve()).as_posix() if _inside(path, lake) else None
        local = old_to_new_in_file.get(rel_to_lake or "", {})
        out_lines: List[str] = []
        fenced = False
        for line in text.splitlines(keepends=True):
            if line.lstrip().startswith("```"):
                fenced = not fenced
            if not fenced and ID_RE.search(line):
                stripped = line.rstrip("\n")
                keep_line = any(stripped.strip() in base_lines.get(o, set()) for o in all_old)
                if not keep_line:
                    line = ID_RE.sub(
                        lambda m: (local.get(f"{m.group(1)}-{m.group(2)}")
                                   or mapping.get(f"{m.group(1)}-{m.group(2)}")
                                   or m.group(0)) if f"{m.group(1)}-{m.group(2)}" in all_old
                        else m.group(0), line)
            out_lines.append(line)
        new_text = "".join(out_lines)
        if new_text != text:
            touched.append(str(path))
            if not dry_run:
                path.write_text(new_text, encoding="utf-8")

    result["files"] = touched
    if not dry_run:
        left = duplicates(lake)
        result["unresolved"] = sorted(left)
    return result


def _inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


# ── CLI ──────────────────────────────────────────────────────────────────────

def _default_lake() -> Path:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from lake_paths import lake_root
    return lake_root()


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description="Allocate and verify global lake IDs.")
    sub = p.add_subparsers(dest="command", required=True)

    def common(sp):
        sp.add_argument("--lake", default=None, help="lake root (default: preferences.output_root)")
        sp.add_argument("--also", action="append", default=[], metavar="DIR")
        sp.add_argument("--json", action="store_true")

    a = sub.add_parser("allocate", help="print the next free IDs for a prefix")
    a.add_argument("prefix", choices=PREFIXES)
    a.add_argument("--count", type=int, default=1)
    a.add_argument("--no-reserve", action="store_true")
    common(a)

    v = sub.add_parser("verify", help="fail on a duplicate definition")
    v.add_argument("--renumber-incoming", metavar="REF", default=None)
    v.add_argument("--dry-run", action="store_true")
    common(v)

    r = sub.add_parser("release", help="drop the reservation file")
    common(r)

    args = p.parse_args(argv)
    lake = Path(args.lake) if args.lake else _default_lake()
    also = [Path(x) for x in args.also]

    if args.command == "release":
        gone = release(lake)
        print("ids: reservations released" if gone else "ids: nothing reserved")
        return 0

    if not lake.is_dir():
        print(f"ids: {lake} does not exist", file=sys.stderr)
        return 2

    if args.command == "allocate":
        try:
            new = allocate(lake, args.prefix, args.count, also, reserve=not args.no_reserve)
        except (ValueError, TimeoutError) as exc:
            print(f"ids: {exc}", file=sys.stderr)
            return 2
        print(json.dumps(new) if args.json else "\n".join(new))
        return 0

    # verify
    if args.renumber_incoming:
        res = renumber_incoming(lake, args.renumber_incoming, also, args.dry_run)
        if res["error"]:
            print(f"ids: {res['error']}", file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps(res, indent=1))
        else:
            for k, new in res["renumbered"].items():  # type: ignore[union-attr]
                print(f"ids: {k} -> {new}")
            for f in res["files"]:  # type: ignore[union-attr]
                print(f"ids: {'would rewrite' if args.dry_run else 'rewrote'} {f}")
            if not res["renumbered"]:
                print("ids: no collisions with the base branch")
        if res["unresolved"]:
            print("ids: duplicates remain: " + ", ".join(res["unresolved"]), file=sys.stderr)  # type: ignore[arg-type]
            return 1
        return 0

    dupes = duplicates(lake)
    if args.json:
        print(json.dumps({i: [{"file": f, "line": ln} for f, ln, _ in d] for i, d in dupes.items()}, indent=1))
    elif dupes:
        for ident, defs in dupes.items():
            where = ", ".join(f"{f}:{ln}" for f, ln, _ in defs)
            print(f"ids: {ident} is defined {len(defs)} times: {where}")
    else:
        print(f"ids: no duplicate IDs ({sum(1 for _ in definitions(lake))} defined)")
    return 1 if dupes else 0


if __name__ == "__main__":
    sys.exit(main())
