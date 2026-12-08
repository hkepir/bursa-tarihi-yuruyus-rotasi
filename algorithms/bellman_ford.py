"""Negatif çevrim tespiti içeren Bellman-Ford algoritması.

Dijkstra'dan farkı: "en yakın düğümü seç" adımı yoktur. Her turda bütün kenarlar
gevşetilir. Negatif ağırlıklı kenarlarla doğru çalışır.

Neden en fazla V-1 tur? Negatif çevrim yoksa en kısa yol basittir, yani en fazla
V-1 kenar içerir. k. turun sonunda en fazla k kenarlı bütün en kısa yollar bulunmuş
olur. Zaman O(V · E), bellek O(V + E).
"""

import math


class NegativeCycleError(ValueError):
    """Kaynaktan ulaşılabilen negatif ağırlıklı bir çevrim var: en kısa yol tanımsız."""


def bellman_ford(graph, source):
    """Dijkstra'larla aynı sözleşme: ``(distances, previous)`` döndürür.

    Negatif ağırlıkları kabul eder. Kaynaktan ulaşılabilen bir negatif çevrim varsa
    ``NegativeCycleError`` verir; ulaşılamayan çevrimler sonucu etkilemez.
    """
    graph.validate_vertex(source)

    distances = [math.inf] * graph.vertex_count
    previous = [None] * graph.vertex_count
    distances[source] = 0
    # Kenarlar her turda yeniden üretilmesin diye bir kez listeye alınır: O(E) ek bellek.
    edges = list(graph.edges())

    # V tur dene: negatif çevrim yoksa mesafeler en geç V-1. turda oturur ve en geç
    # V. turda "hiçbir şey değişmedi" görülür. V. turda bile değişiklik varsa,
    # mesafe sonsuza kadar kısalabiliyor demektir: negatif çevrim.
    for _ in range(graph.vertex_count):
        changed = False
        for u, v, weight in edges:
            # Ulaşılamayan u için ∞ + weight = ∞ olur, karşılaştırma kendiliğinden yanlış çıkar.
            new_distance = distances[u] + weight
            if new_distance < distances[v]:
                distances[v] = new_distance
                previous[v] = u
                changed = True
        # Erken durma: bu turda hiçbir mesafe değişmediyse sonraki turlar da değiştirmez.
        if not changed:
            return distances, previous

    raise NegativeCycleError("Kaynaktan ulaşılabilen negatif ağırlıklı bir çevrim var")
