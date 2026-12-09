#!/usr/bin/env python3
"""
check_docs.py — the prompt pack's internal references, checked mechanically.

SnapCT is mostly prompts. SNAPCT.md routes a user command to a step file, a step
file links to a sibling step, and the whole thing is markdown — so a command that
names a step file which does not exist, or a `./step-*.md` link that no longer
resolves, breaks a run without breaking anything a test currently watches. The
tool selftests cover snapct/tools/*.py and assert nothing about the documents
those tools serve.

This script closes that gap. It reads the pack rather than the lake, so it is not
part of step-04 verification and does not look at the lake at all.

Eight checks:

    routed       every `snapct/steps/<file>.md` named in SNAPCT.md exists
    linked       every relative ./*.md link inside a step file resolves
    reachable    every step file on disk is named by SNAPCT.md or by another
                 step — an orphan step is one nobody can reach
    agents       every steps/agents/*.md referenced by a step file exists
    defaults     every question a step poses states its default. Unattended mode
                 reads that default; a question without one has nothing to take,
                 and the failure is silent
    parity       every command in SNAPCT.md's table also appears in the README,
                 so the two do not drift
    templates    every `snapct/templates/<file>` a prompt names exists, and no prompt
                 names a template that has been retired. A retired template still
                 named is a step that tells Carter to fill in a file that is gone
    placeholders every [Placeholder] in a new-shape template is listed in that
                 template's own `Placeholders:` comment, and every listed one is
                 used. An undocumented placeholder is one Carter has to guess at
    config       a file config.yaml points at exists, AND a preferences key the
                 prompts reference is actually defined in config.yaml. Both
                 directions matter: a key pointing nowhere fails silently, and so
                 does a key the prompts rely on that the template never ships

Reports; it does not judge. Exit codes let CI decide.

    python check_docs.py                  # check the pack this script sits in
    python check_docs.py --root <path>    # check another checkout
    python check_docs.py --json
    python check_docs.py --self-test

Requirements: Python 3.8+, no external dependencies — the same floor the rest of
snapct/tools/ holds to.

Exit codes:
    0  every reference resolves
    1  at least one broken reference
    2  could not run (pack not found where expected)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from typing import Any, Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))

# `snapct/steps/step-04-verification.md` wherever it appears in prose or a table.
STEP_REF = re.compile(r"snapct/steps/([A-Za-z0-9._-]+\.md)")
# A relative markdown link from one pack file to another: [text](./step-08-write-back.md)
REL_LINK = re.compile(r"\]\((\./[A-Za-z0-9._/-]+\.md)\)")
# An agent file named from a step. The pack has TWO agent directories and both are
# legitimate: snapct/agents/ holds the orchestrator persona, snapct/steps/agents/
# holds the sub-agent files. A reference is broken only if it resolves in neither.
AGENT_REF = re.compile(r"(?:snapct/|steps/)?agents/([A-Za-z0-9._-]+\.md)")
# An `Output to user:` block, up to the fence that closes it.
ASK_BLOCK = re.compile(r"Output to user:(.{0,900}?)```", re.S)
# Does that block actually pose a choice, rather than report something?
POSES_CHOICE = re.compile(r"\(yes ?/ ?no|^\s*Which .*\?|\? *$|\(rebuild ?/", re.M)
# One row of SNAPCT.md's user-command table.
CMD_ROW = re.compile(r"^\| (`[^|]+?`[^|]*?) \|", re.M)


# Templates that were folded into the feature page. Their content moved; the files are gone.
# A prompt that still names one tells Carter to fill in a file that does not exist.
RETIRED_TEMPLATES = (
    "feature-requirement-group", "business-rule-group", "edge-case-set",
    "user-journey.template",
)
# Templates that must document their own placeholders. A new template belongs here the day it is added.
DOCUMENTED_TEMPLATES = (
    "feature.template.md", "product-journey.template.md", "product-rules.template.md",
    "prd-index.template.md", "lake.template.yaml", "agents-candidates.template.md",
)
TEMPLATE_REF = re.compile(r"snapct/templates/([A-Za-z0-9._-]+\.(?:md|yaml|json))")
# `[Like this]`, but not a link's text, a task checkbox or a one-character marker.
PLACEHOLDER = re.compile(r"\[([^\[\]\n]+)\](?!\()")
# Text that is written in square brackets on purpose and is not a placeholder: the markers
# the lake still uses, and the two literals a line carries when there is nothing to cite.
LITERAL_BRACKETS = {
    "VERIFIED", "NEEDS CONFIRMATION", "ASSUMED", "NEEDS HUMAN INPUT", "TODO",
    "not stated", "not in code",
    "", "x", "X", "*",                      # task checkboxes and Mermaid's start/end state
}


def _read(path: str) -> str:
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def _placeholders_documented(text: str, is_yaml: bool) -> Optional[set]:
    """The tokens a template's `Placeholders:` comment lists, or None if it has none."""
    if is_yaml:
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if line.lstrip("# ").startswith("Placeholders:"):
                out, j = set(), i + 1
                while j < len(lines) and lines[j].startswith("#"):
                    m = re.match(r"#\s*-\s*\[([^\]]+)\]", lines[j])
                    if m:
                        out.add(m.group(1).strip())
                    j += 1
                return out
        return None
    m = re.search(r"<!--\s*Placeholders:(.*?)-->", text, re.S)
    if not m:
        return None
    return {t.strip() for t in re.findall(r"^\s*-\s*\[([^\]]+)\]", m.group(1), re.M)}


