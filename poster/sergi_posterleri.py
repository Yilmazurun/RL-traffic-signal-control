# -*- coding: utf-8 -*-
"""Sergi posterleri, yeni seri (5 tasarim). Resmi sablondan cok sapmaz:
logo, ust basliklar, proje basligi, "Yazarlar" bandi, yuvarlak+hap bolum basliklari, akis kutulari,
tablo bicimi, Sekil bandi, Tesekkur/Kaynakca cercevesi, renkler (235C8D/539DCD/3385C0), Arial ve
puntolar sablondaki gibidir. Yalniz bloklarin yerlesimi tasarimdan tasarima degisir.

Gorseller: poster/gorsel_ciz.py (SUMO agindan tepe bakis) -> poster/gorseller/yeni/
Calistirma:  py -3.12 poster/sergi_posterleri.py      (PowerPoint varsa PDF + PNG de uretilir)
"""
import copy
import os
import subprocess
import sys
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Pt, Emu

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sablon_doldur as sd  # noqa: E402  (metinler, yazi ve olcum yardimcilari)

BURASI = Path(__file__).resolve().parent
KOK = BURASI.parent
G = BURASI / "gorseller" / "yeni"
GECICI = G / "kirpik"
CIKTI = BURASI / "yeni_seri"
A = sd.A
CM = sd.CM

DANISMAN = "Dr. Öğr. Üyesi Alper Talha KARADENİZ"
YAZARLAR = "Yılmaz Berat ÜRÜN   |   Danışman: " + DANISMAN
TESEKKUR = f"Danışmanım {DANISMAN}’e teşekkür ederim."

LACI = "235C8D"
BANT = "539DCD"
SAYFA_ALT = 58.6        # sablonun alt siniri (Kaynakca kutusu)

# ------------------------------------------------------------------ metinler (sablon_doldur ile ayni)
OZET, GIRIS, YONTEM, BULGU = sd.OZET, sd.GIRIS, sd.YONTEM, sd.BULGU
SONUC = ("Kalkanlı Koridor DQN güvenlik kurallarını bozmadan düşük trafikte koridor süresini %22, ağdaki "
         "araç gecikmesini %64 azalttı. Sonuçlar sentetik talep ile simülasyondan elde edildi. Öneri: sergide "
         "her kavşakta bekleyen araç sayısı canlı gösterilmeli.")
AKIS_YAZI = ("Karar döngüsü: ajan fazı seçer, kalkan ≥90 s kırmızıyı önler; "
             "ödül bekleme + basınç + açlıktır.")
KORIDOR_YAZI = ("Turgut Özal–Batıpark koridoru ve 10 ışıklı kavşak, tepeden (SUMO). Işıklar 40. dakikada "
                "ana yol yönünün durumudur.")
KAVSAK_YAZI = ("Tepeden iki kavşak (SUMO, 40. dk): (a) Yenimahalle Göbeği, 4 ışıklı dönel kavşak; "
               "(b) Türkiş, 3 kollu kavşak. Durma çizgisindeki renk ışık durumudur.")
GOBEK_YAZI = "Yenimahalle Göbeği: 4 ışıklı dönel kavşak (SUMO, tepeden; 40. dk)."
UC_YOL_YAZI = "Türkiş Kavşağı: 3 kollu ışıklı kavşak; ana yolda kırmızıda biriken kuyruk görülüyor."
TABLO_YAZI = ("10 test senaryosunda ortalama koridor süresi (dk). Fark düşük trafikte anlamlıdır "
              "(Holm p = 0,001).")
GRAFIK_YAZI = "Üç trafik düzeyinde ortalama koridor süresi (dk)."


