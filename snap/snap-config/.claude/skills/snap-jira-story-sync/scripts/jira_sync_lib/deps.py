"""Dependency ordering: Kahn's algorithm, ties broken by stories.yaml order, so the
result is identical every run. Loops are reported as cycles, never ordered."""


def _unique(items):
    return list(dict.fromkeys(items))


def order_stories(stories):
    """stories: [{id, blockedBy}] in stories.yaml order -> {order, cycles}"""
    pos = {s["id"]: i for i, s in enumerate(stories)}
    indeg = {s["id"]: 0 for s in stories}
    dependents = {s["id"]: [] for s in stories}
    for s in stories:
        for b in _unique(s["blockedBy"]):
            if b not in pos or b == s["id"]:
                continue  # unknown/self deps are reported by the parser
            indeg[s["id"]] += 1
            dependents[b].append(s["id"])
    ready = [s["id"] for s in stories if indeg[s["id"]] == 0]
    order = []
    while ready:
        ready.sort(key=lambda x: pos[x])
        current = ready.pop(0)
        order.append(current)
        for d in dependents[current]:
            indeg[d] -= 1
            if indeg[d] == 0:
                ready.append(d)
    if len(order) == len(stories):
        return {"order": order, "cycles": []}
    return {"order": order, "cycles": _find_cycles(stories, set(order), pos)}


def _find_cycles(stories, done, pos):
    blockers = {s["id"]: [b for b in _unique(s["blockedBy"]) if b in pos and b != s["id"]] for s in stories}
    left = [s["id"] for s in stories if s["id"] not in done]
    cycles = []
    reported = set()
    state = {}  # 1 = on stack, 2 = finished
    stack = []

    def visit(node):
        state[node] = 1
        stack.append(node)
        # walk "node depends on b" edges in reverse: b blocks node, so b -> node
        for b in blockers[node]:
            if b in done:
                continue
            if state.get(b) == 1:
                cyc = list(reversed(stack[stack.index(b):]))
                # present as a blocker chain starting at the earliest yaml story: a -> b -> ... -> a
                start = 0
                for i, x in enumerate(cyc):
                    if pos[x] < pos[cyc[start]]:
                        start = i
                rot = cyc[start:] + cyc[:start]
                sig = ",".join(sorted(rot))
                if sig not in reported:
                    reported.add(sig)
                    cycles.append(rot + [rot[0]])
            elif not state.get(b):
                visit(b)
        stack.pop()
        state[node] = 2

    for node in left:
        if not state.get(node):
            visit(node)
    return cycles


def link_pairs(stories, order):
    """[{blocker, dependent}] in the given order."""
    by_id = {s["id"]: s for s in stories}
    return [{"blocker": b, "dependent": i} for i in order for b in by_id[i]["blockedBy"]]
