"""O(V²) zaman karmaşıklığına sahip dizi tabanlı Dijkstra algoritması.

Öncelik kuyruğu yerine düz bir mesafe dizisi kullanılır: her turda henüz
kesinleşmemiş en yakın düğüm, dizinin tamamı taranarak bulunur. V tur ve
her turda O(V) tarama yapıldığı için toplam süre O(V²)'dir; kenar
gevşetmeleri toplamda O(E) tutar. Bellek O(V)'dir.

Yoğun çizgelerde (E ≈ V²) heap tabanlı sürümden kuramsal olarak daha iyidir.
"""

import math

from .common import ensure_non_negative_weights


def dijkstra_array(graph, source):
    """``source`` düğümünden bütün düğümlere en kısa mesafeleri hesaplar.

    ``(distances, previous)`` ikilisini döndürür:

    - ``distances[v]``: kaynaktan v'ye en kısa mesafe; ulaşılamıyorsa ``math.inf``.
    - ``previous[v]``: en kısa yolda v'den önceki düğüm; kaynak ve ulaşılamayan
      düğümler için ``None``. Yolu kurmak için ``reconstruct_path`` kullanılır.

    Kaynak geçersizse ya da çizgede negatif ağırlıklı kenar varsa hata verir.
    """
    graph.validate_vertex(source)
    ensure_non_negative_weights(graph)

    vertex_count = graph.vertex_count
    distances = [math.inf] * vertex_count
    previous = [None] * vertex_count
    visited = [False] * vertex_count
    distances[source] = 0

    for _ in range(vertex_count):
        # 1) Ziyaret edilmemiş en yakın düğümü doğrusal taramayla bul: O(V).
        current = None
        best = math.inf
        for vertex in range(vertex_count):
            if not visited[vertex] and distances[vertex] < best:
                best = distances[vertex]
                current = vertex

        # Kalan düğümlerin hiçbirine ulaşılamıyorsa dur.
        if current is None:
            break
        visited[current] = True

        # 2) current'tan çıkan kenarları gevşet.
        for target, weight in graph.neighbors(current):
            new_distance = best + weight
            if new_distance < distances[target]:
                distances[target] = new_distance
                previous[target] = current

    return distances, previous
