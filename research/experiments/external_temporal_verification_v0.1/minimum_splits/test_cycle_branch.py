import itertools
import unittest

from cycle_branch import optimal_splits


class CycleBranchTests(unittest.TestCase):
    def test_all_minimum_sets_on_three_vertices(self):
        vertices = "abc"
        arcs = list(itertools.product(vertices, repeat=2))
        for mask in range(1 << len(arcs)):
            edges = [edge for index, edge in enumerate(arcs) if mask & (1 << index)]
            for size in range(len(vertices) + 1):
                expected = []
                for split in itertools.combinations(vertices, size):
                    remaining = set(vertices) - set(split)
                    induced_edges = [(u, v) for u, v in edges if u in remaining and v in remaining]
                    for order in itertools.permutations(remaining):
                        rank = {vertex: index for index, vertex in enumerate(order)}
                        if all(rank[u] < rank[v] for u, v in induced_edges):
                            expected.append(split)
                            break
                if expected:
                    break
            self.assertEqual(optimal_splits(vertices, edges), expected, edges)
