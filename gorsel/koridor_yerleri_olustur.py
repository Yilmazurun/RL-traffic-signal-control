"""Koridordaki 9 kavsak (Turgut Ozal haric, o turgut_ozal.add.xml'de) icin bilinen yerleri SUMO'ya ekler.

Yontem (simulasyonu degistirmez, sadece gorsel ek dosya uretir):
  * Gercek Ataturk Bulvari'ni (OSM) ve SUMO ana yolunu ayni eksende orta cizgiye indir.
  * Her SUMO kavsagini, bulvari ic taraftan kesen gercek buyuk caddeyle eslestir (sira ve mesafe oranlari
    birebir tutuyor, bkz. GERCEK_KAVSAK). Bu 10 cift, gercek yol mesafesini SUMO yol mesafesine parcali
    dogrusal olarak cevirir (SUMO yolu gercegin ~%90'i uzunlugunda).
  * Her yerin (yol boyu s, yola dik d) koordinati bu esleme ile SUMO'ya tasinir; d (yola uzaklik) aynen kalir.

Girdi : gorsel/osm/*.json  ((c) OpenStreetMap katkicilari, ODbL)
Cikti : gorsel/koridor_yerleri.add.xml
"""
import json
import sys
from pathlib import Path

import numpy as np
from xml.sax.saxutils import escape

sys.path.append("D:/Sumo/tools")
import sumolib  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import utm  # noqa: E402
from yol_cizgisi import noktaya_cevir, orta_cizgi, yol_koordinati  # noqa: E402

NET = HERE.parent / "yeni_normal_sure.net.xml"
EKSEN = (-0.66, 0.75)  # Batipark (guneydogu) -> Turgut Ozal (kuzeybati)
YOL_YARI_GENISLIK = 14.0  # bina/simge bu mesafeden yola yaklasmasin

# SUMO kavsagi -> gercek bulvar uzerindeki eslenik caddenin s'i (gercek_kesisimler.py ciktisindan)
GERCEK_KAVSAK = {
    "atakum_lisesi_kavsak": (1198, "Atakum Lisesi Kavşağı"),      # Ismet Inonu Bulvari
    "yesilyurt_avm_kavsak": (2120, "Yeşilyurt AVM Kavşağı"),
    "mimar_sinan_kavsak": (2657, "Mimar Sinan Kavşağı"),          # Mustafa Kemal Bulvari
    "turkis_kavsak": (3650, "Türkiş Kavşağı"),                    # Alparslan Bulvari
    "omurevleri_kavsak": (4770, "Ömürevleri Kavşağı"),            # Recep Tayyip Erdogan Bulvari
    "atakent_kavsak": (5914, "Atakent Kavşağı"),
    "yenimahalle_kavsak": (6997, "Yenimahalle Göbeği"),           # Vatan Bulvari (gercek gobek)
    "pelitkoy_kavsak": (8007, "Pelitköy Kavşağı"),                # Toplu Konut Bulvari
    "korfez_kavsak": (8934, "Körfez Kavşağı"),                    # Aziz Isik / Belediye Bulvari
    "turgut_ozal_kavsak": (10610, None),                          # sadece esleme icin; tabelasi ayri dosyada
}

# (OSM nesnesi, gosterilecek ad, simge/tur)
YERLER = [
    ("w554666820", "Atakum Mesleki ve Teknik Anadolu Lisesi", "okul"),
    ("w181480846", "Yeşilyurt AVM", "avm"),
    ("w1124237754", "Atakum Kentpark", "park"),
    ("w181490020", "Mimar Sinan İlkokulu", "okul"),
    ("w777344108", "CityMall AVM", "avm"),
    ("w1230251199", "Medical Park Hastanesi", "hastane"),
    ("w500996863", "Ömürevleri Parkı", "park"),
    ("w943251209", "Denizkızı Parkı", "park"),
    ("w427372066", "Atakent Merkez Cami", "cami"),
    ("w919744731", "Özel Samsun Takev Anadolu Lisesi", "okul"),
    ("n6651603285", "B&C Hotel", "otel"),
    ("w494882532", "Kurupelit Cami", "cami"),
]
# Virajda SUMO orta cizgisi kaydigi icin elle ek disari itme (m), ekran goruntusuyle kontrol edildi
EK_ITME = {"w494882532": 35.0}
# OMU kampusu yoldan ~2 km iceride: Omu Caddesi agzina yon tabelasi (gercek s, d)
TABELALAR = [((9600, 60), "→ OMÜ Kurupelit Kampüsü", "universite")]

RENK = {"avm": "190,140,210", "okul": "245,215,120", "cami": "170,215,200", "park": "150,210,130",
        "otel": "150,180,230", "hastane": "240,170,170", "universite": "220,160,160"}


def xy_listesi(e):
    if "geometry" in e:
        return [utm.lonlat_to_xy(p["lon"], p["lat"]) for p in e["geometry"]]
    return [utm.lonlat_to_xy(e["lon"], e["lat"])]


