# -*- coding: utf-8 -*-
"""Sergi posterleri, ikinci yeni seri (F-J): kilavuzun izin verdigi en kucuk puntolar.
  bolum basliklari 25 pt (kilavuz: alt baslik 25-40), metin / sekil-tablo yazilari / tablo / grafik 18 pt
  (kilavuz: metin 18-26), kaynakca 15 pt (kilavuz: <= 18), ana baslik 48 pt (kilavuz: 48-80),
  isimler 21 pt kalin (kilavuz: <= 25). Bolum basligi sekilleri (yuvarlak + hap) 25 pt'ye oranli kucultulur.
Sablon ogeleri (logo, ust basliklar, Yazarlar bandi, akis kutulari, tablo bicimi, renkler) A-E serisindeki gibidir.
Daha uzun metinler ve ek gorseller (egitim egrisi, guvenlik tablosu) final rapordan alinmistir.

Calistirma:  py -3.12 poster/sergi_posterleri2.py        (PowerPoint varsa PDF de uretilir)
"""
import copy
import os
import sys
from pathlib import Path

from lxml import etree
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION, XL_MARKER_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Pt, Emu

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sablon_doldur as sd  # noqa: E402
import sergi_posterleri as sp  # noqa: E402

A, CM, LACI, BANT = sp.A, sp.CM, sp.LACI, sp.BANT
PT = 18                 # metin
LN = PT * 1.4           # satir araligi (sablondaki 20/28 orani)
BPT = 25                # bolum basligi
OLC = BPT / 35          # baslik sekli olcegi (sablon 35 pt)
KPT = 15                # kaynakca
SATIR = LN / 72 * 2.54  # cm


# ------------------------------------------------------------------ metinler (final rapordan)
OZET = ("Batıpark–Engiz koridorundaki (Atatürk Bulvarı, ~10,3 km) 10 ışıklı kavşak SUMO’da modellendi ve "
        "her kavşağa bir öğrenen ajan yerleştirildi. Geliştirilen **Kalkanlı Koridor DQN**, düşük trafikte koridor "
        "süresini sabit süreli programa göre **%22** kısalttı (Holm p = 0,001); sarısız geçiş ve acil duruş görülmedi.")
GIRIS = ("Sabit süreli ışıklar değişen talebe uyum sağlayamaz. Bekleme ödüllü ilk DQL denemesi süreyi kısalttı "
         "ancak kilitlenme, sarısız geçiş ve yan yol açlığı üretti. Amaç; koridoru hızlandıran, güvenli ve "
         "kurala değil öğrenmeye dayanan bir sinyal kontrolüdür.")
YONTEM = ("Ağ OpenStreetMap’ten türetildi; 5 kavşak göbek, 5’i üç yollu. Her kavşaktaki 2×128 nöronlu "
          "**Double DQN** (Python, PyTorch, TraCI) 10 s’de bir 3 yeşil fazdan birini seçer; faz en az 20 s yeşil "
          "kalır, her geçişte 5 s sarı yanar. Ödül; bekleme, basınç ve açlık terimlerinin birleşimidir. "
          "**Kalkan**, ≥90 s kırmızıda bekleyen araç varsa kararı değiştirir ve eğitimde de açıktır. 10 ajan "
          "aynı simülasyonda 30 bölüm birlikte eğitildi.")
BULGU = ("Ölçüt, koridoru baştan sona geçen aracın ağda geçirdiği süredir; üç trafik profili ve eğitimden ayrı 10 "
         "test tohumu kullanıldı. Düşük trafikte süre **20,5 → 15,9 dk** indi, ağ geneli gecikme 133 s’den 48 s’ye "
         "düştü. Düzeltilmiş talepte eğitilen model orta trafikte **%32** kazanç sağladı (Holm p = 0,002).")
GUVENLIK = ("DQL koşu başına 2087–3830 sarısız geçiş ve 35–65 acil duruş üretirken Kalkanlı Koridor DQN’de "
            "ikisi de sıfırdır. Kalkan kararların yalnız **%1,2–4,8**’ini değiştirdi; “yalnız kural” kontrolünde "
            "bu oran %14–15’tir: başarı öğrenmeden gelmektedir.")
EGITIM = ("Eğitim boyunca ağdaki ortalama seyahat süresi 296 s’den 99 s’ye indi, kalkan müdahalesi bölüm başına "
          "984’ten 59’a düştü.")
