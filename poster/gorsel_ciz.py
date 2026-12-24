# -*- coding: utf-8 -*-
"""Poster icin tepe bakis gorselleri (SUMO agindan, PIL ile):
  gobek.png      Yenimahalle Gobegi (isikli dorder kollu donel kavsak), araclar ve isik durumlari
  uc_yol.png     Turkis Kavsagi (3 kollu), araclar ve isik durumlari
  koridor.png    Turgut Ozal -> Batipark koridoru, 10 isikli kavsak
Arac/isik durumu poster/anlik_goruntu.py ile alinan anlik.json'dan gelir.
Calistirma: py -3.12 poster/gorsel_ciz.py
"""
import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.append("D:/Sumo/tools")
import sumolib  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "poster" / "gorseller" / "yeni"
NET = sumolib.net.readNet(str(KOK / "yeni_normal_sure.net.xml"), withInternal=True)
ANLIK = json.load(open(CIKTI / "anlik.json", encoding="utf8"))
SS = 2  # super ornekleme
U = 1.0  # yazi/simge buyutme (gorsele gore ayarlanir)

ARKA = (236, 239, 231)
YESILLIK = (205, 224, 190)
KALDIRIM = (170, 172, 168)
ASFALT = (72, 75, 80)
CIZGI = (245, 245, 245)
LACI = (35, 92, 141)
ISIK = {"r": (226, 35, 26), "y": (250, 190, 0), "g": (40, 190, 70), "o": (120, 120, 120)}
ARAC_RENK = [(250, 250, 250), (200, 203, 208), (150, 155, 162), (40, 44, 52), (35, 92, 141),
             (180, 40, 40), (230, 230, 225), (90, 95, 100), (60, 110, 170), (240, 240, 240)]


def font(pt, b=False):
    return ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if b else "arial.ttf"), int(pt * SS * U))


# ------------------------------------------------------------------ yer ekleri (OSM binalari, etiketler)
def ekler():
    polys, pois = [], []
    for f in (KOK / "gorsel" / "koridor_yerleri.add.xml", KOK / "gorsel" / "turgut_ozal.add.xml"):
        for e in ET.parse(f).getroot():
            if e.tag == "poly":
                pts = [tuple(map(float, p.split(","))) for p in e.get("shape").split()]
                polys.append((pts, tuple(map(int, e.get("color").split(",")))))
            elif e.tag == "poi":
                et = [p.get("value") for p in e.findall("param") if p.get("key") == "etiket"]
                pois.append((float(e.get("x")), float(e.get("y")), et[0] if et else e.get("name"), e.get("type")))
    return polys, pois


POLYS, POIS = ekler()


# ------------------------------------------------------------------ geometri
class Gorus:
    """Dunya (m) -> resim (px). cx,cy merkez; w_m genislik; aci: saat yonu tersine derece dondurme."""

    def __init__(self, cx, cy, w_m, px_w, px_h, aci=0.0):
        self.cx, self.cy, self.s = cx, cy, px_w * SS / w_m
        self.W, self.H = px_w * SS, px_h * SS
        self.c, self.si = math.cos(math.radians(aci)), math.sin(math.radians(aci))
        self.aci = aci

    def p(self, x, y):
        dx, dy = x - self.cx, y - self.cy
        rx = dx * self.c - dy * self.si
        ry = dx * self.si + dy * self.c
        return (self.W / 2 + rx * self.s, self.H / 2 - ry * self.s)

    def ps(self, pts):
        return [self.p(x, y) for x, y in pts]

    def m(self, metre):
        return metre * self.s


def ofset(pts, d):
    """Cizgiyi d metre sola kaydirir (yon: pts sirasina gore)."""
    out = []
    n = len(pts)
    for i in range(n):
        nx = ny = 0.0
        for a, b in ((i - 1, i), (i, i + 1)):
            if 0 <= a and b < n:
                x1, y1 = pts[a]
                x2, y2 = pts[b]
                L = math.hypot(x2 - x1, y2 - y1) or 1
                nx += -(y2 - y1) / L
                ny += (x2 - x1) / L
        L = math.hypot(nx, ny) or 1
        nx, ny = nx / L, ny / L
        out.append((pts[i][0] + nx * d, pts[i][1] + ny * d))
    return out


