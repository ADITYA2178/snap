"""Writes each story's Jira key into stories-functional.md, as a line under the story heading:

    ## Story 1: Server-side booking rules

    **Jira:** [TRAVEL-101](https://example.atlassian.net/browse/TRAVEL-101)

    **User Story**

Safe to run on every sync: a line with the right key is left alone, a line with another key is
replaced, a missing line is added, and the file is not touched when nothing changes. The file's
line endings and byte-order mark are kept.
"""

import os
import re

from .spec_parser import JIRA_LINE, _FENCE, _STORY_HEADING
from .util import write_text_atomic

FUNCTIONAL_FILE = "stories-functional.md"


def jira_line(key, base_url):
    return f"**Jira:** [{key}]({base_url}/browse/{key})"


def apply_jira_ids(text, keys, base_url):
    """-> (new text, [story ids whose line was added or replaced])

    keys: {story id: Jira key}. A story with no key is left alone, including any line it has.
    """
    bom = "﻿" if text.startswith("﻿") else ""
    text = text[len(bom):]
    lines = re.split(r"(?<=\n)", text)
    if lines and lines[-1] == "":
        lines.pop()
    crlf_count = text.count("\r\n")
    eol = "\r\n" if crlf_count and crlf_count * 2 >= text.count("\n") else "\n"
    changed = []
    out = []
    in_fence = False
    index = 0
    while index < len(lines):
        line = lines[index]
        body = line.rstrip("\r\n")
        out.append(line)
        index += 1
        if _FENCE.match(body):
            in_fence = not in_fence
        heading = None if in_fence else _STORY_HEADING.match(body)
        key = keys.get(heading.group(1)) if heading else None
        if not key:
            continue
        wanted = jira_line(key, base_url)
        # an existing line is the first non-blank line under the heading
        probe = index
        while probe < len(lines) and lines[probe].strip() == "":
            probe += 1
        if probe < len(lines) and JIRA_LINE.match(lines[probe]):
            current = lines[probe].rstrip("\r\n")
            if current != wanted:
                lines[probe] = wanted + lines[probe][len(current):]
                changed.append(heading.group(1))
            continue
        if not line.endswith("\n"):
            out[-1] = line + eol  # the heading was the last line of a file with no final newline
        out.append(eol)
        out.append(wanted + eol)
        if index < len(lines) and lines[index].strip() != "":
            out.append(eol)  # keep a blank line between the new line and the text that follows
        changed.append(heading.group(1))
    return bom + "".join(out), changed


def write_jira_ids(spec_dir, keys, base_url):
    """Update stories-functional.md in the spec folder. -> {file, changed: [ids]}; no file -> changed = []."""
    path = os.path.join(spec_dir, FUNCTIONAL_FILE)
    if not os.path.exists(path):
        return {"file": None, "changed": []}
    with open(path, encoding="utf-8", newline="") as handle:
        text = handle.read()
    new_text, changed = apply_jira_ids(text, keys, base_url)
    if changed:
        write_text_atomic(path, new_text)
    return {"file": path, "changed": changed}
