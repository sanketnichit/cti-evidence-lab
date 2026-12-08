"""Small exact reconstruction references for the frozen computational pilot."""

from dataclasses import dataclass
from graphlib import CycleError, TopologicalSorter
from itertools import product


@dataclass(frozen=True)
class Observation:
    types: tuple
    rows: tuple  # (local row ID, allowed left mentions, allowed right mentions)
    hints: tuple = ()  # (mention, mention, must_link)


def ordered(arcs):
    order = TopologicalSorter()
    for source, target in arcs:
        order.add(target, source)
    try:
        tuple(order.static_order())
        return True
    except CycleError:
        return False


def truth(arcs, probe):
    u, v = arcs[probe[0]]
    w, x = arcs[probe[1]]
    return v == w and len({u, v, x}) == 3


def world_fits(observation, partition, arcs):
    if len(partition) != len(observation.types):
        return False
    mapping = list(zip(observation.types, partition))
    if len(set(partition)) != len(set(mapping)):
        return False
    if any((partition[i] == partition[j]) != equal for i, j, equal in observation.hints):
        return False
    if set(arcs) != {row for row, _, _ in observation.rows}:
        return False
    return (
        all(arcs[row][0] in {partition[i] for i in left} and
            arcs[row][1] in {partition[j] for j in right}
            for row, left, right in observation.rows)
        and ordered(arcs.values())
    )


def partitions(types):
    """Enumerate type-homogeneous partitions up to renaming by first appearance."""
    def extend(labels, block_types):
        i = len(labels)
        if i == len(types):
            yield labels
            return
        for block, kind in enumerate(block_types):
            if kind == types[i]:
                yield from extend(labels + (block,), block_types)
        yield from extend(labels + (len(block_types),), block_types + (types[i],))
    yield from extend((), ())


def from_bits(bits):
    return {frozenset(): "inconsistent", frozenset({True}): "necessary",
            frozenset({False}): "excluded", frozenset({True, False}): "ambiguous"}[frozenset(bits)]


def enumerate_worlds(observation, probes, limit=100_000):
    """Independent reference by partition and incidence assignment enumeration."""
    feasible_partitions = 0
    tries = 0
    bits = [set() for _ in probes]
    optimal = [set() for _ in probes]
    minimum = None
    ids = [r for r, _, _ in observation.rows]
    for blocks in partitions(observation.types):
        if any((blocks[i] == blocks[j]) != equal for i, j, equal in observation.hints):
            continue
        choices = [
            sorted(set(product({blocks[i] for i in left}, {blocks[j] for j in right})))
            for _, left, right in observation.rows
        ]
        cost = len(set(blocks))
        found = False
        for endpoints in product(*choices):
            tries += 1
            if tries > limit:
                return {"base": "unknown", "min_blocks": None, "partitions": None, "tried": tries,
                        "all": ["unknown"] * len(probes), "min": ["unknown"] * len(probes)}
            if not ordered(endpoints):
                continue
            found = True
            rows = dict(zip(ids, endpoints))
            if minimum is None or cost < minimum:
                minimum = cost
                optimal = [set() for _ in probes]
            for i, probe in enumerate(probes):
                result = truth(rows, probe)
                bits[i].add(result)
                if cost == minimum:
                    optimal[i].add(result)
        feasible_partitions += found
    return {
        "base": "sat" if feasible_partitions else "inconsistent",
        "min_blocks": minimum, "partitions": feasible_partitions, "tried": tries,
        "all": [from_bits(b) for b in bits], "min": [from_bits(b) for b in optimal],
    }


def solve_smt(observation, probes, timeout_ms=1500):
    import z3

    n = len(observation.types)
    slots = [z3.Int(f"s{i}") for i in range(n)]
    rank = z3.Array("rank", z3.IntSort(), z3.IntSort())
    solver = z3.Solver()
    solver.set(timeout=timeout_ms, random_seed=0, threads=1)
    for i, slot in enumerate(slots):
        solver.add(slot >= 0, slot <= i, rank[i] >= 0, rank[i] < n)
        for j in range(i):
            solver.add(z3.Implies(slot == j, slots[j] == j))
            if observation.types[i] != observation.types[j]:
                solver.add(slot != slots[j])
    for i, j, equal in observation.hints:
        solver.add(slots[i] == slots[j] if equal else slots[i] != slots[j])
    anchors = {}
    for row, left, right in observation.rows:
        u, v = z3.Int(f"from_{row}"), z3.Int(f"to_{row}")
        solver.add(z3.Or([u == slots[i] for i in left]), z3.Or([v == slots[j] for j in right]), rank[u] < rank[v])
        anchors[row] = u, v

    def query(expr=None, probe=None, expected=None):
        solver.push()
        if expr is not None:
            solver.add(expr)
        result = solver.check()
        if result == z3.sat:
            model = solver.model()
            part = tuple(model.eval(s, model_completion=True).as_long() for s in slots)
            arcs = {r: tuple(model.eval(v, model_completion=True).as_long() for v in edge)
                    for r, edge in anchors.items()}
            if not world_fits(observation, part, arcs):
                raise ValueError("SMT witness failed independent world check")
            if probe is not None and truth(arcs, probe) != expected:
                raise ValueError("SMT witness failed independent query check")
        solver.pop()
        return result

    base = query()
    if base != z3.sat:
        status = "inconsistent" if base == z3.unsat else "unknown"
        return {"base": status, "min_blocks": None, "all": [status] * len(probes), "min": [status] * len(probes)}

    def evaluate():
        outputs = []
        for probe in probes:
            (a, b), (c, d) = (anchors[r] for r in probe)
            expr = z3.And(b == c, z3.Distinct(a, b, d))
            pos, neg = query(expr, probe, True), query(z3.Not(expr), probe, False)
            if z3.unknown in (pos, neg):
                outputs.append("unknown")
            else:
                bits = {answer for value, answer in ((pos, True), (neg, False)) if value == z3.sat}
                if not bits:
                    raise ValueError("neither Boolean branch feasible under a feasible base")
                outputs.append(from_bits(bits))
        return outputs

    answers = evaluate()
    count = z3.Sum([z3.If(slot == i, 1, 0) for i, slot in enumerate(slots)])
    for size in range(len(set(observation.types)), n + 1):
        result = query(count == size)
        if result == z3.unknown:
            return {"base": "sat", "min_blocks": None, "all": answers, "min": ["unknown"] * len(probes)}
        if result == z3.sat:
            solver.add(count == size)
            return {"base": "sat", "min_blocks": size, "all": answers, "min": evaluate()}
    raise ValueError("base feasible but no feasible slot cardinality")
