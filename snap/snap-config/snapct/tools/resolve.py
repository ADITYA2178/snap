#!/usr/bin/env python3
"""
resolve.py — the mechanical half of the resolution loop (S15 P1/P2).

Carter writes in one direction: code becomes lake. Nothing writes back. A lake
finishes with dozens of `[NEEDS CONFIRMATION]`, `[ASSUMED]` and
`[NEEDS HUMAN INPUT]` markers, and there is no defined path from "Carter flagged
it" to "a human answered it" to "the lake reflects the answer". They decay in
place: by the time anyone reads them the commit has moved and nobody recorded who
knew what.

This script is the half a machine can settle — finding the open questions, giving
them stable ids, writing a file a human can fill in without a terminal, and
reading it back. Deciding what an answer *means* is judgement and stays with
Carter; see docs S15 P3/P4.

Same split as check_lake.py, and the same reason: a deterministic pass in a
prompt is expensive and non-reproducible.

What a confirmation is
----------------------
Every other claim in the lake cites `file:line`. A confirmation cites a *person*,
which is evidence of a different kind — step-04 reads code, not assertions. So a
resolved marker carries its own provenance rather than becoming a bare tag:

    [CONFIRMED — Priya Nair, 2026-09-04, @0adf6a5, on authority]
    [CONFIRMED — Priya Nair, 2026-09-04, @0adf6a5, verified by invocation counts]
    [CONFIRMED — Priya Nair, 2026-09-04, @plan-3, on authority]
    [ESCALATED — finance lead, 2026-09-04]

`@plan-N` stands in for the commit in a greenfield lake that has no code yet: N is the
plan revision. `--check-stale` skips these.

`on authority` rests on the person; `verified by X` was independently checked.
Those are different strengths and the lake should not blur them. `[ESCALATED]`
records a question asked and not answered — more useful than one that looks
untouched, and never coerced into a confirmation.

Requirements: Python 3.8+, no external dependencies.

Usage:
    python resolve.py --list                 # open questions, one per line
    python resolve.py --list --json          # same, machine-readable
    python resolve.py --emit-questions       # write prd/open-questions.md
    python resolve.py --read-answers         # parse that file back
    python resolve.py --self-test

Options:
    --output-dir PATH   Lake root (default: preferences.output_root in config.yaml)
    --questions PATH    Question file (default: <lake>/prd/open-questions.md)
    --json              Machine-readable output

Exit codes:
    0  ran
    1  --read-answers only: the question file has malformed blocks
    2  could not run (no lake)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

TOOL_VERSION = "1.0"

# The markers that represent an open question. [VERIFIED] and [TODO] are not
# here: the first is settled, the second means "not yet analysed" and is a gap in
# the run rather than a question for a human.
OPEN_MARKERS = ("NEEDS CONFIRMATION", "ASSUMED", "NEEDS HUMAN INPUT")

# A marker inside backticks names the marker; a bare one uses it. The confidence
# legend ships in prd-index.template.md, so counting it would make every lake
# report phantom questions — the same defect check_lake.py carried (S13).
BACKTICKED = re.compile(r"`\[(?:" + "|".join(OPEN_MARKERS) + r"|VERIFIED|TODO)\]`")
MARKER = re.compile(r"\[(" + "|".join(OPEN_MARKERS) + r")\]")

# Contract v2 carries the same open question as a field on the rule line instead of an
# inline marker:
#
#     - BR-112 Refunds are allowed within 45 days of delivery
#       confirmed: needs-confirmation
#
# The question is the rule line; answering it replaces the field value with
# `<person>, <date>` — who and when, which is all the contract records.
FIELD_MARKER = "needs-confirmation"
FIELD_OPEN = re.compile(r"^(\s{2,}confirmed:\s*)needs-confirmation\s*$")
WAS_FIELD = re.compile(r"^\s{2,}was:\s*(.*?)\s*$")
# A built line a person chose to change to what the plan says (S3, S4): `plan:` holds the plan's version.
PLAN_FIELD = re.compile(r"^\s{2,}plan:\s*(.*?)\s*$")
PLAN_TAIL = re.compile(r"\s*\(([^()]+?),\s*plan rev (\d+)\)\s*$")
KEEP_CODE = re.compile(r"^\s*keep\b|\bkeep the (?:code|current)\b", re.I)
RULE_LINE = re.compile(r"^-\s+((?:FR|UJ|NFR|SM|BR|VAL|SC|ST|Q|D)-\d+)\b\s*(.*)$")

# Already-resolved markers, so a second run does not re-ask a settled question.
RESOLVED = re.compile(r"\[(?:CONFIRMED|ESCALATED)\s+—")

EXCLUDED_DIRS = {".cache", ".scratch"}

# The question file quotes the very markers it is asking about, so scanning it
# would re-discover them under a new id — the file would keep asking about
# itself, and every emit would invent a fresh set of questions.
QUESTION_FILE_TYPE = "type: Open Questions"


def strip_backticked(text: str) -> str:
    """Blank out marker *references* so only real uses are found."""
    return BACKTICKED.sub("", text)


def question_id(rel: str, claim: str) -> str:
    """A stable id for a marker, independent of its line number.

    Keyed on the file plus the claim text rather than the position, so inserting
    a paragraph above a question does not renumber it and orphan an answer
    someone is already filling in offline.
    """
    digest = hashlib.sha1(f"{rel}|{claim.strip()}".encode("utf-8")).hexdigest()
    return f"Q-{digest[:8]}"


def claim_for(lines: List[str], index: int) -> str:
    """The sentence a marker sits in — enough for a human to answer without the file.

    Walks back to the start of the paragraph or table row, forward to its end,
    and collapses whitespace. A marker with no readable claim around it is worth
    seeing as such rather than silently dropped.
    """
    if lines[index].lstrip().startswith("|"):
        return " ".join(lines[index].split())

    start = index
    while start > 0 and lines[start - 1].strip() and not lines[start - 1].startswith("#"):
        start -= 1
    end = index
    while end + 1 < len(lines) and lines[end + 1].strip() and not lines[end + 1].startswith("#"):
        end += 1
    return " ".join(" ".join(lines[start:end + 1]).split())


def concept_files(lake: Path) -> List[Path]:
    out: List[Path] = []
    for p in sorted(lake.rglob("*.md")):
        if any(part in EXCLUDED_DIRS for part in p.parts):
            continue
        try:
            if QUESTION_FILE_TYPE in p.read_text(encoding="utf-8")[:400]:
                continue
        except OSError:
            continue
        out.append(p)
    return out


# The confidence legend ships in prd-index.template.md as a table whose first cell is
# the backticked marker and nothing else:
#
#     | `[NEEDS CONFIRMATION]` | Code exists but intent or scope is unclear. |
#
# That shape is what separates a marker being *defined* from one being *used*. A
# reflexive backtick sits in prose, or in a cell alongside other text; a legend row
# is the marker alone. Without the distinction, reporting skipped backticks would
# report the legend on every lake, which is the noise stripping them avoided.
LEGEND_ROW = re.compile(r"^\s*\|\s*`\[(?:" + "|".join(OPEN_MARKERS) +
                        r"|VERIFIED|TODO)\]`\s*\|")


def field_questions(raw: str, rel: str) -> List[Dict[str, Any]]:
    """Contract v2: every rule line whose `confirmed:` field still says needs-confirmation."""
    out: List[Dict[str, Any]] = []
    lines = raw.splitlines()
    fenced = False
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        if fenced or not FIELD_OPEN.match(line):
            continue
        j = i - 1
        while j >= 0 and lines[j].startswith((" ", "\t")):
            j -= 1
        m = RULE_LINE.match(lines[j]) if j >= 0 else None
        if not m:
            continue
        claim = f"{m.group(1)} {m.group(2)}".strip()
        # The id keys on the sentence alone, so a `was:` line appearing later does not
        # renumber a question already out for answer.
        qid = question_id(rel, claim)
        was = plan = ""
        for w in lines[j + 1:]:
            if not w.startswith((" ", "\t")):
                break
            wm = WAS_FIELD.match(w)
            if wm:
                was = wm.group(1).strip()
            pm = PLAN_FIELD.match(w)
            if pm:
                plan = pm.group(1).strip()
        if was:
            # Build changed a planned sentence: the person signing off sees the old
            # wording next to the new one.
            claim = f"{claim} (was: {was})"
        if plan:
            # A person already chose the plan for this line. Both sides are shown again, so the
            # decision can be reversed: "keep the code" removes `plan:` (S4).
            claim = (f"{claim} — The code does this. The plan says: {PLAN_TAIL.sub('', plan)}. "
                     "Build the plan, or keep the code?")
        out.append({"id": qid, "marker": FIELD_MARKER, "file": rel,
                    "line": i + 1, "claim": claim[:600]})
    return out


def collect_questions(lake: Path) -> Dict[str, Any]:
    """Every unresolved marker, and every marker that did NOT become a question.

    Two mechanisms drop markers, both deliberate and both silent, and between them
    they cost four questions on one batch of a real run before anyone noticed:

      backticked  `[NEEDS CONFIRMATION]` names the marker; [NEEDS CONFIRMATION]
                  uses it. Stripping references is correct — otherwise the legend
                  in every PRD index would mint phantom questions — but markdown
                  authors backtick things by reflex, and the marker just vanishes.

      merged      claim_for() gathers a whole paragraph, so three consecutive
                  bullets share one claim, mint one id, and two are deduped as
                  "the same claim restated". A blank line between them fixes it.
                  Nothing said so.

    Neither is a bug. Both are invisible: the count simply comes back lower, and
    the questions the client never gets asked are the ones nobody knows to miss.
    So they are returned alongside the questions rather than dropped in silence.
    """
    found: List[Dict[str, Any]] = []
    skipped: List[Dict[str, Any]] = []
    legend_rows = 0
    seen: Dict[str, str] = {}
    for path in concept_files(lake):
        try:
            raw = path.read_text(encoding="utf-8")
        except OSError:
            continue
        for q in field_questions(raw, path.relative_to(lake).as_posix()):
            if q["id"] not in seen:
                seen[q["id"]] = q["file"]
                found.append(q)
        # .as_posix(): every question/answer record keys off this path as a
        # forward-slash string (the question file, --record, --apply), and
        # str() renders backslash on Windows — see check_lake.py's identical fix.
        rel = path.relative_to(lake).as_posix()

        for i, line in enumerate(raw.splitlines()):
            for m in BACKTICKED.finditer(line):
                if LEGEND_ROW.match(line):
                    legend_rows += 1
                    continue
                skipped.append({
                    "reason": "backticked",
                    "marker": m.group(0).strip("`[]"),
                    "file": rel,
                    "line": i + 1,
                    "text": " ".join(line.split())[:200],
                })

        lines = strip_backticked(raw).splitlines()
        for i, line in enumerate(lines):
            m = MARKER.search(line)
            if not m or RESOLVED.search(line):
                continue
            claim = claim_for(lines, i)
            qid = question_id(rel, claim)
            if qid in seen:          # the same claim restated in one file
                skipped.append({
                    "reason": "merged",
                    "marker": m.group(1),
                    "file": rel,
                    "line": i + 1,
                    "into": qid,
                    "text": " ".join(line.split())[:200],
                })
                continue
            seen[qid] = rel
            found.append({
                "id": qid,
                "marker": m.group(1),
                "file": rel,
                "line": i + 1,
                "claim": claim[:600],
            })
    return {"questions": found, "skipped": skipped, "legend_rows": legend_rows}


def find_open_questions(lake: Path) -> List[Dict[str, Any]]:
    """Every unresolved marker in the lake, with a stable id and its claim."""
    return collect_questions(lake)["questions"]


def render_skips(skipped: List[Dict[str, Any]], explain: bool) -> None:
    """One line saying what did not become a question, so a marker that vanished
    has somewhere to be noticed other than a client's short answer file."""
    if not skipped:
        return
    backticked = [s for s in skipped if s["reason"] == "backticked"]
    merged = [s for s in skipped if s["reason"] == "merged"]
    parts = []
    if backticked:
        parts.append(f"{len(backticked)} backticked marker(s)")
    if merged:
        parts.append(f"{len(merged)} merged into an adjacent claim")
    print(f"  skipped: {', '.join(parts)}"
          + ("" if explain else " — pass --explain-skips to list them"))
    if not explain:
        return
    for s in backticked:
        print(f"    backticked  {s['file']}:{s['line']}  {s['text']}")
        print(f"                remove the backticks to raise it as a question")
    for s in merged:
        print(f"    merged      {s['file']}:{s['line']}  {s['text']}")
        print(f"                shares a paragraph with {s['into']}; separate them "
              f"with a blank line to raise it on its own")