def _placeholders_used(text: str, is_yaml: bool) -> set:
    """Every [Placeholder] in the template body: outside the documentation comment, outside
    code fences, and not a `tags:` list."""
    if is_yaml:
        doc = re.search(r"^#\s*Placeholders:.*?(?=^[^#]|\Z)", text, re.M | re.S)
        body = text.replace(doc.group(0), "") if doc else text
        # A flow map such as `rules: { budget: 1500 }` holds YAML lists, not placeholders.
        body = "\n".join(l for l in body.splitlines() if "{" not in l)
    else:
        body = re.sub(r"<!--\s*Placeholders:.*?-->", "", text, flags=re.S)
        body = re.sub(r"```.*?```", "", body, flags=re.S)
    body = "\n".join(l for l in body.splitlines() if not l.lstrip().startswith("tags:"))
    return {t.strip() for t in PLACEHOLDER.findall(body)} - LITERAL_BRACKETS


def check_templates(root: str, pack: str, prompt_files: List[str], result: Dict[str, Any]) -> None:
    tdir = os.path.join(pack, "templates")
    if not os.path.isdir(tdir):
        return

    # templates — every file a prompt names exists; no prompt names a retired one.
    for path in prompt_files:
        text = _read(path)
        rel = os.path.relpath(path, root)
        for name in sorted(set(TEMPLATE_REF.findall(text))):
            result["checked"] += 1
            if not os.path.isfile(os.path.join(tdir, name)):
                result["broken"].append({
                    "kind": "templates", "from": rel, "to": f"snapct/templates/{name}",
                    "why": "names a template that does not exist"})
        for stem in RETIRED_TEMPLATES:
            if stem in text:
                result["checked"] += 1
                result["broken"].append({
                    "kind": "templates", "from": rel, "to": stem,
                    "why": "names a retired template — its content moved into the feature page"})

    # placeholders — the new-shape templates document every placeholder they use.
    for name in DOCUMENTED_TEMPLATES:
        path = os.path.join(tdir, name)
        if not os.path.isfile(path):
            result["checked"] += 1
            result["broken"].append({
                "kind": "placeholders", "from": f"snapct/templates/{name}", "to": name,
                "why": "a template that must document its placeholders is missing"})
            continue
        text = _read(path)
        is_yaml = name.endswith((".yaml", ".yml"))
        listed = _placeholders_documented(text, is_yaml)
        rel = os.path.relpath(path, root)
        result["checked"] += 1
        if listed is None:
            result["broken"].append({
                "kind": "placeholders", "from": rel, "to": "Placeholders:",
                "why": "no `Placeholders:` comment — Carter has to guess what each [bracket] means"})
            continue
        used = _placeholders_used(text, is_yaml)
        for tok in sorted(used - listed):
            result["broken"].append({
                "kind": "placeholders", "from": rel, "to": f"[{tok}]",
                "why": "placeholder is used but not documented in the template's Placeholders: comment"})
        for tok in sorted(listed - used - LITERAL_BRACKETS):
            result["broken"].append({
                "kind": "placeholders", "from": rel, "to": f"[{tok}]",
                "why": "documented in the Placeholders: comment but never used — the list has gone stale"})