SONUC = ("Kalkanlı Koridor DQN güvenlik kurallarını bozmadan düşük trafikte koridor süresini %22, ağ geneli "
         "gecikmeyi %64 azalttı; kararların çoğunu ajanın kendisi verdi. Talep sentetik, sonuçlar simülasyondur; "
         "kalkan gerçek bir güvenlik garantisi değildir. Öneri: gerçek sayımla talep kalibrasyonu ve sergide "
         "kavşaklardaki bekleyen araç sayısının canlı gösterimi.")
TESEKKUR = sp.TESEKKUR
KAYNAKCA = [
    "Alshiekh M. ve ark. (2018). Safe reinforcement learning via shielding. AAAI-18.",
    "Lopez P. A. ve ark. (2018). Microscopic traffic simulation using SUMO. IEEE ITSC 2018.",
    "Mnih V. ve ark. (2015). Human-level control through deep RL. Nature, 518.",
    "van Hasselt H. ve ark. (2016). Deep RL with double Q-learning. AAAI-16.",
    "Varaiya P. (2013). Max pressure control of a network of signalized intersections. Transp. Res. C, 36.",
]

KORIDOR_YAZI = ("Turgut Özal–Batıpark koridoru ve 10 ışıklı kavşak, tepeden (SUMO). Işıklar 40. dakikada ana yol "
                "yönünün durumudur.")
KAVSAK_YAZI = ("Tepeden (SUMO, 40. dk): (a) Yenimahalle Göbeği, dönel kavşak; (b) Türkiş, 3 kollu kavşak. "
               "Durma çizgisindeki renk ışık durumudur.")
AKIS_YAZI = "Karar döngüsü: ajan faz önerir, kalkan denetler, ajan ödülden öğrenir."
TABLO1_YAZI = "Ortalama koridor süresi (dk, 10 test tohumu)."
TABLO2_YAZI = "Koşu başına güvenlik göstergeleri."
TABLO2 = [["Yöntem", "Sarısız geçiş", "Acil duruş", "Kalkan müdahalesi"],
          ["DQL", "2087–3830", "35–65", "–"],
          ["Yalnız kural", "0", "0", "%14–15"],
          ["Kalkanlı Koridor DQN", "0", "0", "%1,2–4,8"]]
GRAFIK_YAZI = "Üç trafik düzeyinde ortalama koridor süresi (dk)."
EGITIM_YAZI = "Eğitim eğrisi (30 bölüm): " + EGITIM

# Ek B: ana egitim kosusu
SEYAHAT = [295.77, 230.06, 182.39, 167.06, 161.29, 147.35, 147.17, 142.95, 132.40, 141.48, 127.95, 135.02,
           126.04, 111.91, 114.48, 117.74, 100.50, 106.60, 107.67, 104.46, 104.17, 103.74, 104.32, 102.16,
           104.12, 107.46, 100.78, 101.21, 105.33, 98.55]
KALKAN = [984, 942, 760, 593, 437, 319, 277, 274, 256, 202, 152, 163, 97, 116, 107, 131, 89, 85, 121, 98, 100,
          86, 52, 77, 86, 95, 101, 82, 58, 59]