# ── The offline round trip (P2) ───────────────────────────────────────────────

BLOCK_HEADER = re.compile(r"^### (Q-[0-9a-f]{8}) — (.*)$", re.M)
META = re.compile(r"<!--\s*carter:id=(\S+)\s+file=(\S+)\s+line=(\d+)\s+marker=([^>]+?)\s*-->")
FIELD = re.compile(r"^>\s*\*\*(Answer|Confirmed by|Date|How you know):\*\*\s*(.*)$")

HOW_YOU_KNOW = ("measured", "from memory", "asked someone")


ANSWER_ARCHIVE = Path(".snapct") / "answered"


def archive_questions(qfile: Path) -> Optional[Path]:
    """Keep a question file before it is overwritten.

    Emitting rewrites the file whole, and an applied question drops out of the next
    emit because it is settled — so the answer block goes with it. The lake keeps the
    confirmation stamp, which carries who answered and how they knew and *not what
    they said*. Without this, the substance of every answer a client gave is gone by
    the end of a multi-phase run.

    Lands in `.snapct/answered/` beside the run log: it is a record of the run, not
    part of the deliverable, and it is the evidence a later review reads to ask
    whether an answer actually reached the sentence it was about.
    """
    try:
        target_dir = ANSWER_ARCHIVE
        target_dir.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
        target = target_dir / f"{qfile.stem}-{stamp}{qfile.suffix}"
        target.write_text(qfile.read_text(encoding="utf-8"), encoding="utf-8")
        return target
    except OSError:
        return None          # never let bookkeeping stop the run


