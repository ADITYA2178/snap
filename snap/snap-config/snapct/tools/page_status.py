#!/usr/bin/env python3
"""Work out each feature page's `status` from its lines, and write it.

A page's status is never typed by hand. It follows from the state of the lines on
the page (sections 4 to 11, retired lines left out):

    proposed     every line is planned (`verified: planned by ...`), or no line has a state
    in-progress  some lines are planned and some are built
    built        no planned line is left, and at least one built line was checked only by
                 `snap-build` (the builder said so; SnapCT has not read that code yet)
    verified     no planned line is left, and every built line was checked by SnapCT
                 itself (`Initial build` or `refresh`)

A promoted feature (features/{slug}/index.md plus parts) is one feature: the status is
worked out over all its files and written to each of them.

    python page_status.py show  [--lake PATH] [--feature SLUG] [--json]
    python page_status.py apply [--lake PATH] [--feature SLUG] [--json]

`show` changes nothing. `apply` rewrites the `status:` line in the frontmatter of every
page whose stored status differs. `lake_yaml.py write` runs `apply` itself, so every
phase end, refresh, verification and intake run leaves the status right.

Standard library only. Exit codes: 0 ok · 1 no features/ folder · 2 usage error.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

HERE = Path(__file__).resolve().parent
_STATUS_LINE = re.compile(r"^status:[ \t]*.*$", re.M)


def _check_lake():
    spec = importlib.util.spec_from_file_location("_snapct_check_lake_ps", HERE / "check_lake.py")
    module = importlib.util.module_from_spec(spec)          # type: ignore[arg-type]
    spec.loader.exec_module(module)                         # type: ignore[union-attr]
    return module


_CL = None


def cl():
    global _CL
    if _CL is None:
        _CL = _check_lake()
    return _CL


def features(lake: Path, only: Optional[str] = None) -> Dict[str, Dict[str, Any]]:
    """slug -> {files, stored, counts, derived, stale}. The rule is in check_lake.py."""
    mod = cl()
    return mod.feature_status_rows(mod.v2_pages(lake), only)


def set_status(path: Path, status: str) -> bool:
    """Rewrite the frontmatter `status:` line. Adds one after `slug:` when there is none."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return False
    end = text.find("\n---", 3)
    if end == -1:
        return False
    head, rest = text[:end], text[end:]
    if _STATUS_LINE.search(head):
        new_head = _STATUS_LINE.sub(f"status: {status}", head, count=1)
    else:
        new_head = re.sub(r"^(slug:.*)$", rf"\1\nstatus: {status}", head, count=1, flags=re.M)
        if new_head == head:
            new_head = head + f"\nstatus: {status}"
    if new_head == head:
        return False
    path.write_text(new_head + rest, encoding="utf-8")
    return True


def apply(lake: Path, only: Optional[str] = None) -> Dict[str, Any]:
    rows = features(lake, only)
    changed: List[Dict[str, str]] = []
    for slug, row in sorted(rows.items()):
        for rel in row["stale"]:
            if set_status(lake / rel, row["derived"]):
                changed.append({"feature": slug, "page": rel, "status": row["derived"]})
    return {"features": rows, "changed": changed}


def _default_lake() -> Optional[Path]:
    try:
        sys.path.insert(0, str(HERE))
        from lake_paths import lake_root
        return Path(lake_root())
    except Exception:                                       # noqa: BLE001
        return None


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Derive feature page status from its lines.")
    parser.add_argument("command", choices=("show", "apply"))
    parser.add_argument("--lake", help="lake root (default: preferences.output_root)")
    parser.add_argument("--feature", help="only this feature slug")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    lake = Path(args.lake) if args.lake else _default_lake()
    if lake is None:
        print("page_status: no --lake and no output_root in config.yaml", file=sys.stderr)
        return 2
    if not (lake / "features").is_dir():
        print(f"page_status: no features/ folder in {lake}", file=sys.stderr)
        return 1

    if args.command == "show":
        result: Dict[str, Any] = {"features": features(lake, args.feature), "changed": []}
    else:
        result = apply(lake, args.feature)

    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    for slug, row in sorted(result["features"].items()):
        c = row["counts"]
        mark = "  (stored: " + ", ".join(sorted(set(row["stored"]))) + ")" if row["stale"] else ""
        if args.command == "apply" and row["stale"]:
            mark = "  (updated)"
        print(f"{slug:32} {row['derived']:12} {c['planned']} planned, {c['built']} built "
              f"({c['built_by_snap_build']} by snap-build only){mark}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