# ================================================================== temel
class Poster:
    def __init__(self):
        self.prs = Presentation(str(KOK / "2025-Bitirme-Proje-Sergisi-Poster-Sablonu_choladeck.pptx"))
        self.s = self.prs.slides[0]
        self.sekil_no = 0
        self.tablo_no = 0
        self.uyari = []
        self._id = 500
        s = self.s
        # ust kisim (sablondaki gibi doldurulur)
        tb = sd.sekil(s, "TextBox 73")
        sd.yaz(tb, [f"**{b}**" for b in sd.BASLIK], boyut=48, lnspc=52)
        sd.konum(tb, y=4.80)
        sd.yaz(sd.sekil(s, "TextBox 79"), [f"**{YAZARLAR}**"])
        sd.fakulte_duzelt(s)
        # govdedeki sablon sekillerini kaldir; akis kutulari ve tablo sonra gerekirse tasinir
        self.akis_sekilleri = ["Group 20", "Group 17", "Group 26", "Group 23", "Group 42", "Group 45",
                               "Group 48", "TextBox 91", "TextBox 92", "TextBox 93", "TextBox 94"]
        sakla = {"Freeform 72", "TextBox 73", "TextBox 101", "Group 8", "TextBox 78", "TextBox 79",
                 "Table 51", "TextBox 91"} | set(self.akis_sekilleri)
        self.ornek = {}
        for sh in list(s.shapes):
            if sh.name in ("TextBox 99", "TextBox 100", "TextBox 83", "TextBox 95", "TextBox 98"):
                self.ornek[sh.name] = copy.deepcopy(sh._element)
            if sh.name not in sakla:
                sh._element.getparent().remove(sh._element)
        self.akis_kullanildi = False
        self.tablo_kullanildi = False

    def yeni_id(self):
        self._id += 1
        return self._id

    def _kopya(self, ornek_ad):
        el = copy.deepcopy(self.ornek[ornek_ad])
        c = el.find(".//{http://schemas.openxmlformats.org/presentationml/2006/main}cNvPr")
        i = self.yeni_id()
        c.set("id", str(i))
        c.set("name", f"Sekil {i}")
        self.s.shapes._spTree.append(el)
        return self.s.shapes[-1]

    # -------------------------------------------------------------- bolum basligi (sablondaki yuvarlak + hap)
    def baslik(self, x, y, w, metin):
        s = self.s
        hap = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(int((x + 0.71) * CM)), Emu(int((y + 0.34) * CM)),
                                 Emu(int((w - 0.71) * CM)), Emu(int(1.55 * CM)))
        hap.adjustments[0] = 0.5
        hap.fill.solid()
        hap.fill.fore_color.rgb = RGBColor.from_string(LACI)
        hap.line.fill.background()
        hap.shadow.inherit = False
        d = 2.44
        hl = s.shapes.add_shape(MSO_SHAPE.OVAL, Emu(int(x * CM)), Emu(int(y * CM)), Emu(int(d * CM)), Emu(int(d * CM)))
        hl.fill.solid()
        hl.fill.fore_color.rgb = RGBColor(255, 255, 255)
        hl.line.color.rgb = RGBColor.from_string(LACI)
        hl.line.width = Emu(113300)
        hl.shadow.inherit = False
        tb = self._kopya("TextBox 99")
        sd.yaz(tb, [f"**{metin}**"])
        sd.konum(tb, x=x + 1.9, y=y + 0.38, w=w - 1.9 - 0.3)
        return y + 2.75

    # -------------------------------------------------------------- metin
    def metin(self, x, y, w, metin, onek=None, hiza=None, pt=20, ad="metin"):
        tb = self._kopya("TextBox 100")
        if onek:
            sd.yaz(tb, [" " + metin], onek=onek, hiza=hiza, boyut=pt if pt != 20 else None)
            olc = onek + " " + metin
        else:
            sd.yaz(tb, [metin], hiza=hiza, boyut=pt if pt != 20 else None)
            olc = metin
        n = sd.satir_say(olc, pt, w)
        h = n * pt * 1.4 / 72 * 2.54
        sd.konum(tb, x=x, y=y, w=w, h=h)
        return y + h + 0.35

    def sekil_yazi(self, x, y, w, metin, tablo=False):
        if tablo:
            self.tablo_no += 1
            return self.metin(x, y, w, metin, onek=f"Tablo {self.tablo_no}.")
        self.sekil_no += 1
        return self.metin(x, y, w, metin, onek=f"Şekil {self.sekil_no}.")

    # -------------------------------------------------------------- kutular
    def kutu(self, x, y, w, h, dolgu=BANT, cizgi=None, yuvarlak=0.06):
        k = self.s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(int(x * CM)), Emu(int(y * CM)),
                                    Emu(int(w * CM)), Emu(int(h * CM)))
        k.adjustments[0] = yuvarlak
        if dolgu:
            k.fill.solid()
            k.fill.fore_color.rgb = RGBColor.from_string(dolgu)
        else:
            k.fill.background()
        if cizgi:
            k.line.color.rgb = RGBColor.from_string(cizgi)
            k.line.width = Emu(19050)
        else:
            k.line.fill.background()
        k.shadow.inherit = False
        return k

    def resim(self, ad, x, y, w, h, kenar=True):
        GECICI.mkdir(parents=True, exist_ok=True)
        im = Image.open(G / ad).convert("RGB")
        W, H = im.size
        oran = w / h
        if W / H > oran:
            nw = int(H * oran)
            x0 = (W - nw) // 2
            im = im.crop((x0, 0, x0 + nw, H))
        else:
            nh = int(W / oran)
            y0 = (H - nh) // 2
            im = im.crop((0, y0, W, y0 + nh))
        yol = GECICI / f"{Path(ad).stem}_{w:.1f}x{h:.1f}.png"
        im.save(yol)
        p = self.s.shapes.add_picture(str(yol), Emu(int(x * CM)), Emu(int(y * CM)), Emu(int(w * CM)), Emu(int(h * CM)))
        if kenar:
            p.line.color.rgb = RGBColor(255, 255, 255)
            p.line.width = Emu(38100)
        return y + h

    def harf(self, x, y, h):
        """Resim kosesine (a)/(b) etiketi."""
        k = self.s.shapes.add_shape(MSO_SHAPE.OVAL, Emu(int(x * CM)), Emu(int(y * CM)), Emu(int(1.3 * CM)),
                                    Emu(int(1.3 * CM)))
        k.fill.solid()
        k.fill.fore_color.rgb = RGBColor.from_string(LACI)
        k.line.color.rgb = RGBColor(255, 255, 255)
        k.shadow.inherit = False
        tf = k.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        r = tf.paragraphs[0].add_run()
        r.text = h
        r.font.size, r.font.bold, r.font.name = Pt(20), True, "Arial"
        r.font.color.rgb = RGBColor(255, 255, 255)
        from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE

    # -------------------------------------------------------------- akis (sablondaki 4 adim kutusu)
    def akis(self, x, y, olcek=1.0):
        """Sablon akisini (Adim etiketleri dahil, 21.42 x 4.06 cm) (x, y)'ye tasir."""
        self.akis_kullanildi = True
        x0, y0 = 19.39, 21.13
        for ad in self.akis_sekilleri:
            sh = sd.sekil(self.s, ad)
            sh.left = Emu(int((x + (sh.left / CM - x0) * olcek) * CM))
            sh.top = Emu(int((y + (sh.top / CM - y0) * olcek) * CM))
            if sh.shape_type == 6:
                sh.width = Emu(int(sh.width * olcek))
                sh.height = Emu(int(sh.height * olcek))
            else:
                sh.width = Emu(int(sh.width * olcek))
        ornek = sd.sekil(self.s, "TextBox 91")
        for i, (g, satirlar) in enumerate(zip(["Group 20", "Group 17", "Group 26", "Group 23"], sd.ADIMLAR)):
            k = sd.sekil(self.s, g)
            gx, gy, gw, gh = k.left / CM, k.top / CM, k.width / CM, k.height / CM
            sol = gx + (0.25 if i == 0 else 0.85) * olcek
            sag = gx + gw - (0.85 if i < 3 else 0.25) * olcek
            yeni = copy.deepcopy(ornek._element)
            c = yeni.find(".//{http://schemas.openxmlformats.org/presentationml/2006/main}cNvPr")
            c.set("id", str(self.yeni_id()))
            c.set("name", f"Adim{i + 1}Metin")
            self.s.shapes._spTree.append(yeni)
            tb = self.s.shapes[-1]
            sd.yaz(tb, [f"**{t}**" for t in satirlar], lnspc=24, renk=(LACI if i == 0 else "FFFFFF"))
            bd = tb._element.txBody.find(A + "bodyPr")
            for ch in list(bd):
                bd.remove(ch)
            bd.set("anchor", "ctr")
            sd.konum(tb, x=sol, y=gy, w=sag - sol, h=gh)
        return y + 4.06 * olcek + 0.4

    # -------------------------------------------------------------- tablo (sablon tablosu, baslik satiri icine yazilir)
    def tablo(self, x, y, w):
        self.tablo_kullanildi = True
        fr = sd.sekil(self.s, "Table 51")
        fr.left, fr.top = Emu(int(x * CM)), Emu(int(y * CM))
        tbl = fr.table
        for c in tbl.columns:
            c.width = Emu(int(w / 4 * CM))
        fr.width = Emu(int(w * CM))
        duz = etree.fromstring(etree.tostring(self.ornek["TextBox 98"])).find(".//" + A + "rPr")
        satirlar = [sd.TABLO_BASLIK] + sd.TABLO
        for i, satir in enumerate(satirlar):
            for j, deger in enumerate(satir):
                tc = tbl.cell(i, j)._tc
                p = tc.txBody.find(A + "p")
                p.find(A + "pPr").find(A + "lnSpc").find(A + "spcPts").set("val", "2400")
                for e in p.findall(A + "endParaRPr"):
                    p.remove(e)
                r = etree.SubElement(p, A + "r")
                rp = (sd.kalin_rpr if (j == 0 or i == 0) else sd.ince_rpr)(duz)
                rp.set("sz", "2000")
                if i == 0:
                    rp.find(A + "solidFill").find(A + "srgbClr").set("val", "FFFFFF")
                r.append(rp)
                etree.SubElement(r, A + "t").text = deger
                tcpr = tc.find(A + "tcPr")
                for m in ("marT", "marB"):
                    tcpr.set(m, "36000")
        return y + 4 * 1.05 + 0.4

    # -------------------------------------------------------------- grafik (sablondaki grafigin yerine yerel grafik)
    def grafik(self, x, y, w, h, baslik=True, yatay_lejant=False):
        cd = CategoryChartData()
        cd.categories = ["Düşük", "Orta", "Yüksek"]
        for ad, v in sd.GRAFIK.items():
            cd.add_series(ad, v)
        gf = self.s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Emu(int(x * CM)), Emu(int(y * CM)),
                                     Emu(int(w * CM)), Emu(int(h * CM)), cd)
        ch = gf.chart
        ch.font.size = Pt(18)
        ch.font.name = "Arial"
        ch.has_legend = True
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(18)
        ch.has_title = baslik
        if baslik:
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
        for ser, rk in zip(pl.series, sd.GRAFIK_RENK):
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
        return y + h

    # -------------------------------------------------------------- Tesekkur + Kaynakca cercevesi
    def tesekkur_kaynakca(self, x, y, w, h=None, kaynak_pt=15):
        ic = w - 0.9
        n_t = sd.satir_say(TESEKKUR, 20, ic)
        n_k = sum(sd.satir_say(k, kaynak_pt, ic) for k in sd.KAYNAKCA)
        gerek = 0.3 + 1.25 + n_t * 28 / 72 * 2.54 + 0.3 + 1.25 + n_k * kaynak_pt * 1.15 / 72 * 2.54 + 0.4
        h = max(h or 0, gerek)
        self.kutu(x, y, w, h, dolgu="FFFFFF", cizgi=LACI, yuvarlak=0.04)
        tb = self._kopya("TextBox 95")
        sd.yaz(tb, ["**Teşekkür**"])
        sd.konum(tb, x=x + 0.45, y=y + 0.3)
        yy = y + 0.3 + 1.25
        tb = self._kopya("TextBox 100")
        sd.yaz(tb, [TESEKKUR], hiza="l")
        sd.konum(tb, x=x + 0.45, y=yy, w=ic, h=n_t * 28 / 72 * 2.54)
        yy += n_t * 28 / 72 * 2.54 + 0.3
        tb = self._kopya("TextBox 95")
        sd.yaz(tb, ["**Kaynakça**"])
        sd.konum(tb, x=x + 0.45, y=yy)
        yy += 1.25
        tb = self._kopya("TextBox 98")
        sd.yaz(tb, sd.KAYNAKCA, boyut=kaynak_pt, lnspc=kaynak_pt * 1.15, hiza="l")
        sd.konum(tb, x=x + 0.45, y=yy, w=ic, h=n_k * kaynak_pt * 1.15 / 72 * 2.54)
        return y + h

    def tesekkur_kaynakca_yatay(self, x, y, w, kaynak_pt=15):
        """Tam genislik cerceve: solda Tesekkur, sagda Kaynakca."""
        tw = 12.5
        kx = x + tw + 1.0
        kw = x + w - kx - 0.45
        n_t = sd.satir_say(TESEKKUR, 20, tw)
        n_k = sum(sd.satir_say(k, kaynak_pt, kw) for k in sd.KAYNAKCA)
        h = 0.3 + 1.25 + max(n_t * 28 / 72 * 2.54, n_k * kaynak_pt * 1.15 / 72 * 2.54) + 0.4
        self.kutu(x, y, w, h, dolgu="FFFFFF", cizgi=LACI, yuvarlak=0.08)
        for bx, ad in ((x + 0.45, "Teşekkür"), (kx, "Kaynakça")):
            tb = self._kopya("TextBox 95")
            sd.yaz(tb, [f"**{ad}**"])
            sd.konum(tb, x=bx, y=y + 0.3)
        tb = self._kopya("TextBox 100")
        sd.yaz(tb, [TESEKKUR], hiza="l")
        sd.konum(tb, x=x + 0.45, y=y + 1.55, w=tw, h=n_t * 28 / 72 * 2.54)
        tb = self._kopya("TextBox 98")
        sd.yaz(tb, sd.KAYNAKCA, boyut=kaynak_pt, lnspc=kaynak_pt * 1.15, hiza="l")
        sd.konum(tb, x=kx, y=y + 1.55, w=kw, h=n_k * kaynak_pt * 1.15 / 72 * 2.54)
        return y + h

    # -------------------------------------------------------------- kaydet
    def kontrol(self, ad, alt):
        if alt > SAYFA_ALT + 0.05:
            self.uyari.append(f"{ad}: alt={alt:.2f} > {SAYFA_ALT}")

    def kaydet(self, ad):
        if not self.akis_kullanildi:
            for a in self.akis_sekilleri:
                sh = sd.sekil(self.s, a)
                sh._element.getparent().remove(sh._element)
        else:   # sablonun "Adim 1" kalibi da kullanildi; kalir
            pass
        if not self.tablo_kullanildi:
            sh = sd.sekil(self.s, "Table 51")
            sh._element.getparent().remove(sh._element)
        self.prs.core_properties.title = "Bitirme Projesi Posteri"
        self.prs.core_properties.author = "Yılmaz Berat Ürün"
        CIKTI.mkdir(exist_ok=True)
        yol = CIKTI / ad
        self.prs.save(yol)
        print("yazildi:", yol.name, "  UYARI:" if self.uyari else "", "; ".join(self.uyari))
        return yol