def emit_questions(questions: Iterable[Dict[str, Any]], commit: str) -> str:
    """A file a person can fill in without a terminal, and a machine can read back."""
    out: List[str] = []
    qs = list(questions)
    out.append("---")
    out.append("type: Open Questions")
    out.append('title: "Open questions for this context lake"')
    out.append('description: "Questions Carter could not answer from code. Fill in the '
               'blocks below and send this file back."')
    out.append(f'timestamp: "{commit and ""}"'.replace('""', '"[date]"'))
    out.append("snapct:")
    out.append("  status: awaiting-answers")
    out.append(f'  source_commit: "{commit}"')
    out.append("---")
    out.append("")
    out.append("# Open questions")
    out.append("")
    out.append(f"{len(qs)} question(s). Answer whichever you can — a partial file is fine,")
    out.append("and an unanswered block is simply left open.")
    out.append("")
    out.append("**How you know** decides how the answer is recorded. `measured` means you")
    out.append("checked something (a dashboard, a config, a query) and the lake will record")
    out.append("it as verified. `from memory` and `asked someone` are recorded as resting on")
    out.append("your authority — still valuable, just a different kind of evidence.")
    out.append("")
    out.append("If nobody knows, say so in **Answer** and name who should decide. That is")
    out.append("recorded as escalated, which is more useful than leaving it blank.")
    out.append("")
    out.append("---")
    out.append("")
    for q in qs:
        out.append(f"### {q['id']} — {q['marker']}")
        out.append(f"<!-- carter:id={q['id']} file={q['file']} line={q['line']} "
                   f"marker={q['marker']} -->")
        out.append("")
        out.append(f"**Where:** `{q['file']}:{q['line']}`")
        out.append("")
        out.append(f"> {q['claim']}")
        out.append("")
        out.append("> **Answer:**")
        out.append("> **Confirmed by:**")
        out.append("> **Date:**")
        out.append("> **How you know:** measured | from memory | asked someone")
        out.append("")
        out.append("---")
        out.append("")
    return "\n".join(out) + "\n"


PLAN_STAMP = re.compile(r"^@?plan-\d+$")


def is_plan_stamp(commit: str) -> bool:
    """`plan-N` (or `@plan-N`): a plan revision standing in for a commit, for a lake
    with no code yet."""
    return bool(PLAN_STAMP.match(commit or ""))


def default_commit(lake: Path) -> str:
    """What to stamp when no commit was given and the lake has none: `plan-<revision>`
    from lake.yaml, else from prd/sources.md. "" when the lake has no plan revision either."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        import lake_yaml
    except ImportError:
        return ""
    if lake_yaml.source_commit_for(lake):
        return ""
    data = lake_yaml.load(lake) or {}
    rev = str(data.get("plan_revision") or "") or lake_yaml.plan_revision_from(lake)
    return f"plan-{rev}" if rev.isdigit() else ""


def questions_commit(text: str) -> str:
    """The commit the question file was emitted against.

    `--record` has no `--commit` of its own, and a confirmation stamped
    `@unknown-commit` is one `check_stale` can never evaluate — the staleness
    check silently stops covering it, which is worse than not recording it at
    all. The emitted file already carries the commit in its frontmatter, so
    there is no reason to ever guess.
    """
    m = re.search(r'^\s*source_commit:\s*"?(plan-\d+|[0-9a-fA-F]+)"?\s*$', text, re.M)
    return m.group(1) if m else ""


def read_answers(text: str) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Parse a filled question file. Returns (answers, problems).

    A block with no answer is skipped silently — a partial file is the expected
    case. A block that is malformed is reported rather than dropped, because
    losing someone's answer without telling them is the worst outcome here.
    """
    answers: List[Dict[str, Any]] = []
    problems: List[str] = []
    blocks = re.split(r"\n(?=### Q-[0-9a-f]{8} — )", text)
    for block in blocks:
        header = BLOCK_HEADER.search(block)
        if not header:
            continue
        qid = header.group(1)
        meta = META.search(block)
        if not meta:
            problems.append(f"{qid}: metadata comment missing or altered — cannot place "
                            f"this answer back in the lake")
            continue
        fields: Dict[str, str] = {}
        for line in block.splitlines():
            fm = FIELD.match(line.strip())
            if fm:
                fields[fm.group(1).lower()] = fm.group(2).strip()

        answer = fields.get("answer", "")
        if not answer:
            continue                     # unanswered: expected, not a problem
        who = fields.get("confirmed by", "")
        if not who:
            problems.append(f"{qid}: answered but 'Confirmed by' is empty — an answer with "
                            f"no name cannot be attributed, and attribution is the point")
            continue
        how = fields.get("how you know", "").lower()
        # The placeholder left in place means the field was not filled.
        if how.startswith("measured |") or how not in HOW_YOU_KNOW:
            how = ""
        answers.append({
            "id": qid,
            "file": meta.group(2),
            "line": int(meta.group(3)),
            "marker": meta.group(4).strip(),
            "answer": answer,
            "confirmed_by": who,
            "date": fields.get("date", ""),
            "how_you_know": how,
            "strength": "verified" if how == "measured" else "on authority",
        })
    return answers, problems


