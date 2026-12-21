# -*- coding: utf-8 -*-
"""Sergi posteri: resmi sablon (2025-Bitirme-Proje-Sergisi-Poster-Sablonu) birebir korunur,
yalnizca yer tutucu metinler, tablo, grafik ve Sekil 2 gorselleri proje icerigiyle doldurulur.
Calistirma:  py -3.12 poster/sablon_doldur.py
"""
import copy
import os
import re
import sys

from lxml import etree
from PIL import Image, ImageFont
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.util import Pt, Emu

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SABLON = os.path.join(KOK, "2025-Bitirme-Proje-Sergisi-Poster-Sablonu_choladeck.pptx")
CIKTI = os.path.join(KOK, "poster", "poster_sablon.pptx")
GORSEL = os.path.join(KOK, "poster", "gorseller")
GECICI = os.path.join(KOK, "poster", "gorseller", "sablon")

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
CM = 360000

OGRENCILER = ["Yılmaz Berat ÜRÜN"]          # alfabetik sirada
DANISMAN = "[Unvanı Adı SOYADI]"

# ------------------------------------------------------------------ metinler (sablon kutularina gore kisa)
BASLIK = ["PEKİŞTİRMELİ ÖĞRENME İLE", "TRAFİK IŞIĞI KONTROLÜ"]
YAZARLAR = ", ".join(OGRENCILER) + f"   |   Danışman: {DANISMAN}"

OZET = ("Samsun Batıpark–Engiz koridorundaki 10 kavşak SUMO’da modellendi. Önerilen **Kalkanlı "
        "Koridor DQN**, sabit süreli ışıklara göre koridor süresini **%22** kısalttı.")

GIRIS = ("Sabit süreli ışıklar değişen talebe uyum sağlayamaz. Yalnız beklemeyi ödüllendiren bir ajan "
         "ise kilitlenme ve acil duruş gibi güvensiz davranışlar öğrenebilir. Amaç, güvenli ve koridoru "
         "gözeten bir ajandır.")

YONTEM = ("Koridor OpenStreetMap verisinden SUMO 1.26 ile kuruldu; ajanlar Python/PyTorch ile yazılıp "
          "TraCI ile bağlandı. Her kavşaktaki 2×128 nöronlu Double DQN 10 s’de bir 3 yeşil faz arasından "
          "seçer; 10 ajan 30 bölüm birlikte eğitildi.")

SEKIL1 = ("Karar döngüsü: ajan fazı seçer, kalkan ≥90 s kırmızıyı önler; "
          "ödül bekleme + basınç + açlıktır.")
ADIMLAR = [["Durumu", "gözle"], ["Fazı seç", "(DQN)"], ["Kalkanla", "denetle"], ["Ödülle", "öğren"]]

BULGU = ("Ölçüt, koridoru baştan sona geçen aracın ağda geçirdiği süredir. Düşük trafikte süre "
         "**20,5 → 15,9 dk** indi; düzeltilmiş talepte eğitilen model orta trafikte **%32** kazanç "
         "sağladı (Holm p = 0,002).")

TABLO1 = ("10 test senaryosunda ortalama koridor süresi (dk). Önerilen: Kalkanlı Koridor DQN; "
          "fark düşük trafikte anlamlıdır (Holm p = 0,001).")
TABLO_BASLIK = ["Trafik", "Sabit", "Önerilen", "Fark"]
TABLO = [["Düşük", "20,5", "15,9", "−%22"],
         ["Orta", "42,8", "38,7", "−%10"],
         ["Yüksek", "51,5", "46,0", "−%11"]]

# grafik: ortalama koridor suresi, dk
GRAFIK = {"Sabit süreli": [20.5, 42.8, 51.5],
          "Kalkanlı Koridor DQN": [15.9, 38.7, 46.0],
          "Düzeltilmiş talepte eğitim": [19.8, 29.1, 46.3]}
GRAFIK_RENK = ["A6A6A6", "235C8D", "3585C1"]

