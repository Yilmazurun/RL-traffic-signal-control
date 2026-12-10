"""Turgut Ozal kavsagi icin gorsel ek dosyasi uretir (simulasyonu degistirmez).

SUMO agi gercek haritaya birebir oturmuyor (koridor ~1 km kaymis ve biraz bozulmus).
Bu yuzden yurdu kavsaga GORE yerlestiriyoruz:
  1. Gercek haritada (OSM) ana yolun orta cizgisini cikar, kavsagin bu cizgi uzerindeki yerini bul.
  2. Yurt binasinin her kosesi icin (yol boyunca uzaklik s, yola dik uzaklik d) hesapla.
  3. Ayni (s, d) degerlerini SUMO'daki ana yol orta cizgisi ve SUMO kavsak merkezi ile geri ciz.

Cikti: gorsel/turgut_ozal.add.xml (bina poligonu + isim etiketli POI) ve gorsel/simgeler/yurt.png
Girdi : gorsel/osm/turgut_250.json (OSM Overpass indirmesi, (c) OpenStreetMap katkicilari, ODbL)
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.append("D:/Sumo/tools")
import sumolib  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import utm  # noqa: E402

ROOT = HERE.parent
NET = ROOT / "yeni_normal_sure.net.xml"
YURT_OSM_ID = 330367431
YURT_ADI = "Turgut Özal Öğrenci Yurdu"
SUMO_KAVSAK = "turgut_ozal_kavsak"


def yogunlastir(cizgi, adim=2.0):
    out = []
    for a, b in zip(cizgi, cizgi[1:]):
        n = max(1, int(math.dist(a, b) / adim))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    out.append(cizgi[-1])
    return np.array(out)


def orta_cizgi(yon1, yon2):
    """Iki yonlu yolun iki seridinden orta cizgi: yon1 uzerindeki her noktayi yon2'ye en yakinla ortala."""
    a, b = yogunlastir(yon1), yogunlastir(yon2)
    mid = [(p + b[np.argmin(((b - p) ** 2).sum(1))]) / 2 for p in a]
    return np.array(mid)


def yol_koordinati(cizgi, p):
    """p noktasinin cizgi uzerindeki (s, d): s = baslangictan yay uzunlugu, d = isaretli dik uzaklik (sol +)."""
    best = None
    s_acc = 0.0
    for a, b in zip(cizgi, cizgi[1:]):
        ab = b - a
        L = float(np.hypot(*ab))
        if L == 0:
            continue
        t = float(np.clip(np.dot(p - a, ab) / L**2, 0, 1))
        q = a + t * ab
        dist = float(np.hypot(*(p - q)))
        if best is None or dist < best[0]:
            cross = ab[0] * (p - a)[1] - ab[1] * (p - a)[0]
            best = (dist, s_acc + t * L, math.copysign(dist, cross))
        s_acc += L
    return best[1], best[2]


def noktaya_cevir(cizgi, s, d):
    s_acc = 0.0
    son = None
    for a, b in zip(cizgi, cizgi[1:]):
        ab = b - a
        L = float(np.hypot(*ab))
        if L == 0:
            continue
        son = (a, ab, L, s_acc)
        if s_acc + L >= s:
            break
        s_acc += L
    a, ab, L, s_acc = son
    u = ab / L
    n = np.array([-u[1], u[0]])
    return a + (s - s_acc) * u + d * n


