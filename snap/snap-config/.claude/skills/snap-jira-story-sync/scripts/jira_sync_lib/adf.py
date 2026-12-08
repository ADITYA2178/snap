"""Markdown subset -> Atlassian Document Format.

Supported: headings, paragraphs, bold, italic, inline code, bullet lists, GFM tables.
Anything else is kept as plain text. Never raises.
"""

import re

_WORD = re.compile(r"[A-Za-z0-9_]")


def doc(content):
    return {"type": "doc", "version": 1, "content": content if content else [{"type": "paragraph", "content": []}]}


def text(value, marks=None):
    node = {"type": "text", "text": value}
    if marks:
        node["marks"] = [{"type": mark} for mark in marks]
    return node


def link(value, href):
    """A text node that links to `href` (used by the comments Jira shows to people)."""
    return {"type": "text", "text": value, "marks": [{"type": "link", "attrs": {"href": href}}]}


def paragraph(inlines):
    return {"type": "paragraph", "content": [n for n in inlines if n["type"] != "text" or len(n["text"]) > 0]}


def heading(level, inlines):
    return {
        "type": "heading",
        "attrs": {"level": min(max(level, 1), 6)},
        "content": [n for n in inlines if len(n["text"]) > 0],
    }


def inline(source):
    """Parse inline markdown (bold, italic, code) into ADF text nodes."""
    source = "" if source is None else str(source)
    try:
        return _parse_inline(source, [])
    except Exception:  # noqa: BLE001 - never raises; fall back to plain text
        return [text(source)] if source else []


def _at(s, index):
    return s[index] if 0 <= index < len(s) else ""


def _parse_inline(s, marks):
    out = []
    buf = []

    def flush():
        if buf:
            out.append(text("".join(buf), marks))
            buf.clear()

    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s) and s[i + 1] in "\\`*_|":
            buf.append(s[i + 1])
            i += 2
            continue
        if ch == "`":
            end = s.find("`", i + 1)
            if end > i + 1:
                flush()
                out.append(text(s[i + 1:end], ["code"]))
                i = end + 1
                continue
        if ch in "*_" and _at(s, i + 1) == ch:
            end = s.find(ch + ch, i + 2)
            if end > i + 2:
                flush()
                out.extend(_parse_inline(s[i + 2:end], _add_mark(marks, "strong")))
                i = end + 2
                continue
        if ch in "*_":
            prev = _at(s, i - 1)
            left_ok = ch == "*" or not prev or not _WORD.match(prev)
            end = _find_single(s, ch, i + 1)
            if left_ok and end > i + 1 and _at(s, i + 1) != " ":
                flush()
                out.extend(_parse_inline(s[i + 1:end], _add_mark(marks, "em")))
                i = end + 1
                continue
        buf.append(ch)
        i += 1
    flush()
    return out


def _find_single(s, ch, start):
    j = start
    while j < len(s):
        if s[j] == "\\":
            j += 2
            continue
        if s[j] == ch and _at(s, j + 1) != ch and _at(s, j - 1) != " ":
            following = _at(s, j + 1)
            if not (ch == "_" and following and _WORD.match(following)):
                return j
        j += 1
    return -1


def _add_mark(marks, mark):
    return marks if mark in marks else [*marks, mark]


_TABLE_LINE = re.compile(r"^\s*\|.*\|\s*$")
_SEPARATOR = re.compile(r"^\s*\|(\s*:?-{1,}:?\s*\|)+\s*$")
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_BULLET = re.compile(r"^\s*[-*+]\s+(.*)$")
_FENCE = re.compile(r"^\s*```")


def _split_row(line):
    inner = line.strip()
    if inner.startswith("|"):
        inner = inner[1:]
    if inner.endswith("|"):
        inner = inner[:-1]
    cells = []
    current = []
    i = 0
    while i < len(inner):
        if inner[i] == "\\" and _at(inner, i + 1) == "|":
            current.append("|")
            i += 2
            continue
        if inner[i] == "|":
            cells.append("".join(current).strip())
            current = []
            i += 1
            continue
        current.append(inner[i])
        i += 1
    cells.append("".join(current).strip())
    return cells


def _table(rows, has_header):
    width = max(len(row) for row in rows)
    return {
        "type": "table",
        "attrs": {"isNumberColumnEnabled": False, "layout": "default"},
        "content": [
            {
                "type": "tableRow",
                "content": [
                    {
                        "type": "tableHeader" if has_header and row_index == 0 else "tableCell",
                        "attrs": {},
                        "content": [paragraph(inline(row[col] if col < len(row) else ""))],
                    }
                    for col in range(width)
                ],
            }
            for row_index, row in enumerate(rows)
        ],
    }


def markdown_to_blocks(markdown):
    """Markdown (subset) -> list of ADF block nodes. Never raises."""
    markdown = "" if markdown is None else str(markdown)
    try:
        return _parse_blocks(markdown)
    except Exception:  # noqa: BLE001 - never raises; fall back to plain text
        stripped = markdown.strip()
        return [paragraph([text(stripped)])] if stripped else []


def _parse_blocks(markdown):
    lines = markdown.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    blocks = []
    para = []

    def flush_para():
        if para:
            node = paragraph(inline(" ".join(para)))
            if node["content"]:
                blocks.append(node)
            para.clear()

    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            flush_para()
            i += 1
            continue

        match = _HEADING.match(line)
        if match:
            flush_para()
            node = heading(len(match.group(1)), inline(match.group(2)))
            if node["content"]:
                blocks.append(node)
            i += 1
            continue

        if _TABLE_LINE.match(line):
            flush_para()
            rows = []
            has_header = False
            while i < len(lines) and _TABLE_LINE.match(lines[i]):
                if _SEPARATOR.match(lines[i]):
                    if len(rows) == 1:
                        has_header = True
                else:
                    rows.append(_split_row(lines[i]))
                i += 1
            if rows:
                blocks.append(_table(rows, has_header))
            continue

        if _BULLET.match(line):
            flush_para()
            items = []
            while i < len(lines):
                bullet = _BULLET.match(lines[i])
                if bullet:
                    items.append(bullet.group(1))
                    i += 1
                    continue
                # continuation line of the previous item
                if lines[i].strip() and re.match(r"^\s{2,}", lines[i]) and items:
                    items[-1] += " " + lines[i].strip()
                    i += 1
                    continue
                break
            blocks.append({
                "type": "bulletList",
                "content": [{"type": "listItem", "content": [paragraph(inline(item))]} for item in items],
            })
            continue

        if _FENCE.match(line):
            # fenced code: not in the subset -> plain text paragraph, kept verbatim
            flush_para()
            body = []
            i += 1
            while i < len(lines) and not _FENCE.match(lines[i]):
                body.append(lines[i])
                i += 1
            i += 1
            verbatim = "\n".join(body).strip()
            if verbatim:
                blocks.append(paragraph([text(verbatim)]))
            continue

        para.append(line.strip())
        i += 1
    flush_para()
    return blocks


def markdown_to_adf(markdown):
    return doc(markdown_to_blocks(markdown))