def serit_poly(pts, w):
    return ofset(pts, w / 2) + ofset(pts, -w / 2)[::-1]


def kesikli(draw, g, pts, renk, kalin_m, dolu=3.0, bos=6.0):
    """Kesik cizgi (metre cinsinden desen)."""
    t, ac = 0.0, True
    kalan = dolu
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        pos = 0.0
        while pos < L:
            adim = min(kalan, L - pos)
            if ac:
                a = (x1 + (x2 - x1) * pos / L, y1 + (y2 - y1) * pos / L)
                b = (x1 + (x2 - x1) * (pos + adim) / L, y1 + (y2 - y1) * (pos + adim) / L)
                draw.line([g.p(*a), g.p(*b)], fill=renk, width=max(1, int(g.m(kalin_m))))
            pos += adim
            kalan -= adim
            if kalan <= 1e-9:
                ac = not ac
                kalan = dolu if ac else bos


def kutu_dunya(cx, cy, aci_derece, L, W):
    """SUMO acisi (0 = kuzey, saat yonu) ile merkezlenmis dikdortgen kose noktalari."""
    a = math.radians(aci_derece)
    fx, fy = math.sin(a), math.cos(a)          # ileri
    rx, ry = fy, -fx                            # sag
    return [(cx + fx * L / 2 + rx * W / 2, cy + fy * L / 2 + ry * W / 2),
            (cx + fx * L / 2 - rx * W / 2, cy + fy * L / 2 - ry * W / 2),
            (cx - fx * L / 2 - rx * W / 2, cy - fy * L / 2 - ry * W / 2),
            (cx - fx * L / 2 + rx * W / 2, cy - fy * L / 2 + ry * W / 2)]


# ------------------------------------------------------------------ isik durumlari
def serit_isik_durumu():
    """gelen serit id -> 'g'/'y'/'r' (o seritten cikan baglantilarin en yesili)."""
    d = {}
    sira = {"r": 0, "y": 1, "g": 2}
    for tl, v in ANLIK["isiklar"].items():
        for ch, bag in zip(v["durum"], v["baglar"]):
            if not bag:
                continue
            c = {"G": "g", "g": "g", "y": "y", "Y": "y", "r": "r", "R": "r", "s": "r", "u": "y"}.get(ch, "o")
            if c == "o":
                continue
            onceki = d.get(bag[0])
            if onceki is None or sira[c] > sira[onceki]:
                d[bag[0]] = c
    return d


ISIK_DURUM = serit_isik_durumu()


def isik_kafasi(draw, x, y, h_px, durum, yatay=False):
    """Uc lambali isik kafasi; (x,y) merkez, h_px uzun kenar."""
    w = h_px * 0.42
    if yatay:
        kx0, ky0, kx1, ky1 = x - h_px / 2, y - w / 2, x + h_px / 2, y + w / 2
    else:
        kx0, ky0, kx1, ky1 = x - w / 2, y - h_px / 2, x + w / 2, y + h_px / 2
    draw.rounded_rectangle([kx0, ky0, kx1, ky1], radius=w * 0.35, fill=(25, 25, 28), outline=(255, 255, 255),
                           width=max(2, int(w * 0.09)))
    r = w * 0.30
    for i, c in enumerate("ryg"):
        t = (i + 0.5) / 3
        if yatay:
            px, py = kx0 + (kx1 - kx0) * t, y
        else:
            px, py = x, ky0 + (ky1 - ky0) * t
        renk = ISIK[c] if c == durum else (70, 70, 72)
        draw.ellipse([px - r, py - r, px + r, py + r], fill=renk)