SEKIL2 = ("SUMO’daki koridordan dört kavşak (soldan sağa): Atakum Lisesi, Yeşilyurt AVM, Türkiş, "
          "Turgut Özal. Kalkan ajan kararlarının yalnız %1,2–4,8’ini değiştirdi; sarısız geçiş ve acil "
          "duruş görülmedi.")
SEKIL2_GORSEL = ["p6_atakum_lisesi.png", "p6_yesilyurt_avm.png", "p6_turkis.png", "p6_turgut_ozal.png"]

SONUC = ("Kalkanlı Koridor DQN güvenlik kurallarını bozmadan düşük trafikte koridor süresini %22, ağdaki "
         "araç gecikmesini %64 azalttı; kararların çoğunu ajanın kendisi verdi. Sonuçlar "
         "sentetik talep ile simülasyondan elde edildi. Öneri: sergi görünümünde her kavşakta bekleyen "
         "araç sayısı canlı gösterilmelidir.")

TESEKKUR = f"Danışmanım {DANISMAN}’na katkılarından dolayı teşekkür ederim."

KAYNAKCA = [
    "Mnih V. ve ark. (2015). Human-level control through deep RL. Nature, 518.",
    "van Hasselt H. ve ark. (2016). Deep RL with double Q-learning. AAAI-16.",
    "Alshiekh M. ve ark. (2018). Safe reinforcement learning via shielding. AAAI-18.",
    "Lopez P. A. ve ark. (2018). Microscopic traffic simulation using SUMO. IEEE ITSC 2018.",
]
KAYNAK_PT = 15          # kilavuz: en fazla 18 pt

# ------------------------------------------------------------------ olcum (tasma kontrolu)
_F = {}


def font(b, pt):
    k = (b, pt)
    if k not in _F:
        _F[k] = ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if b else "arial.ttf"), int(pt * 10))
    return _F[k]


def satir_say(metin, pt, gen_cm, b=False):
    """Kelime kaydirmali satir sayisi (Arial, bold ** isaretleri yok sayilir)."""
    sade = metin.replace("**", "")
    f = font(b, pt)
    olc = lambda s: f.getlength(s) / 10 / 72 * 2.54
    n, cur = 1, ""
    for k in sade.split(" "):
        t = (cur + " " + k).strip()
        if olc(t) <= gen_cm * 0.985:
            cur = t
        else:
            n, cur = n + 1, k
    return n


UYARI = []


def kontrol(ad, metin, pt, gen_cm, lnspc_pt, ust_cm, sinir_cm, b=False):
    n = satir_say(metin, pt, gen_cm, b)
    alt = ust_cm + n * lnspc_pt / 72 * 2.54
    durum = "OK" if alt <= sinir_cm else "TASMA"
    if durum != "OK":
        UYARI.append(ad)
    print(f"{ad:10s} {n} satir  alt={alt:5.2f}  sinir={sinir_cm:5.2f}  {durum}")


# ------------------------------------------------------------------ xml yardimcilari
def sekil(slide, ad):
    for sh in slide.shapes:
        if sh.name == ad or (isinstance(ad, int) and sh.shape_id == ad):
            return sh
        if sh.shape_type == 6:
            for c in sh.shapes:
                if c.name == ad:
                    return c
    raise KeyError(ad)


def kalin_rpr(rpr):
    r = copy.deepcopy(rpr)
    r.set("b", "1")
    for t in ("latin", "ea", "cs", "sym"):
        e = r.find(A + t)
        if e is not None:
            e.set("typeface", "Arial Bold")
    return r


def ince_rpr(rpr):
    r = copy.deepcopy(rpr)
    if "b" in r.attrib:
        del r.attrib["b"]
    for t in ("latin", "ea", "cs", "sym"):
        e = r.find(A + t)
        if e is not None:
            e.set("typeface", "Arial")
    return r


