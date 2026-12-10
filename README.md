# Bursa Tarihî Merkez Yürüyüş Rotası

Bu proje, Algoritma Analizi dersi için Bursa’nın tarihî merkezinde bir yürüyüş rotası üzerinden üç en kısa yol algoritmasını karşılaştırır. Osmangazi ve Yıldırım’daki 21 yer çizgenin düğümlerini, bu yerleri bağlayan 60 çift yönlü sokak ise kenarlarını oluşturur. Muradiye Külliyesi’nden Yıldırım Bayezid Külliyesi’ne uzanan turun durak sırası önceden belirlenmiştir. Algoritmalar, ardışık her iki durak arasındaki en kısa yolu bulur.

- Dizi tabanlı Dijkstra
- Özel `BinaryMinHeap` kullanan Dijkstra
- Bellman-Ford

## Proje yapısı

```text
main.py                 Yol ağı uygulamasının giriş noktası
graph.py                Komşuluk listesi tabanlı Graph sınıfı
road_network.py         Yol ağı verisini yükleme ve sorgulama
algorithms/             Algoritmalar ve BinaryMinHeap
scripts/                Deney ve grafik üretim betikleri
tests/                  Birim ve rastgele doğruluk testleri
data/                   Yol ağı verisi
results/tables/         Deney tabloları
results/figures/        Deney grafikleri
report/                 Rapor dosyaları
```

`main.py` yol ağı uygulamasını, `scripts/` altındaki dosyalar ise
tekrarlanabilir performans deneylerini çalıştırır. `results/` yalnızca
üretilen çıktıları saklar; çalıştırılabilir kod içermez.

## Çalıştırma

Proje kökünde aşağıdaki komutları çalıştırın.

```powershell
python -m unittest                 # Testler
python -m scripts.run_benchmarks   # Süre ölçümleri
python -m scripts.create_plots      # Grafikler ve oran tablosu
python main.py                      # Varsayılan Bursa yürüyüş turu
python main.py --sec                # Numaralı listeden başlangıç ve varış seçimi
```

Matplotlib yalnızca grafik üretimi için gerekir. Grafikleri oluşturmadan önce
`pip install -r requirements.txt` komutuyla kurabilirsiniz.

Yol ağı veri kaynağı — © OpenStreetMap katkıcıları.

## Deney sınırları

- Genel boyutlar: `V = 100, 500, 1000, 2000, 5000, 10000`
- Yoğun çizgeler: en fazla `V = 2000`
- Bellman-Ford, seyrek çizgeler: en fazla `V = 5000`
- Bellman-Ford, yoğun çizgeler: en fazla `V = 1000`
- Seyrek çizge: yaklaşık `E = 4V`
- Yoğun çizge: yaklaşık `E = V²/4`
- Her algoritma, girdi türü ve `V` birleşimi: en az 5 tekrar

## Geliştirme sırası

1. Proje yapısı ve mimari
2. `Graph` sınıfı
3. Dizi tabanlı Dijkstra
4. `BinaryMinHeap`
5. Heap tabanlı Dijkstra
6. Bellman-Ford
7. Testler
8. Deney ve grafikler
9. Yol ağı uygulaması
10. Rapor

