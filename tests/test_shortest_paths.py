"""Üç en kısa yol algoritmasının ve yol kurmanın birim testleri.

Ortak testler ShortestPathTests içinde bir kez yazılır; her algoritmanın test sınıfı
bu sınıftan türeyip yalnızca ``algorithm`` alanını değiştirir. ShortestPathTests
unittest.TestCase'ten türemediği için tek başına çalıştırılmaz.
"""

import math
import unittest

from algorithms import (
    NegativeCycleError,
    bellman_ford,
    dijkstra_array,
    dijkstra_heap,
    reconstruct_path,
)
from graph import Graph


def build_graph(vertex_count, edges):
    graph = Graph(vertex_count)
    for source, target, weight in edges:
        graph.add_edge(source, target, weight)
    return graph


def path_weight(graph, path):
    """Yoldaki ardışık düğümler arasındaki en hafif kenarların toplamı."""
    total = 0
    for source, target in zip(path, path[1:]):
        total += min(weight for head, weight in graph.neighbors(source) if head == target)
    return total


# 6 düğümlü örnek çizge. Elle hesaplanan en kısa mesafeler (kaynak 0):
# 0 → 1: 7, 0 → 2: 9, 0 → 2 → 5: 11, 0 → 2 → 3: 20, 0 → 2 → 5 → 4: 20
SIX_VERTEX_EDGES = [
    (0, 1, 7), (0, 2, 9), (0, 5, 14),
    (1, 2, 10), (1, 3, 15),
    (2, 3, 11), (2, 5, 2),
    (3, 4, 6),
    (5, 4, 9),
]


class ShortestPathTests:
    """Üç algoritmanın da sağlaması gereken ortak davranış."""

    algorithm = None  # alt sınıflar staticmethod(algoritma) olarak verir

    def test_guide_example_prefers_lighter_path_over_fewer_edges(self):
        # A = 0, B = 1, C = 2. Doğrudan A → B: 4, ama A → C → B: 1 + 2 = 3.
        graph = build_graph(3, [(0, 1, 4), (0, 2, 1), (2, 1, 2)])

        distances, previous = self.algorithm(graph, 0)

        self.assertEqual(distances, [0, 3, 1])
        self.assertEqual(previous, [None, 2, 0])
        self.assertEqual(reconstruct_path(previous, 0, 1), [0, 2, 1])

    def test_six_vertex_graph(self):
        graph = build_graph(6, SIX_VERTEX_EDGES)

        distances, previous = self.algorithm(graph, 0)

        self.assertEqual(distances, [0, 7, 9, 20, 20, 11])
        self.assertEqual(previous, [None, 0, 0, 2, 5, 2])
        self.assertEqual(reconstruct_path(previous, 0, 4), [0, 2, 5, 4])

    def test_path_weight_matches_distance(self):
        graph = build_graph(6, SIX_VERTEX_EDGES)

        distances, previous = self.algorithm(graph, 0)

        for target in graph.vertices():
            with self.subTest(target=target):
                path = reconstruct_path(previous, 0, target)
                self.assertEqual(path_weight(graph, path), distances[target])

    def test_unreachable_vertices(self):
        # 2 → 3 kenarı var ama 0'dan 2'ye hiç yol yok.
        graph = build_graph(4, [(0, 1, 5), (2, 3, 1)])

        distances, previous = self.algorithm(graph, 0)

        self.assertEqual(distances, [0, 5, math.inf, math.inf])
        self.assertEqual(previous, [None, 0, None, None])
        self.assertEqual(reconstruct_path(previous, 0, 3), [])

    def test_single_vertex_graph(self):
        distances, previous = self.algorithm(Graph(1), 0)

        self.assertEqual(distances, [0])
        self.assertEqual(previous, [None])

    def test_source_other_than_zero(self):
        graph = build_graph(3, [(0, 1, 4), (0, 2, 1), (2, 1, 2)])

        distances, previous = self.algorithm(graph, 2)

        self.assertEqual(distances, [math.inf, 2, 0])
        self.assertEqual(previous, [None, 2, None])

    def test_zero_weight_edges(self):
        graph = build_graph(3, [(0, 1, 0), (1, 2, 0), (0, 2, 1)])

        distances, previous = self.algorithm(graph, 0)

        self.assertEqual(distances, [0, 0, 0])
        self.assertEqual(previous, [None, 0, 1])

    def test_parallel_edges_use_lighter_one(self):
        graph = build_graph(2, [(0, 1, 7), (0, 1, 3)])

        distances, _ = self.algorithm(graph, 0)

        self.assertEqual(distances, [0, 3])

    def test_self_loops_do_not_change_result(self):
        graph = build_graph(2, [(0, 0, 5), (0, 1, 2), (1, 1, 0)])

        distances, previous = self.algorithm(graph, 0)

        self.assertEqual(distances, [0, 2])
        self.assertEqual(previous, [None, 0])

    def test_float_weights(self):
        graph = build_graph(3, [(0, 1, 0.5), (1, 2, 0.25)])

        distances, _ = self.algorithm(graph, 0)

        self.assertEqual(distances, [0, 0.5, 0.75])

    def test_invalid_source_is_rejected(self):
        graph = Graph(3)

        for bad_source in (-1, 3):
            with self.subTest(source=bad_source):
                with self.assertRaises(ValueError):
                    self.algorithm(graph, bad_source)
        with self.assertRaises(TypeError):
            self.algorithm(graph, "0")