def record_answer(path: Path, qid: str, answer: str, who: str, date: str,
                  how: str) -> bool:
    """Write one answer into the question file, in the offline format.

    Answers reached in conversation land in the same file the offline path uses,
    so whatever applies them later has ONE input format regardless of how the
    answer was obtained. A chat answer and a posted-back file are the same thing
    by the time they reach P4.
    """
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8")
    blocks = re.split(r"(?=### Q-[0-9a-f]{8} — )", text)
    hit = False
    for i, block in enumerate(blocks):
        header = BLOCK_HEADER.search(block)
        if not header or header.group(1) != qid:
            continue
        blocks[i] = re.sub(
            r"> \*\*Answer:\*\*.*?> \*\*How you know:\*\*[^\n]*",
            (f"> **Answer:** {answer}\n> **Confirmed by:** {who}\n"
             f"> **Date:** {date}\n> **How you know:** {how}"),
            block, flags=re.S)
        hit = True
    if hit:
        path.write_text("".join(blocks), encoding="utf-8")
    return hit


# ── Applying an answer (P4) ───────────────────────────────────────────────────

def confirmation_tag(answer: Dict[str, Any], commit: str) -> str:
    """The marker an answered question becomes.

    Carries its own provenance because a confirmation is a different kind of
    evidence from everything else in the lake: every other claim cites a
    file:line, this one cites a person. Who, when, against which commit, and
    whether they measured it or are going from memory.
    """
    who = answer["confirmed_by"]
    date = answer.get("date") or ""
    strength = answer.get("strength", "on authority")
    if not commit:
        raise ValueError(
            "cannot stamp a confirmation without a commit: check_stale could "
            "never evaluate it. Pass --commit, or emit the question file with "
            "one so it can be read from the frontmatter."
        )
    # `plan-N` is a plan revision, for a lake with no code to take a commit from.
    stamp = f"@{commit.lstrip('@')}"
    return f"[CONFIRMED — {who}, {date}, {stamp}, {strength}]"


def escalation_tag(owner: str, date: str) -> str:
    """A question asked and not answered. Never coerced into a confirmation."""
    return f"[ESCALATED — {owner}, {date}]"


