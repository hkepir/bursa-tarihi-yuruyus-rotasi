"""Yönlü ve ağırlıklı çizgeler için komşuluk listesi temsili.

Düğümler 0 ile V-1 arasındaki tamsayılarla gösterilir. Her düğüm için o
düğümden çıkan kenarlar ``(hedef, ağırlık)`` ikilileri olarak saklanır.

Tasarım kararları:

- Kenarlar yönlüdür: ``add_edge(u, v, w)`` yalnızca ``u → v`` ekler.
- Negatif ağırlıklar saklanabilir, çünkü Bellman-Ford bunları destekler.
  Negatif kenarı reddetmek Dijkstra modüllerinin sorumluluğudur.
- Paralel kenarlara ve öz döngülere izin verilir.
- Graph en kısa yol hesaplamaz; algoritmalar ayrı modüllerde Graph'ı kullanır.
"""

import math
from numbers import Integral, Real


class Graph:
    """Komşuluk listesi tabanlı yönlü ve ağırlıklı çizge.

    Toplam bellek ihtiyacı O(V + E)'dir: V tane liste ve her yönlü kenar
    için bir kayıt tutulur.
    """

    def __init__(self, vertex_count):
        """``vertex_count`` düğümlü, kenarsız bir çizge oluşturur. Zaman: O(V)."""
        #öncelikle düğüm sayısının geçerli bir tamsayı olup olmadığını kontrol ediyoruz
        if not _is_integer(vertex_count):
            raise TypeError(f"Düğüm sayısı tamsayı olmalıdır: {vertex_count!r}")
        if vertex_count < 0:
            raise ValueError(f"Düğüm sayısı negatif olamaz: {vertex_count}")

        #sonra 3 alan oluşturuluyoruz: düğüm sayısı, kenar sayısı ve komşuluk listesi
        self._vertex_count = vertex_count
        self._edge_count = 0
        self._adjacency = [[] for _ in range(vertex_count)]
        # Negatif kenar eklendiğinde add_edge bunu işaretler. Dijkstra kenarları O(E)'de
        # taramak yerine bu bayrağa O(1)'de bakar; tarama yoğun çizgelerde ölçülen
        # sürenin çoğunu oluşturuyordu.
        self.has_negative_weight = False

    @property
    def vertex_count(self):
        """Düğüm sayısı (V). Salt okunurdur."""
        return self._vertex_count

    @property
    def edge_count(self):
        """Eklenen yönlü kenar sayısı (E). Salt okunurdur."""
        return self._edge_count

    #kaynak,hedef ve ağırlık doğrulaması
    def add_edge(self, source, target, weight):
        """``source → target`` yönünde, ``weight`` ağırlıklı bir kenar ekler.

        Ters yöndeki kenar eklenmez. Zaman: O(1) amortize.
        """
        self.validate_vertex(source)
        self.validate_vertex(target)
        _validate_weight(weight)

        if weight < 0:
            self.has_negative_weight = True
        self._adjacency[source].append((target, weight))
        self._edge_count += 1

    def neighbors(self, vertex):
        """``vertex`` düğümünden çıkan kenarları ``(hedef, ağırlık)`` olarak dolaştırır.

        İç liste dışarıya verilmez; yalnızca üzerinde bir dolaştırıcı döner.
        Dolaştırıcıyı almak O(1), tamamını gezmek O(outdegree(vertex)) sürer.
        """
        self.validate_vertex(vertex)
        return iter(self._adjacency[vertex]) #listenin kendisini değil, bir dolaştırıcıyı döndürür

    def vertices(self):
        """Düğümleri 0'dan V-1'e kadar dolaştırır. Zaman: O(1)."""
        return range(self._vertex_count)

    def edges(self):
        """Bütün kenarları ``(kaynak, hedef, ağırlık)`` olarak üretir. Zaman: O(V + E)."""
        for source, adjacency in enumerate(self._adjacency):
            for target, weight in adjacency:
                yield source, target, weight
    #iki tür doğrulama
    def validate_vertex(self, vertex):
        """``vertex`` bu çizgenin geçerli bir düğümü değilse hata verir. Zaman: O(1).

        Algoritmalar da kaynak düğümü aynı kurallarla doğrulamak için kullanır.
        """
        if not _is_integer(vertex):
            raise TypeError(f"Düğüm tamsayı olmalıdır: {vertex!r}") # "1" (metin) ya da 1.0 (float) gibi tamsayı olmayan türler geçersizdir
        if not 0 <= vertex < self._vertex_count:
            raise ValueError(
                f"Düğüm {vertex} geçersiz; geçerli düğümler 0 ile V-1 arasındadır "
                f"(V = {self._vertex_count})"
            ) #tür doğru aralık değer dışında


def random_graph(vertex_count, edge_count, rng, max_weight=100):
    """Öz döngüsü ve paralel kenarı olmayan, tam edge_count kenarlı rastgele yönlü çizge.

    Ağırlıklar 0..max_weight arasında tamsayıdır (ödev: negatif olmayan tamsayı ağırlık).
    """
    graph = Graph(vertex_count)
    others = vertex_count - 1
    # u ≠ v olan her (u, v) çiftine 0..V(V-1)-1 arasında bir numara karşılık gelir.
    # sample tekrar etmeyen numaralar seçtiği için aynı kenar iki kez eklenmez.
    for code in rng.sample(range(vertex_count * others), edge_count):
        source, rest = divmod(code, others)
        target = rest if rest < source else rest + 1  # source'u atla: öz döngü olmaz
        graph.add_edge(source, target, rng.randint(0, max_weight))
    return graph


def _is_integer(value):
    # bool, int'in alt sınıfıdır; True/False'un düğüm sayılmasını engelliyoruz.
    return isinstance(value, Integral) and not isinstance(value, bool)


def _validate_weight(weight):
    if not isinstance(weight, Real) or isinstance(weight, bool):
        raise TypeError(f"Kenar ağırlığı sayı olmalıdır: {weight!r}")
    # NaN ve sonsuz değerler mesafe toplamlarını ve karşılaştırmaları bozar.
    if not math.isfinite(weight):
        raise ValueError(f"Kenar ağırlığı sonlu olmalıdır: {weight!r}")