# ================================================================== olculer
X0, X1 = 1.5, 40.5            # govde sol/sag
TW = X1 - X0
UST = 10.7                    # Yazarlar bandinin altindan itibaren
KOR_ORAN = 4200 / 1200        # koridor.png en/boy
DIK_ORAN = 1300 / 3300        # koridor_dikey.png en/boy


def iki_sutun(sol_w, ara=1.2):
    return (X0, sol_w), (X0 + sol_w + ara, TW - sol_w - ara)


def kavsak_bandi(p, x, y, w, yazi_sag=False, oran=0.72, yazi_w=None):
    """Sablondaki Sekil bandi: acik mavi zemin, (a) gobek + (b) 3 kollu kavsak yan yana."""
    if yazi_sag:
        iw = (w - 1.8 - yazi_w) / 2
    else:
        iw = (w - 1.5) / 2
    ih = iw * oran
    p.kutu(x, y, w, ih + 1.0)
    p.resim("gobek.png", x + 0.5, y + 0.5, iw, ih)
    p.harf(x + 0.8, y + 0.8, "a")
    p.resim("uc_yol.png", x + 1.0 + iw, y + 0.5, iw, ih)
    p.harf(x + 1.3 + iw, y + 0.8, "b")
    if yazi_sag:
        tx = x + 1.5 + 2 * iw + 0.3
        p.sekil_yazi(tx, y + 0.7, x + w - tx - 0.5, KAVSAK_YAZI)
        return y + ih + 1.0 + 0.4
    return p.sekil_yazi(x + 0.3, y + ih + 1.3, w - 0.3, KAVSAK_YAZI)


