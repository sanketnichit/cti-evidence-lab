"""Enumerate minimum directed feedback vertex sets by branching on cycles."""

def directed_cycle(vertices, edges):
    successors = {vertex: [] for vertex in vertices}
    for start, end in sorted(edges):
        if start in vertices and end in vertices:
            successors[start].append(end)

    completed = set()
    path = []
    active = {}

    def visit(vertex):
        if vertex in active:
            return tuple(path[active[vertex]:])
        if vertex in completed:
            return ()
        active[vertex] = len(path)
        path.append(vertex)
        for successor in successors[vertex]:
            cycle = visit(successor)
            if cycle:
                return cycle
        path.pop()
        del active[vertex]
        completed.add(vertex)
        return ()

    for vertex in sorted(vertices):
        cycle = visit(vertex)
        if cycle:
            return cycle
    return ()


def optimal_splits(vertices, edges):
    """Return all minimum split sets for the small deposit graphs."""
    vertices, edges = set(vertices), set(edges)
    best = len(vertices) + 1
    solutions = set()
    visited = set()

    def search(split):
        nonlocal best
        if len(split) > best or split in visited:
            return
        visited.add(split)
        cycle = directed_cycle(vertices - split, edges)
        if not cycle:
            if len(split) < best:
                best = len(split)
                solutions.clear()
            solutions.add(tuple(sorted(split)))
        elif len(split) < best:
            for vertex in cycle:
                search(split | {vertex})

    search(frozenset())
    return sorted(solutions)