# ------------------------------------------------------------------ yakin cekim
def yakin_cekim(ad, cx, cy, w_m, px_w, px_h, aci, adalar=(), etiketler=(), baslik=None, poi_goster=True, u=3.0):
    global U
    U = u
    g = Gorus(cx, cy, w_m, px_w, px_h, aci)
    im = Image.new("RGB", (g.W, g.H), ARKA)
    dr = ImageDraw.Draw(im)
    pad = w_m * 0.8

    def yakin(pts):
        return any(abs(x - cx) < pad and abs(y - cy) < pad for x, y in pts)

    # binalar / alanlar
    for pts, renk in POLYS:
        if yakin(pts):
            dr.polygon(g.ps(pts), fill=renk, outline=tuple(int(c * 0.8) for c in renk))

    kenarlar = [e for e in NET.getEdges(withInternal=False) if yakin(e.getShape())]
    ic = [e for e in NET.getEdges(withInternal=True) if e.getFunction() == "internal" and yakin(e.getShape())]
    kavs = [j for j in NET.getNodes() if j.getType() != "internal" and yakin([j.getCoord()])]

    # kaldirim (seritlerden genis, alt katman)
    for e in kenarlar + ic:
        for l in e.getLanes():
            if len(l.getShape()) > 1:
                dr.polygon(g.ps(serit_poly(l.getShape(), l.getWidth() + 1.6)), fill=KALDIRIM)
    for j in kavs:
        sh = j.getShape()
        if len(sh) > 2:
            dr.polygon(g.ps(ofset_kapali(sh, 0.8)), fill=KALDIRIM)
    # asfalt
    for e in kenarlar + ic:
        for l in e.getLanes():
            if len(l.getShape()) > 1:
                dr.polygon(g.ps(serit_poly(l.getShape(), l.getWidth() + 0.15)), fill=ASFALT)
    for j in kavs:
        sh = j.getShape()
        if len(sh) > 2:
            dr.polygon(g.ps(sh), fill=ASFALT)
    # adalar (gobek ortasi vb.)
    for (ax, ay, r) in adalar:
        x, y = g.p(ax, ay)
        rr = g.m(r)
        dr.ellipse([x - rr - g.m(0.8), y - rr - g.m(0.8), x + rr + g.m(0.8), y + rr + g.m(0.8)], fill=KALDIRIM)
        dr.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(150, 200, 120))
        rr2 = rr * 0.55
        dr.ellipse([x - rr2, y - rr2, x + rr2, y + rr2], fill=(125, 185, 100))
    # serit cizgileri
    for e in kenarlar:
        ls = sorted(e.getLanes(), key=lambda l: l.getIndex())
        for a, b in zip(ls, ls[1:]):
            sa, sb = a.getShape(), b.getShape()
            if len(sa) == len(sb):
                orta = [((x1 + x2) / 2, (y1 + y2) / 2) for (x1, y1), (x2, y2) in zip(sa, sb)]
            else:
                orta = ofset(sa, a.getWidth() / 2)
            kesikli(dr, g, orta, CIZGI, 0.18)
        # en sol (orta refuj tarafi) sinir: duz cizgi
        sol = ls[-1]
        dr.line(g.ps(ofset(sol.getShape(), sol.getWidth() / 2 - 0.3)), fill=CIZGI, width=max(1, int(g.m(0.15))))
        sag = ls[0]
        dr.line(g.ps(ofset(sag.getShape(), -sag.getWidth() / 2 + 0.3)), fill=CIZGI, width=max(1, int(g.m(0.15))))

    # araclar
    for i, (x, y, aci_v, L, W, v, tip) in enumerate(ANLIK["araclar"]):
        if abs(x - cx) > pad or abs(y - cy) > pad:
            continue
        a = math.radians(aci_v)
        mx, my = x - math.sin(a) * L / 2, y - math.cos(a) * L / 2
        renk = ARAC_RENK[(i * 7) % len(ARAC_RENK)]
        k = kutu_dunya(mx, my, aci_v, L * 0.92, W)
        dr.polygon(g.ps(kutu_dunya(mx + 0.25, my - 0.25, aci_v, L * 0.92, W)), fill=(50, 52, 56))  # golge
        dr.polygon(g.ps(k), fill=renk, outline=(30, 30, 30))
        # on cam ve arka cam
        fx, fy = math.sin(a), math.cos(a)
        dr.polygon(g.ps(kutu_dunya(mx + fx * L * 0.14, my + fy * L * 0.14, aci_v, L * 0.17, W * 0.8)),
                   fill=(60, 80, 100))
        dr.polygon(g.ps(kutu_dunya(mx - fx * L * 0.28, my - fy * L * 0.28, aci_v, L * 0.10, W * 0.75)),
                   fill=(70, 88, 105))

    # durma cizgileri ve isik kafalari
    for e in kenarlar:
        for l in e.getLanes():
            d = ISIK_DURUM.get(l.getID())
            if d is None:
                continue
            sh = l.getShape()
            (x1, y1), (x2, y2) = sh[-2], sh[-1]
            L = math.hypot(x2 - x1, y2 - y1) or 1
            ux, uy = (x2 - x1) / L, (y2 - y1) / L
            ex, ey = x2 - ux * 0.6, y2 - uy * 0.6
            nx, ny = -uy, ux
            w = l.getWidth() / 2
            bar = [(ex + nx * w, ey + ny * w), (ex - nx * w, ey - ny * w),
                   (ex - nx * w - ux * 1.2, ey - ny * w - uy * 1.2), (ex + nx * w - ux * 1.2, ey + ny * w - uy * 1.2)]
            dr.polygon(g.ps(bar), fill=ISIK[d])
        # kenar basina bir isik kafasi (sag serit disinda)
        ds = [ISIK_DURUM.get(l.getID()) for l in e.getLanes()]
        if any(ds):
            l0 = min(e.getLanes(), key=lambda l: l.getIndex())
            sh = l0.getShape()
            (x1, y1), (x2, y2) = sh[-2], sh[-1]
            L = math.hypot(x2 - x1, y2 - y1) or 1
            ux, uy = (x2 - x1) / L, (y2 - y1) / L
            nx, ny = uy, -ux  # sag
            hx, hy = x2 - ux * 5 + nx * (l0.getWidth() / 2 + 4.0), y2 - uy * 5 + ny * (l0.getWidth() / 2 + 4.0)
            sira = {"g": 2, "y": 1, "r": 0}
            enyesil = max((d for d in ds if d), key=lambda d: sira[d])
            px, py = g.p(hx, hy)
            isik_kafasi(dr, px, py, g.m(9.0), enyesil)

    # etiketler
    if poi_goster:
        for x, y, et, tip in POIS:
            if tip in (None, "", "kavsak") or "KAVŞA" in et.upper() or "GÖBE" in et.upper():
                continue
            if abs(x - cx) < w_m / 2 and abs(y - cy) < w_m / 2:
                px, py = g.p(x, y)
                etiket(dr, px, py, et, 15)
    for x, y, et in etiketler:
        px, py = g.p(x, y)
        etiket(dr, px, py, et, 15)
    if baslik:
        f = font(22, True)
        tw = dr.textlength(baslik, font=f)
        dr.rounded_rectangle([20 * SS * U, 18 * SS * U, 20 * SS * U + tw + 28 * SS * U, 18 * SS * U + 44 * SS * U], radius=10 * SS * U, fill=LACI)
        dr.text((34 * SS * U, 26 * SS * U), baslik, font=f, fill="white")
    olcek(dr, g, 50)
    kuzey(dr, g)
    im = im.resize((px_w, px_h), Image.LANCZOS)
    im.save(CIKTI / ad, dpi=(300, 300))
    print("yazildi", ad, im.size)


