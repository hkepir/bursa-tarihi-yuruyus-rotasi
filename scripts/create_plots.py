"""Ölçümlerden süre–V grafiklerini ve öngörülen fonksiyona oran tablosunu üretir.

Proje kökünden, run_benchmarks'tan sonra çalıştırılır: python -m scripts.create_plots
Çıktılar: results/tables/oranlar.csv ve results/figures/sure_*.png
"""

import csv
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

import matplotlib

matplotlib.use("Agg")  # pencere açmadan doğrudan dosyaya çizer
import matplotlib.pyplot as plt  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"

# Ödev 5. madde: her algoritmanın öngörülen büyüme fonksiyonu
PREDICTED = {
    "dijkstra_array": ("V²", lambda V, E: V * V),
    "dijkstra_heap": ("(V+E) log V", lambda V, E: (V + E) * math.log2(V)),
    "bellman_ford": ("VE", lambda V, E: V * E),
}
# Renk algoritmayı izler ve bütün grafiklerde aynıdır; renkler renk körlüğü denetiminden
# geçmiş sabit bir paletten sırayla alınmıştır. İşaretçi siyah-beyaz baskıda ayırt ettirir.
STYLE = {
    "dijkstra_array": ("#257de0", "o", "Dizi tabanlı Dijkstra"),
    "dijkstra_heap": ("#f47230", "s", "Heap tabanlı Dijkstra"),
    "bellman_ford": ("#00b894", "^", "Bellman-Ford"),
}
# Grafik dosyası → (başlık, [(algoritma, girdi, çizgi biçimi, etiket eki), ...])
FIGURES = {
    "sure_seyrek": ("Seyrek çizgeler (E ≈ 4V)", [(a, "seyrek", "-", "") for a in STYLE]),
    "sure_yogun": ("Yoğun çizgeler (E ≈ V²/4)", [(a, "yogun", "-", "") for a in STYLE]),
    "sure_bf_en_kotu": ("Bellman-Ford: rastgele ve en kötü durum (E ≈ 4V)", [
        ("bellman_ford", "seyrek", "-", " (rastgele)"),
        ("bellman_ford", "bf_en_kotu", "--", " (en kötü durum)"),
    ]),
}

plt.rcParams.update({  # sade eksenler: koyu metin, gri eksen çizgileri, üst ve sağ çerçeve yok
    "text.color": "#191919", "axes.labelcolor": "#191919", "axes.edgecolor": "#666666",
    "xtick.color": "#666666", "ytick.color": "#666666",
    "axes.spines.top": False, "axes.spines.right": False,
})


def main():
    times, edges = defaultdict(list), {}  # (algoritma, girdi, V) → süreler; aynı anahtar → E
    with open(RESULTS / "tables" / "olcumler.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = (row["algoritma"], row["girdi"], int(row["V"]))
            times[key].append(float(row["saniye"]))
            edges[key] = int(row["E"])

    # Oran = ortalama süre / öngörülen fonksiyon (nanosaniye). V büyürken yaklaşık sabit
    # kalıyorsa ölçülen süre öngörülen fonksiyonla aynı hızda büyüyor demektir.
    rows = []
    for (algorithm, kind, V), values in sorted(times.items()):
        formula, predicted = PREDICTED[algorithm]
        E = edges[algorithm, kind, V]
        rows.append([algorithm, kind, V, E, len(values), f"{mean(values):.6f}", f"{stdev(values):.6f}",
                     formula, f"{mean(values) / predicted(V, E) * 1e9:.4f}"])
    with open(RESULTS / "tables" / "oranlar.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["algoritma", "girdi", "V", "E", "tekrar", "ort_saniye",
                                  "std_saniye", "ongorulen", "oran_ns"]] + rows)
    for algorithm, kind, V, E, _, avg, std, formula, ratio in rows:
        print(f"{algorithm:15} {kind:10} V={V:>6} E={E:>8}  ort={avg} s  std={std}  {formula:12} oran={ratio} ns")

    for filename, (title, series) in FIGURES.items():
        fig, ax = plt.subplots(figsize=(7, 4.5), dpi=200)
        ticks = set()
        for algorithm, kind, linestyle, suffix in series:
            points = sorted((V, mean(v)) for (a, k, V), v in times.items() if (a, k) == (algorithm, kind))
            sizes, seconds = zip(*points)
            ticks.update(sizes)
            color, marker, label = STYLE[algorithm]
            ax.plot(sizes, seconds, linestyle, color=color, marker=marker, linewidth=2, markersize=8,
                    label=label + suffix)
        # İki eksen de logaritmik: V 100'den 10.000'e uzanır; eğrinin eğimi büyüme hızını gösterir.
        ax.set(xscale="log", yscale="log", xlabel="Düğüm sayısı V (log ölçek)",
               ylabel="Ortalama süre, saniye (log ölçek)")
        ax.set_title(title, loc="left")
        ticks = sorted(ticks)  # bütün serilerde ölçülen V değerleri
        ax.set_xticks(ticks, labels=[f"{V:,}".replace(",", ".") for V in ticks])
        ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
        ax.grid(True, which="major", color="#e7e7e7", linewidth=0.8)
        ax.legend(frameon=False)
        fig.savefig(RESULTS / "figures" / f"{filename}.png", bbox_inches="tight")
        plt.close(fig)


if __name__ == "__main__":
    main()
