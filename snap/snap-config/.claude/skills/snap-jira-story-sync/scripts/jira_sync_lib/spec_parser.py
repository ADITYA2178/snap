"""Reads a snap-spec folder: stories.yaml (ids, titles, order), stories-functional.md
(description sections), SPEC.md (epic title + summary).

All checks run here, before any Jira call; every problem is collected, not just the first.
"""

import os
import re

from .deps import order_stories
from .util import read_text, to_text

KNOWN_SECTIONS = ["User Story", "Acceptance Criteria", "Edge Cases", "Validation", "Assumptions", "Dependencies", "Open Questions"]
_GWT_WORDS = {"GIVEN", "WHEN", "THEN", "AND", "BUT"}


def _normalise(text):
    text = "" if text is None else str(text)
    if text.startswith("﻿"):
        text = text[1:]
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _indent_of(line):
    return len(line) - len(line.lstrip())


def resolve_spec_dir(path):
    """Folder, or any file inside it, -> folder. Returns None if the path does not exist."""
    absolute = os.path.abspath(path)
    if not os.path.exists(absolute):
        return None
    return absolute if os.path.isdir(absolute) else os.path.dirname(absolute)


# ---------- stories.yaml: a minimal line-based reader for a list of flat mappings ----------

_KEY_VALUE = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*):(?:\s+(.*)|\s*)$")
_LIST_ITEM = re.compile(r"^-\s+(.*)$")
_BLOCK_MARK = re.compile(r"^[>|][+-]?$")


def _unquote(value):
    value = value.strip()
    if len(value) >= 2 and ((value[0] == '"' and value[-1] == '"') or (value[0] == "'" and value[-1] == "'")):
        inner = value[1:-1]
        if value[0] == '"':
            return inner.replace('\\"', '"').replace("\\\\", "\\")
        return inner.replace("''", "'")
    if value == "true":
        return True
    if value == "false":
        return False
    if value in ("", "~", "null"):
        return None
    return value


def _strip_comment(value):
    if re.match(r"""^["']""", value.strip()):
        return value
    return re.sub(r"\s+#.*$", "", value)


def parse_stories_yaml(text):
    """-> {items: [dict], errors: [str]}"""
    lines = _normalise(text).split("\n")
    items = []
    errors = []
    pos = 0
    current = None

    def read_key_value(indent, rest, line_no):
        nonlocal pos
        match = _KEY_VALUE.match(rest)
        if not match:
            errors.append(f'stories.yaml line {line_no}: unrecognised line "{rest.strip()}"')
            return
        key = match.group(1)
        raw = _strip_comment(match.group(2) or "").strip()
        if _BLOCK_MARK.match(raw):
            # block scalar: following lines indented deeper than the key
            folded = raw.startswith(">")
            block = []
            while pos < len(lines):
                line = lines[pos]
                if line.strip() == "":
                    block.append("")
                    pos += 1
                    continue
                if _indent_of(line) <= indent:
                    break
                block.append(line.strip())
                pos += 1
            while block and block[-1] == "":
                block.pop()
            joined = "\n".join(block)
            current[key] = re.sub(r"([^\n])\n(?=[^\n])", r"\1 ", joined) if folded else joined
            return
        if raw.startswith("["):
            if not raw.endswith("]"):
                errors.append(f'stories.yaml line {line_no}: unrecognised list for "{key}"')
                return
            inner = raw[1:-1].strip()
            current[key] = [to_text(_unquote(part)) for part in inner.split(",")] if inner else []
            return
        if raw == "":
            # possible block list ("- x" lines indented deeper)
            found = []
            while pos < len(lines):
                line = lines[pos]
                if line.strip() == "" or line.strip().startswith("#"):
                    pos += 1
                    continue
                item = _LIST_ITEM.match(line.strip())
                if _indent_of(line) <= indent or not item:
                    break
                found.append(to_text(_unquote(_strip_comment(item.group(1)))))
                pos += 1
            current[key] = found if found else None
            return
        current[key] = _unquote(raw)

    while pos < len(lines):
        line = lines[pos]
        line_no = pos + 1
        pos += 1
        stripped = line.strip()
        if stripped == "" or stripped.startswith("#") or stripped == "---":
            continue
        indent = _indent_of(line)
        item = _LIST_ITEM.match(line.lstrip())
        if indent == 0 and item:
            current = {}
            items.append(current)
            # keys of the item sit where the text after "- " starts
            read_key_value(len(line) - len(item.group(1)), item.group(1), line_no)
            continue
        if current is not None and indent > 0:
            read_key_value(indent, line.lstrip(), line_no)
            continue
        errors.append(f'stories.yaml line {line_no}: expected a list item ("- id: ...") but found "{stripped}"')
    if not items and not errors:
        errors.append('stories.yaml: no stories found (expected a top-level list of "- id: ..." items)')
    return {"items": items, "errors": errors}


