"""En kısa yol algoritmalarının ortak kullandığı yardımcı fonksiyonlar."""


def ensure_non_negative_weights(graph):
    """Çizgede negatif ağırlıklı kenar varsa ``ValueError`` verir. Zaman: O(V + E).

    Dijkstra, kesinleşen bir mesafenin sonradan küçülmeyeceğini varsayar;
    negatif ağırlıklı bir kenar bu varsayımı bozar.
    """
    # Örnek: 0→1 (2), 0→2 (3), 2→1 (-2). Dijkstra 1'i 2 mesafeyle "kesinleşti" sayar,
    # oysa 0→2→1 yolu 3 + (-2) = 1'dir. Varsayım bozulur, sonraki mesafeler yanlış çıkabilir.
    for source, target, weight in graph.edges():
        if weight < 0:
            raise ValueError(
                "Dijkstra negatif ağırlıklı kenarla çalışmaz: "
                f"{source} → {target} (ağırlık {weight})"
            )


def reconstruct_path(previous, source, target):
    """``previous`` dizisini izleyerek ``source``'tan ``target``'a giden yolu kurar.

    Yol düğüm listesi olarak döner, örneğin ``[0, 2, 1]``. ``target``'a
    ``source``'tan ulaşılamıyorsa boş liste döner. Zaman: O(V).
    """
    for vertex in (source, target):
        if not 0 <= vertex < len(previous):
            raise ValueError(
                f"Düğüm {vertex} geçersiz; geçerli düğümler 0 ile V-1 arasındadır "
                f"(V = {len(previous)})"
            )

    # Hedeften başlayıp önceki düğümleri izleyerek kaynağa doğru geri yürü.
    # Örnek: previous = [None, 2, 0], target = 1 → 1, 2, 0 toplanır → ters çevrilince [0, 2, 1].
    path = []
    vertex = target
    while vertex is not None:
        path.append(vertex)
        # Basit bir yol en fazla V düğüm içerir; daha uzunsa dizide döngü vardır.
        if len(path) > len(previous):
            raise ValueError("previous dizisinde döngü var; geçerli bir en kısa yol ağacı değil")
        vertex = previous[vertex]

    path.reverse()
    # Geri yürüyüş kaynakta bitmediyse hedefe kaynaktan ulaşılamıyor demektir.
    if path[0] != source:
        return []
    return path
