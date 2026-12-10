"""Independently enumerate the bounded pooling results cited in the correction."""
from itertools import combinations_with_replacement, product
import json

from examples.netsupport_identity_sensitivity import identity_profiles
from examples.profile_coherence import recorded_profile_groups


def view(graphs, vocabulary, possible=False):
    labels = {}
    edges = set()
    for mappings, relations in graphs:
        edges.update(relations)
        for occurrence, known in mappings.items():
            allowed = known or (vocabulary if possible else ())
            labels.setdefault(occurrence, set()).update(allowed)
    successors = {}
    for left, right in edges:
        successors.setdefault(left, set()).add(right)
    paths = {(a, b, c) for a, b in edges for c in successors.get(b, ()) if len({a, b, c}) == 3}
    witnesses = {(*path, query) for path in paths for query in product(*(labels[n] for n in path))}
    return labels, edges, paths, witnesses


def recorded():
    groups = list(recorded_profile_groups())
    net = identity_profiles()
    groups.append(("netsupport/parent", list(net), [
        (labels, {(row["source_event"], row["target_event"]) for row in edges})
        for labels, edges in net.values()
    ]))
    results = {}
    for name, names, graphs in groups:
        vocabulary = set().union(*(ids for labels, _ in graphs for ids in labels.values()))
        row = {}
        for mode, possible in (("known", False), ("possible", True)):
            labels, edges, paths, witnesses = view(graphs, vocabulary, possible)
            members = [view([graph], vocabulary, possible) for graph in graphs]
            # A profile can omit a vertex that supplies no eligible label fact or edge.
            facts = {(n, t) for n, ts in labels.items() for t in ts}
            covering = [label for label, (m, e, _, _) in zip(names, members)
                        if e == edges and {(n, t) for n, ts in m.items() for t in ts} == facts]
            row[f"{mode}_cover"] = covering
            row[f"pooled_only_{mode}"] = len(witnesses - set().union(*(m[3] for m in members)))
            if not possible:
                row.update(queries=len(vocabulary)**3, supported=len({w[-1] for w in witnesses}),
                           two_edge_paths=len(paths))
        results[name] = row
    return results


def constructed():
    vocabulary = ("A", "B")
    edges = (("u", "v"), ("v", "w"))
    profiles = [(dict(zip("uvw", labels)), {e for e, include in zip(edges, flags) if include})
                for labels in product(((), ("A",), ("B",)), repeat=3)
                for flags in product((False, True), repeat=2)]
    states = ("not_supported", "unresolved", "supported")

    def answers(graphs):
        return tuple(view(graphs, vocabulary, mode)[3] for mode in (False, True))

    individual = [answers([p]) for p in profiles]
    stats = dict(pairs=0, pairs_with_promotion=0, pooled_only_known_witnesses=0, promotions={})
    for a, b in combinations_with_replacement(range(len(profiles)), 2):
        known, possible = (x | y for x, y in zip(individual[a], individual[b]))
        pooled_known, pooled_possible = answers([profiles[a], profiles[b]])
        stats["pairs"] += 1
        stats["pooled_only_known_witnesses"] += len(pooled_known - known)
        before_known, before_possible, after_known, after_possible = (
            {row[-1] for row in witnesses} for witnesses in (known, possible, pooled_known, pooled_possible))
        grew = False
        for query in product(vocabulary, repeat=3):
            before = 2 if query in before_known else int(query in before_possible)
            after = 2 if query in after_known else int(query in after_possible)
            if after > before:
                key = f"{states[before]}_to_{states[after]}"
                stats["promotions"][key] = stats["promotions"].get(key, 0) + 1
                grew = True
        stats["pairs_with_promotion"] += grew
    return stats


if __name__ == "__main__":
    result = {"recorded": recorded(), "constructed": constructed()}
    assert [(r["queries"], r["supported"], r["pooled_only_known"], r["pooled_only_possible"])
            for r in result["recorded"].values()] == [(8, 3, 0, 0), (125, 4, 0, 0), (3375, 8, 0, 0)]
    assert result["recorded"]["netsupport/parent"]["two_edge_paths"] == 19
    assert result["constructed"]["pairs_with_promotion"] == 2935
    assert result["constructed"]["pooled_only_known_witnesses"] == 3640
    print(json.dumps(result, indent=2, sort_keys=True))
