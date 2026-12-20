"""Compare a method SVG's native, named connectors with approved paths."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET


def check(condition, message):
    if not condition:
        raise ValueError(message)


def names(items, minimum=1):
    check(isinstance(items, list) and len(items) >= minimum and
          all(isinstance(i, str) and i.strip() == i and i for i in items),
          "Supply non-empty node names in a list")
    check(len(set(items)) == len(items), "Repeated node. Unroll a loop into distinct steps.")
    return set(items)


def reachable(start, edges):
    graph = defaultdict(set)
    for a, b in edges:
        graph[a].add(b)
    seen, stack = set(start), list(start)
    while stack:
        for v in graph[stack.pop()]:
            if v not in seen:
                stack.append(v)
                seen.add(v)
    return seen


def verify(contract, root):
    """Acyclic, two-stage schematics. Multiple approved paths may share edges."""
    stages = ("forward", "training")
    check(isinstance(contract, dict) and set(contract) - {"training_inputs"} == {
        "inputs", "outputs", "training_outputs", *stages}, "Expected inputs, outputs, training_outputs, forward, training")
    starts = names(contract["inputs"])
    ends = names(contract["outputs"])
    losses = names(contract["training_outputs"], 0)
    targets = names(contract.get("training_inputs", []), 0)
    check(not (starts & ends or losses & (starts | ends) or targets & (starts | ends | losses)),
          "Endpoints must be distinct")
    spec, nodes = {}, set()
    for stage in stages:
        paths = contract[stage]
        check(isinstance(paths, list), "Supply a list of paths for " + stage)
        for path in paths:
            nodes.update(names(path, 2))
            for a, b in zip(path, path[1:]):
                check(spec.setdefault((a,b), stage) == stage, f"Conflicting phase for {a} -> {b}")
    pending = set(nodes)
    while pending:
        children = {b for a, b in spec if a in pending}
        ready = pending - children
        check(ready, "Found a cycle. Unroll the relevant steps first.")
        pending -= ready
    check(set(a for a,b in spec) - set(b for a,b in spec) == starts | targets, "Check input nodes")
    forward = {edge for edge, phase in spec.items() if phase == "forward"}
    live = reachable(starts, forward)
    check(ends <= live and not losses & live, "Check prediction paths and training-only outputs")
    check(not any(b in live for (a,b), phase in spec.items() if phase == "training"),
          "Training-only path reaches a forward node")
    check(all(a in live for a,b in forward), "Forward edge depends on a training-only node")
    leaves = nodes - {a for a,b in spec}
    check(losses <= leaves <= (losses | ends), "Unconsumed branch or missing training output")
    check(not any(a in ends for a,b in forward), "An output still has a forward successor")
    groups = Counter(g.get("id") for g in root.findall("{*}g"))
    check(all(groups[n] == 1 for n in nodes), "Missing or duplicate module group")
    seen = {}
    for p in root.iter():
        if p.get("data-arrow") != "end":
            check("data-source" not in p.attrib and "data-target" not in p.attrib,
                  "Endpoint tags without a directed connector")
            continue
        key = (p.get("data-source"), p.get("data-target"))
        check(key not in seen, f"Duplicate connector {key}")
        check(key in spec and spec[key] == p.get("data-phase"), f"Unexpected connector or phase {key}")
        dashed = p.get("stroke-dasharray", "none") != "none"
        check(dashed == (spec[key] == "training"), f"Wrong line style for {key}")
        seen[key] = p.get("data-phase")
    check(seen == spec, f"Missing connectors {sorted(spec.keys() - seen.keys())}")
    return {"nodes": len(nodes), "forward": len(forward), "training": len(spec) - len(forward)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("svg", type=Path)
    args = parser.parse_args()
    try:
        d = json.loads(args.spec.read_text(encoding="utf-8-sig"))
        root = ET.parse(args.svg).getroot()
        print(json.dumps(verify(d["graph"], root)))
    except (OSError, TypeError, ValueError, KeyError, ET.ParseError) as exc:
        print("Check the graph and SVG:", exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
