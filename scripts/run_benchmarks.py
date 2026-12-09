"""Algoritma sürelerini ölçerek ham deney sonuçlarını CSV olarak üretir.

Proje kökünden çalıştırılır: python -m scripts.run_benchmarks
Çıktı: results/tables/olcumler.csv (algoritma, girdi, V, E, tekrar, saniye)
"""

import csv
import random
import time
from pathlib import Path

from algorithms import bellman_ford, dijkstra_array, dijkstra_heap
from graph import Graph, random_graph

REPEATS = 5
SIZES = {"seyrek": [100, 500, 1000, 2000, 5000, 10000], "yogun": [100, 500, 1000, 2000]}
BELLMAN_FORD_LIMIT = {"seyrek": 5000, "yogun": 1000}  # ödevdeki üst sınırlar
WORST_CASE_SIZES = [100, 500, 1000, 2000, 5000]
OUTPUT = Path(__file__).resolve().parents[1] / "results" / "tables" / "olcumler.csv"


def edge_count(kind, vertex_count):
    return 4 * vertex_count if kind == "seyrek" else vertex_count ** 2 // 4


def worst_case_graph(vertex_count, rng):
    """Bellman-Ford'u V-1 tur çalıştıran seyrek çizge (E ≈ 4V); kaynak V-1.

    En kısa yollar V-1 → V-2 → … → 0 zinciridir (ağırlık 1). edges() kenarları kaynak
    numarasına göre verdiği için her tur zincirde yalnızca bir adım ilerler.
    Kalan 3V kenar en az V ağırlıklıdır: en kısa yola hiç girmez ama her turda taranır.
    """
    graph = Graph(vertex_count)
    for vertex in range(1, vertex_count):
        graph.add_edge(vertex, vertex - 1, 1)
    for _ in range(3 * vertex_count):
        graph.add_edge(rng.randrange(vertex_count), rng.randrange(vertex_count),
                       rng.randint(vertex_count, 2 * vertex_count))
    return graph


def seconds(algorithm, graph, source):
    """Yalnızca algoritmanın süresini ölçer; çizge üretimi dahil değildir."""
    start = time.perf_counter()
    algorithm(graph, source)
    return time.perf_counter() - start


def main():
    rng = random.Random(2026)  # sabit tohum: deney tekrar üretilebilir
    rows = []
    for kind, sizes in SIZES.items():
        for V in sizes:
            for repeat in range(REPEATS):
                # Her tekrarda yeni çizge; algoritmalar aynı çizgede ölçülür (adil karşılaştırma).
                graph = random_graph(V, edge_count(kind, V), rng)
                algorithms = [dijkstra_array, dijkstra_heap]
                if V <= BELLMAN_FORD_LIMIT[kind]:
                    algorithms.append(bellman_ford)
                for algorithm in algorithms:
                    rows.append([algorithm.__name__, kind, V, graph.edge_count, repeat,
                                 seconds(algorithm, graph, 0)])
            print(f"{kind} V={V} tamam")
    for V in WORST_CASE_SIZES:  # ek deney: Bellman-Ford'un en kötü durumu
        for repeat in range(REPEATS):
            graph = worst_case_graph(V, rng)
            rows.append(["bellman_ford", "bf_en_kotu", V, graph.edge_count, repeat,
                         seconds(bellman_ford, graph, V - 1)])
        print(f"bf_en_kotu V={V} tamam")

    with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["algoritma", "girdi", "V", "E", "tekrar", "saniye"])
        writer.writerows(rows)


if __name__ == "__main__":
    main()
