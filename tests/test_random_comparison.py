"""Ödev 4. madde: en az 50 rastgele çizgede üç algoritmanın uzaklıkları karşılaştırılır."""

import random
import unittest

from algorithms import bellman_ford, dijkstra_array, dijkstra_heap
from graph import random_graph

GRAPH_COUNT = 100  # ödev en az 50 istiyor


class RandomComparisonTests(unittest.TestCase):
    def test_three_algorithms_find_same_distances(self):
        rng = random.Random(2026)  # sabit tohum: her çalıştırmada aynı çizgeler
        for index in range(GRAPH_COUNT):
            vertex_count = rng.randint(1, 60)
            # Ödevdeki iki girdi türü sırayla: seyrek E ≈ 4V, yoğun E ≈ V²/4
            wanted = 4 * vertex_count if index % 2 == 0 else vertex_count ** 2 // 4
            edge_count = min(wanted, vertex_count * (vertex_count - 1))
            graph = random_graph(vertex_count, edge_count, rng)
            source = rng.randrange(vertex_count)
            with self.subTest(graph=index, V=vertex_count, E=edge_count, source=source):
                expected, _ = dijkstra_array(graph, source)
                self.assertEqual(dijkstra_heap(graph, source)[0], expected)
                self.assertEqual(bellman_ford(graph, source)[0], expected)


if __name__ == "__main__":
    unittest.main()
