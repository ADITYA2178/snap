#!/usr/bin/env python3
"""Build and validate the manual test case CSV for the snap-test-steps skill.

Reads plan.json (from extract_plan.py) and one JSON file per coverage row from the
cases folder, checks them, and writes the CSV only when there are no errors.

Usage:
    python build_csv.py <plan.json> <cases_dir> <out.csv> [--check-only]

Case file (any name ending .json, one per plan row):
    {
      "plan_test_id": "ABC-API-001",
      "cases": [
        {
          "title": "...",
          "story_scenario": "S2-AC5",
          "requirement": "CAP-3; BR-10",
          "risk": "R-003",                      (optional; defaults to the plan row's risks)
          "preconditions": ["...", "..."],
          "test_data": ["...", "..."],          (list or string; may be empty)
          "steps": [{"do": "...", "expect": "..."}, {"do": "..."}],
          "execution_mode": "UI",               (UI or API)
          "status": "Ready",                    (Ready or Blocked)
          "notes": ""                           (required when Blocked)
        }
      ]
    }

CSV layout: one row per step. The case-level columns (TC ID through Test Data, and
Execution Mode, Status, Notes) are filled on the step 1 row only and left blank on the
case's later step rows. Step # holds the step number; Step and Expected Result hold that
step's text without numbering. Preconditions and Test Data stay multi-line cells.

Exit code 0 = CSV written (warnings may be printed). Exit code 1 = errors, nothing written.
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

COLUMNS = [
    "TC ID", "Plan Test ID", "Title", "Priority", "Test Level", "Story Scenario",
    "Requirement", "Risk", "Preconditions", "Test Data", "Step #", "Step", "Expected Result",
    "Execution Mode", "Status", "Notes",
]
MODES = {"ui": "UI", "api": "API"}
STATUSES = {"ready": "Ready", "blocked": "Blocked"}
FORMULA_START = ("=", "+", "-", "@")
VAGUE = re.compile(
    r"\b(works? (correctly|properly|fine|as intended)|behaves? (correctly|properly)|as expected|"
    r"functions? (correctly|properly))\b",
    re.IGNORECASE,
)


def clean(value):
    if value is None:
        return ""
    text = str(value).replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ")
    return "\n".join(part.rstrip() for part in text.split("\n")).strip()


def as_list(value):
    if value is None:
        return []
    if isinstance(value, str):
        return [clean(value)] if clean(value) else []
    return [clean(v) for v in value if clean(v)]


def numbered(items):
    return "\n".join(f"{i}. {text}" for i, text in enumerate(items, 1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan_json")
    ap.add_argument("cases_dir")
    ap.add_argument("out_csv")
    ap.add_argument("--check-only", action="store_true", help="validate without writing the CSV")
    args = ap.parse_args()

    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass

    plan = json.loads(Path(args.plan_json).read_text(encoding="utf-8"))
    plan_rows = {r["test_id"]: r for r in plan["rows"]}
    errors, warnings = [], []

    by_id = {}
    for path in sorted(Path(args.cases_dir).glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError as exc:
            errors.append(f"{path.name}: not valid JSON ({exc})")
            continue
        test_id = clean(data.get("plan_test_id"))
        if test_id not in plan_rows:
            errors.append(f"{path.name}: plan_test_id '{test_id}' is not a Test ID in the plan")
            continue
        if not plan_rows[test_id]["in_scope"]:
            errors.append(f"{path.name}: {test_id} is out of scope ({plan_rows[test_id]['skip_reason']}); remove the file")
            continue
        if test_id in by_id:
            errors.append(f"{path.name}: second file for {test_id}; keep one file per plan row")
            continue
        cases = data.get("cases")
        if not isinstance(cases, list) or not cases:
            errors.append(f"{path.name}: 'cases' must be a non-empty list")
            continue
        by_id[test_id] = cases

    case_records, out_rows, titles_seen, blocked, mismatches = [], [], {}, [], []
    for row in plan["rows"]:
        test_id = row["test_id"]
        if not row["in_scope"]:
            continue
        cases = by_id.get(test_id)
        if cases is None:
            errors.append(f"{test_id}: in scope but has no case file")
            continue
        if row["test_count"] is not None and len(cases) != row["test_count"]:
            mismatches.append(f"{test_id}: plan Test Count {row['test_count']}, cases written {len(cases)}")
        row_titles = set()
        any_blocked = False
        for n, case in enumerate(cases, 1):
            tc_id = f"{test_id}-TC{n:02d}"
            where = tc_id
            if not isinstance(case, dict):
                errors.append(f"{where}: case must be an object")
                continue
            title = clean(case.get("title"))
            if not title:
                errors.append(f"{where}: title is empty")
            elif title.lower() in row_titles:
                errors.append(f"{where}: title repeats another case in {test_id}; each case needs its own variation in the title")
            else:
                row_titles.add(title.lower())
                if title.lower() in titles_seen:
                    warnings.append(f"{where}: same title as {titles_seen[title.lower()]}")
                else:
                    titles_seen[title.lower()] = tc_id
            if len(title) > 150:
                warnings.append(f"{where}: title is {len(title)} characters; aim for under 150")

            steps_in = case.get("steps")
            step_pairs = []
            if not isinstance(steps_in, list) or not steps_in:
                errors.append(f"{where}: steps must be a non-empty list of {{do, expect}}")
            else:
                for i, step in enumerate(steps_in, 1):
                    if isinstance(step, str):
                        do, expect = clean(step), ""
                    elif isinstance(step, dict):
                        do, expect = clean(step.get("do")), clean(step.get("expect"))
                    else:
                        do, expect = "", ""
                    if not do:
                        errors.append(f"{where}: step {i} has no 'do' text")
                    step_pairs.append((do, expect))
                    if expect:
                        vague = VAGUE.search(expect)
                        if vague:
                            warnings.append(
                                f"{where}: step {i} expected result says '{vague.group(0)}'; "
                                f"state what the tester will observe instead"
                            )
                if not any(expect for _, expect in step_pairs):
                    errors.append(f"{where}: no step has an 'expect'; a case needs at least one expected result")

            mode = MODES.get(clean(case.get("execution_mode")).lower())
            if not mode:
                errors.append(f"{where}: execution_mode must be UI or API")
            status = STATUSES.get(clean(case.get("status") or "Ready").lower())
            if not status:
                errors.append(f"{where}: status must be Ready or Blocked")
            notes = clean(case.get("notes"))
            if status == "Blocked":
                any_blocked = True
                if not notes:
                    errors.append(f"{where}: Blocked case needs notes naming what blocks it")
                first = notes.splitlines()[0] if notes else ""
                blocked.append(f"{tc_id}: {first if len(first) <= 200 else first[:197] + '...'}")

            scenario = clean(case.get("story_scenario"))
            if not scenario and row["scenario_ref"]:
                errors.append(f"{where}: story_scenario is empty; the plan row traces to '{row['scenario_ref']}'")
            risk = clean(case.get("risk")) or "; ".join(row["risks"])

            record = {
                "TC ID": tc_id,
                "Plan Test ID": test_id,
                "Title": title,
                "Priority": row["priority"],
                "Test Level": row["test_level"],
                "Story Scenario": scenario,
                "Requirement": clean(case.get("requirement")),
                "Risk": risk,
                "Preconditions": numbered(as_list(case.get("preconditions"))),
                "Test Data": "\n".join(as_list(case.get("test_data"))),
                "Execution Mode": mode or "",
                "Status": status or "",
                "Notes": notes,
            }
            for col, value in record.items():
                if value.startswith(FORMULA_START):
                    errors.append(
                        f"{where}: '{col}' starts with '{value[0]}', which a spreadsheet reads as a formula; "
                        f"reword so it starts with a letter or digit"
                    )
            for i, (do, expect) in enumerate(step_pairs, 1):
                for col, value in (("Step", do), ("Expected Result", expect)):
                    if value.startswith(FORMULA_START):
                        errors.append(
                            f"{where}: step {i} '{col}' starts with '{value[0]}', which a spreadsheet reads as "
                            f"a formula; reword so it starts with a letter or digit"
                        )
            case_records.append(record)
            # One CSV row per step; case-level fields only on the step 1 row.
            for i, (do, expect) in enumerate(step_pairs or [("", "")], 1):
                line = dict(record) if i == 1 else {col: "" for col in COLUMNS}
                line["Step #"] = str(i) if step_pairs else ""
                line["Step"] = do
                line["Expected Result"] = expect
                out_rows.append(line)
        if (row["blocking_phrase"] or row["open_refs"]) and not any_blocked:
            warnings.append(
                f"{test_id}: plan notes mention an open item ({row['notes']}) but no case is Blocked; "
                f"confirm that is intended"
            )

    if errors:
        print(f"FAILED: {len(errors)} error(s). No CSV written.")
        for e in errors:
            print(f"  ERROR  {e}")
        for w in warnings + mismatches:
            print(f"  WARN   {w}")
        sys.exit(1)

    out_path = Path(args.out_csv).resolve()
    if not args.check_only:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        # utf-8-sig so Excel opens it with the right encoding; QUOTE_ALL keeps multi-line cells intact.
        with out_path.open("w", newline="", encoding="utf-8-sig") as fh:
            writer = csv.DictWriter(fh, fieldnames=COLUMNS, quoting=csv.QUOTE_ALL)
            writer.writeheader()
            writer.writerows(out_rows)
        with out_path.open("r", newline="", encoding="utf-8-sig") as fh:
            read_back = list(csv.reader(fh))
        if read_back[0] != COLUMNS or len(read_back) - 1 != len(out_rows) or any(len(r) != len(COLUMNS) for r in read_back):
            print("FAILED: the CSV did not read back with the expected rows and columns.")
            sys.exit(1)

    def tally(key):
        counts = {}
        for r in case_records:
            counts[r[key] or "-"] = counts.get(r[key] or "-", 0) + 1
        return ", ".join(f"{k}: {v}" for k, v in sorted(counts.items()))

    print(("CHECK OK (no CSV written)" if args.check_only else f"CSV written: {out_path}"))
    print(f"Test cases: {len(case_records)} from {len(by_id)} plan rows "
          f"(plan expected {plan['totals']['expected_cases']}); {len(out_rows)} step rows in the CSV")
    print(f"By priority: {tally('Priority')}")
    print(f"By level: {tally('Test Level')}")
    print(f"By execution mode: {tally('Execution Mode')}")
    print(f"Blocked: {len(blocked)}")
    for b in blocked:
        print(f"  {b}")
    skipped = plan["totals"]["skipped"]
    print(f"Plan rows skipped: {len(skipped)}")
    grouped = {}
    for s in skipped:
        grouped.setdefault(s["reason"], []).append(s["test_id"])
    for reason, ids in grouped.items():
        if reason == "not selected by --only":
            print(f"  {reason}: {len(ids)} rows")
        else:
            print(f"  {reason}: {', '.join(ids)}")
    if mismatches:
        print(f"Count differences vs plan: {len(mismatches)}")
        for m in mismatches:
            print(f"  {m}")
    if warnings:
        print(f"Warnings: {len(warnings)}")
        for w in warnings:
            print(f"  {w}")


if __name__ == "__main__":
    main()
