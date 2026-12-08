#!/usr/bin/env python3
"""Parse a test design plan (markdown) into JSON for the snap-test-steps skill.

Reads the coverage tables of a plan written by snap-test-design
and writes one JSON file listing every coverage row, whether it is in scope for manual
test cases, and the lookup tables (clarifications, tasks) the rows refer to.

Usage:
    python extract_plan.py <plan.md> --out <plan.json> [--all] [--only P0,HVT-API-001]

Scope rule (default): rows owned by QA. When a row has no Owner, rows at Unit or
Component level are skipped. --all includes every row. --only keeps the listed
priorities and Test IDs (a Test ID named explicitly is included whatever its owner).
"""
import argparse
import json
import re
import sys
from pathlib import Path

DEV_LEVELS = ("unit", "component")
BLOCKING_PHRASES = re.compile(
    r"blocked by|reserved until|depends on|to be confirmed|deferred|unknown \(|until [A-Z]{1,3}-\d+",
    re.IGNORECASE,
)
OPEN_REF = re.compile(r"\b(?:C|OQ|Q)-\d+\b")
ANY_ID = re.compile(r"^[A-Z]{1,4}-\d+$")


def split_row(line):
    """Split a markdown table row into cells, honouring \\| and pipes inside code spans."""
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and not text.endswith("\\|"):
        text = text[:-1]
    cells, buf, in_code, i = [], [], False, 0
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text) and text[i + 1] == "|":
            buf.append("|")
            i += 2
            continue
        if ch == "`":
            in_code = not in_code
        if ch == "|" and not in_code:
            cells.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
        i += 1
    cells.append("".join(buf).strip())
    return cells


def naive_split(line):
    text = line.strip().strip("|")
    return [c.strip() for c in text.split("|")]


