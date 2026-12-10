import unittest

from algorithms import dijkstra_heap
from road_network import load_road_network


class RoadNetworkTests(unittest.TestCase):
    def test_bursa_network(self):
        graph, names = load_road_network()
        self.assertEqual((graph.vertex_count, graph.edge_count), (21, 120))

        # Bu tur ayağı ara duraklardan geçer ve toplam 1435 metredir.
        start, end = names.index("Ulu Cami"), names.index("Yeşil Türbe")
        self.assertEqual(dijkstra_heap(graph, start)[0][end], 1435)