def ofset_kapali(pts, d):
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    out = []
    for x, y in pts:
        L = math.hypot(x - cx, y - cy) or 1
        out.append((x + (x - cx) / L * d, y + (y - cy) / L * d))
    return out


def etiket(dr, px, py, metin, pt, renk=(30, 30, 30), arka=(255, 255, 255, 220), b=True):
    f = font(pt, b)
    tw = dr.textlength(metin, font=f)
    h = pt * SS * U * 1.25
    dr.rounded_rectangle([px - tw / 2 - 8 * SS * U, py - h / 2 - 3 * SS * U, px + tw / 2 + 8 * SS * U, py + h / 2 + 3 * SS * U],
                         radius=6 * SS * U, fill=(255, 255, 255), outline=(170, 170, 170), width=int(SS * U))
    dr.text((px - tw / 2, py - h / 2 + 1 * SS * U), metin, font=f, fill=renk)


def olcek(dr, g, metre):
    L = g.m(metre)
    x0, y0 = 30 * SS * U, g.H - 34 * SS * U
    dr.rectangle([x0 - 8 * SS * U, y0 - 30 * SS * U, x0 + L + 50 * SS * U, y0 + 14 * SS * U], fill=(255, 255, 255))
    dr.rectangle([x0, y0, x0 + L / 2, y0 + 7 * SS * U], fill=(30, 30, 30))
    dr.rectangle([x0 + L / 2, y0, x0 + L, y0 + 7 * SS * U], fill=(255, 255, 255), outline=(30, 30, 30), width=int(SS * U))
    f = font(13, True)
    dr.text((x0, y0 - 24 * SS * U), "0", font=f, fill=(30, 30, 30))
    dr.text((x0 + L - 6 * SS * U, y0 - 24 * SS * U), f"{metre:g} m" if metre < 1000 else f"{metre/1000:g} km",
            font=f, fill=(30, 30, 30))


