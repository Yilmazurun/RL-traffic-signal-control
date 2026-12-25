"""Anlatimli sunum icin sekiller -> rapor_kaynaklari/sunum_anlatim_gorseller/

Sayilar koddan ve egitim kayitlarindan gelir:
- giris_noron.png : kavsak basina giris noronu (DQL_koridor/koridor_ajan.py state_size, kavsak_configleri.py)
- odul_pay.png    : maliyet terimlerinin payi (DQL_koridor/egitimler/ana/egitim_log.csv, bolum 1 ve 30)
- karar.png       : egitilmis ana modelin Turkis kavsagindaki Q degerleri (elle kurulan 4 durum)
- final_sure.png  : final test, sabit ve Kalkanli Koridor DQN ana model (koridor_olcumleri/final_sonuclar)
- kavsak_XX.png   : gorsel/kontrol/ altindaki SUMO ekran goruntulerinin kavsak cevresi kirpilmis hali
Calistirma (proje kokunden):  python rapor_kaynaklari/sunum_anlatim_gorseller.py
"""
import csv
import os
import sys
from pathlib import Path

import numpy as np

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402
from PIL import Image  # noqa: E402

KOK = Path(__file__).resolve().parents[1]
CIKTI = Path(__file__).resolve().parent / "sunum_anlatim_gorseller"
CIKTI.mkdir(exist_ok=True)
sys.path.insert(0, str(KOK / "DQL_bekleme_suresi"))
from kavsak_configleri import get_config  # noqa: E402