def is_separator(line):
    return bool(re.match(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$", line))


def norm(header):
    return re.sub(r"[^a-z0-9]+", " ", header.lower()).strip()


def parse_front_matter(lines):
    meta = {"workflowStatus": "", "inputDocuments": []}
    if not lines or lines[0].strip() != "---":
        return meta, 0
    end = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end = idx
            break
    if end is None:
        return meta, 0
    current = None
    for raw in lines[1:end]:
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", raw)
        if m:
            current = m.group(1)
            value = m.group(2).strip().strip("'\"")
            if current == "workflowStatus":
                meta["workflowStatus"] = value
            continue
        m = re.match(r"^\s+-\s+(.*)$", raw)
        if m and current == "inputDocuments":
            meta["inputDocuments"].append(m.group(1).strip().strip("'\""))
    return meta, end + 1


def iter_tables(lines, start):
    """Yield (heading_text, header_cells, rows) for every markdown table."""
    heading = ""
    i = start
    while i < len(lines):
        line = lines[i]
        h = re.match(r"^(#{1,6})\s+(.*)$", line)
        if h:
            heading = h.group(2).strip()
            i += 1
            continue
        if line.lstrip().startswith("|") and i + 1 < len(lines) and is_separator(lines[i + 1]):
            header = split_row(line)
            rows = []
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                cells = split_row(lines[j])
                if len(cells) != len(header):
                    alt = naive_split(lines[j])
                    if len(alt) == len(header):
                        cells = alt
                rows.append(cells)
                j += 1
            yield heading, header, rows
            i = j
            continue
        i += 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan")
    ap.add_argument("--out", required=True)
    ap.add_argument("--all", action="store_true", help="include rows of every owner and level")
    ap.add_argument("--only", default="", help="comma-separated priorities (P0) and/or Test IDs to keep")
    args = ap.parse_args()

    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass

    plan_path = Path(args.plan).resolve()
    if not plan_path.is_file():
        sys.exit(f"ERROR: plan not found: {plan_path}")
    lines = plan_path.read_text(encoding="utf-8-sig").splitlines()
    meta, body_start = parse_front_matter(lines)

    title = ""
    for line in lines[body_start:]:
        m = re.match(r"^#\s+(.*)$", line)
        if m:
            title = m.group(1).strip()
            break

    stem = plan_path.stem
    slug = stem[len("test-design-"):] if stem.startswith("test-design-") else stem

    only = [t.strip() for t in args.only.split(",") if t.strip()]
    only_priorities = {t.upper() for t in only if re.fullmatch(r"[Pp][0-3]", t)}
    only_ids = {t for t in only if not re.fullmatch(r"[Pp][0-3]", t)}

    rows, lookup, seen_ids = [], {}, set()
    synth = {}
    for heading, header, table_rows in iter_tables(lines, body_start):
        keys = [norm(h) for h in header]
        is_coverage = "test level" in keys and ("requirement" in keys or "test id" in keys)
        if is_coverage:
            pm = re.search(r"\bP([0-3])\b", heading)
            heading_priority = f"P{pm.group(1)}" if pm else ""
            for cells in table_rows:
                rec = dict(zip(keys, cells))
                if not any(rec.values()):
                    continue
                priority = heading_priority or rec.get("priority", "").strip().upper()
                test_id = rec.get("test id", "").strip().strip("`*")
                if not test_id:
                    bucket = priority or "TC"
                    synth[bucket] = synth.get(bucket, 0) + 1
                    test_id = f"{bucket}-{synth[bucket]:03d}"
                if test_id in seen_ids:
                    print(f"WARNING: duplicate Test ID {test_id}; later row ignored", file=sys.stderr)
                    continue
                seen_ids.add(test_id)
                level = rec.get("test level", "")
                owner = rec.get("owner", "")
                notes = rec.get("notes", "")
                trace = rec.get("trace", "")
                count_match = re.search(r"\d+", rec.get("test count", ""))
                risk_text = rec.get("risk link", "")
                risks = re.findall(r"R-\d+", risk_text)
                segments = [s.strip() for s in trace.split(" / ")] if trace else []

                in_scope, reason = True, ""
                if not args.all:
                    if owner.strip():
                        if "QA" not in owner.upper():
                            in_scope, reason = False, f"owner {owner.strip()}"
                    elif level.strip().lower().startswith(DEV_LEVELS):
                        in_scope, reason = False, f"{level.strip()} level, no owner given"
                if only:
                    if test_id in only_ids:
                        in_scope, reason = True, ""
                    elif priority not in only_priorities:
                        in_scope, reason = False, "not selected by --only"

                rows.append({
                    "test_id": test_id,
                    "priority": priority,
                    "requirement": rec.get("requirement", ""),
                    "test_level": level,
                    "risks": risks if risks else ([risk_text] if risk_text.strip(" -") else []),
                    "test_count": int(count_match.group(0)) if count_match else None,
                    "owner": owner,
                    "trace": trace,
                    "scenario_ref": segments[0] if segments else "",
                    "notes": notes,
                    "open_refs": sorted(set(OPEN_REF.findall(notes))),
                    "blocking_phrase": bool(BLOCKING_PHRASES.search(notes)),
                    "in_scope": in_scope,
                    "skip_reason": reason,
                })
        elif keys and keys[0] == "id" and len(keys) >= 2:
            for cells in table_rows:
                if cells and ANY_ID.match(cells[0].strip()):
                    lookup[cells[0].strip()] = {
                        "text": cells[1] if len(cells) > 1 else "",
                        "owner_or_why": cells[2] if len(cells) > 2 else "",
                        "section": heading,
                    }

    if not rows:
        sys.exit(
            "ERROR: no coverage table found. Expected a table with a 'Test Level' column and a "
            "'Test ID' or 'Requirement' column (the 'Test Coverage Plan' section of a test design)."
        )
    unknown = only_ids - seen_ids
    if unknown:
        sys.exit(f"ERROR: --only names Test IDs that are not in the plan: {', '.join(sorted(unknown))}")

    in_scope_rows = [r for r in rows if r["in_scope"]]
    counted = [r["test_count"] for r in in_scope_rows if r["test_count"] is not None]
    result = {
        "plan_path": str(plan_path).replace("\\", "/"),
        "title": title,
        "slug": slug,
        "workflow_status": meta["workflowStatus"],
        "input_documents": meta["inputDocuments"],
        "rows": rows,
        "lookup": lookup,
        "totals": {
            "rows": len(rows),
            "in_scope_rows": len(in_scope_rows),
            "expected_cases": sum(counted) if counted else None,
            "rows_without_test_count": [r["test_id"] for r in in_scope_rows if r["test_count"] is None],
            "skipped": [{"test_id": r["test_id"], "reason": r["skip_reason"]} for r in rows if not r["in_scope"]],
        },
    }
    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    t = result["totals"]
    print(f"Plan: {title or plan_path.name}")
    print(f"Status: {meta['workflowStatus'] or 'not stated'}")
    print(f"Coverage rows: {t['rows']} | in scope: {t['in_scope_rows']} | "
          f"expected manual cases: {t['expected_cases'] if t['expected_cases'] is not None else 'no Test Count in plan'}")
    by_priority = {}
    for r in in_scope_rows:
        key = r["priority"] or "-"
        by_priority.setdefault(key, [0, 0])
        by_priority[key][0] += 1
        by_priority[key][1] += r["test_count"] or 0
    for key in sorted(by_priority):
        print(f"  {key}: {by_priority[key][0]} rows, {by_priority[key][1]} cases")
    grouped = {}
    for s in t["skipped"]:
        grouped.setdefault(s["reason"], []).append(s["test_id"])
    for reason, ids in grouped.items():
        if reason == "not selected by --only":
            print(f"Skipped rows ({reason}): {len(ids)}")
        else:
            print(f"Skipped rows ({reason}): {', '.join(ids)}")
    flagged = [r["test_id"] for r in in_scope_rows if r["blocking_phrase"] or r["open_refs"]]
    if flagged:
        print("Rows whose notes mention an open item (check for Blocked cases): " + ", ".join(flagged))
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
