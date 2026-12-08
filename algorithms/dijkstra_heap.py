"""Özel BinaryMinHeap kullanan Dijkstra algoritması.

Dizi tabanlı sürümle aynı fikir; yalnızca "ziyaret edilmemiş en yakın düğüm"
O(V) tarama yerine yığından O(log V)'de alınır. Her düğüm en fazla bir kez
çıkar (V · log V), her kenar en fazla bir decrease_key/push yapar (E · log V):
toplam O((V + E) log V). Bellek O(V). Seyrek çizgelerde dizi sürümünden hızlıdır.
"""

import math

from .binary_min_heap import BinaryMinHeap
from .common import ensure_non_negative_weights


def dijkstra_heap(graph, source):
    """``dijkstra_array`` ile aynı sözleşme: ``(distances, previous)`` döndürür."""
    graph.validate_vertex(source)
    ensure_non_negative_weights(graph)

    distances = [math.inf] * graph.vertex_count
    previous = [None] * graph.vertex_count
    distances[source] = 0
    # Yığında yalnızca keşfedilmiş ama henüz kesinleşmemiş düğümler durur.
    # visited dizisine gerek yok: yığından çıkan düğümün mesafesi kesinleşmiştir.
    heap = BinaryMinHeap(graph.vertex_count)
    heap.push(source, 0)

    while heap:  # boş yığın False sayılır (__len__ == 0)
        # 1) En yakın düğümü al: O(log V). Eşitlikte küçük numaralı düğüm çıkar,
        #    böylece sonuç dizi tabanlı sürümle birebir aynı olur.
        current, best = heap.pop()

        # 2) Gevşetme: dizi sürümüyle aynı; fark yalnızca yığını güncellemekte.
        for target, weight in graph.neighbors(current):
            new_distance = best + weight
            if new_distance < distances[target]:
                distances[target] = new_distance
                previous[target] = current
                if target in heap:
                    heap.decrease_key(target, new_distance)  # zaten bekliyor: önceliğini düşür
                else:
                    # İlk kez keşfedildi. Yığından çıkmış (kesinleşmiş) bir düğüm buraya
                    # gelemez: ağırlıklar negatif olmadığı için new_distance onun mesafesinden küçük olamaz.
                    heap.push(target, new_distance)

    return distances, previous
