#!/usr/bin/env python3
"""
batch_plan.py — propose the order to document module boundaries in, and why.

Phase 3 asks "which modules should I document?" and lists them. On a repo with
fifty-six boundaries that is not a choice anyone makes well: the list carries no
ordering, no grouping, and no signal that two of the directories are a retired
generation nobody should spend tokens on.

This computes a proposal from `blast-radius-map.json`, which Phase 2 has already
written. Carter renders it; the operator disposes. Nothing here selects anything
— the output is an argument with its reasoning attached, and the reasoning is the
point. A proposal you cannot argue with is a decision taken on your behalf.

WHY THIS ORDER

    Dependencies first. A module whose dependencies are already documented can
    cite them; one whose dependencies come later re-derives them, and the two
    descriptions then disagree. Shared packages land first because everything
    depends on them and their documents become the vocabulary the rest reuse.

    Populations do not mix. Boundaries under different top-level parents are
    usually different populations — a current service tree and a retired one, an
    app and its libraries — with different value per token. They are reported as
    observed, by path. This does not guess which population is which: naming one
    "legacy" is a judgement about a repository nobody here has read.

    Cycles are surfaced, never hidden. A dependency cycle between modules is a
    finding worth reporting on its own, and it means the batch boundary is a
    judgement call. Members of a cycle are kept in one batch, because there is no
    order between them to get right.

DEGRADED MODE, WHICH IS THE COMMON CASE

    Import resolution works on TypeScript and JavaScript. It does not work on
    ASP.NET (DI container registration), Spring (annotation wiring), Django,
    Laravel or Rails — `blast_radius_refresh.py` says so and sets
    `analysis.edge_strategy` to "declared" rather than inventing edges. On those
    stacks `imports_from_modules` holds whatever Carter's LLM edge tracing found,
    which may be nothing.

    With no usable graph there is no dependency order, so the plan falls back to
    population and size — and SAYS it did, in the output and in every render. A
    size-ordered list presented as a dependency order is worse than no proposal:
    it carries authority it has not earned.

USAGE

    python batch_plan.py
    python batch_plan.py --output-dir ../_snap-output/context --batch-size 5 --json
    python batch_plan.py --self-test

Requirements: Python 3.8+, no external dependencies.

Exit codes:
    0  a plan was produced (degraded or not)
    1  no usable boundaries — nothing to plan
    2  could not run (map missing or unreadable)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any, Dict, List, Optional, Set, Tuple

DEFAULT_BATCH_SIZE = 5

# Boundary types that are infrastructure rather than product surface. Reported,
# never dropped: "config" is a real boundary and someone may want it documented.
LOW_VALUE_TYPES = {"config", "infrastructure"}


def load_map(lake: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    path = os.path.join(lake, "blast-radius-map.json")
    if not os.path.isfile(path):
        return None, f"{path} not found — Phase 2 writes it (arch-2j); run Phase 2 first"
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh), None
    except (OSError, ValueError) as exc:
        return None, f"{path} could not be read: {exc}"


def population_of(glob: str) -> str:
    """The top-level parent a boundary's files live under.

    `src/modules/orders/**` and `src/services/billing/**` are two populations;
    `services/dispatch/**` and `services/billing/**` are one. Two segments deep,
    because one is almost always `src/` and tells you nothing.
    """
    parts = [p for p in (glob or "").replace("\\", "/").split("/") if p and "*" not in p]
    if not parts:
        return "(unknown)"
    return "/".join(parts[:2]) if len(parts) > 2 else parts[0]


def build_graph(boundaries: Dict[str, Any]) -> Tuple[Dict[str, Set[str]], Dict[str, Set[str]], int]:
    """(depends_on, depended_by, edge_count). Edges to unknown modules are dropped
    — a name that is not a boundary cannot be ordered against one."""
    names = set(boundaries)
    depends_on: Dict[str, Set[str]] = {n: set() for n in names}
    depended_by: Dict[str, Set[str]] = {n: set() for n in names}
    edges = 0
    for name, entry in boundaries.items():
        for edge in (entry or {}).get("imports_from_modules") or []:
            target = edge.get("module") if isinstance(edge, dict) else edge
            if not isinstance(target, str) or target == name or target not in names:
                continue
            if target not in depends_on[name]:
                depends_on[name].add(target)
                depended_by[target].add(name)
                edges += 1
    return depends_on, depended_by, edges


def find_cycles(depends_on: Dict[str, Set[str]]) -> List[List[str]]:
    """Strongly connected components of size > 1, via Tarjan. Iterative, because a
    monorepo's graph is deep enough to blow a recursive one."""
    index: Dict[str, int] = {}
    low: Dict[str, int] = {}
    on_stack: Set[str] = set()
    stack: List[str] = []
    counter = [0]
    out: List[List[str]] = []

    for root in sorted(depends_on):
        if root in index:
            continue
        work: List[Tuple[str, List[str]]] = [(root, sorted(depends_on[root]))]
        index[root] = low[root] = counter[0]
        counter[0] += 1
        stack.append(root)
        on_stack.add(root)
        while work:
            node, pending = work[-1]
            if pending:
                nxt = pending.pop()
                if nxt not in index:
                    index[nxt] = low[nxt] = counter[0]
                    counter[0] += 1
                    stack.append(nxt)
                    on_stack.add(nxt)
                    work.append((nxt, sorted(depends_on[nxt])))
                elif nxt in on_stack:
                    low[node] = min(low[node], index[nxt])
            else:
                work.pop()
                if work:
                    low[work[-1][0]] = min(low[work[-1][0]], low[node])
                if low[node] == index[node]:
                    component = []
                    while True:
                        member = stack.pop()
                        on_stack.discard(member)
                        component.append(member)
                        if member == node:
                            break
                    if len(component) > 1:
                        out.append(sorted(component))
    return sorted(out, key=lambda c: (-len(c), c[0]))