# ================================================================== kilavuzun en kucuk puntolari
class KucukPoster(sp.Poster):
    def __init__(self):
        super().__init__()
        self.tablo_xml = copy.deepcopy(sd.sekil(self.s, "Table 51")._element)
        self.tablolar = 0
        self.tesekkur = TESEKKUR

    # -------------------------------------------------------------- bolum basligi (25 pt, sekil oranli)
    def baslik(self, x, y, w, metin):
        s = self.s
        d = 2.44 * OLC
        hh = 1.55 * OLC
        hap = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(int((x + d * 0.29) * CM)),
                                 Emu(int((y + (d - hh) / 2) * CM)), Emu(int((w - d * 0.29) * CM)), Emu(int(hh * CM)))
        hap.adjustments[0] = 0.5
        hap.fill.solid()
        hap.fill.fore_color.rgb = RGBColor.from_string(LACI)
        hap.line.fill.background()
        hap.shadow.inherit = False
        hl = s.shapes.add_shape(MSO_SHAPE.OVAL, Emu(int(x * CM)), Emu(int(y * CM)), Emu(int(d * CM)), Emu(int(d * CM)))
        hl.fill.solid()
        hl.fill.fore_color.rgb = RGBColor(255, 255, 255)
        hl.line.color.rgb = RGBColor.from_string(LACI)
        hl.line.width = Emu(int(113300 * OLC))
        hl.shadow.inherit = False
        tb = self._kopya("TextBox 99")
        sd.yaz(tb, [f"**{metin}**"], boyut=BPT, lnspc=BPT * 1.4)
        th = BPT * 1.4 / 72 * 2.54
        sd.konum(tb, x=x + d * 0.8, y=y + (d - th) / 2 + 0.02, w=w - d * 0.8 - 0.2, h=th)
        return y + d + 0.25

    # -------------------------------------------------------------- metin (18 pt)
    def metin(self, x, y, w, metin, onek=None, hiza=None, pt=PT, ad="metin"):
        tb = self._kopya("TextBox 100")
        if onek:
            sd.yaz(tb, [" " + metin], onek=onek, hiza=hiza, boyut=pt, lnspc=pt * 1.4)
            olc = onek + " " + metin
        else:
            sd.yaz(tb, [metin], hiza=hiza, boyut=pt, lnspc=pt * 1.4)
            olc = metin
        n = sd.satir_say(olc, pt, w)
        h = n * pt * 1.4 / 72 * 2.54
        sd.konum(tb, x=x, y=y, w=w, h=h)
        return y + h + 0.3

    # -------------------------------------------------------------- tablo (sablon tablosu, 18 pt; ikinci tablo kopya)
    def tablo(self, x, y, w, satirlar=None, genislik=None):
        satirlar = satirlar or [sd.TABLO_BASLIK] + sd.TABLO
        if self.tablolar == 0:
            fr = sd.sekil(self.s, "Table 51")
            self.tablo_kullanildi = True
        else:
            el = copy.deepcopy(self.tablo_xml)
            c = el.find(".//{http://schemas.openxmlformats.org/presentationml/2006/main}cNvPr")
            c.set("id", str(self.yeni_id()))
            c.set("name", f"Tablo {self.tablolar + 1}")
            self.s.shapes._spTree.append(el)
            fr = self.s.shapes[-1]
        self.tablolar += 1
        fr.left, fr.top = Emu(int(x * CM)), Emu(int(y * CM))
        tbl = fr.table
        genislik = genislik or [1] * len(satirlar[0])
        top = sum(genislik)
        for c, g in zip(tbl.columns, genislik):
            c.width = Emu(int(w * g / top * CM))
        fr.width = Emu(int(w * CM))
        duz = etree.fromstring(etree.tostring(self.ornek["TextBox 98"])).find(".//" + A + "rPr")
        for i, satir in enumerate(satirlar):
            for j, deger in enumerate(satir):
                tc = tbl.cell(i, j)._tc
                p = tc.txBody.find(A + "p")
                p.find(A + "pPr").find(A + "lnSpc").find(A + "spcPts").set("val", str(int(PT * 1.2 * 100)))
                for e in p.findall(A + "endParaRPr") + p.findall(A + "r"):
                    p.remove(e)
                r = etree.SubElement(p, A + "r")
                rp = (sd.kalin_rpr if (j == 0 or i == 0) else sd.ince_rpr)(duz)
                rp.set("sz", str(PT * 100))
                if i == 0:
                    rp.find(A + "solidFill").find(A + "srgbClr").set("val", "FFFFFF")
                r.append(rp)
                etree.SubElement(r, A + "t").text = deger
                tcpr = tc.find(A + "tcPr")
                for m in ("marT", "marB"):
                    tcpr.set(m, "30000")
        # yukseklik: her satirda en cok kayan hucreye gore (hucre ic boslugu ~0,47 cm)
        top_h = 0.0
        for i, satir in enumerate(satirlar):
            n = max(sd.satir_say(d, PT, w * g / top - 0.5, b=(i == 0 or j == 0))
                    for j, (d, g) in enumerate(zip(satir, genislik)))
            top_h += n * PT * 1.2 / 72 * 2.54 + 0.2
        return y + top_h + 0.4

    # -------------------------------------------------------------- grafikler (18 pt)
    def _eksen(self, ch, va_max, va_birim):
        va = ch.value_axis
        va.maximum_scale, va.minimum_scale, va.major_unit = va_max, 0, va_birim
        va.has_major_gridlines = True
        va.major_gridlines.format.line.color.rgb = RGBColor(0xD9, 0xD9, 0xD9)
        va.format.line.fill.background()
        va.tick_labels.font.size = Pt(PT)
        ch.category_axis.tick_labels.font.size = Pt(PT)
        ch.category_axis.format.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)

    def grafik(self, x, y, w, h, baslik=True, yatay_lejant=False):
        cd = CategoryChartData()
        cd.categories = ["Düşük", "Orta", "Yüksek"]
        for ad, v in sd.GRAFIK.items():
            cd.add_series(ad, v)
        gf = self.s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Emu(int(x * CM)), Emu(int(y * CM)),
                                     Emu(int(w * CM)), Emu(int(h * CM)), cd)
        ch = gf.chart
        ch.font.size = Pt(PT)
        ch.font.name = "Arial"
        ch.has_legend = True
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(PT)
        ch.has_title = baslik
        if baslik:
            ch.chart_title.text_frame.text = "Ortalama koridor süresi (dk)"
            tr = ch.chart_title.text_frame.paragraphs[0].runs[0]
            tr.font.size, tr.font.bold = Pt(PT), True
        pl = ch.plots[0]
        pl.gap_width, pl.overlap = 40, -8
        pl.has_data_labels = True
        pl.data_labels.font.size = Pt(PT)
        pl.data_labels.number_format = '0'
        pl.data_labels.number_format_is_linked = False
        pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
        for ser, rk in zip(pl.series, sd.GRAFIK_RENK):
            ser.format.fill.solid()
            ser.format.fill.fore_color.rgb = RGBColor.from_string(rk)
        self._eksen(ch, 60, 30 if h < 7.9 else 20)
        return y + h

    def egitim_grafik(self, x, y, w, h, tur="seyahat"):
        """Ek B: 30 bolumluk egitim egrisi (cizgi grafik)."""
        cd = CategoryChartData()
        cd.categories = [str(i) for i in range(1, 31)]
        if tur == "seyahat":
            cd.add_series("Ort. seyahat süresi (s)", SEYAHAT)
            renk, vmax, vb = "235C8D", 300, 100
        else:
            cd.add_series("Kalkan müdahalesi / bölüm", KALKAN)
            renk, vmax, vb = "E06A1F", 1000, 250
        gf = self.s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Emu(int(x * CM)), Emu(int(y * CM)),
                                     Emu(int(w * CM)), Emu(int(h * CM)), cd)
        ch = gf.chart
        ch.font.size = Pt(PT)
        ch.font.name = "Arial"
        ch.has_legend = False
        ch.has_title = True
        ch.chart_title.text_frame.text = list(cd._series)[0].name if hasattr(cd, "_series") else ""
        ch.chart_title.text_frame.text = ("Ort. seyahat süresi (s)" if tur == "seyahat"
                                          else "Kalkan müdahalesi / bölüm")
        tr = ch.chart_title.text_frame.paragraphs[0].runs[0]
        tr.font.size, tr.font.bold = Pt(PT), True
        ser = ch.plots[0].series[0]
        ser.format.line.color.rgb = RGBColor.from_string(renk)
        ser.format.line.width = Pt(3)
        ser.smooth = False
        ser.marker.style = XL_MARKER_STYLE.CIRCLE
        ser.marker.size = 6
        ser.marker.format.fill.solid()
        ser.marker.format.fill.fore_color.rgb = RGBColor.from_string(renk)
        ser.marker.format.line.color.rgb = RGBColor.from_string(renk)
        if h < 5.0:  # cok kisa grafikte yalniz 0 ve tepe
            vb = vmax
        elif h < 6.0:  # kisa grafikte eksen yazilari ust uste binmesin
            vb *= 2
        self._eksen(ch, vmax, vb)
        ca = ch.category_axis
        ca.tick_label_position  # noqa
        ca_el = ca._element
        # her 5 bolumde bir etiket
        from pptx.oxml.ns import qn
        for tag in ("c:tickLblSkip", "c:tickMarkSkip"):
            e = ca_el.find(qn(tag))
            if e is None:
                e = etree.SubElement(ca_el, qn(tag))
            e.set("val", "5")
        return y + h

    # -------------------------------------------------------------- Tesekkur + Kaynakca (18 / 25 / 15 pt)
    def tesekkur_kaynakca(self, x, y, w, h=None, kaynak_pt=KPT):
        ic = w - 0.9
        n_t = sd.satir_say(self.tesekkur, PT, ic)
        n_k = sum(sd.satir_say(k, kaynak_pt, ic) for k in KAYNAKCA)
        gerek = 0.3 + 1.2 + n_t * SATIR + 0.25 + 1.2 + n_k * kaynak_pt * 1.15 / 72 * 2.54 + 0.4
        h = max(h or 0, gerek)
        self.kutu(x, y, w, h, dolgu="FFFFFF", cizgi=LACI, yuvarlak=0.04)
        tb = self._kopya("TextBox 95")
        sd.yaz(tb, ["**Teşekkür**"], boyut=BPT, lnspc=BPT * 1.2)
        sd.konum(tb, x=x + 0.45, y=y + 0.3)
        yy = y + 0.3 + 1.2
        tb = self._kopya("TextBox 100")
        sd.yaz(tb, [self.tesekkur], hiza="l", boyut=PT, lnspc=LN)
        sd.konum(tb, x=x + 0.45, y=yy, w=ic, h=n_t * SATIR)
        yy += n_t * SATIR + 0.25
        tb = self._kopya("TextBox 95")
        sd.yaz(tb, ["**Kaynakça**"], boyut=BPT, lnspc=BPT * 1.2)
        sd.konum(tb, x=x + 0.45, y=yy)
        yy += 1.2
        tb = self._kopya("TextBox 98")
        sd.yaz(tb, KAYNAKCA, boyut=kaynak_pt, lnspc=kaynak_pt * 1.15, hiza="l")
        sd.konum(tb, x=x + 0.45, y=yy, w=ic, h=n_k * kaynak_pt * 1.15 / 72 * 2.54)
        return y + h

    def tesekkur_kaynakca_yatay(self, x, y, w, kaynak_pt=KPT, tw=11.0):
        kx = x + tw + 1.0
        kw = x + w - kx - 0.45
        n_t = sd.satir_say(self.tesekkur, PT, tw)
        n_k = sum(sd.satir_say(k, kaynak_pt, kw) for k in KAYNAKCA)
        h = 0.3 + 1.2 + max(n_t * SATIR, n_k * kaynak_pt * 1.15 / 72 * 2.54) + 0.4
        self.kutu(x, y, w, h, dolgu="FFFFFF", cizgi=LACI, yuvarlak=0.06)
        for bx, ad in ((x + 0.45, "Teşekkür"), (kx, "Kaynakça")):
            tb = self._kopya("TextBox 95")
            sd.yaz(tb, [f"**{ad}**"], boyut=BPT, lnspc=BPT * 1.2)
            sd.konum(tb, x=bx, y=y + 0.3)
        tb = self._kopya("TextBox 100")
        sd.yaz(tb, [self.tesekkur], hiza="l", boyut=PT, lnspc=LN)
        sd.konum(tb, x=x + 0.45, y=y + 1.5, w=tw, h=n_t * SATIR)
        tb = self._kopya("TextBox 98")
        sd.yaz(tb, KAYNAKCA, boyut=kaynak_pt, lnspc=kaynak_pt * 1.15, hiza="l")
        sd.konum(tb, x=kx, y=y + 1.5, w=kw, h=n_k * kaynak_pt * 1.15 / 72 * 2.54)
        return y + h

    def harf(self, x, y, h):
        k = self.s.shapes.add_shape(MSO_SHAPE.OVAL, Emu(int(x * CM)), Emu(int(y * CM)), Emu(int(1.1 * CM)),
                                    Emu(int(1.1 * CM)))
        k.fill.solid()
        k.fill.fore_color.rgb = RGBColor.from_string(LACI)
        k.line.color.rgb = RGBColor(255, 255, 255)
        k.shadow.inherit = False
        tf = k.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        r = tf.paragraphs[0].add_run()
        r.text = h
        r.font.size, r.font.bold, r.font.name = Pt(PT), True, "Arial"
        r.font.color.rgb = RGBColor(255, 255, 255)
        from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE

    def akis(self, x, y, olcek=1.0):
        """Sablon akisi; adim metinleri 18 pt."""
        alt = super().akis(x, y, olcek)
        for i in range(4):
            tb = sd.sekil(self.s, f"Adim{i + 1}Metin")
            for r in tb._element.iter(A + "rPr"):
                r.set("sz", str(PT * 100))
        for ad in ("TextBox 91", "TextBox 92", "TextBox 93", "TextBox 94"):
            for r in sd.sekil(self.s, ad)._element.iter(A + "rPr"):
                r.set("sz", str(PT * 100))
        return alt


