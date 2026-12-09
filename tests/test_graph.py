"""Graph sınıfının birim testleri."""

import random
import unittest

from graph import Graph, random_graph


class GraphConstructionTests(unittest.TestCase):
    def test_new_graph_has_vertices_but_no_edges(self):
        graph = Graph(3)

        self.assertEqual(graph.vertex_count, 3)
        self.assertEqual(graph.edge_count, 0)
        self.assertEqual(list(graph.vertices()), [0, 1, 2])
        self.assertEqual(list(graph.edges()), [])

    def test_empty_graph_is_allowed(self):
        graph = Graph(0)

        self.assertEqual(graph.vertex_count, 0)
        self.assertEqual(list(graph.vertices()), [])
        self.assertEqual(list(graph.edges()), [])

    def test_negative_vertex_count_is_rejected(self):
        with self.assertRaises(ValueError):
            Graph(-1)

    def test_non_integer_vertex_count_is_rejected(self):
        for bad_count in (2.5, "3", None, True):
            with self.subTest(vertex_count=bad_count):
                with self.assertRaises(TypeError):
                    Graph(bad_count)

    def test_counts_are_read_only(self):
        graph = Graph(2)

        with self.assertRaises(AttributeError):
            graph.vertex_count = 5
        with self.assertRaises(AttributeError):
            graph.edge_count = 5


class AddEdgeTests(unittest.TestCase):
    def test_guide_example(self):
        # Çalışma notundaki örnek: A = 0, B = 1, C = 2.
        graph = Graph(3)
        graph.add_edge(0, 1, 4)
        graph.add_edge(0, 2, 1)
        graph.add_edge(2, 1, 2)

        self.assertEqual(graph.edge_count, 3)
        self.assertEqual(list(graph.neighbors(0)), [(1, 4), (2, 1)])
        self.assertEqual(list(graph.neighbors(1)), [])
        self.assertEqual(list(graph.neighbors(2)), [(1, 2)])
        self.assertEqual(list(graph.edges()), [(0, 1, 4), (0, 2, 1), (2, 1, 2)])

    def test_edge_is_directed(self):
        graph = Graph(2)
        graph.add_edge(0, 1, 5)

        self.assertEqual(list(graph.neighbors(0)), [(1, 5)])
        self.assertEqual(list(graph.neighbors(1)), [])

    def test_negative_zero_and_float_weights_are_allowed(self):
        graph = Graph(2)
        graph.add_edge(0, 1, -3)
        graph.add_edge(0, 1, 0)
        graph.add_edge(1, 0, 2.5)

        self.assertEqual(list(graph.edges()), [(0, 1, -3), (0, 1, 0), (1, 0, 2.5)])

    def test_negative_weight_flag(self):
        graph = Graph(2)
        graph.add_edge(0, 1, 0)
        self.assertFalse(graph.has_negative_weight)

        graph.add_edge(1, 0, -1)
        self.assertTrue(graph.has_negative_weight)

    def test_parallel_edges_are_kept(self):
        graph = Graph(2)
        graph.add_edge(0, 1, 7)
        graph.add_edge(0, 1, 3)

        self.assertEqual(graph.edge_count, 2)
        self.assertEqual(list(graph.neighbors(0)), [(1, 7), (1, 3)])

    def test_self_loop_is_allowed(self):
        graph = Graph(3)
        graph.add_edge(2, 2, -1)

        self.assertEqual(list(graph.neighbors(2)), [(2, -1)])

    def test_out_of_range_vertex_is_rejected(self):
        graph = Graph(3)

        for source, target in ((-1, 0), (0, -1), (3, 0), (0, 3)):
            with self.subTest(source=source, target=target):
                with self.assertRaises(ValueError):
                    graph.add_edge(source, target, 1)

    def test_non_integer_vertex_is_rejected(self):
        graph = Graph(3)

        for bad_vertex in (1.0, "1", None, True):
            with self.subTest(vertex=bad_vertex):
                with self.assertRaises(TypeError):
                    graph.add_edge(bad_vertex, 0, 1)
                with self.assertRaises(TypeError):
                    graph.add_edge(0, bad_vertex, 1)

    def test_non_numeric_weight_is_rejected(self):
        graph = Graph(2)

        for bad_weight in ("5", None, True, [1]):
            with self.subTest(weight=bad_weight):
                with self.assertRaises(TypeError):
                    graph.add_edge(0, 1, bad_weight)

    def test_non_finite_weight_is_rejected(self):
        graph = Graph(2)

        for bad_weight in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(weight=bad_weight):
                with self.assertRaises(ValueError):
                    graph.add_edge(0, 1, bad_weight)

    def test_rejected_edge_leaves_graph_unchanged(self):
        graph = Graph(2)
        graph.add_edge(0, 1, 1)

        with self.assertRaises(ValueError):
            graph.add_edge(0, 5, 1)
        with self.assertRaises(ValueError):
            graph.add_edge(0, 1, float("nan"))

        self.assertEqual(graph.edge_count, 1)
        self.assertEqual(list(graph.edges()), [(0, 1, 1)])


class TraversalTests(unittest.TestCase):
    def test_neighbors_rejects_invalid_vertex(self):
        graph = Graph(2)

        with self.assertRaises(ValueError):
            graph.neighbors(2)
        with self.assertRaises(TypeError):
            graph.neighbors("0")

    def test_neighbors_does_not_expose_internal_list(self):
        graph = Graph(2)
        graph.add_edge(0, 1, 1)

        view = graph.neighbors(0)

        self.assertFalse(hasattr(view, "append"))
        self.assertEqual(list(graph.neighbors(0)), [(1, 1)])

    def test_edges_visits_every_edge_once(self):
        graph = Graph(4)
        expected = [(0, 1, 2), (0, 3, 5), (1, 2, -1), (3, 3, 0), (3, 0, 4)]
        for source, target, weight in expected:
            graph.add_edge(source, target, weight)

        edges = list(graph.edges())

        self.assertEqual(len(edges), graph.edge_count)
        self.assertCountEqual(edges, expected)


class RandomGraphTests(unittest.TestCase):
    def test_random_graph_is_simple_with_requested_edge_count(self):
        graph = random_graph(30, 200, random.Random(1))
        edges = list(graph.edges())

        self.assertEqual(len(edges), 200)
        self.assertTrue(all(u != v and 0 <= w <= 100 for u, v, w in edges))
        self.assertEqual(len({(u, v) for u, v, _ in edges}), 200)  # paralel kenar yok


if __name__ == "__main__":
    unittest.main()
