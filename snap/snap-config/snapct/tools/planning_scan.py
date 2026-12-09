#!/usr/bin/env python3
"""Scan a planning folder: the read-only, no-LLM half of greenfield intake (spec B2).

    python planning_scan.py <planning_root> [--compact]

Lists every file under the folder, in any format. For each file it gives a hash of the
bytes. For Markdown and text files it also splits the text into sections by heading and
reports the PM IDs, the `MQ-` references, the external links and the stated version and
date. For any other format (docx, pdf, html, images) it reports `sections: "not-available"`:
the intake agent reads those files as they are, and update mode compares them as a whole.

Output is JSON on stdout:

    {
      "planning_root": "/abs/path",
      "documents": [
        {"path": "fsd-f01.md",              # relative to the planning folder, always "/"
         "format": "md",                     # lower-case extension without the dot
         "bytes": 1234,
         "file_hash": "9f2c...",             # first 16 hex of SHA-256 of the bytes
         "version": "1.2" | null,            # stated in the header block, as written
         "date": "12 Nov 2026" | null,
         "sections": [
           {"ref": "F-01.4",                 # the PM ID, else the heading slug
            "pm_id": "F-01.4" | null,
            "heading": "F-01.4 Booking limits",
            "level": 3, "line": 120,
            "section_hash": "ab12...",       # hash of the normalised text
            "mq_refs": ["MQ-02"]}
         ] | "not-available",
         "mq_refs": ["MQ-01", "MQ-02"],      # every MQ- reference in the document
         "links": [{"url": "https://...", "label": "text" | null,
                    "heading": "nearest heading" | null, "ref": "section ref" | null}]}
      ]
    }

A heading that carries a PM ID (`F-01`, `F-01.4`, `MQ-12`) starts a section that runs to the
next heading with a PM ID, or to the next heading of the same or a higher level. Headings
without a PM ID under it belong to it. Text before the first heading is the section
`preamble`. Hidden files and folders (names that start with a dot) are skipped.

Exit codes: 0 always, except 2 when the planning folder does not exist.
Standard library only. Python 3.8+.
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

HASH_LEN = 16
TEXT_EXTENSIONS = {".md", ".markdown", ".txt"}

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
PM_ID_RE = re.compile(r"(?<![A-Za-z0-9-])(F-\d+(?:\.\d+)?|MQ-\d+)(?![\w]|\.\d)")
MQ_RE = re.compile(r"(?<![A-Za-z0-9-])MQ-\d+(?![\w])")
URL_RE = re.compile(r"https?://[^\s<>\"'`]+")
MD_LINK_RE = re.compile(r"\[([^\]]*)\]\((https?://[^)\s]+)[^)]*\)")
VERSION_RE = re.compile(r"^\W*(?:\|\s*)?\**\s*version\s*\**\s*(?:[:|]\s*)\**\s*(.+?)[\s|*]*$", re.I)
DATE_RE = re.compile(r"^\W*(?:\|\s*)?\**\s*date\s*\**\s*(?:[:|]\s*)\**\s*(.+?)[\s|*]*$", re.I)
HEADER_LINES = 40          # the header block is read from the first lines only


def short_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:HASH_LEN]


def normalize(text: str) -> str:
    """Whitespace collapsed, Markdown markup stripped. A wording change survives; a
    reflow, a bold marker or a table-pipe change does not."""
    text = MD_LINK_RE.sub(lambda m: "%s %s" % (m.group(1), m.group(2)), text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", text, flags=re.M)
    text = re.sub(r"^[\s|:-]*-{3,}[\s|:-]*$", " ", text, flags=re.M)
    text = re.sub(r"[*_`~>#|]", " ", text)
    return " ".join(text.split())


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "section"


def clean_url(url: str) -> str:
    return url.rstrip(".,;:!?)]}")


def stated_header(lines: List[str]) -> Dict[str, Optional[str]]:
    out = {"version": None, "date": None}   # type: Dict[str, Optional[str]]
    for line in lines[:HEADER_LINES]:
        for key, rx in (("version", VERSION_RE), ("date", DATE_RE)):
            if out[key] is None:
                m = rx.match(line)
                if m and m.group(1).strip(" |*"):
                    out[key] = m.group(1).strip(" |*")
    return out


def split_sections(lines: List[str]) -> List[Dict[str, Any]]:
    """Walk the lines once; return sections with their text, links' headings and levels."""
    sections = []           # type: List[Dict[str, Any]]
    current = {"heading": None, "level": 0, "line": 1, "pm_id": None, "body": [],
               "ref": "preamble", "owner": None}   # type: Dict[str, Any]
    owner = None            # the PM-ID section that heading-less children fold into
    in_fence = False
    used = {"preamble": 1}  # type: Dict[str, int]

    def close() -> None:
        sections.append(current)

    for number, line in enumerate(lines, start=1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
        m = None if in_fence else HEADING_RE.match(line)
        if not m:
            current["body"].append(line)
            continue
        level, heading = len(m.group(1)), m.group(2)
        pm = PM_ID_RE.search(heading)
        pm_id = pm.group(1) if pm else None
        if pm_id is None and owner is not None and level > owner["level"]:
            # A child heading of a PM section: its text and links belong to the owner.
            owner["body"].append(line)
            owner["children"].append({"heading": heading, "start": len(owner["body"])})
            continue
        close()
        if pm_id is not None:
            ref = pm_id
        else:
            ref = slugify(heading)
        n = used.get(ref, 0) + 1
        used[ref] = n
        if n > 1:
            ref = "%s-%d" % (ref, n)
        current = {"heading": heading, "level": level, "line": number, "pm_id": pm_id,
                   "body": [], "ref": ref, "children": []}
        owner = current if pm_id is not None else None
        if pm_id is not None:
            current["level"] = level
    close()
    return [s for s in sections if s["heading"] is not None or "".join(s["body"]).strip()]


def links_in(section: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Links in a section, each with the nearest heading above it."""
    found = []              # type: List[Dict[str, Any]]
    heading = section["heading"]
    children = section.get("children", [])
    for index, line in enumerate(section["body"]):
        for child in children:
            if child["start"] - 1 == index:
                heading = child["heading"]
        labelled = {}       # type: Dict[str, str]
        for m in MD_LINK_RE.finditer(line):
            labelled[clean_url(m.group(2))] = m.group(1).strip()
        for m in URL_RE.finditer(line):
            url = clean_url(m.group(0))
            found.append({"url": url, "label": labelled.get(url) or None,
                          "heading": heading, "ref": section["ref"]})
    return found


def scan_text_document(text: str) -> Dict[str, Any]:
    lines = text.splitlines()
    sections = split_sections(lines)
    out_sections = []       # type: List[Dict[str, Any]]
    links = []              # type: List[Dict[str, Any]]
    seen_links = set()
    for s in sections:
        body = "\n".join(s["body"])
        whole = (s["heading"] or "") + "\n" + body
        out_sections.append({
            "ref": s["ref"],
            "pm_id": s["pm_id"],
            "heading": s["heading"],
            "level": s["level"],
            "line": s["line"],
            "section_hash": short_hash(normalize(whole).encode("utf-8")),
            "mq_refs": sorted(set(MQ_RE.findall(whole))),
        })
        for link in links_in(s):
            key = (link["url"], link["ref"], link["heading"])
            if key not in seen_links:
                seen_links.add(key)
                links.append(link)
    header = stated_header(lines)
    return {"version": header["version"], "date": header["date"],
            "sections": out_sections,
            "mq_refs": sorted(set(MQ_RE.findall(text))),
            "links": links}


def scan_file(root: Path, path: Path) -> Dict[str, Any]:
    data = path.read_bytes()
    entry = {
        "path": path.relative_to(root).as_posix(),
        "format": path.suffix.lower().lstrip(".") or "none",
        "bytes": len(data),
        "file_hash": short_hash(data),
    }   # type: Dict[str, Any]
    if path.suffix.lower() in TEXT_EXTENSIONS:
        entry.update(scan_text_document(data.decode("utf-8", errors="replace")))
    else:
        entry.update({"version": None, "date": None, "sections": "not-available",
                      "mq_refs": [], "links": []})
    return entry


def scan(root: Path) -> Dict[str, Any]:
    files = []              # type: List[Path]
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).parts
        if p.is_file() and not any(part.startswith(".") for part in rel):
            files.append(p)
    return {"planning_root": str(root.resolve()),
            "documents": [scan_file(root, p) for p in files]}


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Scan a planning folder (read-only). JSON on stdout.")
    parser.add_argument("planning_root", help="the folder that holds the planning documents")
    parser.add_argument("--compact", action="store_true", help="one-line JSON")
    args = parser.parse_args(argv)
    root = Path(args.planning_root).expanduser()
    if not root.is_dir():
        print("planning_scan: planning folder not found: %s" % root, file=sys.stderr)
        return 2
    result = scan(root.resolve())
    print(json.dumps(result, ensure_ascii=False, indent=None if args.compact else 2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
