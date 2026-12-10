"""Bursa yürüyüş turunu veya seçilen iki yer arasındaki yolu gösterir."""

import sys

from algorithms import bellman_ford, dijkstra_array, dijkstra_heap, reconstruct_path
from road_network import load_road_network

TOUR = [
    "Muradiye Külliyesi",
    "Tophane (Osman Gazi Türbesi, Saat Kulesi)",
    "Ulu Cami",
    "Yeşil Türbe",
    "Emir Sultan Camii",
    "Yıldırım Bayezid Külliyesi",
]


def route(graph, names, start, end):
    s, t = names.index(start), names.index(end)
    distances, previous = dijkstra_heap(graph, s)
    # Üç algoritmanın aynı hedef mesafesini bulduğunu kontrol et.
    assert distances[t] == dijkstra_array(graph, s)[0][t] == bellman_ford(graph, s)[0][t]
    return distances[t], [names[v] for v in reconstruct_path(previous, s, t)]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    graph, names = load_road_network()
    print(f"Bursa tarihi merkez: {graph.vertex_count} yer, {graph.edge_count // 2} sokak\n")

    if sys.argv[1:] == ["--sec"]:
        # Liste 1'den başlar, çizgedeki düğüm numaraları 0'dan başlar.
        for number, name in enumerate(names, 1):
            print(f"{number:2}. {name}")

        error = f"1 ile {len(names)} arasında bir yer numarası girin."
        try:
            start = int(input("Başlangıç numarası: "))
            end = int(input("Varış numarası: "))
        except ValueError:
            sys.exit(error)

        if not (1 <= start <= len(names) and 1 <= end <= len(names)):
            sys.exit(error)
        pairs = [(names[start - 1], names[end - 1])]
    elif len(sys.argv) == 1:
        # Ardışık durakları eşleştirerek turun beş ayağını oluştur.
        pairs = list(zip(TOUR, TOUR[1:]))
    else:
        sys.exit("Kullanım: python main.py [--sec]")

    total = 0
    for number, (start, end) in enumerate(pairs, 1):
        meters, path = route(graph, names, start, end)
        total += meters
        print(f"{number}. {start} → {end}: {meters} m\n   " + " → ".join(path))
    print(f"\nToplam yürüme: {total} m")


if __name__ == "__main__":
    main()