def order_modules(boundaries: Dict[str, Any], depends_on: Dict[str, Set[str]],
                  depended_by: Dict[str, Set[str]], sizes: Dict[str, int],
                  cycles: List[List[str]],
                  populations: Optional[Dict[str, str]] = None) -> List[str]:
    """Dependencies before dependents. Kahn's algorithm, with a deterministic
    tiebreak among everything currently ready: most depended-upon first (that is
    what makes shared packages lead), then largest, then by name so two runs of
    the same map produce the same plan.

    A cycle never becomes ready, so its members are released together once
    everything outside the cycle that they wait on has been placed."""
    in_cycle: Dict[str, int] = {}
    for i, component in enumerate(cycles):
        for member in component:
            in_cycle[member] = i

    remaining = set(boundaries)
    placed: List[str] = []
    placed_set: Set[str] = set()

    def ready(name: str) -> bool:
        outstanding = depends_on[name] - placed_set
        # Dependencies inside your own cycle can never be satisfied first.
        if name in in_cycle:
            outstanding -= set(cycles[in_cycle[name]])
        return not outstanding

    def rank(name: str) -> Tuple[int, int, str]:
        return (-len(depended_by[name]), -sizes.get(name, 0), name)

    # Among modules that are equally ready, prefer one from the population just
    # placed. Batches never mix populations, so without this the order interleaves
    # them and the batcher cuts on every switch — a run that should have been three
    # full batches becomes five, two of them holding a single module, and a batch of
    # one wastes the parallel dispatch it was cut for. Preference only ever reorders
    # modules that were all ready anyway, so no dependency is crossed to get it.
    where = populations or {}
    last_population: List[Optional[str]] = [None]

    def clustered(name: str) -> Tuple[int, int, int, str]:
        same = 0 if where.get(name) == last_population[0] else 1
        return (same,) + rank(name)

    while remaining:
        available = sorted((n for n in remaining if ready(n)), key=clustered)
        if not available:
            # Nothing is ready and nothing is a declared cycle: take the least
            # blocked, so an unexpected graph still yields a plan.
            available = sorted(remaining, key=lambda n: (len(depends_on[n] - placed_set), rank(n)))
            available = available[:1]
        head = available[0]
        group = cycles[in_cycle[head]] if head in in_cycle else [head]
        for member in sorted(group, key=rank):
            if member in remaining:
                placed.append(member)
                placed_set.add(member)
                remaining.discard(member)
                last_population[0] = where.get(member, last_population[0])
    return placed