def koridor_resmi(p, x, y, w, cerceve=True):
    h = w / KOR_ORAN
    if cerceve:
        p.kutu(x, y, w, h + 0.8)
        p.resim("koridor.png", x + 0.4, y + 0.4, w - 0.8, h - 0.8 / KOR_ORAN)
        y += h + 0.8 + 0.3
    else:
        y = p.resim("koridor.png", x, y, w, h) + 0.3
    return p.sekil_yazi(x + 0.3, y, w - 0.3, KORIDOR_YAZI)


# ================================================================== A) sablon duzeni + gorseller
def poster_1():
    """Sablonun yerlesimine en yakin: ust iki sutun (Ozet+Giris | Yontem + koridor), Bulgular (tablo + grafik),
    Sekil bandinda iki kavsak, Sonuc + Tesekkur/Kaynakca."""
    p = Poster()
    (lx, lw), (rx, rw) = iki_sutun(15.0)
    y = p.baslik(lx, UST, lw, "Özet")
    y = p.metin(lx + 0.4, y, lw - 0.4, OZET)
    y = p.baslik(lx, y + 0.1, lw, "Giriş")
    ysol = p.metin(lx + 0.4, y, lw - 0.4, GIRIS)
    y = p.baslik(rx, UST, rw, "Materyal ve Yöntem")
    y = p.metin(rx + 0.3, y, rw - 0.3, YONTEM)
    ysag = koridor_resmi(p, rx, y, rw, cerceve=False)
    y = max(ysol, ysag)
    y = p.baslik(X0 - 0.2, y, TW + 0.2, "Bulgular ve Tartışma")
    gx = 27.4
    ysol = p.metin(X0 + 0.4, y, gx - X0 - 1.0, BULGU)
    ysol = p.sekil_yazi(X0 + 0.4, ysol, gx - X0 - 1.0, TABLO_YAZI, tablo=True)
    ysol = p.tablo(X0 + 0.4, ysol, gx - X0 - 2.0)
    ysag = p.grafik(gx, y - 0.4, X1 - gx, 10.4)
    y = max(ysol, ysag) + 0.1
    y = kavsak_bandi(p, X0, y, TW, yazi_sag=True, yazi_w=13.5, oran=0.66)
    (lx, lw), (rx, rw) = iki_sutun(18.6)
    y2 = p.baslik(lx, y, lw, "Sonuç ve Öneriler")
    a1 = p.metin(lx + 0.3, y2, lw - 0.3, SONUC)
    a2 = p.tesekkur_kaynakca(rx, y + 0.2, rw)
    p.kontrol("alt", max(a1, a2))
    return p.kaydet("poster_A_sablon_gorselli.pptx")