# ================================================================== ortak bloklar
X0, X1, TW, UST = sp.X0, sp.X1, sp.TW, 10.6
KOR_ORAN, DIK_ORAN = sp.KOR_ORAN, sp.DIK_ORAN


def kavsak_bandi(p, x, y, w, oran=0.66, yazi_sag=None, yazi=KAVSAK_YAZI):
    if yazi_sag:
        iw = (w - 1.8 - yazi_sag) / 2
    else:
        iw = (w - 1.5) / 2
    ih = iw * oran
    p.kutu(x, y, w, ih + 1.0)
    p.resim("gobek.png", x + 0.5, y + 0.5, iw, ih)
    p.harf(x + 0.75, y + 0.75, "a")
    p.resim("uc_yol.png", x + 1.0 + iw, y + 0.5, iw, ih)
    p.harf(x + 1.25 + iw, y + 0.75, "b")
    if yazi_sag:
        tx = x + 1.5 + 2 * iw + 0.3
        p.sekil_yazi(tx, y + 0.6, x + w - tx - 0.5, yazi)
        return y + ih + 1.0 + 0.35
    return p.sekil_yazi(x + 0.2, y + ih + 1.25, w - 0.2, yazi)


def kavsak_dikey(p, x, y, w, oran=0.66):
    """(a) ve (b) alt alta, mavi bant icinde."""
    iw = w - 1.0
    ih = iw * oran
    p.kutu(x, y, w, 2 * ih + 1.4)
    p.resim("gobek.png", x + 0.5, y + 0.5, iw, ih)
    p.harf(x + 0.75, y + 0.75, "a")
    p.resim("uc_yol.png", x + 0.5, y + 0.9 + ih, iw, ih)
    p.harf(x + 0.75, y + 1.15 + ih, "b")
    return p.sekil_yazi(x + 0.2, y + 2 * ih + 1.65, w - 0.2, KAVSAK_YAZI)