def plan_apply(lake: Path, answer: Dict[str, Any], commit: str) -> Dict[str, Any]:
    """What applying one answer would change — computed, never guessed.

    Returns the primary site (the marker the question came from) and any other
    files that quote the same claim. Semantic reach — "this answer also
    invalidates that requirement" — is NOT computed here: it needs a reader, and
    step-07b dispatches a scan sub-agent for it. This function is the part a
    machine can be certain about.
    """
    rel = answer["file"]
    path = lake / rel
    out: Dict[str, Any] = {"id": answer["id"], "primary": None, "echoes": [],
                           "missing": False}
    if not path.is_file():
        out["missing"] = True
        return out

    lines = path.read_text(encoding="utf-8").splitlines()
    idx = answer["line"] - 1

    if answer["marker"] == FIELD_MARKER:
        # A field line looks the same on every rule, so it cannot be found by searching.
        # It is where the question said it was, or the lake has moved and the answer
        # has to be re-checked by a person.
        m = FIELD_OPEN.match(lines[idx]) if 0 <= idx < len(lines) else None
        if not m:
            out["missing"] = True
            return out
        out["primary"] = {
            "file": rel, "line": idx + 1, "before": lines[idx],
            "after": f"{m.group(1)}{answer['confirmed_by']}, {answer.get('date') or ''}".rstrip(", "),
        }
        # Sign-off: a person has answered, so the planned wording `was:` kept for them
        # to compare is no longer needed. It goes with the confirmation.
        k = idx - 1
        while k >= 0 and lines[k].startswith((" ", "\t")):
            k -= 1
        for w in range(k + 1, len(lines)):
            if not lines[w].startswith((" ", "\t")):
                break
            if WAS_FIELD.match(lines[w]):
                out["primary"]["drop"] = {"line": w + 1, "before": lines[w]}
                break
        # A `plan:` line and the answer "keep the code": the plan is dropped, and the PM is told.
        for w in range(k + 1, len(lines)):
            if not lines[w].startswith((" ", "\t")):
                break
            pm = PLAN_FIELD.match(lines[w])
            if pm:
                if KEEP_CODE.search(answer.get("answer", "")):
                    head = RULE_LINE.match(lines[k]) if k >= 0 else None
                    ref = PLAN_TAIL.search(pm.group(1))
                    out["primary"]["drop_plan"] = {"line": w + 1, "before": lines[w]}
                    out["primary"]["kept"] = {
                        "id": head.group(1) if head else "", "ref": ref.group(1) if ref else "",
                        "code": head.group(2) if head else "", "plan": PLAN_TAIL.sub("", pm.group(1)).strip()}
                break
        return out

    marker = f"[{answer['marker']}]"
    # The line may have moved since the question was emitted; the id is stable
    # but positions are not. Search outward from the recorded line rather than
    # trusting it, and report honestly when the marker is gone.
    candidates = [idx] + [i for i in range(len(lines)) if i != idx]
    for i in candidates:
        if 0 <= i < len(lines) and marker in lines[i]:
            out["primary"] = {
                "file": rel, "line": i + 1,
                "before": lines[i],
                "after": lines[i].replace(marker, confirmation_tag(answer, commit), 1),
            }
            break
    if out["primary"] is None:
        out["missing"] = True
        return out

    # Other files carrying the same marker AND a strong overlap with this claim.
    # The words come from the line actually found, not from the answer record —
    # read_answers carries the answer, not the original claim, and an empty word
    # set would silently find no echoes at all.
    claim_words = {w for w in re.findall(r"[A-Za-z_]{5,}", out["primary"]["before"])}
    if claim_words:
        for other in concept_files(lake):
            orel = other.relative_to(lake).as_posix()
            if orel == rel:
                continue
            try:
                otext = other.read_text(encoding="utf-8")
            except OSError:
                continue
            for i, line in enumerate(otext.splitlines()):
                if marker not in line:
                    continue
                overlap = claim_words & set(re.findall(r"[A-Za-z_]{5,}", line))
                if len(overlap) >= max(3, len(claim_words) // 4):
                    out["echoes"].append({"file": orel, "line": i + 1,
                                          "text": " ".join(line.split())[:160]})
    return out


def apply_answer(lake: Path, plan: Dict[str, Any]) -> bool:
    """Write the single primary edit. Echoes are never written automatically.

    An echo is a *candidate* — a line elsewhere that looks related. Rewriting it
    without a reader having agreed is exactly the failure this phase is designed
    to avoid, so they are reported and left alone.
    """
    primary = plan.get("primary")
    if not primary:
        return False
    path = lake / primary["file"]
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    i = primary["line"] - 1
    if i >= len(lines) or primary["before"] not in lines[i]:
        return False
    ending = "\n" if lines[i].endswith("\n") else ""
    lines[i] = primary["after"] + ending
    drops = [x for x in (primary.get("drop"), primary.get("drop_plan")) if x]
    for drop in sorted(drops, key=lambda x: -x["line"]):        # bottom first: lines above stay put
        d = drop["line"] - 1
        if d < len(lines) and lines[d].rstrip("\r\n") == drop["before"]:
            del lines[d]
    path.write_text("".join(lines), encoding="utf-8")
    if primary.get("kept"):
        add_kept_as_built(lake, primary["kept"])
    return True


def add_kept_as_built(lake: Path, kept: Dict[str, str]) -> None:
    """A person kept the code over the plan (S4): tell the PM in the change list, which is built
    again on the next intake run. The row goes under the table in prd/intake-changes.md."""
    path = lake / "prd" / "intake-changes.md"
    row = "| kept-as-built | %s | %s | %s | %s |  |" % (
        kept["id"], kept["ref"], kept["code"].replace("|", "\\|"), kept["plan"].replace("|", "\\|"))
    if path.is_file():
        text = path.read_text(encoding="utf-8").rstrip("\n") + "\n" + row + "\n"
    else:
        text = ("---\ntype: Intake Change List\ntitle: \"Intake Changes\"\nplan_revision: 0\n"
                "timestamp: \"[date]\"\n---\n\n# Intake changes\n\n"
                "| Outcome | Line | Ref | Old text | New text | Covering specs |\n"
                "|---|---|---|---|---|---|\n" + row + "\n")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _block(lines: List[str], ident: str) -> Optional[Tuple[int, int]]:
    """(start, end) of the rule line `- ID ...` and its indented fields, or None."""
    for i, line in enumerate(lines):
        m = RULE_LINE.match(line)
        if m and m.group(1) == ident:
            j = i + 1
            while j < len(lines) and lines[j].startswith((" ", "\t")) and lines[j].strip():
                j += 1
            return i, j
    return None


def apply_decisions(lake: Path, decisions: List[Dict[str, str]]) -> Dict[str, Any]:
    """The decision checkpoint's answers (S3), as the person gave them. For each:

        {"file": "features/authentication.md", "id": "BR-31", "pick": "plan",
         "plan": "A password has at least 12 characters (F-01.3, plan rev 1)",
         "who": "...", "date": "YYYY-MM-DD"}

    A line (`id` set) is stamped `confirmed: <who>, <date>`. `pick: plan` writes `plan:`;
    `pick: match` only stamps a line the plan agrees with (entry `matched`); `pick: code` leaves the line as it is and returns a `kept-as-built` (the plan differed) or
    `not-in-plan` (`plan` empty) entry for the change list. With no `id` the decision is about
    the whole page: `pick: plan` writes `plan:` into its frontmatter and nothing is stamped.
    Nothing here edits a sentence, `source` or `verified`.
    """
    applied: List[str] = []
    entries: List[Dict[str, str]] = []
    problems: List[str] = []
    for d in decisions:
        path = lake / d["file"]
        if not path.is_file():
            problems.append(f"{d['file']}: not found")
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        if d.get("id"):
            span = _block(lines, d["id"])
            if span is None:
                problems.append(f"{d['file']}: {d['id']} not found")
                continue
            start, end = span
            body = [x for x in lines[start + 1:end] if not PLAN_FIELD.match(x)]   # a new decision replaces `plan:`
            body = [re.sub(r"^(\s{2,}confirmed:\s*).*$",
                           lambda m: f"{m.group(1)}{d['who']}, {d['date']}", x) for x in body]
            if d["pick"] == "plan":
                body.append(f"  plan: {d['plan']}")
            lines[start + 1:end] = body
            ident = d["id"]
            head = RULE_LINE.match(lines[start])
            if d["pick"] == "match":
                entries.append({"outcome": "matched", "line": ident, "ref": d.get("ref", ""),
                                "old": head.group(2) if head else "", "new": head.group(2) if head else ""})
            if d["pick"] == "code":
                entries.append({"outcome": "kept-as-built" if d.get("plan") else "not-in-plan", "line": ident,
                                "ref": (PLAN_TAIL.search(d["plan"]).group(1) if d.get("plan") and PLAN_TAIL.search(d["plan"]) else ""),
                                "old": head.group(2) if head else "",
                                "new": PLAN_TAIL.sub("", d.get("plan", "")).strip()})
        else:
            ident = "page"
            if d["pick"] == "plan":
                if not lines or lines[0] != "---":
                    problems.append(f"{d['file']}: no frontmatter")
                    continue
                end = lines.index("---", 1)
                head = [x for x in lines[1:end] if not x.startswith("plan:")]
                lines[1:end] = head + [f"plan: {d['plan']}"]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        applied.append(f"{d['file']} {ident}")
    return {"applied": applied, "entries": entries, "problems": problems}


# ── Staleness and checkability (P5) ───────────────────────────────────────────

CONFIRMATION = re.compile(
    r"\[CONFIRMED — ([^,\]]+),\s*([^,\]]*),\s*@(\S+?),\s*([^\]]+)\]")
ESCALATION = re.compile(r"\[ESCALATED — ([^,\]]+),\s*([^\]]+)\]")


def find_confirmations(lake: Path) -> List[Dict[str, Any]]:
    """Every confirmation and escalation already recorded in the lake."""
    out: List[Dict[str, Any]] = []
    for path in concept_files(lake):
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        rel = path.relative_to(lake).as_posix()
        for i, line in enumerate(text.splitlines(), 1):
            m = CONFIRMATION.search(line)
            if m:
                out.append({"kind": "confirmed", "file": rel, "line": i,
                            "who": m.group(1).strip(), "date": m.group(2).strip(),
                            "commit": m.group(3).strip(), "strength": m.group(4).strip(),
                            "text": " ".join(line.split())[:200]})
                continue
            e = ESCALATION.search(line)
            if e:
                out.append({"kind": "escalated", "file": rel, "line": i,
                            "who": e.group(1).strip(), "date": e.group(2).strip(),
                            "commit": None, "strength": None,
                            "text": " ".join(line.split())[:200]})
    return out


def check_stale(lake: Path, current_commit: str) -> List[Dict[str, Any]]:
    """Confirmations made against a commit the lake has since moved past.

    A confirmation is true as of a moment. Six months and four hundred commits
    later it may not be, and nothing in the lake would say so — the person who
    knew has moved on and the line still reads as settled fact.

    This does NOT read the concept file's `snapct.source_commit`, and must not:
    that field means "the commit this was derived from" and commit-drift
    detection depends on it keeping that meaning. A confirmation carries its own
    stamp precisely so the two can disagree without either being wrong.
    """
    if not current_commit:
        return []
    stale: List[Dict[str, Any]] = []
    for c in find_confirmations(lake):
        if c["kind"] != "confirmed" or not c["commit"]:
            continue
        if is_plan_stamp(c["commit"]):
            continue        # a plan revision, not a commit: the update flow resets these
        # Short hashes are the norm in these stamps, so compare by prefix in
        # whichever direction is shorter rather than demanding equality.
        a, b = c["commit"], current_commit
        if not (a.startswith(b) or b.startswith(a)):
            stale.append(c)
    return stale


# Questions whose answer is sitting somewhere checkable rather than in someone's
# memory. Carter offers the check instead of asking, and records `verified` only
# when it was actually run. Keyed on words that appear in the claim.
CHECKABLE_HINTS: Tuple[Tuple[str, Tuple[str, ...], str], ...] = (
    ("dead-or-live-code",
     ("still in use", "still called", "legacy", "retained", "deployed", "superseded"),
     "deployment or invocation metrics for the functions in question — a count of "
     "zero over a representative window answers this without anyone remembering"),
    ("value-set",
     ("enum", "status", "free text", "literal", "constant", "values"),
     "grep the codebase for every literal written to the field, and compare that "
     "set against the one the schema declares"),
    ("unused-constant",
     ("no consumer", "no caller", "dormant", "never read"),
     "search for imports and references of the symbol across the whole repo, "
     "including any sibling repository that consumes it"),
    ("config-value",
     ("timeout", "ttl", "retention", "limit", "pool size", "concurrency"),
     "read the deployed configuration for the environment in question rather than "
     "the default in source"),
)


def checkable(claim: str) -> Optional[Dict[str, str]]:
    """Whether a question has an answer that can be measured, and how.

    A measured answer outranks a remembered one, and offering the check costs a
    sentence. Deliberately conservative: a wrong suggestion wastes someone's time
    and teaches them to ignore the next one.
    """
    low = claim.lower()
    for kind, hints, how in CHECKABLE_HINTS:
        if sum(1 for h in hints if h in low) >= 2:
            return {"kind": kind, "how": how}
    return None


# ── CLI ───────────────────────────────────────────────────────────────────────

def _run_self_test() -> int:
    import importlib.util

    path = Path(__file__).resolve().parent / "selftest.py"
    if not path.is_file():
        print("resolve: --self-test needs selftest.py and fixtures/, which "
              "`snapct init` deliberately does not scaffold. Run it from the "
              "installed package instead:\n"
              "  python node_modules/@snap/snapct/snapct/tools/selftest.py "
              "--tool resolve", file=sys.stderr)
        return 2
    spec = importlib.util.spec_from_file_location("_snapct_selftest", path)
    if spec is None or spec.loader is None:
        print(f"resolve: could not load {path}", file=sys.stderr)
        return 2
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.main(["--tool", "resolve", "--verbose"])


def _lake_default(*parts: str) -> str:
    """Default lake location, from preferences.output_root in config.yaml."""
    import os as _os
    import sys as _sys
    _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
    from lake_paths import lake_root
    return str(lake_root().joinpath(*parts))


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Extract the lake's open questions, and round-trip them through a "
                    "file a human can fill in offline.")
    parser.add_argument("--output-dir", default=None,
                        help="lake root (default: preferences.output_root in config.yaml)")
    parser.add_argument("--questions", default=None,
                        help="question file (default: <lake>/prd/open-questions.md)")
    parser.add_argument("--list", action="store_true", help="list open questions")
    parser.add_argument("--emit-questions", action="store_true",
                        help="write the fillable question file")
    parser.add_argument("--read-answers", action="store_true",
                        help="parse a filled question file")
    parser.add_argument("--check-stale", action="store_true",
                        help="report confirmations made against a commit the lake has "
                             "since moved past (needs --commit)")
    parser.add_argument("--status", action="store_true",
                        help="what is settled, what is escalated, what is still open")
    parser.add_argument("--plan", action="store_true",
                        help="show what applying the recorded answers would change, "
                             "and write nothing")
    parser.add_argument("--apply", action="store_true",
                        help="apply the recorded answers (run --plan first)")
    parser.add_argument("--record", nargs=5, metavar=("ID", "ANSWER", "WHO", "DATE", "HOW"),
                        help="write one answer into the question file, in the same "
                             "format the offline path uses")
    parser.add_argument("--decisions", metavar="FILE",
                        help="apply the decision checkpoint's answers (JSON list; see apply_decisions) "
                             "and print the change-list entries they produce")
    parser.add_argument("--commit", default="", help="source commit to stamp")
    parser.add_argument("--force", action="store_true",
                        help="overwrite a question file that already holds answers, "
                             "losing them")
    parser.add_argument("--explain-skips", action="store_true",
                        help="list every marker that did not become a question, and "
                             "why — backticked, or merged into an adjacent claim")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--self-test", action="store_true",
                        help="run this script's own assertions against "
                             "snapct/tools/fixtures/ and exit")
    args = parser.parse_args(argv)

    if args.self_test:
        return _run_self_test()

    args.output_dir = args.output_dir or _lake_default()
    lake = Path(args.output_dir)
    if not lake.is_dir():
        print(f"resolve: {lake} does not exist — nothing to resolve", file=sys.stderr)
        return 2
    qfile = Path(args.questions) if args.questions else lake / "prd" / "open-questions.md"

    if args.decisions:
        try:
            decisions = json.loads(Path(args.decisions).read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            print(f"resolve: cannot read {args.decisions}: {exc}", file=sys.stderr)
            return 2
        result = apply_decisions(lake, decisions)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 1 if result["problems"] else 0

    if args.status:
        recorded = find_confirmations(lake)
        collected_status = collect_questions(lake)
        open_qs = collected_status["questions"]
        confirmed = [c for c in recorded if c["kind"] == "confirmed"]
        escalated = [c for c in recorded if c["kind"] == "escalated"]
        if args.json:
            print(json.dumps({"confirmed": confirmed, "escalated": escalated,
                              "open": open_qs,
                              "skipped": collected_status["skipped"]}, indent=2))
            return 0
        print(f"resolve: {len(confirmed)} confirmed, {len(escalated)} escalated, "
              f"{len(open_qs)} still open")
        render_skips(collected_status["skipped"], args.explain_skips)
        by_strength: Dict[str, int] = {}
        for c in confirmed:
            by_strength[c["strength"]] = by_strength.get(c["strength"], 0) + 1
        for strength, n in sorted(by_strength.items(), key=lambda kv: -kv[1]):
            print(f"  {n:>4}  confirmed, {strength}")
        for e in escalated:
            print(f"    awaiting {e['who']} since {e['date']} — {e['file']}:{e['line']}")
        checkables = [(q, checkable(q["claim"])) for q in open_qs]
        offerable = [(q, c) for q, c in checkables if c]
        if offerable:
            print(f"\n  {len(offerable)} open question(s) may be answerable by checking "
                  f"rather than asking:")
            for q, c in offerable[:10]:
                print(f"    {q['id']}  {c['kind']}")
                print(f"      {c['how']}")
        return 0

    if args.check_stale:
        if not args.commit:
            print("resolve: --check-stale needs --commit <current source commit>",
                  file=sys.stderr)
            return 2
        stale = check_stale(lake, args.commit)
        if args.json:
            print(json.dumps({"stale": stale, "current_commit": args.commit}, indent=2))
            return 0
        if not stale:
            print(f"resolve: no confirmations are behind {args.commit}")
            return 0
        print(f"resolve: {len(stale)} confirmation(s) made against an older commit")
        print("  A confirmation is true as of a moment. These were settled when the")
        print("  code read differently; whether they still hold is a judgement call.")
        for c in stale:
            print(f"    {c['file']}:{c['line']}  @{c['commit']} by {c['who']} "
                  f"({c['strength']})")
        return 1

    if args.plan or args.apply:
        if not qfile.is_file():
            print(f"resolve: {qfile} not found — nothing to apply", file=sys.stderr)
            return 2
        qtext = qfile.read_text(encoding="utf-8")
        answers, problems = read_answers(qtext)
        for prob in problems:
            print(f"resolve: [problem] {prob}", file=sys.stderr)
        if not answers:
            print("resolve: no answers recorded yet — nothing to apply")
            return 0
        # The question file knows which commit it was emitted against; an
        # explicit --commit still wins.
        commit = args.commit or questions_commit(qtext) or default_commit(lake)
        if not commit:
            print("resolve: no commit to stamp — pass --commit, or re-emit the "
                  "question file so its frontmatter carries one. A confirmation "
                  "without a commit is one --check-stale can never evaluate.",
                  file=sys.stderr)
            return 2

        plans = [plan_apply(lake, a, commit) for a in answers]
        by_id = {a["id"]: a for a in answers}
        applied = skipped = 0
        to_apply: List[Dict[str, Any]] = []
        for plan in plans:
            a = by_id[plan["id"]]
            if plan["missing"]:
                print(f"  [skip] {plan['id']}: the {a['marker']} marker is no longer at "
                      f"{a['file']} — the lake changed since the question was asked")
                skipped += 1
                continue
            pr = plan["primary"]
            print(f"  {plan['id']}  {pr['file']}:{pr['line']}")
            # The answer, beside the line it is about. Applying only ever swaps the
            # marker — the sentence is left exactly as it was — so an answer that
            # REFUTES its claim stamps [CONFIRMED] onto something now known to be
            # false, with a named person's authority attached. Whether that has
            # happened is a reading task no script can do, and it is invisible in a
            # before/after diff, because both lines say the same wrong thing. So the
            # answer is printed where a reviewer cannot miss it.
            print(f"    answer: {a['answer'].strip()[:150]}  "
                  f"— {a['confirmed_by']}, {a.get('strength', 'on authority')}")
            print(f"    - {pr['before'].strip()[:150]}")
            print(f"    + {pr['after'].strip()[:150]}")
            if pr.get("drop"):
                print(f"    - {pr['drop']['before'].strip()[:150]}   (sign-off: was: removed)")
            if pr.get("drop_plan"):
                print(f"    - {pr['drop_plan']['before'].strip()[:150]}   "
                      "(keep the code: plan: removed, kept-as-built entry added)")
            print("    ↳ if that answer contradicts the claim, the sentence must be "
                  "rewritten too — a stamp alone leaves a false statement confirmed")
            for echo in plan["echoes"]:
                print(f"    ~ related, NOT changed: {echo['file']}:{echo['line']}  "
                      f"{echo['text'][:90]}")
            to_apply.append(plan)

        if args.apply:
            # Bottom of a file first: dropping a `was:` line moves everything below it,
            # and the planned line numbers of the answers still to apply are from before.
            for plan in sorted(to_apply, key=lambda p: (p["primary"]["file"], -p["primary"]["line"])):
                applied += 1 if apply_answer(lake, plan) else 0
            print(f"\nresolve: applied {applied}, skipped {skipped}")
        else:
            echoes = sum(len(p["echoes"]) for p in plans)
            print(f"\nresolve: {len(plans) - skipped} change(s) planned, {skipped} skipped, "
                  f"{echoes} related line(s) reported but NOT changed")
            print("resolve: nothing written — re-run with --apply to write")
        return 0

    if args.record:
        qid, answer, who, date, how = args.record
        if how not in HOW_YOU_KNOW:
            print(f"resolve: --record HOW must be one of {HOW_YOU_KNOW}", file=sys.stderr)
            return 2
        if record_answer(qfile, qid, answer, who, date, how):
            print(f"resolve: recorded {qid} ({who})")
            return 0
        print(f"resolve: {qid} not found in {qfile}", file=sys.stderr)
        return 2

    if args.read_answers:
        if not qfile.is_file():
            print(f"resolve: {qfile} not found", file=sys.stderr)
            return 2
        answers, problems = read_answers(qfile.read_text(encoding="utf-8"))
        if args.json:
            print(json.dumps({"answers": answers, "problems": problems}, indent=2))
        else:
            print(f"resolve: {len(answers)} answered, {len(problems)} problem(s)")
            for a in answers:
                print(f"  {a['id']}  {a['confirmed_by']} ({a['strength']})  {a['file']}")
            for p in problems:
                print(f"  [problem] {p}")
        return 1 if problems else 0

    collected = collect_questions(lake)
    questions = collected["questions"]

    if args.emit_questions:
        # Emitting rewrites the file whole. `--record` writes answers INTO this same
        # file, and a filled file returned from offline lands back at this same path,
        # so a second emit — the natural move once a later phase opens new questions —
        # destroys answers nobody has applied yet. Recorded and unapplied is the exact
        # state that cannot be reconstructed: the marker is still open in the lake, so
        # the question comes back, and the answer that settled it is gone along with
        # who gave it and how they knew.
        if qfile.is_file():
            try:
                existing, _ = read_answers(qfile.read_text(encoding="utf-8"))
            except OSError:
                existing = []
            # Only answers still waiting to be applied are at risk. An applied one has
            # had its marker replaced, so plan_apply reports it missing — and it stays
            # in the file afterwards, which is why counting every answer here blocked
            # re-emitting for the rest of the run and made "apply them first" advice
            # that could not be followed.
            pending = [a for a in existing
                       if not plan_apply(lake, a, args.commit or "pending")["missing"]]
            # Whatever is here is about to be overwritten, applied or not. The answers
            # are the only record of what a person actually said — the lake keeps who
            # and when, never the words — so the file is kept before it is replaced.
            if existing:
                archive_questions(qfile)
            if pending and not args.force:
                print(f"resolve: {qfile} holds {len(pending)} answer(s) that have not "
                      "been applied. Emitting would overwrite them.", file=sys.stderr)
                print("  Apply them into the lake first:", file=sys.stderr)
                print(f"    resolve.py --output-dir {args.output_dir} --plan   "
                      "# see what they would change", file=sys.stderr)
                print(f"    resolve.py --output-dir {args.output_dir} --apply", file=sys.stderr)
                print("  Then re-emit: the applied questions are settled and will not "
                      "be asked again.", file=sys.stderr)
                print("  Or pass --force to overwrite them.", file=sys.stderr)
                return 1
        qfile.parent.mkdir(parents=True, exist_ok=True)
        qfile.write_text(emit_questions(questions, args.commit or default_commit(lake)),
                         encoding="utf-8")
        print(f"resolve: wrote {len(questions)} question(s) to {qfile}")
        render_skips(collected["skipped"], args.explain_skips)
        return 0

    if args.json:
        print(json.dumps({"questions": questions, "count": len(questions),
                          "skipped": collected["skipped"]}, indent=2))
    else:
        print(f"resolve: {len(questions)} open question(s)")
        by_marker: Dict[str, int] = {}
        for q in questions:
            by_marker[q["marker"]] = by_marker.get(q["marker"], 0) + 1
        for marker, n in sorted(by_marker.items(), key=lambda kv: -kv[1]):
            print(f"  {n:>4}  [{marker}]")
        for q in questions[:20]:
            print(f"    {q['id']}  {q['file']}:{q['line']}  {q['claim'][:70]}")
        render_skips(collected["skipped"], args.explain_skips)
        if len(questions) > 20:
            print(f"    … {len(questions) - 20} more")
    return 0


if __name__ == "__main__":
    sys.exit(main())