# ================================================================== B) koridor manset
def poster_2():
    """Yazarlar bandinin altinda tam genislik koridor; iki sutun: (Ozet, Giris, Bulgular + tablo) |
    (Yontem, iki kavsak, Sonuc); altta yatay Tesekkur/Kaynakca cercevesi."""
    p = Poster()
    y = koridor_resmi(p, X0, UST, TW)
    (lx, lw), (rx, rw) = iki_sutun(19.0)
    y1 = p.baslik(lx, y, lw, "Özet")
    y1 = p.metin(lx + 0.4, y1, lw - 0.4, OZET)
    y1 = p.baslik(lx, y1 + 0.1, lw, "Giriş")
    y1 = p.metin(lx + 0.4, y1, lw - 0.4, GIRIS)
    y1 = p.baslik(lx, y1 + 0.1, lw, "Bulgular ve Tartışma")
    y1 = p.metin(lx + 0.4, y1, lw - 0.4, BULGU)
    y1 = p.sekil_yazi(lx + 0.4, y1, lw - 0.4, TABLO_YAZI, tablo=True)
    y1 = p.tablo(lx + 0.4, y1, lw - 0.6)
    y2 = p.baslik(rx, y, rw, "Materyal ve Yöntem")
    y2 = p.metin(rx + 0.3, y2, rw - 0.3, YONTEM)
    y2 = kavsak_bandi(p, rx, y2 + 0.1, rw)
    y2 = p.baslik(rx, y2 + 0.1, rw, "Sonuç ve Öneriler")
    y2 = p.metin(rx + 0.3, y2, rw - 0.3, SONUC)
    y = max(y1, y2) + 0.1
    a = p.tesekkur_kaynakca_yatay(X0, y, TW)
    p.kontrol("alt", a)
    return p.kaydet("poster_B_koridor_manset.pptx")