def koridor(p, x, y, w, cerceve=True, yazi=KORIDOR_YAZI):
    h = w / KOR_ORAN
    if cerceve:
        p.kutu(x, y, w, h + 0.7)
        p.resim("koridor.png", x + 0.35, y + 0.35, w - 0.7, h - 0.7 / KOR_ORAN)
        y += h + 0.7 + 0.3
    else:
        y = p.resim("koridor.png", x, y, w, h) + 0.3
    return p.sekil_yazi(x + 0.2, y, w - 0.2, yazi)


def egitim_cifti(p, x, y, w, h=7.0):
    gw = (w - 0.6) / 2
    p.egitim_grafik(x, y, gw, h, "seyahat")
    p.egitim_grafik(x + gw + 0.6, y, gw, h, "kalkan")
    return p.sekil_yazi(x + 0.2, y + h + 0.2, w - 0.2, EGITIM_YAZI)


def guvenlik(p, x, y, w, metin=True):
    if metin:
        y = p.metin(x + 0.3, y, w - 0.3, GUVENLIK)
    y = p.sekil_yazi(x + 0.3, y, w - 0.3, TABLO2_YAZI, tablo=True)
    return p.tablo(x + 0.3, y, w - 0.5, TABLO2, genislik=[2.1, 1.4, 1.1, 1.6])


