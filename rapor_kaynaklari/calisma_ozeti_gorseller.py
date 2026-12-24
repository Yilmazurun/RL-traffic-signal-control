"""Calisma ozeti raporu icin ek sekiller -> rapor_kaynaklari/calisma_ozeti_gorseller/

Veri: koridor_olcumleri/final_sonuclar/<profil>/ozetler/*.csv (final test, tohum bazinda)
ve analiz/sonuclar/final_ozet_ve_farklar.csv.

  python rapor_kaynaklari/calisma_ozeti_gorseller.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
import numpy as np
import pandas as pd
from scipy import stats

KOK = Path(__file__).resolve().parent.parent
CIKTI = Path(__file__).resolve().parent / "calisma_ozeti_gorseller"
CIKTI.mkdir(exist_ok=True)
FINAL = KOK / "koridor_olcumleri" / "final_sonuclar"

MAVI, KOYU_MAVI, GRI, ACIK_GRI, TURUNCU = "#257de0", "#0f4a96", "#8c8c8c", "#c8c8c8", "#f47230"
YESIL = "#1e9e5a"
YAZI, YAZI2 = "#191919", "#666666"
plt.rcParams.update({
    "font.family": "Times New Roman", "font.size": 10, "axes.edgecolor": ACIK_GRI,
    "axes.labelcolor": YAZI2, "xtick.color": YAZI2, "ytick.color": YAZI2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#ececec", "grid.linewidth": 0.8, "axes.axisbelow": True,
    "legend.frameon": False, "savefig.dpi": 200, "savefig.bbox": "tight",
})

PROFIL = ["dusuk", "orta", "yuksek"]
PROFIL_AD = ["Düşük trafik", "Orta trafik", "Yüksek trafik"]
TOHUM7 = range(101, 108)


def tr(x, n=0):
    return f"{x:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")


def deger(p, y, t, c="test_mean_network_time"):
    return float(pd.read_csv(FINAL / p / "ozetler" / f"{y}_s{t}.csv")[c].iloc[0])


def seri(p, yontemler, c="test_mean_network_time", tohumlar=TOHUM7):
    """Birden fazla egitim verilirse tohum bazinda ortalamalari."""
    return np.mean([[deger(p, y, t, c) for t in tohumlar] for y in yontemler], axis=0)


def kutu(ax, x, y, w, h, metin, renk, yazi="white", boyut=9.5, kalin=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=renk, ec="none", zorder=2))
    ax.text(x + w / 2, y + h / 2, metin, ha="center", va="center", color=yazi, fontsize=boyut,
            weight="bold" if kalin else "normal", zorder=3, linespacing=1.3)


# --- Sekil: sinir agi mimarisi ----------------------------------------------
def mimari(giris_yazi="15, 21 veya 23", cikti=None):
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    ax.axis("off"); ax.grid(False)
    katmanlar = [(0.0, 9, f"Giriş katmanı\n{giris_yazi} nöron\n(durum vektörü)", GRI),
                 (2.6, 12, "Gizli katman 1\n128 nöron\nReLU", MAVI),
                 (5.2, 12, "Gizli katman 2\n128 nöron\nReLU", MAVI),
                 (7.8, 3, "Çıkış katmanı\n3 nöron\n(her eylemin Q değeri)", KOYU_MAVI)]
    konum = {}
    for x, n, ad, renk in katmanlar:
        if n > 3:
            ys = np.concatenate([np.linspace(-1.6, -0.45, n // 2), np.linspace(0.45, 1.6, n // 2)])
        else:
            ys = np.array([-0.9, 0, 0.9])
        konum[x] = ys
        for y in ys:
            ax.add_patch(Circle((x, y), 0.11, fc="white", ec=renk, lw=1.6, zorder=3))
        if n > 3:
            for yy in (-0.15, 0, 0.15):
                ax.add_patch(Circle((x, yy), 0.035, fc=renk, ec="none", zorder=3))
        ax.text(x, -2.05, ad, ha="center", va="top", fontsize=9, color=YAZI)
    xs = [k[0] for k in katmanlar]
    for a, b in zip(xs[:-1], xs[1:]):
        for y1 in konum[a]:
            for y2 in konum[b]:
                ax.plot([a, b], [y1, y2], color="#d6e4f5", lw=0.35, zorder=1)
    eylem = ["Eylem 0: ana yol yeşil", "Eylem 1: dönüş / 2. faz", "Eylem 2: yan yol / 3. faz"]
    for y, e in zip(konum[7.8], eylem[::-1]):
        ax.text(8.05, y, e, va="center", fontsize=8.5, color=YAZI2)
    ax.text(4.0, 2.15, "Her kavşakta ayrı bir ağ  •  tam bağlantılı (Linear) katmanlar  •  "
            "en büyük Q değerli eylem seçilir", ha="center", fontsize=9, color=YAZI2)
    ax.set_xlim(-0.6, 10.3); ax.set_ylim(-3.1, 2.4)
    fig.savefig(cikti or CIKTI / "sekil_mimari.png"); plt.close(fig)


# --- Sekil: durum vektorunun bilesenleri -------------------------------------
def durum():
    fig, ax = plt.subplots(figsize=(7.4, 2.0))
    ax.grid(False)
    for spine in ax.spines.values():
        spine.set_visible(False)
    satirlar = [("Göbek kavşak, 7 dedektör\ngrubu (23 giriş)", [14, 3, 3, 1, 2]), ("Üç yollu kavşak, 3 dedektör\ngrubu (15 giriş)", [6, 3, 3, 1, 2])]
    ad = ["Dedektör grupları: duran + hareketli araç", "Kırmızı yaşı", "Şu anki faz", "Faz süresi", "Komşu kuyruğu"]
    renk = [MAVI, TURUNCU, KOYU_MAVI, GRI, YESIL]
    for i, (etiket, parca) in enumerate(satirlar):
        sol = 0
        for j, n in enumerate(parca):
            ax.barh(i, n, left=sol, color=renk[j], edgecolor="white", linewidth=2, height=0.6,
                    label=ad[j] if i == 0 else None)
            ax.text(sol + n / 2, i, str(n), ha="center", va="center", color="white", fontsize=9, weight="bold")
            sol += n
    ax.set_yticks([0, 1], [s[0] for s in satirlar], fontsize=9)
    ax.set_xticks([]); ax.invert_yaxis()
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.55), fontsize=8.5, handlelength=1.2)
    fig.savefig(CIKTI / "sekil_durum.png"); plt.close(fig)


# --- Sekil: yol haritasi -----------------------------------------------------
def yol_haritasi():
    adimlar = [
        ("1", "Q-öğrenme", "Türkiş, tek kavşak\nQ-tablosu (192 durum)", GRI),
        ("2", "DQL (kuyruk)", "Türkiş, tek kavşak\nödül: kuyruk uzunluğu", GRI),
        ("3", "DQL (bekleme)", "10 kavşak, her biri ayrı\nödül: bekleme süresi", GRI),
        ("4", "Koridor ölçümü", "Sabit, yeşil dalga, DQL\nsorunlar bulundu", TURUNCU),
        ("5", "DQL + güvenlik", "Eğitim sonrası kural\nMax-Pressure denendi", GRI),
        ("6", "KK-DQN", "Kalkanlı Koridor DQN\n10 ajan birlikte, ablasyon", MAVI),
        ("7", "Final test", "Düzeltilmiş talep, 3 yoğunluk\n10 test tohumu, istatistik", KOYU_MAVI),
        ("8", "Sunum / sergi", "Testler, izleme paneli\nsergi görünümü", YESIL),
    ]
    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    ax.axis("off"); ax.grid(False)
    for satir in range(2):
        y = 0 if satir == 0 else -2.2
        ax.plot([0.9, 7.1], [y, y], color=ACIK_GRI, lw=2, zorder=1)
    for i, (no, baslik, alt, renk) in enumerate(adimlar):
        x = 0.9 + (i % 4) * 2.07
        y = 0 if i < 4 else -2.2
        ax.add_patch(Circle((x, y), 0.25, fc=renk, ec="white", lw=2, zorder=3))
        ax.text(x, y, no, ha="center", va="center", color="white", fontsize=11, weight="bold", zorder=4)
        ax.text(x, y + 0.38, baslik, ha="center", va="bottom", fontsize=9.5, weight="bold", color=YAZI)
        ax.text(x, y - 0.38, alt, ha="center", va="top", fontsize=8.3, color=YAZI2, linespacing=1.3)
    ax.set_xlim(-0.2, 8.0); ax.set_ylim(-3.5, 0.9); ax.set_aspect("equal", adjustable="datalim")
    fig.savefig(CIKTI / "sekil_yol_haritasi.png"); plt.close(fig)


# --- Sekil: yesil dalga karsilastirmasi --------------------------------------
def yesil_dalga():
    yontem = [("Sabit süreli", ["sabit"], ACIK_GRI), ("Yeşil dalga", ["yesil_dalga"], GRI),
              ("KK-DQN (ana model)", ["dqlk_ana"], MAVI),
              ("KK-DQN, düzeltilmiş talepte\neğitim (3 eğitim ort.)", ["dqlk_duz_t1", "dqlk_duz_t2", "dqlk_duz_t3"], KOYU_MAVI)]
    fig, ax = plt.subplots(figsize=(7.4, 3.3))
    w = 0.2
    sonuc = {}
    for i, p in enumerate(PROFIL):
        yd = seri(p, ["yesil_dalga"])
        for j, (ad, ys, renk) in enumerate(yontem):
            v = seri(p, ys) / 60
            x = i + (j - 1.5) * w
            ax.bar(x, v.mean(), w * 0.92, color=renk, label=ad if i == 0 else None)
            ax.errorbar(x, v.mean(), yerr=v.std(ddof=1), color=YAZI2, capsize=2, lw=0.8)
            ax.text(x, v.mean() + v.std(ddof=1) + 1.0, tr(v.mean(), 1), ha="center", fontsize=7.5, color=YAZI)
            if j >= 2:
                fark = (v * 60 - yd).mean() / yd.mean() * 100
                p_deg = stats.ttest_rel(v * 60, yd).pvalue
                sonuc[(p, ad)] = (fark, p_deg)
    ax.set_xticks(range(3), PROFIL_AD)
    ax.set_ylabel("Koridor geçiş süresi (dk)")
    ax.set_ylim(0, 64)
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.2), fontsize=8)
    fig.savefig(CIKTI / "sekil_yesil_dalga.png"); plt.close(fig)
    return sonuc


# --- Sekil: guvenlik ---------------------------------------------------------
def guvenlik():
    yontem = [("Sabit", "sabit"), ("Yeşil dalga", "yesil_dalga"), ("Eski DQL", "dql"),
              ("DQL + güvenlik", "dql_kalkan"), ("KK-DQN", "dqlk_ana")]
    tohum = range(101, 111)
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.6))
    for ax, (sutun, baslik) in zip(axs, [("yellowless_switches", "Sarısız yeşil→kırmızı geçiş (koşu başına)"),
                                        ("emergency_stops", "Acil duruş (koşu başına)")]):
        v = [np.mean([deger("orta", y, t, sutun) for t in tohum]) for _, y in yontem]
        renk = [TURUNCU if y == "dql" else (MAVI if y == "dqlk_ana" else GRI) for _, y in yontem]
        ax.barh(range(len(v)), v, color=renk, height=0.6)
        for i, d in enumerate(v):
            ax.text(d + max(v) * 0.02, i, tr(d, 1 if 0 < d < 10 else 0), va="center", fontsize=8.5)
        ax.set_yticks(range(len(v)), [a for a, _ in yontem], fontsize=9)
        ax.invert_yaxis(); ax.set_title(baslik, fontsize=9.5, loc="left", color=YAZI)
        ax.set_xlim(0, max(v) * 1.25 if max(v) > 0 else 1)
        ax.grid(axis="y", visible=False)
    fig.tight_layout(w_pad=2)
    fig.savefig(CIKTI / "sekil_guvenlik.png"); plt.close(fig)


# --- Sekil: ablasyon (orta trafik, final test) -------------------------------
def ablasyon():
    satir = [("Tam yöntem (KK-DQN)", "dqlk_ana"), ("Komşu bilgisi yok", "dqlk_abl_komsusuz"),
             ("Kalkansız eğitim", "dqlk_abl_kalkansiz"), ("Sade durum\n(duran/hareketli ayrımı ve kırmızı yaşı yok)", "dqlk_abl_durum_sade"),
             ("Yalnız bekleme ödülü\n(basınç ve açlık cezası yok)", "dqlk_abl_odul_bekleme")]
    fig, ax = plt.subplots(figsize=(7.4, 2.9))
    v = [seri("orta", [y]) / 60 for _, y in satir]
    ort = [x.mean() for x in v]
    ax.barh(range(len(v)), ort, xerr=[x.std(ddof=1) for x in v], color=[MAVI] + [GRI] * 4, height=0.6,
            error_kw=dict(ecolor=YAZI2, lw=0.8, capsize=2))
    for i, d in enumerate(ort):
        ax.text(d + v[i].std(ddof=1) + 1.5, i, f"{tr(d, 1)} dk", va="center", fontsize=8.5)
    ax.set_yticks(range(len(v)), [s for s, _ in satir], fontsize=8.5)
    ax.invert_yaxis(); ax.set_xlabel("Koridor geçiş süresi, orta trafik (dk; 7 test tohumu)")
    ax.set_xlim(0, 105); ax.grid(axis="y", visible=False)
    fig.savefig(CIKTI / "sekil_ablasyon.png"); plt.close(fig)


if __name__ == "__main__":
    mimari(); durum(); yol_haritasi(); guvenlik(); ablasyon()
    for k, (f, p) in yesil_dalga().items():
        print("yesil dalgaya gore", k, f"{f:.1f}%", f"p={p:.4f}")
    print("yazildi:", sorted(x.name for x in CIKTI.glob("*.png")))