def yaz(shape, paragraflar, rpr_kaynak=None, boyut=None, lnspc=None, renk=None, hiza=None, onek=None):
    """Kutudaki paragraflari sablonun ilk paragraf/run bicimiyle yeniden yazar.
    paragraflar: str listesi; **kalin** isaretlenebilir. onek: ilk paragrafa kalin on ek ("Şekil 1.")."""
    tx = shape._element.txBody
    ps = tx.findall(A + "p")
    p0 = ps[0]
    ppr = p0.find(A + "pPr")
    r0 = p0.find(A + "r")
    rpr = (rpr_kaynak if rpr_kaynak is not None else r0.find(A + "rPr"))
    for p in ps:
        tx.remove(p)
    duz = ince_rpr(rpr)
    kal = kalin_rpr(rpr)
    for rp in (duz, kal):
        if boyut:
            rp.set("sz", str(int(boyut * 100)))
        if renk:
            sf = rp.find(A + "solidFill")
            sf.find(A + "srgbClr").set("val", renk)
        if "err" in rp.attrib:
            del rp.attrib["err"]
    for i, metin in enumerate(paragraflar):
        p = etree.SubElement(tx, A + "p")
        if ppr is not None:
            yp = copy.deepcopy(ppr)
            if lnspc:
                yp.find(A + "lnSpc").find(A + "spcPts").set("val", str(int(lnspc * 100)))
            if hiza:
                yp.set("algn", hiza)
            p.append(yp)
        parcalar = []
        if i == 0 and onek:
            parcalar.append((onek, True))
        for j, s in enumerate(re.split(r"\*\*", metin)):
            if s:
                parcalar.append((s, j % 2 == 1))
        for s, b in parcalar:
            r = etree.SubElement(p, A + "r")
            r.append(copy.deepcopy(kal if b else duz))
            t = etree.SubElement(r, A + "t")
            t.text = s


def konum(shape, x=None, y=None, w=None, h=None):
    if x is not None: shape.left = Emu(int(x * CM))
    if y is not None: shape.top = Emu(int(y * CM))
    if w is not None: shape.width = Emu(int(w * CM))
    if h is not None: shape.height = Emu(int(h * CM))


# ------------------------------------------------------------------ gorsel kirpma (sablon cerceve oranina)
def kirp(ad, oran):
    os.makedirs(GECICI, exist_ok=True)
    im = Image.open(os.path.join(GORSEL, ad)).convert("RGB")
    w, h = im.size
    if w / h > oran:
        nw = int(h * oran)
        x0 = (w - nw) // 2
        im = im.crop((x0, 0, x0 + nw, h))
    else:
        nh = int(w / oran)
        y0 = (h - nh) // 2
        im = im.crop((0, y0, w, y0 + nh))
    yol = os.path.join(GECICI, ad)
    im.save(yol)
    return yol


# ================================================================== doldur
FAKULTE = "BİLGİSAYAR VE BİLİŞİM BİLİMLERİ FAKÜLTESİ"


def fakulte_duzelt(s):
    """Sablondaki fakulte satiri: run bicimi korunur, yalniz metin degisir."""
    runs = sekil(s, "TextBox 101").text_frame.paragraphs[1].runs
    runs[0].text = FAKULTE
    for r in runs[1:]:
        r.text = ""