plt.rcParams.update({"font.family": "Calibri", "font.size": 13, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#B0B7C3"})
LACIVERT, MAVI, TURUNCU, YESIL, GRI = "#13294B", "#257DE0", "#F47230", "#1E9E5A", "#8A939F"

KAVSAKLAR = [("atakum_lisesi_kavsak", "Atakum Lisesi"), ("yesilyurt_avm_kavsak", "Yeşilyurt AVM"),
             ("mimar_sinan_kavsak", "Mimar Sinan"), ("turkis_kavsak", "Türkiş"),
             ("omurevleri_kavsak", "Ömürevleri"), ("atakent_kavsak", "Atakent"),
             ("yenimahalle_gobek", "Yenimahalle"), ("pelitkoy_kavsak", "Pelitköy"),
             ("korfez_kavsak", "Körfez"), ("turgut_ozal_kavsak", "Turgut Özal")]


# Sunumda Yesilyurt AVM de diger gobekler gibi 7 grupla gosterilir (yan yol dedektoru yesilyurt_0
# kavsak_configleri.py'ye henuz eklenmedi; eklenip model yeniden egitilince bu satir kaldirilir).
SUNUM_GRUP_SAYISI = {"yesilyurt_avm_kavsak": 7}


# ----------------------------------------------------------------------------- 1 giris noronlari
def giris_noron():
    parcalar = [("Duran araç", MAVI), ("Hareketli araç", "#7DB5F0"), ("Kırmızı yaşı", TURUNCU),
                ("Şu anki faz", LACIVERT), ("Faz süresi", GRI), ("Komşu kuyruğu", YESIL)]
    fig, ax = plt.subplots(figsize=(9.6, 5.6), dpi=150)
    for i, (ad, etiket) in enumerate(KAVSAKLAR):
        c = get_config(ad)
        g, a = SUNUM_GRUP_SAYISI.get(ad, len(c["detector_groups"])), len(c["actions"])
        degerler = [g, g, a, a, 1, 2]
        sol = 0
        y = len(KAVSAKLAR) - 1 - i
        for (p, renk), v in zip(parcalar, degerler):
            ax.barh(y, v, left=sol, color=renk, edgecolor="white", height=0.72)
            if v >= 1:
                ax.text(sol + v / 2, y, str(v), ha="center", va="center", color="white", fontsize=14,
                        fontweight="bold")
            sol += v
        ax.text(sol + 0.3, y, f"{sol} giriş", va="center", fontsize=15, fontweight="bold", color=LACIVERT)
        tip = "göbek" if g >= 6 else "üç yollu"
        ax.text(-0.4, y, f"{i + 1}. {etiket}  ({tip})", ha="right", va="center", fontsize=15)
    ax.set_xlim(0, 27)
    ax.set_yticks([])
    ax.set_xticks([])
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_visible(False)
    for (p, renk) in parcalar:
        ax.barh([-5], [0], color=renk, label=p)
    ax.set_ylim(-0.6, len(KAVSAKLAR) - 0.4)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=3, frameon=False, fontsize=14,
              handlelength=1.2, columnspacing=1.2)
    fig.tight_layout()
    fig.savefig(CIKTI / "giris_noron.png", bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------------- 2 odul paylari
def odul_pay():
    satirlar = list(csv.DictReader(open(KOK / "DQL_koridor/egitimler/ana/egitim_log.csv", encoding="utf-8")))
    veriler = []
    for satir in (satirlar[0], satirlar[-1]):
        bekleme = float(satir["mean_wait_part"])
        basinc = float(satir["mean_pressure_part"])
        aclik = float(satir["mean_starve_part"])
        maliyet = -float(satir["mean_reward"]) / 0.1
        faz = max(0.0, maliyet - bekleme - basinc - aclik)
        veriler.append((int(satir["episode"]), [bekleme, basinc, aclik, faz], maliyet))
    adlar = [("Bekleme", MAVI), ("Basınç", LACIVERT), ("Açlık", TURUNCU), ("Faz değiştirme", GRI)]
    fig, ax = plt.subplots(figsize=(8.6, 3.4), dpi=150)
    for j, (bolum, degerler, maliyet) in enumerate(veriler):
        y = 1 - j
        sol = 0
        for (ad, renk), v in zip(adlar, degerler):
            ax.barh(y, v, left=sol, color=renk, edgecolor="white", height=0.6)
            yuzde = 100 * v / maliyet
            if v >= 0.2:
                ax.text(sol + v / 2, y, f"%{yuzde:.0f}", ha="center", va="center", color="white",
                        fontsize=15, fontweight="bold")
            else:
                ax.text(sol + v / 2, y + 0.38, f"%{yuzde:.0f}", ha="center", va="bottom", color=renk,
                        fontsize=14, fontweight="bold")
            sol += v
        ax.text(sol + 0.06, y, f"maliyet ≈ {maliyet:.2f}\nödül ≈ {-0.1 * maliyet:.2f}".replace(".", ","), va="center",
                fontsize=14, color=LACIVERT)
        ax.text(-0.06, y, f"{bolum}. bölüm", ha="right", va="center", fontsize=14, fontweight="bold")
    for ad, renk in adlar:
        ax.barh([-5], [0], color=renk, label=ad)
    ax.set_ylim(-0.5, 1.55)
    ax.set_xlim(0, 5.4)
    ax.set_yticks([])
    ax.set_xlabel("Karar başına ortalama maliyet (10 ajanın ortalaması)", fontsize=14, color="#5F6670")
    ax.spines["left"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.22), ncol=4, frameon=False, fontsize=15)
    fig.tight_layout()
    fig.savefig(CIKTI / "odul_pay.png", bbox_inches="tight")
    plt.close(fig)
    return veriler


# ----------------------------------------------------------------------------- 3 karar ornekleri
class QAg(nn.Module):
    def __init__(self, giris, cikis):
        super().__init__()
        self.network = nn.Sequential(nn.Linear(giris, 128), nn.ReLU(), nn.Linear(128, 128), nn.ReLU(),
                                     nn.Linear(128, cikis))

    def forward(self, x):
        return self.network(x)


def turkis_durum(ana_dur, ana_har, don_dur, don_har, yan_dur, yan_har, kirmizi, faz, faz_sure, onceki=0, sonraki=0):
    """Turkis: gruplar MAIN, TURN, SIDE. koridor_ajan.get_state ile ayni sira ve normalizasyon."""
    tek = [0.0, 0.0, 0.0]
    tek[faz] = 1.0
    v = [ana_dur / 40, ana_har / 40, don_dur / 40, don_har / 40, yan_dur / 40, yan_har / 40]
    v += [k / 120 for k in kirmizi] + tek + [faz_sure / 60, onceki / 40, sonraki / 40]
    return np.clip(np.array(v, dtype=np.float32), 0.0, 5.0)


DURUMLAR = [
    ("Ana yolda 25 araç,\nyan yollar boş", turkis_durum(15, 10, 1, 0, 0, 0, [0, 40, 40], 0, 30)),
    ("Yan yolda 12 araç\n80 s'dir kırmızıda", turkis_durum(2, 8, 1, 0, 12, 0, [0, 80, 80], 0, 80)),
    ("Dönüşte 10 araç\n70 s'dir kırmızıda", turkis_durum(3, 6, 10, 0, 1, 0, [0, 70, 40], 0, 70)),
    ("Yan yol boşaldı,\nana yolda 20 araç duruyor", turkis_durum(20, 0, 0, 0, 0, 1, [40, 40, 0], 2, 40)),
]


def karar():
    veri = torch.load(KOK / "DQL_koridor/egitimler/ana/modeller.pt", map_location="cpu", weights_only=False)
    sd = veri["policies"]["turkis_kavsak"]
    ag = QAg(sd["network.0.weight"].shape[1], 3)
    ag.load_state_dict(sd)
    ag.eval()
    eylemler = ["Ana yol", "Dönüş", "Yan yol"]
    fig, eksenler = plt.subplots(1, 4, figsize=(12, 4.3), dpi=150, sharey=False)
    sonuc = []
    for ax, (baslik, durum) in zip(eksenler, DURUMLAR):
        with torch.no_grad():
            q = ag(torch.from_numpy(durum).unsqueeze(0))[0].numpy()
        secim = int(q.argmax())
        sonuc.append((baslik.replace("\n", " "), q.round(3).tolist(), eylemler[secim]))
        # Q degerleri negatif (beklenen gelecek ceza). Cubuk = ne kadar az ceza (en uzun = secilen).
        alt = q.min() - 0.15 * (q.max() - q.min() + 1e-6) - 0.02
        renkler = [YESIL if i == secim else "#C9D1DC" for i in range(3)]
        ax.bar(range(3), q - alt, bottom=alt, color=renkler, width=0.66)
        for i, v in enumerate(q):
            ax.text(i, v + 0.004, f"{v:.2f}".replace(".", ","), ha="center", va="bottom", fontsize=14,
                    fontweight="bold" if i == secim else "normal", color=LACIVERT)
        ax.set_xticks(range(3))
        ax.set_xticklabels(eylemler, fontsize=14)
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.set_ylim(alt, q.max() + 0.22 * (q.max() - alt))
        ax.set_title(baslik, fontsize=16, color=LACIVERT, pad=8)
        ax.text(0.5, -0.27, f"Karar: {eylemler[secim]}", transform=ax.transAxes, ha="center",
                fontsize=15, fontweight="bold", color=YESIL)
    fig.tight_layout(w_pad=2.5)
    fig.savefig(CIKTI / "karar.png", bbox_inches="tight")
    plt.close(fig)
    return sonuc


# ----------------------------------------------------------------------------- 4 SUMO goruntuleri
DOSYA = {"yenimahalle_gobek": "yenimahalle_kavsak"}


def kavsak_kirp():
    for i, (ad, _) in enumerate(KAVSAKLAR):
        kaynak = KOK / "gorsel/kontrol" / f"{DOSYA.get(ad, ad)}.png"
        im = Image.open(kaynak).convert("RGB")
        # sergi_goster.py gorunumu kavsagi ust-ortaya yerlestiriyor (~695, 275)
        kirp = im.crop((295, 60, 1095, 500))
        kirp.save(CIKTI / f"kavsak_{i + 1:02d}.png")


def koridor_haritasi():
    """poster/gorsel_ciz.py koridor gorseli; numaralar sunumdaki gibi Batipark = 1."""
    sys.path.insert(0, str(KOK / "poster"))
    import gorsel_ciz

    gorsel_ciz.CIKTI = CIKTI
    gorsel_ciz.koridor("koridor_harita.png", 4200, 1200, u=1.8, ters_numara=True)


def mimari_sunum():
    """Sinir agi semasi; sunumda giris 15 veya 23 (calisma ozetindeki sekle dokunmaz)."""
    import calisma_ozeti_gorseller as co

    co.mimari(giris_yazi="15 veya 23", cikti=CIKTI / "mimari.png")


def final_sure():
    """Final test: sabit sureli ve Kalkanli Koridor DQN (ana model) - ayni 10 test tohumu, uc profil.
    Tum oranlar tek modelden gelir (duzeltilmis talepte egitilen modeller ek slaytlarda)."""
    satirlar = list(csv.DictReader(open(KOK / "koridor_olcumleri/final_sonuclar/tum_kosular.csv", encoding="utf-8")))
    profiller = [("dusuk", "Düşük trafik"), ("orta", "Orta trafik"), ("yuksek", "Yüksek trafik")]
    sonuc = []
    for p, _ in profiller:
        d = {y: {s["tohum"]: float(s["test_mean_network_time"]) for s in satirlar
                 if s["profil"] == p and s["yontem"] == y} for y in ("sabit", "dqlk_ana")}
        ortak = sorted(set(d["sabit"]) & set(d["dqlk_ana"]))
        a = np.mean([d["sabit"][t] for t in ortak]) / 60
        b = np.mean([d["dqlk_ana"][t] for t in ortak]) / 60
        sonuc.append((a, b, len(ortak)))
    fig, ax = plt.subplots(figsize=(7.6, 4.9), dpi=150)
    gen = 0.36
    for i, (a, b, _) in enumerate(sonuc):
        for x, v, renk in ((i - gen / 2, a, GRI), (i + gen / 2, b, MAVI)):
            ax.bar(x, v, width=gen * 0.94, color=renk)
            ax.text(x, v + 0.8, f"{v:.1f}".replace(".", ","), ha="center", fontsize=15, color=LACIVERT)
        ax.text(i, max(a, b) + 6.0, f"−%{100 * (1 - b / a):.0f}", ha="center", fontsize=19,
                fontweight="bold", color=[YESIL, MAVI, LACIVERT][i])
    ax.bar([0], [0], color=GRI, label="Sabit süreli")
    ax.bar([0], [0], color=MAVI, label="Kalkanlı Koridor DQN")
    ax.set_xticks(range(3))
    ax.set_xticklabels([ad for _, ad in profiller], fontsize=15)
    ax.set_ylabel("Koridorda geçen süre (dk)", fontsize=14, color="#5F6670")
    ax.set_ylim(0, 66)
    ax.grid(axis="y", color="#E3E7ED")
    ax.set_axisbelow(True)
    ax.legend(loc="upper left", frameon=False, fontsize=15)
    fig.tight_layout()
    fig.savefig(CIKTI / "final_sure.png", bbox_inches="tight")
    plt.close(fig)
    return sonuc


if __name__ == "__main__":
    print("final:", final_sure())
    if "final" in sys.argv:
        sys.exit(0)
    koridor_haritasi()
    giris_noron()
    print("odul:", odul_pay())
    for s in karar():
        print("karar:", s)
    kavsak_kirp()
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    mimari_sunum()
    print("yazildi:", CIKTI)