def kuzey(dr, g):
    x, y, r = g.W - 46 * SS * U, 52 * SS * U, 26 * SS * U
    dr.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=(150, 150, 150), width=int(SS * U))
    a = math.radians(g.aci)       # kuzey yonu resimde
    ux, uy = -math.sin(a), -math.cos(a)
    vx, vy = -uy, ux
    tip = (x + ux * r * 0.78, y + uy * r * 0.78)
    dr.polygon([tip, (x + vx * r * 0.32, y + vy * r * 0.32), (x - ux * r * 0.1, y - uy * r * 0.1)], fill=(200, 30, 30))
    dr.polygon([tip, (x - vx * r * 0.32, y - vy * r * 0.32), (x - ux * r * 0.1, y - uy * r * 0.1)], fill=(140, 20, 20))
    f = font(12, True)
    dr.text((x - ux * r * 0.62 - 5 * SS * U, y - uy * r * 0.62 - 8 * SS * U), "K", font=f, fill=(30, 30, 30))


# ------------------------------------------------------------------ koridor genel gorunumu
KORIDOR = [  # Turgut Ozal -> Batipark sirasiyla (sumo_kavsaklar.json)
    ("turgut_ozal_kavsak", "Turgut Özal"), ("korfez_kavsak", "Körfez"), ("pelitkoy_kavsak", "Pelitköy"),
    ("yenimahalle_kavsak", "Yenimahalle Göbeği"), ("atakent_kavsak", "Atakent"), ("omurevleri_kavsak", "Ömürevleri"),
    ("turkis_kavsak", "Türkiş"), ("mimar_sinan_kavsak", "Mimar Sinan"), ("yesilyurt_avm_kavsak", "Yeşilyurt AVM"),
    ("atakum_lisesi_kavsak", "Atakum Lisesi")]
BATIPARK = (272117.0, 4580256.0)


def ana_yon_durumu(tl):
    """Isigin ana yol (en cok seritli gelen kenar) yonundeki durumu."""
    v = ANLIK["isiklar"].get(tl)
    if not v:
        return "r"
    kenar = {}
    for ch, bag in zip(v["durum"], v["baglar"]):
        if bag:
            e = NET.getLane(bag[0]).getEdge()
            kenar.setdefault(e.getID(), (e.getLaneNumber(), []))[1].append(ch)
    en = max(kenar.values(), key=lambda t: t[0])[1]
    if any(c in "Gg" for c in en):
        return "g"
    return "y" if any(c in "yY" for c in en) else "r"