def main():
    yukle = lambda ad: json.load(open(HERE / "osm" / ad, encoding="utf-8"))  # noqa: E731
    osm_orta = orta_cizgi([xy_listesi(e) for e in yukle("d010.json")["elements"]], EKSEN)

    net = sumolib.net.readNet(str(NET), withPrograms=True)
    sumo_orta = orta_cizgi([e.getShape() for e in net.getEdges() if e.getType() == "highway.trunk"], EKSEN)
    kavsak_xy, cift = {}, []
    for tls, (s_gercek, _) in GERCEK_KAVSAK.items():
        ns = {c[0].getEdge().getToNode().getID() for c in net.getTLS(tls).getConnections()}
        kavsak_xy[tls] = np.mean([net.getNode(n).getCoord() for n in ns], axis=0)
        cift.append((s_gercek, yol_koordinati(sumo_orta, kavsak_xy[tls])[0]))
    cift.sort()
    G, S = np.array(cift).T
    oran = np.diff(S) / np.diff(G)
    print("SUMO/gercek mesafe orani (kavsak araliklari):", np.round(oran, 2))

    def sumo_s(s):
        if s < G[0]:
            return S[0] + (s - G[0]) * oran[0]
        if s > G[-1]:
            return S[-1] + (s - G[-1]) * oran[-1]
        return float(np.interp(s, G, S))

    def tasi(p):
        s, d = yol_koordinati(osm_orta, p)
        return s, d

    def ciz(sd_listesi, kaydir=0.0):
        return np.array([noktaya_cevir(sumo_orta, sumo_s(s), d + kaydir) for s, d in sd_listesi])

    elemanlar = {("w" if e["type"] == "way" else "n") + str(e["id"]): e for e in yukle("onemli_yerler.json")["elements"]}
    satirlar = []
    rapor = []
    for oid, ad_ham, tur in YERLER:
        ad = escape(ad_ham, {'"': "&quot;"})
        pts = xy_listesi(elemanlar[oid])
        sd = [tasi(p) for p in pts]
        ds = np.array([d for _, d in sd])
        taraf = 1 if ds.mean() > 0 else -1
        # yola fazla yaklasan / yolun ustune binen binayi yoldan disari it
        en_yakin = (ds * taraf).min()
        kaydir = taraf * (max(0.0, YOL_YARI_GENISLIK - en_yakin) + EK_ITME.get(oid, 0.0))
        sekil = ciz(sd, kaydir)
        merkez = sekil.mean(0)
        sid = oid
        if len(pts) > 2:
            shape = " ".join(f"{x:.2f},{y:.2f}" for x, y in sekil)
            satirlar.append(f'    <poly id="bina_{sid}" type="{tur}" color="{RENK[tur]}" fill="1" layer="-1" shape="{shape}"/>')
        satirlar.append(
            f'    <poi id="yer_{sid}" name="{ad}" type="{tur}" color="255,255,255" layer="5" '
            f'x="{merkez[0]:.2f}" y="{merkez[1]:.2f}" imgFile="simgeler/{tur}.png" width="26" height="26">\n'
            f'        <param key="etiket" value="{ad}"/>\n    </poi>')
        rapor.append((ad_ham, round(float(np.mean([s for s, _ in sd]))), round(float(ds.mean())), round(kaydir, 1)))
    for (s, d), ad_ham, tur in TABELALAR:
        ad = escape(ad_ham)
        x, y = noktaya_cevir(sumo_orta, sumo_s(s), d)
        satirlar.append(
            f'    <poi id="tabela_omu" name="{ad}" type="{tur}" color="255,255,255" layer="5" '
            f'x="{x:.2f}" y="{y:.2f}" imgFile="simgeler/{tur}.png" width="26" height="26">\n'
            f'        <param key="etiket" value="{ad}"/>\n    </poi>')
    for tls, (_, ad) in GERCEK_KAVSAK.items():
        if ad is None:
            continue
        x, y = kavsak_xy[tls]
        satirlar.append(
            f'    <poi id="tabela_{tls}" name="{ad}" type="Kavşak" color="20,90,200" layer="6" '
            f'x="{x:.2f}" y="{y + 30:.2f}">\n        <param key="etiket" value="{ad.upper()}"/>\n    </poi>')

    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           "<!-- Gorsel ek: koridordaki bilinen yerler. Uretici: gorsel/koridor_yerleri_olustur.py\n"
           "     Bina sekilleri (c) OpenStreetMap katkicilari (ODbL), SUMO agina kavsaklara gore tasindi. -->\n"
           "<additional>\n" + "\n".join(satirlar) + "\n</additional>\n")
    (HERE / "koridor_yerleri.add.xml").write_text(xml, encoding="utf-8")
    json.dump({k: v.tolist() for k, v in kavsak_xy.items()}, open(HERE / "sumo_kavsaklar.json", "w"), indent=1)
    for r in rapor:
        print("  %-42s gercek s=%5d  yola uzaklik=%4d m  disari itme=%s m" % r)
    print("yazildi:", HERE / "koridor_yerleri.add.xml")


if __name__ == "__main__":
    main()