# ---------- stories-functional.md ----------

_FENCE = re.compile(r"^\s*```")
_STORY_HEADING = re.compile(r"^##\s+Story\s+([A-Za-z0-9_.-]+)\s*:\s*(.*?)\s*$")
_TOP_HEADING = re.compile(r"^#{1,2}\s")
_SECTION_HEADING = re.compile(r"^\s*\*\*([^*]+?)\*\*\s*:?\s*$")


# The line this skill writes under a story heading: **Jira:** [TRAVEL-101](https://.../browse/TRAVEL-101)
JIRA_LINE = re.compile(r"^\*\*Jira:\*\*(?:\s|$)")


def split_functional(text):
    """-> [{id, title, sections: [{name, text}]}]

    A `**Jira:**` line directly under a story heading (written by this skill) is not story text:
    it is skipped, so it never reaches Jira or the content hash.
    """
    stories = []
    current = None
    in_fence = False
    for line in _normalise(text).split("\n"):
        if _FENCE.match(line):
            in_fence = not in_fence
        heading = None if in_fence else _STORY_HEADING.match(line)
        if heading:
            current = {"id": heading.group(1), "title": heading.group(2), "lines": [], "started": False}
            stories.append(current)
            continue
        if not in_fence and _TOP_HEADING.match(line) and current is not None:
            # another level-1/2 heading ends the current story
            current = None
            continue
        if current is not None:
            if not current["started"] and line.strip():
                current["started"] = True
                if JIRA_LINE.match(line):
                    continue
            current["lines"].append(line)
    return [{"id": s["id"], "title": s["title"], "sections": _split_sections(s["lines"])} for s in stories]


def _split_sections(lines):
    sections = []
    current = {"name": None, "lines": []}
    known = {name.lower(): name for name in KNOWN_SECTIONS}

    def keep(section):
        return section["name"] is not None or any(line.strip() for line in section["lines"])

    for line in lines:
        match = _SECTION_HEADING.match(line)
        name = re.sub(r"\s*:$", "", match.group(1).strip()).strip() if match else ""  # "**Dependencies:**" too
        if match and name and name.upper() not in _GWT_WORDS:
            if keep(current):
                sections.append(current)
            current = {"name": known.get(name.lower(), name), "lines": []}
            continue
        current["lines"].append(line)
    if keep(current):
        sections.append(current)
    return [{"name": s["name"], "text": "\n".join(s["lines"]).strip()} for s in sections]


# ---------- Dependencies prose ----------

# one id or a range ("1-3", "1–3"); separators: ",", ", and", ", or", "&", "and", "or"
_REF_ITEM = r"[0-9]+(?:\.[0-9]+)?(?:\s*[-–]\s*[0-9]+)?"
_REF_SEP = r"(?:\s*,\s*(?:(?:and|or)\s+)?|\s*&\s*|\s+(?:and|or)\s+)"
REF_RE = re.compile(
    rf"(?<![A-Za-z0-9_])stor(?:y|ies)\s+({_REF_ITEM}(?:{_REF_SEP}(?:story\s+)?{_REF_ITEM})*)",
    re.I,
)
_REF_ID = re.compile(r"([0-9]+(?:\.[0-9]+)?)(?:\s*[-–]\s*([0-9]+))?")


def expand_ref_ids(text):
    """ "1, 2, and 4-6" -> ["1","2","4","5","6"] """
    ids = []
    for match in _REF_ID.finditer(text):
        first, last = match.group(1), match.group(2)
        if last is not None and "." not in first and int(last) >= int(first) and int(last) - int(first) <= 100:
            ids.extend(str(n) for n in range(int(first), int(last) + 1))
        else:
            ids.append(first)
            if last is not None:
                ids.append(last)
    return ids


