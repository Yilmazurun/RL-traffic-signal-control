"""Final rapor sekilleri (PNG) -> rapor_kaynaklari/final_gorseller/

Veri: analiz/sonuclar/final_ozet_ve_farklar.csv (final test) ve
DQL_koridor/egitimler/ana/egitim_log.csv (ogrenme egrisi). On olcum sayilari
genel_rapor_icerik.md Bolum 10.1'den alinmistir.

  python rapor_kaynaklari/final_gorseller_olustur.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, RegularPolygon
import pandas as pd

KOK = Path(__file__).resolve().parent.parent
CIKTI = Path(__file__).resolve().parent / "final_gorseller"
CIKTI.mkdir(exist_ok=True)

MAVI, KOYU_MAVI, GRI, ACIK_GRI, TURUNCU = "#257de0", "#0f4a96", "#8c8c8c", "#c8c8c8", "#f47230"
YAZI, YAZI2 = "#191919", "#666666"
plt.rcParams.update({
    "font.family": "Times New Roman", "font.size": 10, "axes.edgecolor": ACIK_GRI,
    "axes.labelcolor": YAZI2, "xtick.color": YAZI2, "ytick.color": YAZI2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.color": "#ececec", "grid.linewidth": 0.8, "axes.axisbelow": True,
    "legend.frameon": False, "savefig.dpi": 200, "savefig.bbox": "tight",
})

PROFIL = ["dusuk", "orta", "yuksek"]
PROFIL_AD = ["Düşük", "Orta", "Yüksek"]


def tr(x, n=0):
    return f"{x:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "\u2212")


veri = pd.read_csv(KOK / "analiz/sonuclar/final_ozet_ve_farklar.csv")
ozet = veri[veri.karsilastirma.isna()].set_index(["profil", "yontem"])
fark = veri[veri.karsilastirma == "test_mean_network_time - sabit"].set_index(["profil", "yontem"])


def deger(p, y, sutun="test_mean_network_time_ort"):
    return float(ozet.loc[(p, y), sutun])


def duz_ort(p, sutun="test_mean_network_time_ort"):
    return sum(deger(p, f"dqlk_duz_t{i}", sutun) for i in (1, 2, 3)) / 3


# --- Sekil: koridor semasi ---------------------------------------------------
def koridor():
    kav = [("Atakum Lisesi", "g"), ("Yeşilyurt AVM", "g"), ("Mimar Sinan", "u"), ("Türkiş", "u"),
           ("Ömürevleri", "u"), ("Atakent", "u"), ("Yenimahalle", "g"), ("Pelitköy", "g"),
           ("Körfez", "u"), ("Turgut Özal", "g")]
    fig, ax = plt.subplots(figsize=(7.2, 1.9))
    ax.axis("off"); ax.grid(False)
    ax.annotate("", xy=(11.3, 0), xytext=(-0.3, 0),
                arrowprops=dict(arrowstyle="-|>", color=GRI, lw=2.2))
    ax.text(-0.35, 0, "Batıpark", ha="right", va="center", fontsize=10, color=YAZI, weight="bold")
    ax.text(11.4, 0, "Engiz", ha="left", va="center", fontsize=10, color=YAZI, weight="bold")
    for i, (ad, tip) in enumerate(kav):
        x = i + 1
        renk = TURUNCU if ad == "Turgut Özal" else MAVI
        if tip == "g":
            ax.add_patch(Circle((x, 0), 0.2, fc="white", ec=renk, lw=2, zorder=3))
        else:
            ax.add_patch(RegularPolygon((x, 0), 3, radius=0.24, fc="white", ec=renk, lw=2, zorder=3))
        yukari = i % 2 == 0
        ax.text(x, 0.42 if yukari else -0.42, f"{i + 1}. {ad}", ha="center",
                va="bottom" if yukari else "top", fontsize=8.5, color=YAZI)
    ax.add_patch(Circle((1.2, -1.15), 0.12, fc="white", ec=MAVI, lw=1.6))
    ax.text(1.45, -1.15, "Göbek (dönel) kavşak", va="center", fontsize=8, color=YAZI2)
    ax.add_patch(RegularPolygon((4.6, -1.15), 3, radius=0.15, fc="white", ec=MAVI, lw=1.6))
    ax.text(4.85, -1.15, "Üç yollu kavşak", va="center", fontsize=8, color=YAZI2)
    ax.add_patch(Circle((7.4, -1.15), 0.12, fc="white", ec=TURUNCU, lw=1.6))
    ax.text(7.65, -1.15, "DQL'de kilitlenme görülen kavşak", va="center", fontsize=8, color=YAZI2)
    ax.set_xlim(-1.3, 12.2); ax.set_ylim(-1.4, 0.9)
    fig.savefig(CIKTI / "sekil_koridor.png"); plt.close(fig)


# --- Sekil: ana dongu --------------------------------------------------------
def dongu():
    fig, ax = plt.subplots(figsize=(7.2, 2.1))
    ax.axis("off"); ax.grid(False)
    kutular = [("Trafik (SUMO)\n+ TraCI", GRI), ("Yapay zekâ ajanı\n(Double DQN)", MAVI),
               ("Kalkan\n(güvenlik kuralı)", KOYU_MAVI), ("Trafik ışığı\n(5 s sarı)", GRI)]
    oklar = ["durum", "önerilen\neylem", "uygulanan\neylem"]
    w, h, bos = 1.75, 0.9, 1.0
    for i, (ad, renk) in enumerate(kutular):
        x = i * (w + bos)
        ax.add_patch(FancyBboxPatch((x, 0), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=renk, ec="white", lw=2))
        ax.text(x + w / 2, h / 2, ad, ha="center", va="center", color="white", fontsize=9.5, weight="bold")
        if i < 3:
            ax.annotate("", xy=(x + w + bos - 0.04, h / 2), xytext=(x + w + 0.04, h / 2),
                        arrowprops=dict(arrowstyle="-|>", color=YAZI2, lw=1.5))
            ax.text(x + w + bos / 2, h / 2 + 0.12, oklar[i], ha="center", va="bottom", fontsize=8, color=YAZI2)
    son = 3 * (w + bos) + w / 2
    ax.annotate("", xy=(w / 2, -0.02), xytext=(son, -0.02),
                arrowprops=dict(arrowstyle="-|>", color=YAZI2, lw=1.5,
                                connectionstyle="bar,angle=180,fraction=-0.08"))
    ax.text((w / 2 + son) / 2, -0.62, "ödül: bekleme + basınç + açlık + faz değiştirme  ·  "
            "deneyim belleğine uygulanan eylem yazılır", ha="center", fontsize=8, color=YAZI2)
    ax.set_xlim(-0.1, 4 * w + 3 * bos + 0.1); ax.set_ylim(-0.8, 1.1)
    fig.savefig(CIKTI / "sekil_dongu.png"); plt.close(fig)


# --- Sekil: ogrenme egrisi ---------------------------------------------------
def ogrenme():
    log = pd.read_csv(KOK / "DQL_koridor/egitimler/ana/egitim_log.csv")
    log = log[log.episode <= 30]
    alanlar = [("mean_travel_time", "Ortalama seyahat süresi (s)"), ("mean_reward", "Ortalama ödül"),
               ("overrides", "Kalkan müdahalesi (bölüm başına)"), ("epsilon", "Epsilon (keşif oranı)")]
    fig, eksen = plt.subplots(2, 2, figsize=(7.0, 4.4))
    for ax, (s, baslik) in zip(eksen.flat, alanlar):
        ax.plot(log.episode, log[s], color=MAVI, lw=2)
        ax.set_title(baslik, fontsize=10, color=YAZI, loc="left")
        ax.set_xlim(1, 30)
        ax.set_xlabel("Bölüm", fontsize=9)
    fig.tight_layout()
    fig.savefig(CIKTI / "sekil_ogrenme.png"); plt.close(fig)


# --- Sekil: on olcum ---------------------------------------------------------
def on_olcum():
    ad = ["Sabit süreli", "Yeşil dalga", "DQL", "DQL + güvenlik katmanı", "Kalkanlı Koridor DQN"]
    ort = [1254, 1099, 1040, 677, 665]
    sd = [99, 43, 272, 15, 10]
    renk = [GRI, GRI, TURUNCU, GRI, MAVI]
    fig, ax = plt.subplots(figsize=(6.6, 2.6))
    y = range(len(ad))[::-1]
    ax.barh(list(y), [o / 60 for o in ort], color=renk, height=0.6,
            xerr=[s / 60 for s in sd], error_kw=dict(ecolor=YAZI2, lw=1, capsize=3))
    ax.set_yticks(list(y)); ax.set_yticklabels(ad)
    for yi, o, s in zip(y, ort, sd):
        ax.text((o + s) / 60 + 0.3, yi, f"{tr(o / 60, 1)} dk", va="center", fontsize=9, color=YAZI)
    ax.set_xlabel("Koridorda geçen süre (dk), hata çubuğu = tohumlar arası sd")
    ax.grid(axis="y", visible=False)
    fig.savefig(CIKTI / "sekil_on_olcum.png"); plt.close(fig)


# --- Sekil: final koridor suresi ----------------------------------------------
def final_sure():
    seriler = [("Sabit süreli", lambda p: deger(p, "sabit"), GRI),
               ("DQL + güvenlik katmanı", lambda p: deger(p, "dql_kalkan"), ACIK_GRI),
               ("Kalkanlı Koridor DQN (t1)", lambda p: deger(p, "dqlk_ana"), MAVI),
               ("Düzeltilmiş talepte eğitim (3 eğitim ort.)", duz_ort, KOYU_MAVI)]
    fig, ax = plt.subplots(figsize=(7.0, 3.2))
    gen = 0.2
    for j, (ad, f, renk) in enumerate(seriler):
        xs = [i + (j - 1.5) * gen for i in range(3)]
        ys = [f(p) / 60 for p in PROFIL]
        ax.bar(xs, ys, width=gen * 0.92, color=renk, label=ad)
        for x, v in zip(xs, ys):
            ax.text(x, v + 0.6, tr(v, 1), ha="center", fontsize=7.5, color=YAZI)
    ax.set_xticks(range(3)); ax.set_xticklabels([f"{a} trafik" for a in PROFIL_AD])
    ax.set_ylabel("Koridorda geçen süre (dk)")
    ax.grid(axis="x", visible=False)
    ax.legend(ncol=2, fontsize=8.5, loc="upper left")
    ax.set_ylim(0, 75)
    fig.savefig(CIKTI / "sekil_final_sure.png"); plt.close(fig)


# --- Sekil: sabite gore fark ve %95 GA ------------------------------------------
def fark_ga():
    seriler = [("Kalkanlı Koridor DQN (t1)", "dqlk_ana", MAVI, "o"),
               ("Kalkanlı Koridor DQN, 3 eğitim ort.", "Kalkanli Koridor DQN, 3 egitimin ortalamasi", "#84b9f3", "s"),
               ("Düzeltilmiş talepte eğitim, 3 eğitim ort.", "Duzeltilmis talepte egitim, 3 egitimin ortalamasi", KOYU_MAVI, "D")]
    fig, ax = plt.subplots(figsize=(7.0, 3.0))
    for j, (ad, y, renk, m) in enumerate(seriler):
        for i, p in enumerate(PROFIL):
            r = fark.loc[(p, y)]
            yy = 2 - i + (1 - j) * 0.22
            ax.plot([r.lo, r.hi], [yy, yy], color=renk, lw=2)
            ax.plot(r["mean"], yy, m, color=renk, ms=7, mec="white", mew=1.2,
                    label=ad if i == 0 else None)
            yildiz = " *" if r.p_holm < 0.05 else ""
            ax.text(r.hi + 25, yy, f"{tr(r['mean'], 0)}{yildiz}", va="center", fontsize=8, color=YAZI)
    ax.axvline(0, color=YAZI2, lw=1)
    ax.set_yticks([2, 1, 0]); ax.set_yticklabels([f"{a}" for a in PROFIL_AD])
    ax.set_xlabel("Sabit süreliye göre fark (s), çizgi = %95 GA; * = Holm p < 0,05  (negatif = daha hızlı)")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(-1250, 900)
    ax.legend(fontsize=8, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3)
    fig.savefig(CIKTI / "sekil_fark_ga.png"); plt.close(fig)


# --- Sekil: yan yol beklemesi ve mudahale orani --------------------------------
def yan_yol_mudahale():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 2.9))
    seriler = [("Sabit süreli", lambda p: deger(p, "sabit", "mean_waiting_side_ort"), GRI),
               ("Kalkanlı Koridor DQN (t1)", lambda p: deger(p, "dqlk_ana", "mean_waiting_side_ort"), MAVI),
               ("Düzeltilmiş eğitim (3 ort.)", lambda p: duz_ort(p, "mean_waiting_side_ort"), KOYU_MAVI)]
    gen = 0.26
    for j, (ad, f, renk) in enumerate(seriler):
        xs = [i + (j - 1) * gen for i in range(3)]
        a1.bar(xs, [f(p) for p in PROFIL], width=gen * 0.92, color=renk, label=ad)
    a1.set_xticks(range(3)); a1.set_xticklabels(PROFIL_AD)
    a1.set_title("(a) Yan yol ortalama bekleme (s)", fontsize=10, loc="left", color=YAZI)
    a1.legend(fontsize=7.5, loc="upper left"); a1.grid(axis="x", visible=False)
    a1.set_ylim(0, 500)

    seriler = [("Yalnız kural", "kural", ACIK_GRI), ("Max-Pressure + kalkan", "max_pressure_kalkan", GRI),
               ("DQL + güvenlik katmanı", "dql_kalkan", "#5f5f5f"), ("Kalkanlı Koridor DQN (t1)", "dqlk_ana", MAVI)]
    gen = 0.2
    for j, (ad, y, renk) in enumerate(seriler):
        xs = [i + (j - 1.5) * gen for i in range(3)]
        a2.bar(xs, [100 * deger(p, y, "override_rate_ort") for p in PROFIL], width=gen * 0.92, color=renk, label=ad)
    a2.set_xticks(range(3)); a2.set_xticklabels(PROFIL_AD)
    a2.set_title("(b) Kalkan müdahale oranı (%)", fontsize=10, loc="left", color=YAZI)
    a2.legend(fontsize=7.5, loc="upper left"); a2.grid(axis="x", visible=False)
    a2.set_ylim(0, 24)
    fig.tight_layout()
    fig.savefig(CIKTI / "sekil_yan_yol_mudahale.png"); plt.close(fig)


if __name__ == "__main__":
    for f in (koridor, dongu, ogrenme, on_olcum, final_sure, fark_ga, yan_yol_mudahale):
        f()
    print("yazildi:", sorted(p.name for p in CIKTI.glob("*.png")))