def check(root: str) -> Dict[str, Any]:
    """Every internal reference in the prompt pack, resolved or reported."""
    pack = os.path.join(root, "snapct")
    steps_dir = os.path.join(pack, "steps")
    snapct_md = os.path.join(pack, "SNAPCT.md")

    result: Dict[str, Any] = {
        "root": root, "checked": 0, "broken": [], "orphans": [],
        "steps_on_disk": [], "missing_pack": False,
    }

    if not os.path.isdir(steps_dir) or not os.path.isfile(snapct_md):
        result["missing_pack"] = True
        return result

    on_disk = sorted(f for f in os.listdir(steps_dir)
                     if f.endswith(".md") and f.startswith("step-"))
    result["steps_on_disk"] = on_disk

    step_files = [os.path.join(steps_dir, f) for f in on_disk]
    named_anywhere = set()

    # 1. routed — SNAPCT.md names a step file that must exist.
    snapct_text = _read(snapct_md)
    for name in STEP_REF.findall(snapct_text):
        result["checked"] += 1
        named_anywhere.add(name)
        if not os.path.isfile(os.path.join(steps_dir, name)):
            result["broken"].append({
                "kind": "routed", "from": "snapct/SNAPCT.md", "to": name,
                "why": "SNAPCT.md routes to a step file that does not exist"})

    # 2. linked + 4. agents — references made from inside a step file.
    for path in step_files:
        text = _read(path)
        rel = os.path.relpath(path, root)

        for name in STEP_REF.findall(text):
            named_anywhere.add(name)

        for link in REL_LINK.findall(text):
            result["checked"] += 1
            target = os.path.normpath(os.path.join(os.path.dirname(path), link))
            base = os.path.basename(target)
            if base.startswith("step-"):
                named_anywhere.add(base)
            if not os.path.isfile(target):
                result["broken"].append({
                    "kind": "linked", "from": rel, "to": link,
                    "why": "relative link does not resolve"})

        for agent in AGENT_REF.findall(text):
            result["checked"] += 1
            candidates = [os.path.join(steps_dir, "agents", agent),
                          os.path.join(pack, "agents", agent)]
            if not any(os.path.isfile(c) for c in candidates):
                result["broken"].append({
                    "kind": "agents", "from": rel, "to": f"agents/{agent}",
                    "why": "step names an agent file that exists in neither "
                           "snapct/steps/agents/ nor snapct/agents/"})

    # 3. reachable — a step nobody names is a step nobody can run.
    for name in on_disk:
        if name not in named_anywhere:
            result["orphans"].append(name)

    # 5. defaults — a question with no stated default breaks unattended mode
    #    silently, because that is the value the mode falls back to.
    for path in step_files + [snapct_md]:
        rel = os.path.relpath(path, root)
        for m in ASK_BLOCK.finditer(_read(path)):
            block = m.group(1)
            if not POSES_CHOICE.search(block):
                continue                      # a report, not a question
            result["checked"] += 1
            if "default" not in block.lower():
                first = next((l.strip() for l in block.splitlines()
                              if "?" in l), block.strip()[:60])
                result["broken"].append({
                    "kind": "defaults", "from": rel, "to": first[:80],
                    "why": "question states no default — unattended mode has "
                           "nothing to fall back on"})

    # 7. config — a preference naming a file must name one that is there. A
    #    writing_rules key pointing at a deleted file fails silently: documents
    #    just quietly stop following any house style.
    cfg = _read(os.path.join(pack, "config.yaml"))
    m = re.search(r"^\s*writing_rules:\s*[\"']?([^\"'#\n]+)", cfg, re.M)
    if m:
        value = m.group(1).strip()
        if value.lower() not in ("none", "null", "false", ""):
            result["checked"] += 1
            target = value if os.path.isabs(value) else os.path.join(root, value)
            if not os.path.isfile(target):
                result["broken"].append({
                    "kind": "config", "from": "snapct/config.yaml", "to": value,
                    "why": "preferences.writing_rules names a file that does not exist"})

    # The other direction: the prompts reference `preferences.<key>`, so the
    # shipped template has to define it. A key the prompts rely on and the
    # template omits reads fine in review and is absent on every fresh install.
    referenced = set()
    for path in step_files + [snapct_md, os.path.join(steps_dir, "agents",
                                                      "_shared-preamble.md")]:
        referenced |= set(re.findall(r"`?preferences\.([a-z_]+)`?", _read(path)))
    for key in sorted(referenced):
        result["checked"] += 1
        if not re.search(r"^\s*%s\s*:" % re.escape(key), cfg, re.M):
            result["broken"].append({
                "kind": "config", "from": "snapct/config.yaml", "to": f"preferences.{key}",
                "why": "the prompts reference this preference but config.yaml does not "
                       "define it — absent on every fresh install"})

    # 8. templates + placeholders — the templates the prompts fill in.
    prompt_files = step_files + [snapct_md, os.path.join(pack, "SNAPCT-ux.md"),
                                 os.path.join(pack, "state.yaml")]
    for d in (os.path.join(steps_dir, "agents"), os.path.join(pack, "agents")):
        if os.path.isdir(d):
            prompt_files += [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith(".md")]
    check_templates(root, pack, [f for f in prompt_files if os.path.isfile(f)], result)

    # 6. parity — SNAPCT.md's command table against the README's copy of it.
    readme = os.path.join(root, "README.md")
    if os.path.isfile(readme):
        text = _read(snapct_md)
        start = text.find("## User commands")
        if start != -1:
            end = text.find("\n## ", start + 5)
            table = text[start:end if end != -1 else len(text)]
            # Scope to the README's own command table, not the whole file — a
            # command named in passing in the prose is not the same as a row in
            # the menu, and it is the menu that drifts.
            readme_text = _read(readme)
            rstart = readme_text.find("| Say | Effect |")
            if rstart == -1:
                result["broken"].append({
                    "kind": "parity", "from": "README.md", "to": "| Say | Effect |",
                    "why": "README has no command table to compare against"})
            else:
                rend = readme_text.find("\n\n", rstart)
                menu = readme_text[rstart:rend if rend != -1 else len(readme_text)]
                for row in CMD_ROW.findall(table):
                    names = re.findall(r"`([^`]+)`", row)
                    if not names:
                        continue
                    result["checked"] += 1
                    if not any(n in menu for n in names):
                        result["broken"].append({
                            "kind": "parity", "from": "snapct/SNAPCT.md",
                            "to": names[0],
                            "why": "command is in SNAPCT.md's table but not in "
                                   "the README's command menu"})

    return result


