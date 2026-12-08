"""Independent bounded temporal semantics for the research controls.

This module is deliberately outside the core package. Z3 is needed only to
solve. The witness verifier checks concrete worlds with the standard library.
"""

from hashlib import sha256
from itertools import permutations
import json


def canonical(profiles, query, mode):
    if mode not in ("explicit", "order") or isinstance(query, str) or len(query) != 3:
        raise ValueError("Expected a three-label explicit or order query")
    if not profiles or any(not isinstance(q, str) or not q for q in query):
        raise ValueError("Expected at least one interpretation and three labels")
    worlds = []
    for profile in profiles:
        labels = {}
        for key, values in profile["labels"].items():
            if not isinstance(key, str) or not key.strip():
                raise ValueError("Expected a nonempty occurrence ID")
            if not isinstance(values, (list, tuple, set, frozenset)) or any(
                    not isinstance(v, str) or not v.strip() for v in values):
                raise ValueError("Expected a collection of explicit labels")
            labels[key] = sorted(set(values))
        edges = sorted({tuple(edge) for edge in profile["before"]})
        if any(u not in labels or v not in labels for u, v in edges):
            raise ValueError("Unknown occurrence in BEFORE fact")
        worlds.append({"labels": labels, "before": edges})
    binding = json.dumps([worlds, query, mode], sort_keys=True, separators=(",", ":"))
    return worlds, sha256(binding.encode()).hexdigest()


def concrete_witness(world, query, mode, times):
    edges = set(world["before"])
    labels = world["labels"]
    for path in permutations(sorted(labels), 3):
        if any(label not in labels[node] for node, label in zip(path, query)):
            continue
        pairs = list(zip(path, path[1:]))
        if mode == "explicit" and all(pair in edges for pair in pairs):
            return list(path)
        if mode == "order" and all(times[u] < times[v] for u, v in pairs):
            return list(path)
    return None


def verify_world(profiles, query, mode, certificate):
    """Verify a positive or negative admissible world, not an UNSAT proof."""
    worlds, digest = canonical(profiles, query, mode)
    index = certificate["interpretation"]
    if certificate["input_sha256"] != digest or type(index) is not int or not 0 <= index < len(worlds):
        raise ValueError("Certificate input binding or interpretation changed")
    world = worlds[index]
    times = certificate["times"]
    if set(times) != world["labels"].keys():
        raise ValueError("Occurrence set changed")
    if any(type(t) is not int or not 0 <= t < len(times) for t in times.values()):
        raise ValueError("Time lies outside the stated bound")
    if any(times[u] >= times[v] for u, v in world["before"]):
        raise ValueError("A strict BEFORE fact is violated")
    witness = concrete_witness(world, query, mode, times)
    if certificate["witness"] != witness:
        raise ValueError("Witness or counterexample does not replay")
    return witness is not None


def solve(profiles, query, mode="explicit"):
    import z3

    worlds, binding = canonical(profiles, query, mode)
    solver = z3.Solver()
    solver.set(timeout=3000)
    selected = z3.Int("interpretation")
    solver.add(selected >= 0, selected < len(worlds))
    times = z3.Array("occurrence_time", z3.IntSort(), z3.IntSort())
    # Indexing is local to each selected interpretation.
    a, b, c = z3.Ints("first middle last")
    alternatives = []
    for index, world in enumerate(worlds):
        active = selected == index
        labels = world["labels"]
        keys = {v: i for i, v in enumerate(sorted(labels))}
        bounded = [z3.And(times[i] >= 0, times[i] < len(keys)) for i in keys.values()]
        precedences = [times[keys[u]] < times[keys[v]] for u, v in world["before"]]
        solver.add(z3.Implies(active, z3.And(*(bounded + precedences))))
        bindings = [z3.Or(*(var == keys[v] for v in keys if label in labels[v]))
                    for var, label in zip((a, b, c), query)]
        if mode == "explicit":
            links = [z3.Or(*(z3.And(left == keys[u], right == keys[v])
                             for u, v in world["before"])) for left, right in ((a, b), (b, c))]
        else:
            links = [times[a] < times[b], times[b] < times[c]]
        alternatives.append(z3.And(active, *bindings, *links))
    claim = z3.Exists((a, b, c), z3.And(z3.Distinct(a, b, c), z3.Or(*alternatives)))

    def check(formula, positive):
        solver.push()
        solver.add(formula)
        outcome = solver.check()
        cert = None
        if outcome == z3.sat:
            model = solver.model()
            chosen = model.eval(selected).as_long()
            world = worlds[chosen]
            concrete = {v: model.eval(times[i], model_completion=True).as_long()
                        for i, v in enumerate(sorted(world["labels"]))}
            cert = {"input_sha256": binding, "interpretation": chosen, "times": concrete,
                    "witness": concrete_witness(world, query, mode, concrete)}
            if verify_world(profiles, query, mode, cert) != positive:
                raise ValueError("Solver world failed independent certificate validation")
        solver.pop()
        return str(outcome), cert

    positive, witness = check(claim, True)
    negative, counterexample = check(z3.Not(claim), False)
    status = {("sat", "unsat"): "supported", ("unsat", "sat"): "contradicted"}.get(
        (positive, negative), "unresolved")
    return {"status": status, "claim": positive, "negation": negative,
            "inconsistent_evidence": positive == negative == "unsat",
            "positive_world": witness, "negative_world": counterexample}