def koridor(ad, px_w, px_h, dikey=False, u=2.2, ters_numara=False):
    """ters_numara: numaralar Batipark=1 ... Turgut Ozal=10 (sunum sirasi)."""
    global U
    U = u
    kv = json.load(open(KOK / "gorsel" / "sumo_kavsaklar.json"))
    tx, ty = kv["turgut_ozal_kavsak"]
    bx, by = BATIPARK
    aci = -math.degrees(math.atan2(by - ty, bx - tx))   # Turgut->Batipark yatay, saga
    if dikey:
        aci -= 90                                        # Turgut ustte, Batipark altta
    uz = math.hypot(bx - tx, by - ty)
    cx, cy = (tx + bx) / 2, (ty + by) / 2
    w_m = uz * 1.12 if not dikey else uz * 1.12 * px_w / px_h
    g0 = Gorus(cx, cy, w_m, px_w, px_h, aci)
    pts = [g0.p(*kv[k]) for k, _ in KORIDOR] + [g0.p(bx, by)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    drx = ((min(xs) + max(xs)) / 2 - g0.W / 2) / g0.s if dikey else 0.0
    dry = -((min(ys) + max(ys)) / 2 - g0.H / 2) / g0.s + 0.012 * w_m if not dikey else 0.0
    cx += drx * g0.c + dry * g0.si
    cy += -drx * g0.si + dry * g0.c
    g = Gorus(cx, cy, w_m, px_w, px_h, aci)
    im = Image.new("RGB", (g.W, g.H), ARKA)
    dr = ImageDraw.Draw(im)

    def icerde(pts):
        return any(-0.05 * g.W < g.p(x, y)[0] < 1.05 * g.W and -0.1 * g.H < g.p(x, y)[1] < 1.1 * g.H for x, y in pts)

    for pts, renk in POLYS:
        if icerde(pts):
            dr.polygon(g.ps(pts), fill=renk)
    kenarlar = [e for e in NET.getEdges(withInternal=False) if icerde(e.getShape())]
    for kat in (0, 1):
        for e in kenarlar:
            ana = e.getLaneNumber() >= 2 and e.getType() == "highway.trunk"
            w = g.m(46) if ana else g.m(22)
            renk = KALDIRIM if kat == 0 else (ASFALT if ana else (115, 118, 122))
            ww = w + (g.m(14) if kat == 0 else 0)
            dr.line(g.ps(e.getShape()), fill=renk, width=max(2, int(ww)), joint="curve")
    # ana yol ortasinda kesik beyaz cizgi
    for e in kenarlar:
        if e.getLaneNumber() >= 2 and e.getType() == "highway.trunk":
            kesikli(dr, g, e.getShape(), (235, 235, 235), 5, dolu=40, bos=40)
    for i, (kid, isim) in enumerate(KORIDOR):
        x, y = kv[kid]
        px, py = g.p(x, y)
        durum = ana_yon_durumu(kid)
        r = g.m(75)
        dr.ellipse([px - r, py - r, px + r, py + r], outline=LACI, width=int(5 * SS * U))
        h = 92 * SS * U
        nr = 18 * SS * U
        f = font(17, True)
        t = str(len(KORIDOR) - i if ters_numara else i + 1)
        if not dikey:
            yukari = i % 2 == 0
            hx = px
            hy = py - r - h / 2 - 34 * SS * U if yukari else py + r + h / 2 + 34 * SS * U
            dr.line([(px, py - r if yukari else py + r), (px, hy + (h / 2 if yukari else -h / 2))],
                    fill=(40, 40, 40), width=int(3 * SS * U))
            isik_kafasi(dr, hx, hy, h, durum)
            ex, ey = px, (hy - h / 2 - 30 * SS * U if yukari else hy + h / 2 + 30 * SS * U)
        else:
            sol = i % 2 == 0
            hw = h * 0.42
            hx = px - r - hw / 2 - 40 * SS * U if sol else px + r + hw / 2 + 40 * SS * U
            hy = py
            dr.line([(px - r if sol else px + r, py), (hx + (hw / 2 if sol else -hw / 2), py)],
                    fill=(40, 40, 40), width=int(3 * SS * U))
            isik_kafasi(dr, hx, hy, h, durum)
            ex, ey = hx, hy + h / 2 + 30 * SS * U
        nx_, ny_ = hx + 42 * SS * U, hy - h / 2 + 10 * SS * U
        dr.ellipse([nx_ - nr, ny_ - nr, nx_ + nr, ny_ + nr], fill=LACI)
        dr.text((nx_ - dr.textlength(t, font=f) / 2, ny_ - 11 * SS * U), t, font=f, fill="white")
        if dikey:   # etiket kenara tasmasin
            tw = dr.textlength(isim, font=font(24, True))
            ex = min(max(ex, tw / 2 + 14 * SS * U), g.W - tw / 2 - 14 * SS * U)
        etiket(dr, ex, ey, isim, 24, renk=LACI)
    f = font(28, True)
    tp = g.p(tx, ty)
    bp = g.p(*BATIPARK)
    for et, (qx, qy), son in (("Engiz yönü", tp, False), ("Batıpark", bp, True)):
        tw = dr.textlength(et, font=f)
        if not dikey:
            xx = g.W - tw - 40 * SS * U if son else 40 * SS * U
            yy = qy + 40 * SS * U if son else qy + 60 * SS * U
            et2 = et + " ►" if son else "◄ " + et
        else:
            xx = g.W / 2 - tw / 2
            yy = g.H - 60 * SS * U if son else 20 * SS * U
            et2 = et
        tw = dr.textlength(et2, font=f)
        dr.rounded_rectangle([xx - 14 * SS * U, yy - 8 * SS * U, xx + tw + 14 * SS * U, yy + 42 * SS * U], radius=10 * SS * U, fill=LACI)
        dr.text((xx, yy), et2, font=f, fill="white")
    # lejant
    f = font(20, True)
    lx, ly = (g.W - 600 * SS * U, g.H - 84 * SS * U) if not dikey else (g.W / 2 - 280 * SS * U, g.H - 150 * SS * U)
    dr.rounded_rectangle([lx, ly, lx + 560 * SS * U, ly + 54 * SS * U], radius=10 * SS * U, fill=(255, 255, 255),
                         outline=(170, 170, 170), width=int(SS * U))
    xx = lx + 20 * SS * U
    for c, t in (("g", "yeşil"), ("y", "sarı"), ("r", "kırmızı")):
        dr.ellipse([xx, ly + 15 * SS * U, xx + 24 * SS * U, ly + 39 * SS * U], fill=ISIK[c])
        dr.text((xx + 32 * SS * U, ly + 14 * SS * U), t, font=f, fill=(30, 30, 30))
        xx += 140 * SS * U
    dr.text((xx - 10 * SS * U, ly + 14 * SS * U), "(ana yol)", font=font(18), fill=(90, 90, 90))
    if not dikey:
        olcek(dr, g, 1000)
    im = im.resize((px_w, px_h), Image.LANCZOS)
    im.save(CIKTI / ad, dpi=(300, 300))
    print("yazildi", ad, im.size, "isiklar:", [ana_yon_durumu(k) for k, _ in KORIDOR])


if __name__ == "__main__":
    kv = json.load(open(KOK / "gorsel" / "sumo_kavsaklar.json"))
    hedef = sys.argv[1:] or ["gobek", "uc_yol", "koridor", "koridor_dikey"]
    if "gobek" in hedef:
        x, y = kv["yenimahalle_kavsak"]
        yakin_cekim("gobek.png", x, y + 6, 185, 2400, 1800, 0, adalar=[(x - 1, y + 1, 13.6)])
    if "uc_yol" in hedef:
        x, y = kv["turkis_kavsak"]
        yakin_cekim("uc_yol.png", x + 3, y - 12, 165, 2000, 1500, 27)
    if "koridor" in hedef:
        koridor("koridor.png", 4200, 1200, u=1.8)
    if "koridor_dikey" in hedef:
        koridor("koridor_dikey.png", 1300, 3300, dikey=True, u=1.35)