def main():
    prs = Presentation(SABLON)
    s = prs.slides[0]
    fakulte_duzelt(s)

    # --- baslik: sablon kutusu ortasi korunur, 2 satir 48 pt (kilavuz: 48-80 pt)
    tb = sekil(s, "TextBox 73")
    yaz(tb, [f"**{b}**" for b in BASLIK], boyut=48, lnspc=52)
    konum(tb, y=4.80)

    # --- yazarlar bandi (kilavuz: isimler kalin, en fazla 25 pt)
    tb = sekil(s, "TextBox 79")
    yaz(tb, [f"**{YAZARLAR}**"])

    # --- Ozet / Giris / Materyal ve Yontem
    kontrol("Özet", OZET, 20, 14.31, 28, 14.06, 18.30)
    yaz(sekil(s, "TextBox 100"), [OZET])
    kontrol("Giriş", GIRIS, 20, 14.31, 28, 21.28, 26.30)
    yaz(sekil(s, "TextBox 76"), [GIRIS])
    kontrol("Yöntem", YONTEM, 20, 21.27, 28, 14.03, 18.30)
    yaz(sekil(s, "TextBox 77"), [YONTEM])
    kontrol("Şekil 1", "Şekil 1. " + SEKIL1, 20, 21.49, 28, 18.35, 21.10)
    yaz(sekil(s, "TextBox 80"), [" " + SEKIL1], onek="Şekil 1.")

    # --- akis semasi: Adim kutularinin icine kisa yazi (kutu ve oklar sablondaki gibi)
    kutular = ["Group 20", "Group 17", "Group 26", "Group 23"]       # soldan saga
    ornek = sekil(s, "TextBox 91")                                     # "Adim 1" bicimi
    for i, (g, satirlar) in enumerate(zip(kutular, ADIMLAR)):
        k = sekil(s, g)
        x, y, w, h = k.left / CM, k.top / CM, k.width / CM, k.height / CM
        sol = x + (0.25 if i == 0 else 0.85)      # sol ok kutunun icine giriyor
        sag = x + w - (0.85 if i < 3 else 0.25)
        yeni = copy.deepcopy(ornek._element)
        yeni.find(".//{http://schemas.openxmlformats.org/presentationml/2006/main}cNvPr").set("name", f"Adim{i+1}Metin")
        yeni.find(".//{http://schemas.openxmlformats.org/presentationml/2006/main}cNvPr").set("id", str(300 + i))
        s.shapes._spTree.append(yeni)
        tb = s.shapes[-1]
        yaz(tb, [f"**{t}**" for t in satirlar], lnspc=24,
            renk=("235C8D" if i == 0 else "FFFFFF"))
        bd = tb._element.txBody.find(A + "bodyPr")
        for c in list(bd):
            bd.remove(c)
        bd.set("anchor", "ctr")
        konum(tb, x=sol, y=y, w=sag - sol, h=h)

    # --- Bulgular ve Tartisma
    kontrol("Bulgular", BULGU, 20, 25.19, 28, 29.83, 33.15)
    yaz(sekil(s, "TextBox 82"), [BULGU])
    kontrol("Tablo 1", "Tablo 1. " + TABLO1, 20, 24.99, 28, 33.19, 35.35)
    tb = sekil(s, "TextBox 84")
    yaz(tb, [" " + TABLO1], onek="Tablo 1.")

    # tablo basliklari (sablonda tablo uzerindeki ayri metin kutulari)
    for ad, t in zip([85, 86, 89, 102], TABLO_BASLIK):
        yaz(sekil(s, ad), [f"**{t}**"])
    yaz(sekil(s, "TextBox 87"), [" "])           # tablo disindaki gorunmez 5. kopya bos kalir

    tbl = sekil(s, "Table 51").table
    duz_rpr = sekil(s, "TextBox 98")._element.txBody.find(A + "p").find(A + "r").find(A + "rPr")
    for i, satir in enumerate(TABLO, start=1):
        for j, deger in enumerate(satir):
            tc = tbl.cell(i, j)._tc
            p = tc.txBody.find(A + "p")
            p.find(A + "pPr").find(A + "lnSpc").find(A + "spcPts").set("val", "2400")
            for e in p.findall(A + "endParaRPr"):
                p.remove(e)
            r = etree.SubElement(p, A + "r")
            rp = (kalin_rpr if j == 0 else ince_rpr)(duz_rpr)
            rp.set("sz", "2000")
            r.append(rp)
            etree.SubElement(r, A + "t").text = deger
            tcpr = tc.find(A + "tcPr")
            for m in ("marT", "marB"):
                tcpr.set(m, "36000")

    # grafik: sablondaki grafik resmi ayni yere, yerel (duzenlenebilir) sutun grafikle degistirilir
    pic = sekil(s, "Picture 58")
    px, pw = pic.left, pic.width
    cd = CategoryChartData()
    cd.categories = ["Düşük", "Orta", "Yüksek"]
    for ad, v in GRAFIK.items():
        cd.add_series(ad, v)
    gy, gh = 28.75, 12.70
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, px, Emu(int(gy * CM)), pw, Emu(int(gh * CM)), cd)
    ch = gf.chart
    ch.font.size = Pt(18)
    ch.font.name = "Arial"
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.TOP
    ch.legend.include_in_layout = False
    ch.legend.font.size = Pt(18)
    ch.has_title = True
    ch.chart_title.text_frame.text = "Ortalama koridor süresi (dk)"
    tr = ch.chart_title.text_frame.paragraphs[0].runs[0]
    tr.font.size, tr.font.bold = Pt(20), True
    pl = ch.plots[0]
    pl.gap_width, pl.overlap = 45, -12
    pl.has_data_labels = True
    pl.data_labels.font.size = Pt(15)
    pl.data_labels.number_format = '0.0'
    pl.data_labels.number_format_is_linked = False
    pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    for ser, rk in zip(pl.series, GRAFIK_RENK):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = RGBColor.from_string(rk)
    va = ch.value_axis
    va.maximum_scale, va.minimum_scale, va.major_unit = 60, 0, 10
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = RGBColor(0xD9, 0xD9, 0xD9)
    va.format.line.fill.background()
    va.tick_labels.font.size = Pt(18)
    ch.category_axis.tick_labels.font.size = Pt(20)
    ch.category_axis.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
    # z-sirasi: resmin yerine
    pic._element.addprevious(gf._element)
    pic._element.getparent().remove(pic._element)

    # --- Sekil 2: sablondaki 4 fotograf cercevesine SUMO kavsak goruntuleri
    for g, ad in zip(["Group 38", "Group 40", "Group 59", "Group 61"], SEKIL2_GORSEL):
        grp = sekil(s, g)
        fr = grp.shapes[0]
        oran = grp.width / grp.height
        yol = kirp(ad, oran)
        _, rid = s.part.get_or_add_image_part(yol)
        bf = fr._element.spPr.find(A + "blipFill")
        bf.find(A + "blip").set(R + "embed", rid)
        fill = bf.find(A + "stretch").find(A + "fillRect")
        for k in list(fill.attrib):
            del fill.attrib[k]
    kontrol("Şekil 2", "Şekil 2. " + SEKIL2, 20, 20.76, 28, 42.84, 46.90)
    yaz(sekil(s, "TextBox 83"), [" " + SEKIL2], onek="Şekil  2.")

    # --- Sonuc ve Oneriler
    kontrol("Sonuç", SONUC, 20, 20.72, 28, 51.68, 57.40)
    yaz(sekil(s, "TextBox 90"), [SONUC])

    # --- Tesekkur + Kaynakca (sablondaki cerceve icinde)
    kontrol("Teşekkür", TESEKKUR, 20, 15.54, 28, 50.22, 52.30)
    yaz(sekil(s, "TextBox 96"), [TESEKKUR], hiza="l")
    baslik_y = 50.22 + satir_say(TESEKKUR, 20, 15.54) * 28 / 72 * 2.54 + 0.20
    konum(sekil(s, "TextBox 97"), y=baslik_y)
    kay_y = baslik_y + 1.25
    tb = sekil(s, "TextBox 98")
    yaz(tb, KAYNAKCA, boyut=KAYNAK_PT, lnspc=KAYNAK_PT * 1.15, hiza="l")
    konum(tb, y=kay_y)
    n = sum(satir_say(k, KAYNAK_PT, 15.54) for k in KAYNAKCA)
    alt = kay_y + n * KAYNAK_PT * 1.15 / 72 * 2.54
    print(f"Kaynakça   {n} satir  alt={alt:5.2f}  sinir=58.60  {'OK' if alt <= 58.6 else 'TASMA'}")
    if alt > 58.6:
        UYARI.append("Kaynakça")

    prs.save(CIKTI)
    print("kaydedildi:", CIKTI)
    if UYARI:
        print("UYARI tasma:", UYARI)
        sys.exit(1)


if __name__ == "__main__":
    main()
