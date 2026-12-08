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
    # Girdi kontrolü: kaynak geçerli bir düğüm mü, çizgede negatif kenar var mı?
    graph.validate_vertex(source)
    ensure_non_negative_weights(graph)

    # Başlangıç durumu:
    #   distances[v]: kaynaktan v'ye bilinen en kısa mesafe; kaynak 0, diğerleri ∞ (yol bilinmiyor)
    #   previous[v] : en kısa yolda v'den önceki düğüm; yolu sonradan geri izlemek için
    #   visited[v]  : v'nin mesafesi kesinleşti mi?
    vertex_count = graph.vertex_count
    distances = [math.inf] * vertex_count
    previous = [None] * vertex_count
    visited = [False] * vertex_count
    distances[source] = 0

    # Her turda bir düğümün mesafesi kesinleşir; bu yüzden en fazla V tur gerekir.
    for _ in range(vertex_count):
        # 1) Ziyaret edilmemiş en yakın düğümü doğrusal taramayla bul: O(V).
        #    "<" kullanıldığı için eşitlikte önce görülen, yani küçük numaralı düğüm seçilir.
        current = None
        best = math.inf
        for vertex in range(vertex_count):
            if not visited[vertex] and distances[vertex] < best:
                best = distances[vertex]
                current = vertex

        # Seçilecek düğüm yoksa kalanların hepsi ∞: onlara hiç yol yok, dur.
        if current is None:
            break

        # current'ın mesafesi artık kesin: ziyaret edilmemiş başka bir düğüm üzerinden
        # gelen her yol en az best uzunluğundadır, çünkü kenarlar negatif değildir.
        visited[current] = True

        # 2) Gevşetme: current üzerinden target'a gitmek bilinen yoldan kısaysa güncelle.
        #    Örnek: best = 1, weight = 2, distances[target] = 4 → 1 + 2 = 3 < 4, güncellenir.
        for target, weight in graph.neighbors(current):
            new_distance = best + weight
            if new_distance < distances[target]:
                distances[target] = new_distance
                previous[target] = current

    return distances, previous