def tablo1(p, x, y, w):
    y = p.sekil_yazi(x + 0.3, y, w - 0.3, TABLO1_YAZI, tablo=True)
    return p.tablo(x + 0.3, y, w - 0.5, genislik=[1.15, 1.0, 1.3, 1.0])


def bolum(p, x, y, w, ad, metin):
    y = p.baslik(x, y, w, ad)
    return p.metin(x + 0.3, y, w - 0.3, metin)


def son(p, ad):
    return p.kaydet(ad)


def sutunlar(n, ara=0.9):
    cw = (TW - (n - 1) * ara) / n
    return [X0 + i * (cw + ara) for i in range(n)], cw


# ================================================================== F) sablon duzeni, zengin
def poster_f():
    """Sablon sirasi: ust iki sutun (Ozet+Giris | Yontem + koridor), Bulgular (metin, tablo, guvenlik | grafik),
    Sekil bandinda iki kavsak, Sonuc + Tesekkur/Kaynakca."""
    p = KucukPoster()
    lw = 15.4
    rx, rw = X0 + lw + 1.0, TW - lw - 1.0
    a = bolum(p, X0, UST, lw, "Özet", OZET)
    a = bolum(p, X0, a, lw, "Giriş", GIRIS)
    b = bolum(p, rx, UST, rw, "Materyal ve Yöntem", YONTEM)
    b = koridor(p, rx, b, rw, cerceve=False)
    y = p.baslik(X0, max(a, b), TW, "Bulgular ve Tartışma")
    lw2 = 24.0
    rx2, rw2 = X0 + lw2 + 0.8, TW - lw2 - 0.8
    a = p.metin(X0 + 0.3, y, lw2 - 0.3, BULGU)
    a = tablo1(p, X0, a, lw2)
    a = p.metin(X0 + 0.3, a, lw2 - 0.3, GUVENLIK)
    b = p.grafik(rx2, y - 0.2, rw2, 9.6)
    y = max(a, b) + 0.1
    y = kavsak_bandi(p, X0, y, TW, oran=0.44, yazi_sag=11.0)
    lw3 = 18.8
    a = bolum(p, X0, y, lw3, "Sonuç ve Öneriler", SONUC)
    b = p.tesekkur_kaynakca(X0 + lw3 + 0.8, y + 0.1, TW - lw3 - 0.8)
    p.kontrol("alt", max(a, b))
    return son(p, "poster_F_sablon_zengin.pptx")


