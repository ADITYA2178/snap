#!/usr/bin/env python3
"""
graphql_sdl.py — deterministic GraphQL SDL extraction, with locations.

entry_points.py answers "which entry points exist, declared where" across many
frameworks, and for GraphQL it stops at the operation name. This script answers
the next question for a GraphQL stack — "what is this operation's actual
signature, and what shape does it take and return" — by reading the SDL itself.

That distinction matters for a REST-shaped surface and matters more for GraphQL:
a GraphQL operation's request and response contract is *already written down*, in
schema files, at a citable file:line. Any agent that paraphrases it from a
resolver is guessing at something the repository states outright.

Same split as the rest of snapct/tools/: the script computes facts, Carter
verifies and renders them.

  - Parsing is block-and-brace level, not a spec-complete GraphQL parser. It
    reads `type` / `input` / `enum` / `interface` / `union` blocks and the fields
    inside them, joining fields that wrap across lines. Directives, descriptions
    and `extend type` are recorded verbatim in the field's own text rather than
    interpreted.
  - A schema assembled at runtime (string concatenation, code-first builders,
    `makeExecutableSchema` over fragments) is invisible here. This script reads
    .graphql files on disk, nothing else.
  - An operation name may be defined in more than one file when a repo runs
    several schemas — every definition is returned, never collapsed. The caller
    disambiguates by file.

Output schema (this docstring is the contract):

    {
      "generated": "2026-09-02T12:00:00Z",
      "root": "/abs/path/to/target",
      "tool_version": "1.0",
      "files_parsed": 123,

      // Root Query/Mutation/Subscription fields — the callable surface.
      "operations": [
        {
          "op_type": "QUERY" | "MUTATION" | "SUBSCRIPTION",
          "name": "getJob",
          "args": "(input: GetJobInput!)",   // verbatim, "" when the op takes none
          "returns": "GetJobResponse",       // type only, directives stripped
          "directives": [],                  // e.g. ['@aws_subscribe(mutations: ["updateCrew"])']
          "raw_returns": "GetJobResponse",   // type + directives exactly as written
          "file": "services/dispatch/src/graphql/queries.graphql",
          "line": 412
        }
      ],

      // Every named type definition found, keyed by name. A name defined in more
      // than one file yields more than one entry in its list.
      "types": {
        "GetJobInput": [
          {
            "kind": "input",
            "name": "GetJobInput",
            "file": "...",
            "line": 400,
            "fields": [{"name": "id", "args": "", "type": "ID!", "line": 401}]
          }
        ]
      }
    }

Exit codes:
    0  extraction completed (an empty result is still success — a repo with no
       .graphql files is a fact, not a failure)
    1  --self-test only: an assertion failed
    2  bad usage (unreadable --root)
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

TOOL_VERSION = "1.0"

SKIP_DIRS = {"node_modules", "dist", "lib", "build", "out", ".git",
             ".serverless", "__generated__", "generated", "coverage", "vendor"}

BLOCK_RE = re.compile(r"^\s*(?:extend\s+)?(type|input|enum|interface|union)\s+(\w+)")
FIELD_RE = re.compile(r"^(\w+)\s*(\(.*\))?\s*:\s*(.+?)\s*$")
# A field's type may be followed by directives — @aws_subscribe, @deprecated, @auth.
# They are not part of the type, and a consumer that has to split them off a string
# is doing the parser's job: AppSync's @aws_subscribe IS the entire implementation of
# a subscription, so it is content, not decoration.
DIRECTIVE_RE = re.compile(r"@\w+(?:\s*\([^)]*\))?")
ROOT_TYPES = ("Query", "Mutation", "Subscription")


# ── Ignore matching ───────────────────────────────────────────────────────────
#
# A copy of repo_map.py's matcher, duplicated rather than imported for the reason
# every script here is duplicated: each one runs standalone, on a machine that may
# hold only snapct/tools/. Kept byte-identical so a fix lands in one shape.
#
# Added after a self-run pointed SnapCT at its own repository and this tool walked
# straight into snapct/tools/fixtures/ — whole fake projects, whose contents then
# read as the target's own.


def glob_to_regex(pattern: str) -> "re.Pattern[str]":
    """Compile a repo-relative glob into a regex.

    `**/` spans directories (or nothing), `*` and `?` stay within one path
    segment — i.e. the semantics prompts and .gitignore files assume, which
    fnmatch does not provide (its `*` happily eats `/`).
    """
    out: List[str] = []
    i = 0
    n = len(pattern)
    while i < n:
        ch = pattern[i]
        if pattern.startswith("**/", i):
            out.append("(?:[^/]+/)*")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif ch == "*":
            out.append("[^/]*")
            i += 1
        elif ch == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(ch))
            i += 1
    return re.compile("^" + "".join(out) + "$")


class IgnoreRules:
    """A gitignore subset: comments, `dir/`, leading `/` anchor, `!` negation.

    Deliberately not a full gitignore implementation — SnapCT's .snapctignore
    ships with a fixed, simple shape, and the built-in skip floor covers the
    cases a fancier matcher would buy us.
    """

    def __init__(self, patterns: Sequence[str]) -> None:
        self.rules: List[Tuple[bool, bool, "re.Pattern[str]", bool]] = []
        for raw in patterns:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            negated = line.startswith("!")
            if negated:
                line = line[1:].strip()
            if not line:
                continue
            dir_only = line.endswith("/")
            if dir_only:
                line = line.rstrip("/")
            anchored = line.startswith("/")
            if anchored:
                line = line.lstrip("/")
            if not line:
                continue
            # A pattern without a slash matches by basename at any depth;
            # one with a slash matches the repo-relative path.
            has_slash = "/" in line
            regex = glob_to_regex(line)
            self.rules.append((negated, dir_only, regex, has_slash or anchored))

    @classmethod
    def from_file(cls, path: Optional[Path]) -> "IgnoreRules":
        if path is None or not path.is_file():
            return cls([])
        try:
            return cls(path.read_text(encoding="utf-8", errors="ignore").splitlines())
        except OSError:
            return cls([])

    def matches(self, rel_path: str, is_dir: bool) -> bool:
        """Last matching rule wins, so `!keep-me` after a broad pattern works."""
        basename = rel_path.rsplit("/", 1)[-1]
        decision = False
        for negated, dir_only, regex, path_scoped in self.rules:
            if dir_only and not is_dir:
                continue
            target = rel_path if path_scoped else basename
            if regex.match(target):
                decision = not negated
        return decision


def sdl_files(root: str, extra_skip: Optional[set] = None,
              ignore: Optional["IgnoreRules"] = None) -> List[str]:
    """Every .graphql/.gql file under root, minus build and vendor trees, minus
    anything `.snapctignore` excludes.

    The ignore file matters more here than the built-in floor does. SKIP_DIRS
    catches build output; it cannot know that a target vendors a fixture tree, or
    that the team has excluded a directory of examples. A schema read out of
    either is indistinguishable in the output from one the product actually
    serves."""
    skip = SKIP_DIRS | (extra_skip or set())
    rules = ignore or IgnoreRules([])
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = os.path.relpath(dirpath, root)
        rel_dir = "" if rel_dir == "." else rel_dir.replace(os.sep, "/")
        dirnames[:] = [
            d for d in dirnames
            if d not in skip and not d.startswith(".")
            and not rules.matches(f"{rel_dir}/{d}" if rel_dir else d, True)
        ]
        for f in filenames:
            if not f.endswith((".graphql", ".gql")):
                continue
            rel = f"{rel_dir}/{f}" if rel_dir else f
            if rules.matches(rel, False):
                continue
            found.append(os.path.join(dirpath, f))
    return sorted(found)


def parse_file(path: str, root: str) -> Dict[str, dict]:
    """Parse one SDL file into {typename: block}. Later blocks win on collision
    within a single file, which only happens in malformed SDL."""
    rel = os.path.relpath(path, root)
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return {}
    lines = text.split("\n")
    blocks: Dict[str, dict] = {}
    i = 0
    while i < len(lines):
        m = BLOCK_RE.match(lines[i])
        # a block opens on this line or the next; anything else is not a block head
        if not m or "{" not in "".join(lines[i:i + 2]):
            i += 1
            continue
        kind, name = m.group(1), m.group(2)
        start = i
        depth = lines[i].count("{") - lines[i].count("}")
        body = []
        j = i
        while depth > 0 and j + 1 < len(lines):
            j += 1
            body.append((j + 1, lines[j]))   # 1-based, to match the block's own `line`
            depth += lines[j].count("{") - lines[j].count("}")

        fields, buf, buf_line = [], "", None
        for lineno, raw in body:
            t = raw.strip()
            if not t or t.startswith("#") or t.startswith('"') or t == "}":
                continue
            if buf_line is None:
                buf_line = lineno
            buf += (" " + t) if buf else t
            # a field wrapping across lines is only complete once its parens balance
            if buf.count("(") == buf.count(")"):
                fm = FIELD_RE.match(buf)
                if fm:
                    raw_type = fm.group(3).rstrip(",")
                    directives = DIRECTIVE_RE.findall(raw_type)
                    fields.append({"name": fm.group(1),
                                   "args": (fm.group(2) or "").strip(),
                                   "type": DIRECTIVE_RE.sub("", raw_type).strip(),
                                   "directives": directives,
                                   "raw_type": raw_type,
                                   "line": buf_line})
                buf, buf_line = "", None
        blocks[name] = {"kind": kind, "name": name, "file": rel,
                        "line": start + 1, "fields": fields}
        i = j + 1
    return blocks


def extract(root: str, ignore: Optional["IgnoreRules"] = None) -> dict:
    types: Dict[str, List[dict]] = {}
    operations: List[dict] = []
    files = sdl_files(root, ignore=ignore)
    for path in files:
        for name, block in parse_file(path, root).items():
            types.setdefault(name, []).append(block)
            if name in ROOT_TYPES:
                for f in block["fields"]:
                    operations.append({"op_type": name.upper(), "name": f["name"],
                                       "args": f["args"], "returns": f["type"],
                                       "directives": f.get("directives") or [],
                                       "raw_returns": f.get("raw_type", f["type"]),
                                       "file": block["file"], "line": f["line"]})
    return {"generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "root": os.path.abspath(root), "tool_version": TOOL_VERSION,
            "files_parsed": len(files), "operations": operations, "types": types}


def resolve_shape(result: dict, type_expr: str) -> Optional[dict]:
    """Strip [] and ! off a type expression and return its definition, if named
    in this schema. Scalars and unknown types return None — the caller decides
    whether that is a gap or simply a scalar."""
    base = type_expr.replace("[", "").replace("]", "").replace("!", "").strip()
    defs = result["types"].get(base)
    return defs[0] if defs else None


SELF_TEST_SDL = '''
type Query {
  getJob(input: GetJobInput!): GetJobResponse
  ping: String
}

type Mutation {
  createPreExistingDamageUploadUrls(
    input: CreateUploadUrlsInput!
  ): CreateUploadUrlsResponse
}

input GetJobInput {
  id: ID!
  branchId: String
}

type GetJobResponse {
  message: String
  nodes: [Job]
}
'''


def self_test() -> int:
    import tempfile
    failures = []

    def check(cond, msg):
        if not cond:
            failures.append(msg)

    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "svc", "node_modules"), exist_ok=True)
        open(os.path.join(d, "svc", "schema.graphql"), "w").write(SELF_TEST_SDL)
        # a file inside a skipped tree must not be parsed
        open(os.path.join(d, "svc", "node_modules", "ignored.graphql"), "w").write(
            "type Query { shouldNotAppear: String }")
        r = extract(d)

        check(r["files_parsed"] == 1, f"expected 1 file parsed, got {r['files_parsed']}")
        names = {(o["op_type"], o["name"]) for o in r["operations"]}
        check(("QUERY", "getJob") in names, "getJob not extracted")
        check(("QUERY", "ping") in names, "argument-less field 'ping' not extracted")
        check(("MUTATION", "createPreExistingDamageUploadUrls") in names,
              "multi-line field signature not joined")
        check(("QUERY", "shouldNotAppear") not in names, "node_modules was not skipped")

        gj = next(o for o in r["operations"] if o["name"] == "getJob")
        check(gj["args"] == "(input: GetJobInput!)", f"bad args: {gj['args']!r}")
        check(gj["returns"] == "GetJobResponse", f"bad return: {gj['returns']!r}")
        ping = next(o for o in r["operations"] if o["name"] == "ping")
        check(ping["args"] == "", f"argument-less op should have empty args, got {ping['args']!r}")

        shape = resolve_shape(r, "GetJobInput!")
        check(shape is not None and shape["kind"] == "input", "input type not resolved")
        check([f["name"] for f in shape["fields"]] == ["id", "branchId"],
              f"input fields wrong: {shape and [f['name'] for f in shape['fields']]}")
        check(resolve_shape(r, "[Job]") is None, "unknown type should resolve to None")
        check(resolve_shape(r, "String") is None, "scalar should resolve to None")

        line_ok = next(o for o in r["operations"] if o["name"] == "getJob")["line"]
        check(line_ok == 3, f"getJob should be on line 3, got {line_ok}")

    if failures:
        for f in failures:
            print(f"graphql_sdl: FAIL {f}", file=sys.stderr)
        return 1
    print("graphql_sdl: self-test passed")
    return 0


def _lake_default(*parts: str) -> str:
    """Default lake location, from preferences.output_root in config.yaml."""
    import os as _os
    import sys as _sys
    _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
    from lake_paths import lake_root
    return str(lake_root().joinpath(*parts))


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(
        description="Deterministic GraphQL SDL extraction, with file:line locations.")
    p.add_argument("--root", default=".", help="target repo root (default: .)")
    p.add_argument("--output", default=None,
                   help="where to write the JSON result "
                        "(default: <lake>/.cache/graphql-sdl.json)")
    p.add_argument("--ignore", default=None,
                   help="ignore file in gitignore syntax (default: <root>/.snapctignore)")
    p.add_argument("--quiet", action="store_true", help="print only the summary line")
    p.add_argument("--self-test", action="store_true",
                   help="run this script's own assertions and exit")
    a = p.parse_args(argv)
    if a.output is None:
        a.output = _lake_default(".cache", "graphql-sdl.json")

    if a.self_test:
        return self_test()
    if not os.path.isdir(a.root):
        print(f"graphql_sdl: --root is not a directory: {a.root}", file=sys.stderr)
        return 2

    ignore = IgnoreRules.from_file(
        Path(a.ignore) if a.ignore else Path(a.root) / ".snapctignore")
    r = extract(a.root, ignore)
    os.makedirs(os.path.dirname(os.path.abspath(a.output)) or ".", exist_ok=True)
    json.dump(r, open(a.output, "w"), indent=1)

    ops = r["operations"]
    by_type: Dict[str, int] = {}
    for o in ops:
        by_type[o["op_type"]] = by_type.get(o["op_type"], 0) + 1
    if not a.quiet:
        print(f"graphql_sdl: {r['files_parsed']} SDL file(s), "
              f"{len(r['types'])} type definition(s)")
        for k in ROOT_TYPES:
            if by_type.get(k.upper()):
                print(f"  {k.lower():13s}: {by_type[k.upper()]}")
        if not ops:
            print("  no root Query/Mutation/Subscription fields found — either this repo "
                  "builds its schema at runtime, or it is not a GraphQL service")
    print(f"graphql_sdl: {len(ops)} operation(s) -> {a.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