def main():
    # ---------------- gercek harita (OSM)
    osm = json.load(open(HERE / "osm" / "turgut_250.json", encoding="utf-8"))
    yollar = {e["id"]: e for e in osm["elements"]}
    xy = lambda e: [utm.lonlat_to_xy(p["lon"], p["lat"]) for p in e["geometry"]]  # noqa: E731
    # gercek kavsak: ana yoldan ayrilan baglanti yollari (trunk_link) kumesinin merkezi
    linkler = [p for e in osm["elements"] if e["tags"].get("highway") == "trunk_link" for p in xy(e)]
    osm_kavsak = np.mean(linkler, axis=0)
    # Ataturk Bulvari: iki ayri yon; gidis yonune (x artiyor/azaliyor) gore ayir, kavsaga 600 m icini al
    yon_a, yon_b = [], []
    for e in osm["elements"]:
        if e["tags"].get("highway") != "trunk":
            continue
        g = xy(e)
        yakin = [p for p in g if math.dist(p, osm_kavsak) < 600]
        (yon_a if g[-1][0] > g[0][0] else yon_b).extend(yakin)
    yon_a.sort(key=lambda p: p[0]); yon_b.sort(key=lambda p: p[0])
    osm_orta = orta_cizgi(yon_a, yon_b)
    s0_osm, d0_osm = yol_koordinati(osm_orta, osm_kavsak)
    yurt = np.array(xy(yollar[YURT_OSM_ID]))
    yurt_sd = [yol_koordinati(osm_orta, p) for p in yurt]

    # ---------------- SUMO
    net = sumolib.net.readNet(str(NET), withPrograms=True)
    ns = {c[0].getEdge().getToNode().getID() for c in net.getTLS(SUMO_KAVSAK).getConnections()}
    merkez = np.mean([net.getNode(n).getCoord() for n in ns], axis=0)
    trunk_kenar = [e for e in net.getEdges() if e.getType() == "highway.trunk"
                   and min(math.dist(p, merkez) for p in e.getShape()) < 800]
    # SUMO'da da kenarlari iki yone ayir (yon vektorunun x isaretine gore)
    yon_a, yon_b = [], []
    for e in trunk_kenar:
        s = e.getShape()
        s = yogunlastir(s, 10.0)
        (yon_a if s[-1][0] > s[0][0] else yon_b).extend([tuple(p) for p in s if math.dist(p, merkez) < 600])
    yon_a.sort(key=lambda p: p[0]); yon_b.sort(key=lambda p: p[0])
    sumo_orta = orta_cizgi(yon_a, yon_b)
    s0_sumo, _ = yol_koordinati(sumo_orta, merkez)

    yeni = [noktaya_cevir(sumo_orta, s0_sumo + (s - s0_osm), d) for s, d in yurt_sd]
    yeni = np.array(yeni)
    cx, cy = yeni.mean(0)
    print(f"OSM kavsak->yurt: s={np.mean([s for s, _ in yurt_sd]) - s0_osm:.0f} m, "
          f"d={np.mean([d for _, d in yurt_sd]):.0f} m (sol +)")
    print(f"SUMO yurt merkezi: {cx:.1f}, {cy:.1f}  (kavsak merkezi {merkez[0]:.1f}, {merkez[1]:.1f})")

    shape = " ".join(f"{x:.2f},{y:.2f}" for x, y in yeni)
    # imgFile ek dosyaya gore goreli; etiket metni gui_ayarlari.xml'deki poiTextParam="etiket" ile gosterilir
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!-- Gorsel ek: Turgut Ozal kavsagi. Uretici: gorsel/turgut_ozal_olustur.py
     Bina sekli (c) OpenStreetMap katkicilari (ODbL), SUMO agina kavsaga gore tasindi. -->
<additional>
    <poly id="bina_turgut_yurdu" type="Yurt" color="230,150,60" fill="1" layer="-1" shape="{shape}"/>
    <poi id="yurt_turgut_ozal" name="{YURT_ADI}" type="Yurt" color="255,255,255" layer="5"
         x="{cx:.2f}" y="{cy:.2f}" imgFile="simgeler/yurt.png" width="28" height="28">
        <param key="etiket" value="{YURT_ADI}"/>
    </poi>
    <poi id="tabela_turgut_ozal" name="Turgut Özal Kavşağı" type="Kavşak" color="20,90,200" layer="6"
         x="{merkez[0]:.2f}" y="{merkez[1] + 30:.2f}">
        <param key="etiket" value="TURGUT ÖZAL KAVŞAĞI"/>
    </poi>
</additional>
"""
    (HERE / "turgut_ozal.add.xml").write_text(xml, encoding="utf-8")
    json.dump({"kavsak": merkez.tolist(), "yurt": [cx, cy]}, open(HERE / "turgut_konum.json", "w"))
    print("yazildi:", HERE / "turgut_ozal.add.xml")


if __name__ == "__main__":
    main()