def make_batches(order: List[str], populations: Dict[str, str], cycles: List[List[str]],
                 batch_size: int) -> List[Dict[str, Any]]:
    """Cut the order into batches. Two things never split: a cycle, because there
    is no order inside it to respect, and a population, because two generations of
    a codebase have different value per token and a batch that mixes them cannot be
    reviewed as one thing."""
    cycle_of: Dict[str, int] = {}
    for i, component in enumerate(cycles):
        for member in component:
            cycle_of[member] = i

    batches: List[Dict[str, Any]] = []
    current: List[str] = []
    current_population: Optional[str] = None

    def flush() -> None:
        nonlocal current, current_population
        if current:
            batches.append({
                "n": len(batches) + 1,
                "population": current_population,
                "modules": list(current),
                "cycle": sorted({cycle_of[m] for m in current if m in cycle_of}) or None,
            })
            current = []
            current_population = None

    i = 0
    while i < len(order):
        name = order[i]
        group = [name]
        if name in cycle_of:
            group = [m for m in order[i:] if cycle_of.get(m) == cycle_of[name]]
        population = populations.get(name, "(unknown)")
        if current and (population != current_population
                        or len(current) + len(group) > batch_size):
            flush()
        current_population = population
        current.extend(group)
        i += len(group)
        if len(current) >= batch_size:
            flush()
    flush()
    return batches


def plan(lake: str, batch_size: int = DEFAULT_BATCH_SIZE) -> Dict[str, Any]:
    data, error = load_map(lake)
    if error:
        return {"error": error, "batches": []}

    boundaries = data.get("module_boundaries")
    if not isinstance(boundaries, dict) or not boundaries:
        return {"error": "blast-radius-map.json declares no module_boundaries",
                "batches": []}

    analysis = data.get("analysis") if isinstance(data.get("analysis"), dict) else {}
    depends_on, depended_by, edges = build_graph(boundaries)

    sizes: Dict[str, int] = {}
    types: Dict[str, str] = {}
    populations: Dict[str, str] = {}
    for name, entry in boundaries.items():
        owns = (entry or {}).get("owns_files") or {}
        glob = owns.get("glob") if isinstance(owns, dict) else None
        populations[name] = population_of(glob if isinstance(glob, str) else "")
        types[name] = (owns.get("type") if isinstance(owns, dict) else None) or "unclassified"
        sizes[name] = len((entry or {}).get("imports_from_shared") or [])

    with_edges = sum(1 for n in boundaries if depends_on[n] or depended_by[n])
    # One edge across fifty boundaries is not a dependency graph. Half of them
    # carrying an edge is enough to order on; below that the order would be mostly
    # tie-break, which is size in a dependency order's clothing.
    degraded = edges == 0 or with_edges * 2 < len(boundaries)

    if degraded:
        cycles: List[List[str]] = []
        order = sorted(boundaries,
                       key=lambda n: (populations[n], -sizes.get(n, 0), n))
        why = ("no usable dependency graph: "
               + (f"{edges} edge(s) across {len(boundaries)} boundaries"
                  if edges else "the map carries no cross-module edges")
               + f"; edge_strategy is {analysis.get('edge_strategy') or 'unset'}")
    else:
        cycles = find_cycles(depends_on)
        order = order_modules(boundaries, depends_on, depended_by, sizes, cycles,
                              populations)
        why = (f"{edges} cross-module edge(s) over {with_edges} of "
               f"{len(boundaries)} boundaries; edge_strategy is "
               f"{analysis.get('edge_strategy') or 'unset'}")

    population_counts: Dict[str, int] = {}
    for name in boundaries:
        population_counts[populations[name]] = population_counts.get(populations[name], 0) + 1

    return {
        "error": None,
        "strategy": "population-and-size" if degraded else "dependency-order",
        "degraded": degraded,
        "why": why,
        "edge_strategy": analysis.get("edge_strategy"),
        "source_commit": data.get("source_commit"),
        "boundaries": len(boundaries),
        "edges": edges,
        "boundaries_with_edges": with_edges,
        "populations": population_counts,
        "cycles": cycles,
        "low_value": sorted(n for n in boundaries if types[n] in LOW_VALUE_TYPES),
        "batch_size": batch_size,
        "batches": make_batches(order, populations, cycles, batch_size),
    }


