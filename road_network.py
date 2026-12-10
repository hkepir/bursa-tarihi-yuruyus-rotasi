"""Bursa tarihi merkez yürüyüş ağını (Osmangazi ve Yıldırım) dosyadan yükler.

Mesafeler OpenStreetMap verisiyle yaya yönlendirmesinden alınmıştır
(© OpenStreetMap katkıcıları).
"""

import csv
from pathlib import Path

from graph import Graph

ROADS_FILE = Path(__file__).resolve().parent / "data" / "bursa_yollar.csv"


def load_road_network(path=ROADS_FILE):
    """(graph, names) döndürür. names[i], i numaralı düğümün yer adıdır."""
    with open(path, encoding="utf-8") as f:
        roads = [(r["nereden"], r["nereye"], int(r["metre"])) for r in csv.DictReader(f)]

    # Her yer, CSV'de ilk görüldüğü sıraya göre bir düğüm numarası alır.
    ids = {}
    for a, b, _ in roads:
        ids.setdefault(a, len(ids))
        ids.setdefault(b, len(ids))

    graph = Graph(len(ids))
    # Her sokak için iki kenar ekle, her yön için bir tane.
    for a, b, meters in roads:
        graph.add_edge(ids[a], ids[b], meters)
        graph.add_edge(ids[b], ids[a], meters)
    return graph, list(ids)