# ================================================================== G) uc sutun, metin agirlikli
def poster_g():
    """Uc sutun: 1) Ozet, Giris, Yontem  2) Bulgular, grafik, tablo, guvenlik  3) iki kavsak alt alta, Sonuc;
    altta koridor + guvenlik tablosu ve Tesekkur/Kaynakca."""
    p = KucukPoster()
    xs, cw = sutunlar(3)
    a = bolum(p, xs[0], UST, cw, "Özet", OZET)
    a = bolum(p, xs[0], a, cw, "Giriş", GIRIS)
    a = bolum(p, xs[0], a, cw, "Materyal ve Yöntem", YONTEM)
    b = bolum(p, xs[1], UST, cw, "Bulgular ve Tartışma", BULGU)
    b = p.grafik(xs[1], b - 0.2, cw, 8.4) + 0.2
    b = tablo1(p, xs[1], b, cw)
    b = p.metin(xs[1] + 0.3, b, cw - 0.3, GUVENLIK)
    c = kavsak_dikey(p, xs[2], UST, cw, oran=0.66)
    c = bolum(p, xs[2], c, cw, "Sonuç ve Öneriler", SONUC)
    y = max(a, b)
    w2 = 2 * cw + 0.9
    k = koridor(p, X0, y, w2)
    k = p.sekil_yazi(X0 + 0.3, k, w2 - 0.3, TABLO2_YAZI, tablo=True)
    k = p.tablo(X0 + 0.3, k, w2 - 0.6, TABLO2, genislik=[2.1, 1.4, 1.1, 1.6])
    t = p.tesekkur_kaynakca(xs[2], c + 0.1, cw, kaynak_pt=14)
    p.kontrol("alt", max(k, t))
    return son(p, "poster_G_uc_sutun_metin.pptx")