def report(r: Dict[str, Any], as_json: bool = False) -> int:
    if as_json:
        print(json.dumps(r, indent=1))
        return 2 if r["missing_pack"] else (1 if r["broken"] else 0)

    if r["missing_pack"]:
        print(f"check_docs: no prompt pack under {r['root']}/snapct — "
              f"expected SNAPCT.md and steps/", file=sys.stderr)
        return 2

    print("check_docs: prompt pack internal references")
    print(f"  step files on disk    : {len(r['steps_on_disk'])}")
    print(f"  references checked    : {r['checked']}")
    print(f"  broken                : {len(r['broken'])}")
    print(f"  unreachable steps     : {len(r['orphans'])}")

    if r["broken"]:
        print()
        for b in r["broken"]:
            print(f"  [{b['kind']}] {b['from']} → {b['to']}")
            print(f"            {b['why']}")
    if r["orphans"]:
        print()
        for name in r["orphans"]:
            print(f"  [orphan] steps/{name} is named by nothing — "
                  f"no command or step can reach it")

    print()
    verdict = "ok" if not r["broken"] else f"{len(r['broken'])} broken reference(s)"
    print(f"check_docs: {verdict}")
    return 1 if r["broken"] else 0


# ── Self-test ─────────────────────────────────────────────────────────────────