# ================================================================== C) dikey koridor seridi
def poster_3():
    """Sol kenarda dikey koridor seridi (Turgut Ozal ustte, Batipark altta); sagda bolumler,
    akis ve iki kavsak bandi; altta Sonuc + Tesekkur/Kaynakca."""
    p = Poster()
    sw = 9.6
    y = p.baslik(X0, UST, sw, "Koridor")
    ih = (sw - 0.6) / DIK_ORAN
    p.kutu(X0, y - 0.1, sw, ih + 0.6)
    p.resim("koridor_dikey.png", X0 + 0.3, y + 0.2, sw - 0.6, ih)
    ysol = p.sekil_yazi(X0 + 0.1, y + ih + 0.8, sw - 0.1, "Turgut Özal → Batıpark, 10 ışıklı kavşak (SUMO, 40. dk).")
    rx = X0 + sw + 1.0
    rw = X1 - rx
    cw = (rw - 1.0) / 2
    y1 = p.baslik(rx, UST, cw, "Özet")
    y1 = p.metin(rx + 0.3, y1, cw - 0.3, OZET)
    y2 = p.baslik(rx + cw + 1.0, UST, cw, "Giriş")
    y2 = p.metin(rx + cw + 1.3, y2, cw - 0.3, GIRIS)
    y = max(y1, y2)
    y = p.baslik(rx, y, rw, "Materyal ve Yöntem")
    y = p.metin(rx + 0.3, y, rw - 0.3, YONTEM)
    aw = 21.42
    p.akis(rx + 0.2, y + 0.1, olcek=1.0)
    p.sekil_yazi(rx + aw + 0.8, y + 0.4, rw - aw - 0.8, "Ajanın karar döngüsü.")
    y += 4.06 * aw / 21.42 + 0.5
    y = p.baslik(rx, y, rw, "Bulgular ve Tartışma")
    y = p.metin(rx + 0.3, y, rw - 0.3, BULGU)
    y = kavsak_bandi(p, rx, y, rw, oran=0.58)
    y0 = max(y, ysol)
    (lx, lw), (rx2, rw2) = iki_sutun(20.0)
    y2 = p.baslik(lx, y0, lw, "Sonuç ve Öneriler")
    a1 = p.metin(lx + 0.3, y2, lw - 0.3, SONUC)
    a2 = p.tesekkur_kaynakca(rx2, y0 + 0.2, rw2)
    p.kontrol("alt", max(a1, a2))
    return p.kaydet("poster_C_dikey_koridor.pptx")


