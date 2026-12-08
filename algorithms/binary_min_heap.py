"""Hazır öncelik kuyruğu kullanmayan, decrease_key destekli ikili minimum yığın.

Öğeler 0 ile capacity-1 arasındaki tamsayılardır (Dijkstra'da düğümler).
Yığın düz bir dizide tutulur: i'nin ebeveyni (i-1)//2, çocukları 2i+1 ve 2i+2.
``_position`` her öğenin dizideki yerini tutar; decrease_key öğeyi aramadan
O(1)'de bulur. Öncelikler eşitse küçük numaralı öğe önce çıkar.

Yalnızca kurallara uyan Dijkstra tarafından kullanıldığı için girdi doğrulaması
yapmaz. Bellek: O(capacity).
"""


class BinaryMinHeap:
    # Yığın kuralı: her öğenin önceliği çocuklarınınkinden küçüktür; en küçük öğe kökte.
    #
    # Örnek (öğe: öncelik)              _heap     = [3, 0, 5, 1, 2]
    #               3: 1                _position = [1, 3, 4, 0, None, 2]
    #             /      \              (_position[3] = 0: öğe 3 kökte;
    #          0: 4      5: 2            öğe 4 yığında değil → None)
    #         /    \
    #      1: 7    2: 5
    #
    # Bu örnek testlerdeki test_decrease_key_example_from_plan ile aynıdır.

    def __init__(self, capacity):
        self._heap = []                     # yığın sırasındaki öğeler (ağacın dizi hâli)
        self._key = [None] * capacity       # öğe → (öncelik, öğe)
        self._position = [None] * capacity  # öğe → _heap içindeki indeks; yığında değilse None
        # Neden (öncelik, öğe) ikilisi? Python ikilileri önce ilk elemana, eşitse ikinciye
        # göre karşılaştırır: (5, 1) < (5, 3). Böylece eşitlikte küçük numaralı öğe önce çıkar.

    def __len__(self):
        return len(self._heap)

    def __contains__(self, item):
        return self._position[item] is not None

    def push(self, item, priority):
        """Öğeyi ekler. Zaman: O(log n)."""
        # Yeni öğe dizinin sonuna, yani ağacın en alttaki ilk boş yerine konur;
        # sonra ebeveyninden küçük olduğu sürece yukarı çıkar.
        self._key[item] = (priority, item)
        self._heap.append(item)
        self._sift_up(len(self._heap) - 1)

    def pop(self):
        """En küçük öğeyi çıkarır ve ``(öğe, öncelik)`` döndürür. Zaman: O(log n)."""
        # Kök en küçük öğedir. Kökün yeri sondaki öğeyle doldurulur, çünkü sondan öğe
        # almak ağacın şeklini bozmaz. Listenin pop() metodu yalnızca son elemanı alır (O(1));
        # öncelik kuyruğu değildir.
        root, last = self._heap[0], self._heap.pop()  # yığın boşsa IndexError
        self._position[root] = None
        if self._heap:
            # Köke taşınan öğe büyük olabilir: çocuklarından küçük olana kadar aşağı iner.
            self._heap[0] = last
            self._sift_down(0)
        return root, self._key[root][0]

    def decrease_key(self, item, priority):
        """Yığındaki öğenin önceliğini düşürür. Zaman: O(log n)."""
        # Öncelik yalnızca düştüğü için öğe ebeveyninden küçük kalmış olabilir ama
        # çocuklarından büyük olamaz: yalnızca yukarı doğru düzeltmek yeter.
        # _position sayesinde öğenin yeri aramadan, O(1)'de bulunur.
        self._key[item] = (priority, item)
        self._sift_up(self._position[item])

    # İki metot da yer değiştirmek (takas) yerine öğeyi elde tutar, yolundakileri birer
    # basamak kaydırır ve öğeyi en sonda bir kez yerine yazar. Her adım ağaçta bir seviye
    # ilerler; ağacın yüksekliği log n olduğu için ikisi de O(log n) sürer.

    def _sift_up(self, i):
        # Döngüde self._heap yerine yerel değişken kullanmak her erişimi hızlandırır.
        heap, key, position = self._heap, self._key, self._position
        item = heap[i]
        while i > 0:
            parent = (i - 1) // 2
            if key[heap[parent]] < key[item]:
                break  # ebeveyn zaten küçük: yığın kuralı sağlandı
            heap[i] = heap[parent]  # ebeveyni aşağı kaydır, boşluk (i) yukarı çıkar
            position[heap[i]] = i
            i = parent
        heap[i] = item  # öğeyi bulduğu yere tek seferde yaz
        position[item] = i

    def _sift_down(self, i):
        heap, key, position = self._heap, self._key, self._position
        item, size = heap[i], len(heap)
        # child = sol çocuk. ":=" değeri hem atar hem aynı satırda karşılaştırır.
        # Sol çocuk yoksa öğe yapraktadır, inecek yer kalmamıştır.
        while (child := 2 * i + 1) < size:
            if child + 1 < size and key[heap[child + 1]] < key[heap[child]]:
                child += 1  # sağ çocuk daha küçükse onu seç
            # Küçük çocukla karşılaştırılır: yukarı çıkacak çocuk, diğer çocuktan da küçük olmalı.
            if key[item] < key[heap[child]]:
                break  # öğe iki çocuğundan da küçük: yerini buldu
            heap[i] = heap[child]  # küçük çocuğu yukarı kaydır, boşluk (i) aşağı iner
            position[heap[i]] = i
            i = child
        heap[i] = item
        position[item] = i