def parse_dependencies(text):
    """-> {ids: [str], refs: [{id, reason}], unparsed: bool}"""
    body = ("" if text is None else str(text)).strip()
    if not body or re.match(r"^(none\.?|-|n/a\.?)$", body, re.I):
        return {"ids": [], "refs": [], "unparsed": False}
    refs = []
    matches = list(REF_RE.finditer(body))
    for index, match in enumerate(matches):
        next_start = matches[index + 1].start() if index + 1 < len(matches) else len(body)
        reason = re.split(r"[;\n]", body[match.end():next_start])[0].strip()
        reason = re.sub(r"[.,]+$", "", reason).strip()
        for ref_id in expand_ref_ids(match.group(1)):
            refs.append({"id": ref_id, "reason": reason})
    ids = list(dict.fromkeys(ref["id"] for ref in refs))
    return {"ids": ids, "refs": refs, "unparsed": len(ids) == 0}


# ---------- SPEC.md ----------

_TITLE = re.compile(r"^#\s+(.+?)\s*$")
_NOT_PROSE = re.compile(r"^\s*(#|>|[-*+]\s|[0-9]+\.\s|```|\|)")


def parse_spec_md(text):
    """-> {title, summary}: the first "# " heading and the first prose paragraph after it."""
    body = _normalise(text)
    if body.startswith("---\n"):
        end = body.find("\n---", 4)
        if end != -1:
            body = body[body.find("\n", end + 1) + 1:]
    lines = body.split("\n")
    title = None
    summary = None
    index = 0
    while index < len(lines):
        match = _TITLE.match(lines[index])
        index += 1
        if match:
            title = match.group(1)
            break
    if title:
        paragraph = []
        while index < len(lines):
            line = lines[index]
            index += 1
            if line.strip() == "" or _NOT_PROSE.match(line):
                if paragraph:
                    break
                continue
            paragraph.append(line.strip())
        summary = " ".join(paragraph) if paragraph else None
    return {"title": title, "summary": summary}


_JIRA_KEY = re.compile(r"^[A-Za-z][A-Za-z0-9_]*-[0-9]+$")
_NO_EPIC = {"", "none", "n/a", "-", "~", "null"}
# one value (double-quoted, single-quoted or bare), then an optional "# comment"
_EPIC_LINE = re.compile(r"""^epic:[ \t]*(?:"([^"]*)"|'([^']*)'|([^\s#"']*))[ \t]*(?:#.*)?$""")


def parse_frontmatter_epic(text):
    """The `epic:` key of SPEC.md's leading frontmatter block -> (key or None, warning or None).

    Only a top-level key inside the block counts. An empty value, "none" and the like mean no
    epic; anything else must look like a Jira key (letters, a dash, digits) or it is ignored
    with a warning.
    """

    def ignored(shown):
        return None, f'SPEC.md frontmatter epic "{shown}" is not a Jira epic key (like TRAVEL-12); ignoring it'

    body = _normalise(text)
    if not body.startswith("---\n"):
        return None, None
    end = body.find("\n---", 4)
    if end == -1:
        return None, None
    for line in body[4:end].split("\n"):
        if not line.startswith("epic:"):
            continue
        match = _EPIC_LINE.match(line.rstrip())
        if not match:
            return ignored(line[5:].strip())
        value = next((g for g in match.groups() if g is not None), "").strip()
        if value.lower() in _NO_EPIC:
            return None, None
        if _JIRA_KEY.match(value):
            return value.upper(), None
        return ignored(value)
    return None, None


# ---------- whole spec ----------