def _write(path: str, text: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def self_test() -> int:
    """Assertions against built trees, so the whole path runs, not just a regex."""
    failures: List[str] = []

    def expect(cond: bool, msg: str) -> None:
        if not cond:
            failures.append(msg)

    with tempfile.TemporaryDirectory() as tmp:
        # A pack where everything resolves.
        _write(os.path.join(tmp, "snapct", "SNAPCT.md"),
               "| `resolve` | Load `snapct/steps/step-07-resolve.md` and work. |\n")
        _write(os.path.join(tmp, "snapct", "steps", "step-07-resolve.md"),
               "See [step-08](./step-08-write-back.md) and steps/agents/phase2-sa-3.md.\n")
        _write(os.path.join(tmp, "snapct", "steps", "step-08-write-back.md"),
               "Back to [resolve](./step-07-resolve.md).\n")
        _write(os.path.join(tmp, "snapct", "steps", "agents", "phase2-sa-3.md"), "x\n")
        _write(os.path.join(tmp, "snapct", "agents", "carter.md"), "persona\n")

        r = check(tmp)
        expect(r["broken"] == [], f"a consistent pack should report nothing: {r['broken']}")

        # The pack has two agent directories and a reference may name either.
        _write(os.path.join(tmp, "snapct", "steps", "step-07-resolve.md"),
               "The greeting is defined in `snapct/agents/carter.md` and the scan agent "
               "is steps/agents/phase2-sa-3.md. Still links [step-08](./step-08-write-back.md).\n")
        r = check(tmp)
        expect(not any(b["kind"] == "agents" for b in r["broken"]),
               "an agent in snapct/agents/ resolves as readily as one in steps/agents/")
        expect(r["orphans"] == [], f"both steps are named, so neither is an orphan: {r['orphans']}")
        expect(r["checked"] >= 4, "every reference should be counted")

        # A command routing to a step that does not exist.
        _write(os.path.join(tmp, "snapct", "SNAPCT.md"),
               "| `x` | Load `snapct/steps/step-99-nope.md` and go. |\n")
        r = check(tmp)
        expect(any(b["kind"] == "routed" for b in r["broken"]),
               "a command naming a missing step must be reported as routed")

        # A step file nobody names.
        _write(os.path.join(tmp, "snapct", "SNAPCT.md"),
               "| `resolve` | Load `snapct/steps/step-07-resolve.md`. |\n")
        _write(os.path.join(tmp, "snapct", "steps", "step-42-orphan.md"), "alone\n")
        r = check(tmp)
        expect("step-42-orphan.md" in r["orphans"],
               "a step named by nothing must surface as an orphan")
        expect(not any(b["kind"] == "linked" and "step-42" in b["to"] for b in r["broken"]),
               "an orphan is not a broken link — it is reachable-by-nobody")

    with tempfile.TemporaryDirectory() as tmp:
        # A dangling relative link between steps.
        _write(os.path.join(tmp, "snapct", "SNAPCT.md"),
               "Load `snapct/steps/step-01-prd.md`.\n")
        _write(os.path.join(tmp, "snapct", "steps", "step-01-prd.md"),
               "See [gone](./step-77-missing.md).\n")
        r = check(tmp)
        expect(any(b["kind"] == "linked" and b["to"] == "./step-77-missing.md"
                   for b in r["broken"]),
               "a dangling ./step link must be reported as linked")

        # A missing agent file.
        _write(os.path.join(tmp, "snapct", "steps", "step-01-prd.md"),
               "Dispatch per steps/agents/does-not-exist.md.\n")
        r = check(tmp)
        expect(any(b["kind"] == "agents" for b in r["broken"]),
               "a step naming a missing agent file must be reported")

    with tempfile.TemporaryDirectory() as tmp:
        r = check(tmp)
        expect(r["missing_pack"], "no pack at all must be reported, not crash")

    for f in failures:
        print(f"  FAIL  {f}")
    if failures:
        print(f"check_docs: self-test FAILED ({len(failures)})")
        return 1
    print("check_docs: self-test passed")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(
        description="Check the SnapCT prompt pack's internal references.")
    p.add_argument("--root", default=None,
                   help="repo root holding snapct/ (default: the pack this script sits in)")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    p.add_argument("--self-test", action="store_true",
                   help="run this script's own assertions and exit")
    a = p.parse_args(argv)

    if a.self_test:
        return self_test()

    root = a.root if a.root is not None else os.path.dirname(os.path.dirname(HERE))
    return report(check(root), a.json)


if __name__ == "__main__":
    sys.exit(main())