# ================================================================== D) gorsel sutunu
def poster_4():
    """Sol sutunda bolumler sirasiyla (koridor Yontem icinde); sag sutun gorsel sutunu:
    gobek ve 3 kollu kavsak buyuk, alt alta; altinda grafik ve Tesekkur/Kaynakca."""
    p = Poster()
    (lx, lw), (rx, rw) = iki_sutun(22.4)
    y = p.baslik(lx, UST, lw, "Özet")
    y = p.metin(lx + 0.4, y, lw - 0.4, OZET)
    y = p.baslik(lx, y + 0.1, lw, "Giriş")
    y = p.metin(lx + 0.4, y, lw - 0.4, GIRIS)
    y = p.baslik(lx, y + 0.1, lw, "Materyal ve Yöntem")
    y = p.metin(lx + 0.4, y, lw - 0.4, YONTEM)
    y = koridor_resmi(p, lx, y, lw, cerceve=False)
    y = p.baslik(lx, y + 0.1, lw, "Bulgular ve Tartışma")
    y = p.metin(lx + 0.4, y, lw - 0.4, BULGU)
    y = p.baslik(lx, y + 0.1, lw, "Sonuç ve Öneriler")
    ysol = p.metin(lx + 0.4, y, lw - 0.4, SONUC)
    ih = (rw - 0.8) * 0.70
    yr = UST + 0.2
    p.kutu(rx, yr, rw, 2 * ih + 1.3)
    p.resim("gobek.png", rx + 0.4, yr + 0.4, rw - 0.8, ih)
    p.harf(rx + 0.7, yr + 0.7, "a")
    p.resim("uc_yol.png", rx + 0.4, yr + ih + 0.9, rw - 0.8, ih)
    p.harf(rx + 0.7, yr + ih + 1.2, "b")
    yr = p.sekil_yazi(rx + 0.2, yr + 2 * ih + 1.6, rw - 0.2, KAVSAK_YAZI)
    yr = p.grafik(rx, yr - 0.3, rw, 10.0) + 0.1
    a2 = p.tesekkur_kaynakca(rx, yr, rw)
    p.kontrol("alt", max(ysol, a2))
    return p.kaydet("poster_D_gorsel_sutunu.pptx")