# ================================================================== H) dikey koridor seridi, zengin
def poster_h():
    """Solda dikey koridor ve altinda iki kavsak; sagda Ozet|Giris, Yontem + akis, Bulgular, iki tablo yan yana,
    Sonuc ve yatay Tesekkur/Kaynakca."""
    p = KucukPoster()
    sw = 9.4
    y = p.baslik(X0, UST, sw, "Koridor")
    ih = (sw - 0.6) / DIK_ORAN
    p.kutu(X0, y - 0.1, sw, ih + 0.6)
    p.resim("koridor_dikey.png", X0 + 0.3, y + 0.2, sw - 0.6, ih)
    s1 = p.sekil_yazi(X0 + 0.1, y + ih + 0.7, sw - 0.1, "Turgut Özal → Batıpark, 10 ışıklı kavşak (SUMO, 40. dk).")
    s1 = kavsak_dikey(p, X0, s1 + 0.1, sw, oran=0.66)
    rx = X0 + sw + 0.9
    rw = X1 - rx
    cw = (rw - 0.9) / 2
    a = bolum(p, rx, UST, cw, "Özet", OZET)
    b = bolum(p, rx + cw + 0.9, UST, cw, "Giriş", GIRIS)
    y = max(a, b)
    y = bolum(p, rx, y, rw, "Materyal ve Yöntem", YONTEM)
    p.akis(rx + 0.2, y + 0.05, olcek=1.0)
    p.sekil_yazi(rx + 21.9, y + 0.3, rw - 21.9, "Ajanın karar döngüsü.")
    y += 4.06 + 0.45
    y = bolum(p, rx, y, rw, "Bulgular ve Tartışma", BULGU + " " + GUVENLIK)
    a = tablo1(p, rx, y, cw)
    b = p.sekil_yazi(rx + cw + 0.6, y, cw - 0.3, TABLO2_YAZI, tablo=True)
    b = p.tablo(rx + cw + 0.6, b, cw - 0.3, TABLO2, genislik=[2.05, 1.45, 1.05, 1.6])
    y = max(a, b)
    y = bolum(p, rx, y, rw, "Sonuç ve Öneriler", SONUC)
    t = p.tesekkur_kaynakca_yatay(rx, y + 0.05, rw, tw=9.5, kaynak_pt=14)
    p.kontrol("alt", max(t, s1))
    return son(p, "poster_H_dikey_koridor_zengin.pptx")


# ================================================================== I) sag gorsel sutunu, zengin
def poster_i():
    """Sol genis sutunda tum bolumler (koridor Yontem icinde); sag sutunda iki kavsak alt alta, grafik,
    Tesekkur/Kaynakca."""
    p = KucukPoster()
    lw = 23.4
    rx, rw = X0 + lw + 1.0, TW - lw - 1.0
    a = bolum(p, X0, UST, lw, "Özet", OZET)
    a = bolum(p, X0, a, lw, "Giriş", GIRIS)
    a = bolum(p, X0, a, lw, "Materyal ve Yöntem", YONTEM)
    a = koridor(p, X0, a, lw, cerceve=False)
    a = bolum(p, X0, a, lw, "Bulgular ve Tartışma", BULGU)
    a = p.metin(X0 + 0.3, a, lw - 0.3, GUVENLIK)
    a = bolum(p, X0, a, lw, "Sonuç ve Öneriler", SONUC)
    b = kavsak_dikey(p, rx, UST, rw, oran=0.62)
    b = p.grafik(rx, b - 0.2, rw, 8.6) + 0.2
    b = p.tesekkur_kaynakca(rx, b, rw, kaynak_pt=14)
    p.kontrol("alt", max(a, b))
    return son(p, "poster_I_gorsel_sutunu_zengin.pptx")


# ================================================================== J) koridor manset, zengin
def poster_j():
    """Ustte tam genislik koridor; iki sutun: (Ozet, Giris, Yontem) | (Bulgular, tablo, iki kavsak);
    altta Sonuc + Tesekkur/Kaynakca."""
    p = KucukPoster()
    y = koridor(p, X0, UST, TW)
    lw = 19.0
    rx, rw = X0 + lw + 1.0, TW - lw - 1.0
    a = bolum(p, X0, y, lw, "Özet", OZET)
    a = bolum(p, X0, a, lw, "Giriş", GIRIS)
    a = bolum(p, X0, a, lw, "Materyal ve Yöntem", YONTEM)
    b = bolum(p, rx, y, rw, "Bulgular ve Tartışma", BULGU)
    b = tablo1(p, rx, b, rw)
    b = kavsak_bandi(p, rx, b, rw, oran=0.66)
    y = max(a, b)
    a = bolum(p, X0, y, lw, "Sonuç ve Öneriler", SONUC)
    b = p.tesekkur_kaynakca(rx, y + 0.1, rw)
    p.kontrol("alt", max(a, b))
    return son(p, "poster_J_koridor_manset_zengin.pptx")


if __name__ == "__main__":
    fonk = {"f": poster_f, "g": poster_g, "h": poster_h, "i": poster_i, "j": poster_j}
    secim = [a.lower() for a in sys.argv[1:] if not a.startswith("-")] or list(fonk)
    yollar = [fonk[k]() for k in secim]
    if "--pdf-yok" not in sys.argv:
        sp.disa_aktar(yollar)