def render(result: Dict[str, Any]) -> int:
    if result.get("error"):
        print(f"batch_plan: {result['error']}", file=sys.stderr)
        return 2
    if not result["batches"]:
        print("batch_plan: no boundaries to plan", file=sys.stderr)
        return 1

    print(f"batch_plan: {result['boundaries']} boundaries in "
          f"{len(result['batches'])} batch(es) of up to {result['batch_size']}")
    print(f"  basis: {result['why']}")
    if result["degraded"]:
        print("  ⚠ this is NOT a dependency order. Import resolution did not produce a")
        print("    usable graph on this stack, so the order below is population and size.")
        print("    Ask Carter to \"refresh blast radius\" for LLM edge tracing, or take the")
        print("    order as a starting point and reorder it yourself — it carries no")
        print("    dependency information.")

    if len(result["populations"]) > 1:
        shown = ", ".join(f"{k} ({v})" for k, v in
                          sorted(result["populations"].items(), key=lambda kv: -kv[1]))
        print(f"  populations: {shown} — batches never mix them")

    for cycle in result["cycles"]:
        print(f"  ⚠ dependency cycle: {' ↔ '.join(cycle)} — kept in one batch; "
              "there is no order between them to get right")

    if result["low_value"]:
        print(f"  infrastructure/config boundaries: {', '.join(result['low_value'])} "
              "— documented last unless you say otherwise")

    print()
    for batch in result["batches"]:
        label = f"  Batch {batch['n']}"
        if batch["population"]:
            label += f"  [{batch['population']}]"
        print(label)
        for name in batch["modules"]:
            print(f"    - {name}")
    print()
    print("  Carter proposes; you dispose. Say which batches to run, reorder them,")
    print("  or name modules directly — nothing here has been selected.")
    return 0


def self_test() -> int:
    """A smoke pass. The full case set lives in selftest.py."""
    failures: List[str] = []

    def expect(cond: bool, msg: str) -> None:
        if not cond:
            failures.append(msg)

    def m(name, deps=(), glob=None, type_="feature-module"):
        return name, {
            "owns_files": {"glob": glob or f"src/services/{name}/**", "type": type_},
            "imports_from_modules": [{"module": d} for d in deps],
        }

    boundaries = dict([m("shared"), m("orders", ["shared"]), m("billing", ["shared", "orders"])])
    depends_on, depended_by, edges = build_graph(boundaries)
    expect(edges == 3, f"three edges, got {edges}")
    order = order_modules(boundaries, depends_on, depended_by, {}, [])
    expect(order[0] == "shared", f"the most depended-upon leads, got {order}")
    expect(order.index("orders") < order.index("billing"), f"deps before dependents: {order}")

    cyc = dict([m("a", ["b"]), m("b", ["a"]), m("c", ["a"])])
    d_on, d_by, _ = build_graph(cyc)
    cycles = find_cycles(d_on)
    expect(cycles == [["a", "b"]], f"the cycle is found: {cycles}")

    expect(population_of("src/services/orders/**") == "src/services", "two segments deep")
    expect(population_of("modules/orders/**") == "modules",
           "a two-segment glob is population/module, so the module name is dropped")
    expect(population_of("") == "(unknown)", "a boundary with no glob is not guessed at")

    for f in failures:
        print(f"  FAIL  {f}")
    if failures:
        print(f"batch_plan: self-test FAILED ({len(failures)})")
        return 1
    print("batch_plan: self-test passed")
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
        description="Propose the order to document module boundaries in, and why.")
    p.add_argument("--output-dir", default=None,
                   help="lake root holding blast-radius-map.json "
                        "(default: preferences.output_root in config.yaml)")
    p.add_argument("--batch-size", type=int, default=DEFAULT_BATCH_SIZE,
                   help=f"most modules in one batch (default: {DEFAULT_BATCH_SIZE})")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    p.add_argument("--self-test", action="store_true",
                   help="run this script's own assertions and exit")
    a = p.parse_args(argv)

    if a.self_test:
        return self_test()
    if a.batch_size < 1:
        print("batch_plan: --batch-size must be at least 1", file=sys.stderr)
        return 2

    result = plan(a.output_dir or _lake_default(), a.batch_size)
    if a.json:
        print(json.dumps(result, indent=2))
        return 2 if result.get("error") else (0 if result["batches"] else 1)
    return render(result)


if __name__ == "__main__":
    sys.exit(main())