class DijkstraTests(ShortestPathTests):
    """İki Dijkstra'ya özgü: negatif kenar reddedilir."""

    def test_negative_weight_is_rejected(self):
        graph = build_graph(2, [(0, 1, -1)])

        with self.assertRaises(ValueError):
            self.algorithm(graph, 0)

    def test_negative_weight_is_rejected_even_if_unreachable(self):
        # Kural basit tutuldu: çizgenin herhangi bir yerinde negatif kenar varsa reddedilir.
        graph = build_graph(3, [(0, 1, 1), (2, 1, -5)])

        with self.assertRaises(ValueError):
            self.algorithm(graph, 0)


class DijkstraArrayTests(DijkstraTests, unittest.TestCase):
    algorithm = staticmethod(dijkstra_array)


class DijkstraHeapTests(DijkstraTests, unittest.TestCase):
    algorithm = staticmethod(dijkstra_heap)


class BellmanFordTests(ShortestPathTests, unittest.TestCase):
    algorithm = staticmethod(bellman_ford)

    def test_negative_weights(self):
        # common.py'deki, Dijkstra'yı bozan örnek: 0 → 2 → 1 yolu 3 + (-2) = 1.
        graph = build_graph(4, [(0, 1, 2), (0, 2, 3), (2, 1, -2), (1, 3, 1)])

        distances, previous = bellman_ford(graph, 0)

        self.assertEqual(distances, [0, 1, 3, 2])
        self.assertEqual(previous, [None, 2, 0, 1])

    def test_reachable_negative_cycle_is_detected(self):
        cases = {
            "1 → 2 → 1 çevrimi, toplam -1": (3, [(0, 1, 1), (1, 2, -2), (2, 1, 1)]),
            "negatif öz döngü": (1, [(0, 0, -1)]),
        }
        for name, (vertex_count, edges) in cases.items():
            with self.subTest(name):
                with self.assertRaises(NegativeCycleError):
                    bellman_ford(build_graph(vertex_count, edges), 0)

    def test_unreachable_negative_cycle_is_ignored(self):
        # 2 ↔ 3 negatif çevrim, ama 0'dan oraya yol yok.
        graph = build_graph(4, [(0, 1, 1), (2, 3, -1), (3, 2, -1)])

        distances, _ = bellman_ford(graph, 0)

        self.assertEqual(distances, [0, 1, math.inf, math.inf])


class ReconstructPathTests(unittest.TestCase):
    def test_path_to_source_is_source_alone(self):
        self.assertEqual(reconstruct_path([None, 0], 0, 0), [0])

    def test_unreachable_target_gives_empty_path(self):
        self.assertEqual(reconstruct_path([None, None], 0, 1), [])

    def test_invalid_vertex_is_rejected(self):
        for source, target in ((0, 2), (0, -1), (-1, 0)):
            with self.subTest(source=source, target=target):
                with self.assertRaises(ValueError):
                    reconstruct_path([None, 0], source, target)

    def test_cycle_in_previous_is_detected(self):
        # 1 ile 2 birbirini gösteriyor; geri yürüme hiç bitmezdi.
        with self.assertRaises(ValueError):
            reconstruct_path([None, 2, 1], 0, 1)


if __name__ == "__main__":
    unittest.main()