def parse_spec(spec_dir):
    """-> {ok, dir, folderName, title, summary, stories, order, errors, warnings}

    stories: [{id, title, yaml, sections, blockedBy, depRefs}]
    """
    errors = []
    warnings = []
    directory = os.path.abspath(spec_dir)
    folder_name = os.path.basename(directory)
    yaml_path = os.path.join(directory, "stories.yaml")
    md_path = os.path.join(directory, "stories-functional.md")
    spec_path = os.path.join(directory, "SPEC.md")
    out = {
        "ok": False, "dir": directory, "folderName": folder_name, "title": None, "summary": None, "epic": None,
        "stories": [], "order": [], "errors": errors, "warnings": warnings,
    }

    if not os.path.exists(yaml_path):
        errors.append(f"stories.yaml not found in {directory}")
    if not os.path.exists(md_path):
        errors.append(f"stories-functional.md not found in {directory}")
    if errors:
        return out

    parsed_yaml = parse_stories_yaml(read_text(yaml_path))
    items = parsed_yaml["items"]
    errors.extend(parsed_yaml["errors"])
    functional = split_functional(read_text(md_path))

    if os.path.exists(spec_path):
        spec_text = read_text(spec_path)
        spec_md = parse_spec_md(spec_text)
        out["title"] = spec_md["title"]
        out["summary"] = spec_md["summary"]
        out["epic"], epic_warning = parse_frontmatter_epic(spec_text)
        if epic_warning:
            warnings.append(epic_warning)
        if not spec_md["title"]:
            warnings.append('SPEC.md has no "# " title; using the folder name as the epic title')
    else:
        warnings.append("SPEC.md not found; using the folder name as the epic title")
    if not out["title"]:
        out["title"] = folder_name

    # ids
    seen = set()
    yaml_stories = []
    for index, item in enumerate(items):
        raw_id = item.get("id")
        story_id = "" if raw_id is None else to_text(raw_id).strip()
        if not story_id:
            errors.append(f"stories.yaml item {index + 1} has no id")
            continue
        if story_id in seen:
            errors.append(f"Duplicate story id {story_id}")
            continue
        seen.add(story_id)
        title = item.get("title")
        has_title = isinstance(title, str) and bool(title)
        if not has_title:
            errors.append(f"Story {story_id} has no title in stories.yaml")
        yaml_stories.append({"id": story_id, "title": title if isinstance(title, str) else "", "yaml": item})

    md_by_id = {}
    for entry in functional:
        if entry["id"] in md_by_id:
            errors.append(f"Duplicate story id {entry['id']} in stories-functional.md")
            continue
        md_by_id[entry["id"]] = entry
    for story in yaml_stories:
        if story["id"] not in md_by_id:
            errors.append(f"Story {story['id']} missing from stories-functional.md")
    for entry in functional:
        if entry["id"] not in seen:
            errors.append(f"Story {entry['id']} is in stories-functional.md but missing from stories.yaml")

    # stories + dependencies
    for story in yaml_stories:
        entry = md_by_id.get(story["id"])
        if entry and entry["title"].strip() != story["title"].strip():
            warnings.append(
                f'Story {story["id"]} title differs: stories.yaml "{story["title"]}" vs '
                f'stories-functional.md "{entry["title"]}" (Jira uses the yaml title)'
            )
        sections = entry["sections"] if entry else []
        dep_refs = []
        yaml_deps = story["yaml"].get("depends_on")
        if isinstance(yaml_deps, list):
            blocked_by = list(dict.fromkeys(to_text(d) for d in yaml_deps))
        else:
            dep_section = next((s for s in sections if s["name"] == "Dependencies"), None)
            parsed = parse_dependencies(dep_section["text"] if dep_section else "")
            blocked_by = parsed["ids"]
            dep_refs = parsed["refs"]
            if parsed["unparsed"]:
                shown = re.sub(r"\s+", " ", dep_section["text"])[:80]
                warnings.append(f'Story {story["id"]}: Dependencies text names no "Story <n>"; no link will be made ("{shown}")')
        for blocker in blocked_by:
            if blocker == story["id"]:
                errors.append(f"Story {story['id']} depends on itself")
            elif blocker not in seen:
                errors.append(f"Story {story['id']} depends on Story {blocker}, which is not in this spec")
        out["stories"].append({
            "id": story["id"], "title": story["title"], "yaml": story["yaml"], "sections": sections,
            "blockedBy": [b for b in blocked_by if b != story["id"] and b in seen], "depRefs": dep_refs,
        })

    ordered = order_stories([{"id": s["id"], "blockedBy": s["blockedBy"]} for s in out["stories"]])
    for cycle in ordered["cycles"]:
        errors.append(f"Dependency cycle: {' → '.join(cycle)}")
    out["order"] = [] if ordered["cycles"] else ordered["order"]
    out["ok"] = len(errors) == 0
    return out