# ================================================================== E) uc sutun
def poster_5():
    """Uc esit sutun: 1) Ozet, Giris, gobek  2) Yontem, 3 kollu kavsak  3) Bulgular, grafik, Sonuc,
    Tesekkur/Kaynakca. Ilk iki sutunun altinda koridor ve tablo."""
    p = Poster()
    g = 0.9
    cw = (TW - 2 * g) / 3
    xs = [X0, X0 + cw + g, X0 + 2 * (cw + g)]
    ih = cw * 0.72
    y = p.baslik(xs[0], UST, cw, "Özet")
    y = p.metin(xs[0] + 0.3, y, cw - 0.3, OZET)
    y = p.baslik(xs[0], y + 0.1, cw, "Giriş")
    y = p.metin(xs[0] + 0.3, y, cw - 0.3, GIRIS)
    p.resim("gobek.png", xs[0], y + 0.1, cw, ih)
    y1 = p.sekil_yazi(xs[0] + 0.2, y + ih + 0.4, cw - 0.2, GOBEK_YAZI)
    y = p.baslik(xs[1], UST, cw, "Yöntem")
    y = p.metin(xs[1] + 0.3, y, cw - 0.3, YONTEM)
    p.resim("uc_yol.png", xs[1], y + 0.1, cw, ih)
    y2 = p.sekil_yazi(xs[1] + 0.2, y + ih + 0.4, cw - 0.2, UC_YOL_YAZI)
    y = p.baslik(xs[2], UST, cw, "Bulgular")
    y = p.metin(xs[2] + 0.3, y, cw - 0.3, BULGU)
    y = p.grafik(xs[2], y - 0.3, cw, 9.6) + 0.2
    y = p.baslik(xs[2], y, cw, "Sonuç")
    y = p.metin(xs[2] + 0.3, y, cw - 0.3, SONUC)
    a3 = p.tesekkur_kaynakca(xs[2], y + 0.1, cw, kaynak_pt=14)
    y = max(y1, y2)
    w2 = 2 * cw + g
    y = koridor_resmi(p, X0, y, w2)
    y = p.sekil_yazi(X0 + 0.3, y, w2 - 0.3, TABLO_YAZI, tablo=True)
    a1 = p.tablo(X0 + 0.3, y, w2 - 0.6)
    p.kontrol("alt", max(a1, a3))
    return p.kaydet("poster_E_uc_sutun.pptx")


# ================================================================== disa aktarma (yalniz PDF)
ONIZLEME = os.environ.get("POSTER_ONIZLEME")      # verilirse kontrol icin PNG oraya yazilir (teslim degil)


def disa_aktar(yollar):
    satirlar = ["$pp = New-Object -ComObject PowerPoint.Application"]
    for y in yollar:
        pdf = y.with_suffix(".pdf")
        ek = ""
        if ONIZLEME:
            ek = f"; $d.Slides(1).Export('{Path(ONIZLEME) / (y.stem + '.png')}', 'PNG', 1240, 1754)"
        satirlar.append(f"$d = $pp.Presentations.Open('{y}', $true, $false, $false); "
                        f"$d.SaveAs('{pdf}', 32){ek}; $d.Close()")
    satirlar.append("$pp.Quit()")
    r = subprocess.run(["powershell", "-NoProfile", "-Command", "; ".join(satirlar)], capture_output=True, text=True)
    print("PDF:", "tamam" if r.returncode == 0 else r.stderr.strip()[:400])


if __name__ == "__main__":
    secim = [a for a in sys.argv[1:] if not a.startswith("-")] or ["1", "2", "3", "4", "5"]
    fonk = {"1": poster_1, "2": poster_2, "3": poster_3, "4": poster_4, "5": poster_5}
    yollar = [fonk[k]() for k in secim]
    if "--pdf-yok" not in sys.argv:
        disa_aktar(yollar)
