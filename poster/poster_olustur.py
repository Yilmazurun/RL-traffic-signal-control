"""Bitirme proje sergisi posterleri (70 x 100 cm, dikey) -> poster/

SAMU 2025 poster kilavuzu ve sablonuna gore 4 farkli tasarim uretir:
  poster_1_sablon.pptx    sablonun yerlesimine birebir sadik
  poster_2_koridor.pptx   koridor semasi ve yontem dongusu odakli
  poster_3_sayilar.pptx   buyuk sayilar, ag mimarisi, ag geneli etkiler
  poster_4_once_sonra.pptx sorun / cozum karsilastirmasi, GA grafigi

Kilavuz: ana baslik 48-80 pt kalin, alt baslik 25-40 pt, metin 18-26 pt,
isimler <= 25 pt kalin, kaynakca <= 18 pt, kenar boslugu >= 2 cm.
Sayilar analiz/sonuclar/final_ozet_ve_farklar.csv (final test) ile ayni.

  py -3.12 poster/poster_olustur.py
"""
import copy
import re
from pathlib import Path

from PIL import Image, ImageFont
from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Cm, Pt, Emu

BURASI = Path(__file__).resolve().parent
KOK = BURASI.parent
GORSEL = BURASI / "gorseller"
GORSEL.mkdir(exist_ok=True)

# ---------------------------------------------------------------- bilgiler
BASLIK = "SAMSUN BATIPARK–ENGİZ KORİDORUNDA PEKİŞTİRMELİ ÖĞRENME İLE TRAFİK IŞIĞI KONTROLÜ"
OGRENCILER = ["Yılmaz Berat ÜRÜN"]          # alfabetik sirada
DANISMAN = "[Unvanı Adı SOYADI]"

# ---------------------------------------------------------------- renkler (sablondan)
LACI = RGBColor(0x23, 0x5C, 0x8D)      # sablonun ana mavisi
ORTA = RGBColor(0x35, 0x85, 0xC1)      # sablon grafik mavisi
ACIKM = RGBColor(0x53, 0x9D, 0xCD)     # sablon sekil 2 bandi
BUZ = RGBColor(0xE8, 0xF1, 0xF9)       # acik zemin
BUZ2 = RGBColor(0xD3, 0xE5, 0xF3)
GRI = RGBColor(0x8C, 0x8C, 0x8C)
ACIK_GRI = RGBColor(0xC4, 0xC4, 0xC4)
KOYU_GRI = RGBColor(0x5F, 0x5F, 0x5F)
YAZI = RGBColor(0x1E, 0x1E, 0x1E)
YAZI2 = RGBColor(0x55, 0x55, 0x55)
TURUNCU = RGBColor(0xE0, 0x6A, 0x1F)
TURUNCU_ACIK = RGBColor(0xFD, 0xEB, 0xDD)
YESIL = RGBColor(0x2E, 0x8B, 0x57)
BEYAZ = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Arial"

W, H = 70.0, 100.0
M = 2.5                     # kenar boslugu (kilavuz: en az 2 cm)
IC_W = W - 2 * M

# ---------------------------------------------------------------- veriler (final test)
PROFIL = ["Düşük", "Orta", "Yüksek"]
# koridorda (agda) gecen sure, dk
SURE = {
    "Sabit süreli": [20.5, 42.8, 51.5],
    "Yeşil dalga": [23.7, 44.1, 51.7],
    "DQL + güvenlik katmanı": [27.4, 55.4, 52.1],
    "Kalkanlı Koridor DQN": [15.9, 38.7, 46.0],
    "Düzeltilmiş talepte eğitim": [19.8, 29.1, 46.3],
}
# tum araclarin ortalama gecikmesi, s
GECIKME = {
    "Sabit süreli": [132.9, 229.8, 309.1],
    "Kalkanlı Koridor DQN": [47.8, 223.5, 315.3],
    "Düzeltilmiş talepte eğitim": [54.1, 133.8, 288.0],
}
# kalkanin ajan kararini degistirme orani, %
MUDAHALE = {
    "Yalnız kural": [14.1, 14.0, 15.4],
    "Max-Pressure + kalkan": [9.8, 10.5, 12.0],
    "DQL + güvenlik katmanı": [6.6, 5.1, 7.8],
    "Kalkanlı Koridor DQN": [1.2, 2.7, 4.8],
}
# sabit sureliye gore fark (s): ort, alt, ust, Holm p
FARK = {
    "Kalkanlı Koridor DQN (eski talep, t1)": [(-272.8, -372.7, -173.0, "0,001"),
                                              (-246.5, -787.3, 294.3, "1,000"),
                                              (-332.6, -571.4, -93.7, "0,117")],
    "Düzeltilmiş talepte eğitim (3 eğitim ort.)": [(-83.7, -159.1, -8.3, "0,070"),
                                                   (-837.2, -1072.8, -601.5, "0,002"),
                                                   (-279.4, -419.4, -139.5, "0,030")],
}

KAYNAKLAR = [
    "Mnih, V. ve ark. (2015). Human-level control through deep reinforcement learning. Nature, 518, 529–533.",
    "van Hasselt, H., Guez, A., Silver, D. (2016). Deep reinforcement learning with double Q-learning. AAAI-16.",
    "Wei, H. ve ark. (2019a). PressLight: Learning max pressure control to coordinate traffic signals in arterial network. KDD ’19, 1290–1298.",
    "Wei, H. ve ark. (2019b). CoLight: Learning network-level cooperation for traffic signal control. CIKM ’19, 1913–1922.",
    "Alshiekh, M. ve ark. (2018). Safe reinforcement learning via shielding. AAAI-18, 2669–2678.",
    "Lopez, P. A. ve ark. (2018). Microscopic traffic simulation using SUMO. IEEE ITSC 2018, 2575–2582.",
    "OpenStreetMap katkıcıları. Harita verisi, ODbL lisansı. https://www.openstreetmap.org",
]

# ---------------------------------------------------------------- ortak metinler
OZET = ("Samsun’daki 10,3 km’lik Batıpark–Engiz koridorunun 10 sinyalize kavşağı SUMO simülatöründe modellendi ve "
        "her kavşağa bir Derin Q-Ağı (Double DQN) ajanı yerleştirildi. Önerilen **Kalkanlı Koridor DQN**; duran ve "
        "hareketli araçları, kırmızı süresini ve komşu kavşak kuyruğunu gören bir durum, bekleme + basınç + açlık "
        "cezalarından oluşan birleşik bir ödül ve uzun süre kırmızıda kalan yöne yeşil veren bir güvenlik kalkanı kullanır. "
        "Eğitimden ayrı 10 test senaryosunda düşük trafikte koridor süresi sabit süreli ışıklara göre **%22** kısaldı "
        "(20,5 → 15,9 dk); düzeltilmiş talepte eğitilen modeller orta trafikte **%32** kazanç sağladı. "
        "Sarısız geçiş ve acil duruş hiç görülmedi.")

GIRIS = ("Ana arterlerde sabit süreli trafik ışıkları değişen talebe uyum sağlayamaz; kuyruk ve gecikme oluşur. "
         "Pekiştirmeli öğrenme (PÖ) ile ışıklar trafikten öğrenerek uyarlanabilir. Ancak yalnız bekleme süresini "
         "ödüllendiren bir ajan ortalamada hızlı görünse de güvensiz davranış öğrenebilir: ön ölçümde böyle bir "
         "DQL modelinde **kilitlenme** (bir kavşakta 52 dk bekleme), senaryo başına **82 acil duruş** ve **187 takılan araç** "
         "saptandı. Amaç, güvenlik kurallarına uyan ve başarısını kurala değil kendi öğrenmesine borçlu olan, "
         "koridor farkındalıklı bir ajan geliştirmektir.")

YONTEM = ("Koridor ağı OpenStreetMap verisinden SUMO 1.26 ile oluşturuldu. Ajanlar Python ve PyTorch ile yazıldı, "
          "simülasyonla TraCI üzerinden haberleşir. Her kavşaktaki 2 × 128 nöronlu ağ 10 s’de bir 3 yeşil faz arasından "
          "seçim yapar; her geçişte 5 s sarı yanar. 10 ajan aynı simülasyonda 30 bölüm × 19.000 s birlikte eğitildi.")

BULGU = ("Ana ölçüt, koridoru baştan sona geçen test araçlarının ağda geçirdiği süredir. Düşük trafikte Kalkanlı "
         "Koridor DQN sabit programa göre **272,8 s** daha hızlıdır (%95 GA −372,7 … −173,0; Holm p = 0,001); tüm "
         "ağdaki araç gecikmesi 132,9 s’den 47,8 s’ye iner. Orta trafikte eski talepte eğitilen modelde fark "
         "gösterilemedi; düzeltilmiş talepte yeniden eğitilen modeller **837 s** kazanç sağladı (Holm p = 0,002). "
         "Kalkan, ajan kararlarının yalnız **%1,2–4,8**’ine müdahale etti.")

SINIR = ("Talep sentetiktir ve tüm sonuçlar SUMO simülasyonudur; gerçek sahada denenmemiştir. "
         "Yüksek trafikte sonuç eğitime bağlıdır.")
ONERI = ("Sergi görünümünde her kavşakta o anda bekleyen araç sayısının canlı gösterilmesi; böylece izleyici "
         "yapay zekânın hangi yönde kuyruğu erittiğini doğrudan görebilecek.")


# ================================================================ yardimcilar
def rgb_hex(c):
    return str(c)


TASMA = []


def sinir(x, y, w, h, ne):
    """Kilavuz: her kenarda en az 2 cm bosluk; negatif boyut dosyayi bozar."""
    if w <= 0 or h <= 0 or x < 2.0 - 1e-6 or y < 2.0 - 1e-6 or x + w > W - 2.0 + 1e-6 or y + h > H - 2.0 + 1e-6:
        TASMA.append((round(x, 1), round(y, 1), round(w, 1), round(h, 1), str(ne)[:40]))


def yeni_sunum():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Cm(W), Cm(H)
    s = prs.slides.add_slide(prs.slide_layouts[6])
    return prs, s


def kutu(s, x, y, w, h, dolgu=None, cizgi=None, kalinlik=2, sekil=MSO_SHAPE.RECTANGLE, yuvarlak=None, ad=None):
    h = max(h, 0.5)
    if y > 17.2 or x > 0.1:
        sinir(x, y, w, h, ad or "kutu")
    sh = s.shapes.add_shape(sekil, Cm(x), Cm(y), Cm(w), Cm(h))
    if dolgu is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = dolgu
    if cizgi is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = cizgi
        sh.line.width = Pt(kalinlik)
    if yuvarlak is not None:
        sh.adjustments[0] = yuvarlak
    sh.shadow.inherit = False
    if ad:
        sh.name = ad
    return sh


def _runlar(p, metin, boyut, renk, kalin, font, italik=False):
    # **kalin** isaretlemesi
    for i, parca in enumerate(re.split(r"\*\*", metin)):
        if not parca:
            continue
        r = p.add_run()
        r.text = parca
        f = r.font
        f.size = Pt(boyut)
        f.name = font
        f.bold = kalin or (i % 2 == 1)
        f.italic = italik
        f.color.rgb = renk


def _madde(p, sembol="•", girinti=0.9):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(Cm(girinti)))
    pPr.set("indent", str(-Cm(girinti)))
    for e in pPr.findall(qn("a:buNone")):
        pPr.remove(e)
    bf = etree.SubElement(pPr, qn("a:buFont"))
    bf.set("typeface", "Arial")
    bc = etree.SubElement(pPr, qn("a:buChar"))
    bc.set("char", sembol)


_FONTLAR = {}


def _font(kalin):
    if kalin not in _FONTLAR:
        _FONTLAR[kalin] = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf" if kalin else
                                             "C:/Windows/Fonts/arial.ttf", 200)
    return _FONTLAR[kalin]


def olc(paragraflar, w, boyut=22, satir=1.1, aralik=8, kalin=False):
    """Metnin PowerPoint'te kaplayacagi yuksekligi (cm) Arial olculeriyle tahmin eder."""
    if isinstance(paragraflar, str):
        paragraflar = [paragraflar]
    top = 0.0
    for i, oge in enumerate(paragraflar):
        metin, sec = (oge, {}) if isinstance(oge, str) else oge
        b = sec.get("boyut", boyut)
        kal = sec.get("kalin", kalin)
        genislik = w - (sec.get("girinti", 0.9) if sec.get("madde") else 0)
        f = _font(kal)
        olcek = b / 200 * 0.03528 * 0.97      # 200 px'lik font -> cm (PowerPoint biraz dar dizer)
        satirlar = 0
        for parca in metin.replace("**", "").split("\n"):
            gen = 0.0
            satirlar += 1
            for kelime in parca.split(" "):
                k = f.getlength(kelime + " ") * olcek * (1.04 if "**" in metin else 1.0)
                if gen + k - f.getlength(" ") * olcek > genislik and gen > 0:
                    satirlar += 1
                    gen = k
                else:
                    gen += k
        top += satirlar * b * 1.17 * satir * 0.03528
        if i > 0:
            top += sec.get("once", aralik) * 0.03528
    return top + 0.15


def yazi(s, x, y, w, h, paragraflar, boyut=22, renk=YAZI, kalin=False, hiza=PP_ALIGN.LEFT, font=FONT,
         dikey=MSO_ANCHOR.TOP, aralik=8, satir=1.1, kenar=0, ad=None):
    """paragraflar: str veya liste. Liste ogesi str ya da (str, {secenek}).
    secenekler: boyut, renk, kalin, madde, hiza, italik, once"""
    if h is None:
        h = olc(paragraflar, w - 2 * kenar, boyut, satir, aralik, kalin)
    sinir(x, y, w, h, paragraflar)
    h = max(h, 1.0)
    tb = s.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h))
    tb.alt = y + h
    if ad:
        tb.name = ad
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = tf.margin_right = Cm(kenar)
    tf.margin_top = tf.margin_bottom = Cm(0)
    tf.vertical_anchor = dikey
    if isinstance(paragraflar, str):
        paragraflar = [paragraflar]
    for i, oge in enumerate(paragraflar):
        metin, sec = (oge, {}) if isinstance(oge, str) else oge
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = sec.get("hiza", hiza)
        p.line_spacing = satir
        if i > 0:
            p.space_before = Pt(sec.get("once", aralik))
        _runlar(p, metin, sec.get("boyut", boyut), sec.get("renk", renk), sec.get("kalin", kalin), font,
                sec.get("italik", False))
        if sec.get("madde"):
            _madde(p, sec.get("sembol", "•"), sec.get("girinti", 0.9))
    return tb


def bolum(s, x, y, w, ad, numara=None, boy=2.35):
    """Sablonun bolum basligi: koyu mavi hap + solda beyaz ici kalin halkali daire."""
    cap = boy * 1.55
    kutu(s, x + cap * 0.45, y + (cap - boy) / 2, w - cap * 0.45, boy, dolgu=LACI,
         sekil=MSO_SHAPE.ROUNDED_RECTANGLE, yuvarlak=0.5, ad=f"Baslik {ad}")
    d = kutu(s, x, y, cap, cap, dolgu=BEYAZ, cizgi=LACI, kalinlik=13, sekil=MSO_SHAPE.OVAL, ad=f"Daire {ad}")
    if numara is not None:
        tf = d.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _runlar(p, str(numara), 36, LACI, True, FONT)
    yazi(s, x + cap + 0.3, y + (cap - boy) / 2, w - cap - 0.6, boy, [(ad, {"hiza": PP_ALIGN.CENTER})],
         boyut=38, renk=BEYAZ, kalin=True, dikey=MSO_ANCHOR.MIDDLE)
    return y + cap + 0.6


def ust_bolum(s):
    """Sablonun ust kismi: logo, universite/fakulte, baslik, Yazarlar bandi."""
    s.shapes.add_picture(str(BURASI / "logo.png"), Cm(M), Cm(2.2), Cm(10.0), Cm(10.0))
    yazi(s, 14.5, 2.2, W - 14.5 - M, 4.4,
         [("SAMSUN ÜNİVERSİTESİ", {}), ("BİLGİSAYAR VE BİLİŞİM BİLİMLERİ FAKÜLTESİ", {}),
          ("BİTİRME PROJE SERGİSİ", {})],
         boyut=34, kalin=True, hiza=PP_ALIGN.CENTER, aralik=0, satir=1.0, renk=YAZI)
    yazi(s, 14.5, 6.9, W - 14.5 - M, 6.6, BASLIK, boyut=56, kalin=True, renk=LACI, hiza=PP_ALIGN.CENTER,
         dikey=MSO_ANCHOR.MIDDLE, satir=0.95)
    kutu(s, 0, 14.4, W, 2.7, dolgu=LACI, ad="Yazarlar bandi")
    yazi(s, M, 14.4, 11, 2.7, "Yazarlar", boyut=40, renk=BEYAZ, font="Times New Roman", dikey=MSO_ANCHOR.MIDDLE)
    isimler = "   ·   ".join(OGRENCILER) + f"          Danışman: {DANISMAN}"
    yazi(s, 14.5, 14.4, W - 14.5 - M, 2.7, isimler, boyut=25, kalin=True, renk=BEYAZ, dikey=MSO_ANCHOR.MIDDLE)
    return 18.6


def resim(s, yol, x, y, w=None, h=None):
    a = {}
    if w:
        a["width"] = Cm(w)
    if h:
        a["height"] = Cm(h)
    return s.shapes.add_picture(str(yol), Cm(x), Cm(y), **a)


def ok(s, x1, y1, x2, y2, renk=YAZI2, kalinlik=4, bas=True):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Cm(x1), Cm(y1), Cm(x2), Cm(y2))
    c.line.color.rgb = renk
    c.line.width = Pt(kalinlik)
    if bas:
        ln = c.line._get_or_add_ln()
        t = etree.SubElement(ln, qn("a:tailEnd"))
        t.set("type", "triangle")
        t.set("w", "med")
        t.set("len", "med")
    return c


def cizgi(s, x1, y1, x2, y2, renk=ACIK_GRI, kalinlik=1):
    return ok(s, x1, y1, x2, y2, renk, kalinlik, bas=False)


def grafik(s, x, y, w, h, tur, kategoriler, seriler, renkler, baslik=None, eksen=None, bicim="0.0",
           yazi_boyut=20, etiket_boyut=18, gosterge=True, eksen_max=None, bosluk=60, ust_uste=0):
    cd = CategoryChartData()
    cd.categories = kategoriler
    for ad, deger in seriler.items():
        cd.add_series(ad, deger)
    gf = s.shapes.add_chart(tur, Cm(x), Cm(y), Cm(w), Cm(h), cd)
    ch = gf.chart
    ch.font.size = Pt(yazi_boyut)
    ch.font.name = FONT
    ch.font.color.rgb = YAZI
    ch.has_title = bool(baslik)
    if baslik:
        ch.chart_title.text_frame.text = baslik
        r = ch.chart_title.text_frame.paragraphs[0].runs[0]
        r.font.size = Pt(22)
        r.font.bold = True
        r.font.color.rgb = YAZI
    ch.has_legend = gosterge
    if gosterge:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(yazi_boyut)
    plot = ch.plots[0]
    plot.gap_width = bosluk
    plot.overlap = ust_uste
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format = bicim
    dl.number_format_is_linked = False
    dl.font.size = Pt(etiket_boyut)
    dl.font.color.rgb = YAZI
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    for seri, renk in zip(plot.series, renkler):
        seri.format.fill.solid()
        seri.format.fill.fore_color.rgb = renk
    va = ch.value_axis
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = RGBColor(0xE3, 0xE3, 0xE3)
    va.format.line.fill.background()
    va.tick_labels.font.size = Pt(18)
    va.tick_labels.font.color.rgb = YAZI2
    if eksen_max:
        va.maximum_scale = eksen_max
    va.minimum_scale = 0
    if eksen:
        va.has_title = True
        va.axis_title.text_frame.text = eksen
        r = va.axis_title.text_frame.paragraphs[0].runs[0]
        r.font.size = Pt(18)
        r.font.bold = False
        r.font.color.rgb = YAZI2
    ca = ch.category_axis
    ca.tick_labels.font.size = Pt(yazi_boyut)
    ca.format.line.color.rgb = ACIK_GRI
    ca.has_major_gridlines = False
    return ch


def tablo(s, x, y, w, satirlar, genislik, boyut=20, satir_h=1.45, baslik_renk=ORTA, vurgu=None):
    t = s.shapes.add_table(len(satirlar), len(satirlar[0]), Cm(x), Cm(y), Cm(w), Cm(satir_h * len(satirlar))).table
    for j, g in enumerate(genislik):
        t.columns[j].width = Cm(g)
    for i, sat in enumerate(satirlar):
        t.rows[i].height = Cm(satir_h)
        for j, deger in enumerate(sat):
            c = t.cell(i, j)
            c.margin_left = c.margin_right = Cm(0.3)
            c.margin_top = c.margin_bottom = Cm(0.1)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            bas = i == 0
            vur = vurgu is not None and i in vurgu
            _runlar(p, deger, boyut, BEYAZ if bas else YAZI, bas or vur, FONT)
            c.fill.solid()
            c.fill.fore_color.rgb = baslik_renk if bas else (BUZ2 if vur else (BEYAZ if i % 2 else BUZ))
    return t


def sekil_yazisi(s, x, y, w, h, etiket, metin, boyut=20, renk=YAZI):
    return yazi(s, x, y, w, h, f"**{etiket}** {metin}", boyut=boyut, renk=renk)


def kaynakca(s, x, y, w, h, boyut=16, numarali=True, kaynaklar=KAYNAKLAR):
    satirlar = [(f"[{i + 1}] {k}" if numarali else k, {}) for i, k in enumerate(kaynaklar)]
    return yazi(s, x, y, w, h, satirlar, boyut=boyut, aralik=4, renk=YAZI2, satir=1.0)


def kirp(ad, kutu_, cikti):
    yol = KOK / "gorsel" / "kontrol" / ad
    if not yol.exists():
        yol = KOK / "rapor_kaynaklari" / "final_gorseller" / ad
    im = Image.open(yol).convert("RGB").crop(kutu_)
    im.save(GORSEL / cikti)
    return GORSEL / cikti


def sayi_kart(s, x, y, w, h, sayi, aciklama, renk=LACI, zemin=BUZ, sayi_boyut=80, acik_boyut=22):
    kutu(s, x, y, w, h, dolgu=zemin, sekil=MSO_SHAPE.ROUNDED_RECTANGLE, yuvarlak=0.08)
    yazi(s, x + 0.8, y + 0.6, w - 1.6, 3.6, sayi, boyut=sayi_boyut, kalin=True, renk=renk, dikey=MSO_ANCHOR.MIDDLE)
    yazi(s, x + 0.8, y + 4.4, w - 1.6, h - 4.8, aciklama, boyut=acik_boyut, renk=YAZI, satir=1.05)


def kaydet(prs, ad):
    prs.core_properties.title = "Bitirme Projesi Posteri – " + BASLIK.title()
    prs.core_properties.author = OGRENCILER[0]
    yol = BURASI / ad
    prs.save(yol)
    print("yazildi:", yol)
    for t in TASMA:
        print("  TASMA:", t)
    TASMA.clear()


# ================================================================ cizimler
KAVSAK = [("Atakum Lisesi", "g"), ("Yeşilyurt AVM", "g"), ("Mimar Sinan", "u"), ("Türkiş", "u"),
          ("Ömürevleri", "u"), ("Atakent", "u"), ("Yenimahalle", "g"), ("Pelitköy", "g"),
          ("Körfez", "u"), ("Turgut Özal", "g")]


def koridor_semasi(s, x, y, w, boyut=20, etiket=""):
    """Batipark -> Engiz koridoru: 10 kavsak, gobek = daire, uc yollu = ucgen."""
    orta_y = y + 3.2
    bas_x, son_x = x + 5.2, x + w - 5.0
    ok(s, bas_x - 1.0, orta_y, son_x + 1.4, orta_y, renk=GRI, kalinlik=10)
    yazi(s, x, orta_y - 0.9, 3.9, 1.8, "Batıpark", boyut=boyut + 2, kalin=True, hiza=PP_ALIGN.RIGHT,
         dikey=MSO_ANCHOR.MIDDLE)
    yazi(s, son_x + 1.6, orta_y - 0.9, x + w - son_x - 1.6, 1.8, "Engiz", boyut=boyut + 2, kalin=True, dikey=MSO_ANCHOR.MIDDLE)
    adim = (son_x - bas_x) / 9
    for i, (ad, tip) in enumerate(KAVSAK):
        cx = bas_x + i * adim
        r = 0.85
        sek = MSO_SHAPE.OVAL if tip == "g" else MSO_SHAPE.ISOSCELES_TRIANGLE
        kutu(s, cx - r, orta_y - r, 2 * r, 2 * r, dolgu=BEYAZ, cizgi=ORTA, kalinlik=6, sekil=sek)
        yukari = i % 2 == 0
        ty = orta_y - 3.2 if yukari else orta_y + 1.3
        yazi(s, cx - 3.4, ty, 6.8, 1.9, [(f"{i + 1}. {ad}", {"hiza": PP_ALIGN.CENTER})], boyut=boyut,
             dikey=MSO_ANCHOR.BOTTOM if yukari else MSO_ANCHOR.TOP)
    # gosterge
    gy = orta_y + 3.7
    yazi(s, x + 0.3, gy - 0.2, w - 26.0, 1.4, etiket, boyut=boyut, renk=YAZI2, dikey=MSO_ANCHOR.MIDDLE)
    lx = x + w - 24.5
    kutu(s, lx, gy, 1.0, 1.0, dolgu=BEYAZ, cizgi=ORTA, kalinlik=4, sekil=MSO_SHAPE.OVAL)
    yazi(s, lx + 1.3, gy - 0.2, 11, 1.4, "Göbek (dönel) kavşak", boyut=boyut - 1, renk=YAZI2, dikey=MSO_ANCHOR.MIDDLE)
    kutu(s, lx + 13.5, gy, 1.0, 1.0, dolgu=BEYAZ, cizgi=ORTA, kalinlik=4, sekil=MSO_SHAPE.ISOSCELES_TRIANGLE)
    yazi(s, lx + 14.8, gy - 0.2, w - (lx - x) - 14.8, 1.4, "Üç yollu kavşak", boyut=boyut - 1, renk=YAZI2,
         dikey=MSO_ANCHOR.MIDDLE)
    return gy + 1.3


def dongu_semasi(s, x, y, w, kutu_h=4.2):
    """SUMO -> ajan -> kalkan -> isik, odul geri beslemesi."""
    adlar = [("Trafik\n(SUMO + TraCI)", GRI), ("Yapay zekâ ajanı\n(Double DQN)", ORTA),
             ("Kalkan\n(güvenlik kuralı)", LACI), ("Trafik ışığı\n(5 s sarı)", KOYU_GRI)]
    oklar = ["durum", "önerilen\neylem", "uygulanan\neylem"]
    bos = 3.4
    kw = (w - 3 * bos) / 4
    for i, (ad, renk) in enumerate(adlar):
        kx = x + i * (kw + bos)
        k = kutu(s, kx, y, kw, kutu_h, dolgu=renk, sekil=MSO_SHAPE.ROUNDED_RECTANGLE, yuvarlak=0.15)
        satirlar = ad.split("\n")
        yazi(s, kx + 0.2, y, kw - 0.4, kutu_h, [(satirlar[0], {"hiza": PP_ALIGN.CENTER}),
                                                (satirlar[1], {"hiza": PP_ALIGN.CENTER, "boyut": 19, "kalin": False})],
             boyut=22, kalin=True, renk=BEYAZ, dikey=MSO_ANCHOR.MIDDLE, aralik=2)
        if i < 3:
            ok(s, kx + kw + 0.2, y + kutu_h / 2, kx + kw + bos - 0.2, y + kutu_h / 2, kalinlik=5)
            yazi(s, kx + kw - 0.3, y - 2.4, bos + 0.6, 2.2, [(oklar[i].replace("\n", " "), {"hiza": PP_ALIGN.CENTER})],
                 boyut=18, renk=YAZI2, dikey=MSO_ANCHOR.BOTTOM, satir=0.95)
    # geri besleme
    alt = y + kutu_h + 1.6
    ilk_x = x + kw / 2
    son_x = x + 3 * (kw + bos) + kw / 2
    cizgi(s, son_x, y + kutu_h, son_x, alt, renk=YAZI2, kalinlik=5)
    cizgi(s, son_x, alt, ilk_x, alt, renk=YAZI2, kalinlik=5)
    ok(s, ilk_x, alt, ilk_x, y + kutu_h + 0.1, kalinlik=5)
    yazi(s, x + kw, alt + 0.3, w - 2 * kw, 1.4,
         [("ödül = bekleme + basınç + açlık + faz değiştirme cezası", {"hiza": PP_ALIGN.CENTER})],
         boyut=20, renk=YAZI2)
    return alt + 1.9


def ag_mimarisi(s, x, y, w, h):
    """Durum vektoru -> 128 -> 128 -> 3 eylem (vektor cizim)."""
    katmanlar = [(8, GRI, "Durum\n15–23 giriş"), (10, ORTA, "Gizli katman\n128 · ReLU"),
                 (10, ORTA, "Gizli katman\n128 · ReLU"), (3, LACI, "Eylem\nQ değerleri")]
    etiket_h = 3.0
    ust, alt = y + 0.4, y + h - etiket_h - 0.4
    xs = [x + 1.5 + i * (w - 3.0) / 3 for i in range(4)]
    konum = []
    for (n, renk, _), cx in zip(katmanlar, xs):
        ys = [ust + (alt - ust) * (k + 0.5) / n for k in range(n)]
        konum.append([(cx, yy) for yy in ys])
    for a, b in zip(konum, konum[1:]):
        for (x1, y1) in a:
            for (x2, y2) in b:
                cizgi(s, x1, y1, x2, y2, renk=RGBColor(0xCF, 0xE0, 0xF2), kalinlik=0.75)
    r = 0.55
    for (n, renk, ad), nokta, cx in zip(katmanlar, konum, xs):
        for (px, py) in nokta:
            kutu(s, px - r, py - r, 2 * r, 2 * r, dolgu=BEYAZ, cizgi=renk, kalinlik=4, sekil=MSO_SHAPE.OVAL)
        a, b = ad.split("\n")
        yazi(s, cx - 3.6, alt + 1.0, 7.2, etiket_h, [(a, {"hiza": PP_ALIGN.CENTER, "kalin": True}),
                                                     (b, {"hiza": PP_ALIGN.CENTER})], boyut=19, aralik=0)
    eylemler = ["ana yol yeşil", "dönüş / 2. faz", "yan yol / 3. faz"]
    for (px, py), e in zip(konum[3], eylemler):
        yazi(s, px + 0.9, py - 0.7, 7.5, 1.4, e, boyut=18, renk=YAZI2, dikey=MSO_ANCHOR.MIDDLE)


def orman_grafigi(s, x, y, w, h, boyut=19):
    """Sabit sureliye gore fark ve %95 GA (negatif = daha hizli), vektor cizim."""
    sol_etiket = 6.0
    sag_etiket = 7.5
    gx, gw = x + sol_etiket, w - sol_etiket - sag_etiket
    eks_min, eks_max = -1200, 400
    sx = lambda v: gx + (v - eks_min) / (eks_max - eks_min) * gw
    ust = y + 0.5
    satir = (h - 4.6) / 3
    renkler = [ACIKM, LACI]
    for t in range(-1200, 401, 400):
        cizgi(s, sx(t), ust, sx(t), ust + 3 * satir, renk=RGBColor(0xE6, 0xE6, 0xE6), kalinlik=1)
        yazi(s, sx(t) - 2, ust + 3 * satir + 0.2, 4, 1.0,
             [(f"{t:+d}".replace("-", "−").replace("+0", "0"), {"hiza": PP_ALIGN.CENTER})], boyut=17, renk=YAZI2)
    cizgi(s, sx(0), ust - 0.2, sx(0), ust + 3 * satir, renk=YAZI, kalinlik=2.5)
    yazi(s, gx, ust + 3 * satir + 1.3, gw, 1.0,
         [("Sabit süreliye göre fark (s)  ·  ← daha hızlı     daha yavaş →", {"hiza": PP_ALIGN.CENTER})],
         boyut=18, renk=YAZI2)
    for i, profil in enumerate(PROFIL):
        cy = ust + satir * (i + 0.5)
        yazi(s, x, cy - 0.8, sol_etiket - 0.4, 1.6, profil + " trafik", boyut=boyut + 1, kalin=True,
             dikey=MSO_ANCHOR.MIDDLE)
        if i:
            cizgi(s, x, ust + satir * i, x + w, ust + satir * i, renk=RGBColor(0xEE, 0xEE, 0xEE), kalinlik=1)
        for j, (ad, renk) in enumerate(zip(FARK, renkler)):
            ort, lo, hi, p = FARK[ad][i]
            yy = cy + (j - 0.5) * 1.35
            cizgi(s, sx(lo), yy, sx(hi), yy, renk=renk, kalinlik=7)
            r = 0.45
            kutu(s, sx(ort) - r, yy - r, 2 * r, 2 * r, dolgu=renk, cizgi=BEYAZ, kalinlik=2, sekil=MSO_SHAPE.OVAL)
            yildiz = " *" if p not in ("1,000", "0,117", "0,070") else ""
            yazi(s, x + w - sag_etiket + 0.3, yy - 0.6, sag_etiket, 1.2,
                 f"{ort:,.0f}".replace(",", ".").replace("-", "−") + f" s  (p={p}){yildiz}",
                 boyut=17, renk=renk if j else ORTA, dikey=MSO_ANCHOR.MIDDLE, kalin=bool(yildiz))
    # gosterge
    gy = y + h - 1.2
    for j, (ad, renk) in enumerate(zip(FARK, renkler)):
        gx0 = x + j * w / 2
        cizgi(s, gx0 + 0.2, gy + 0.5, gx0 + 1.6, gy + 0.5, renk=renk, kalinlik=7)
        yazi(s, gx0 + 2.0, gy - 0.1, w / 2 - 2.2, 1.2, ad, boyut=17, renk=YAZI, dikey=MSO_ANCHOR.MIDDLE)




# ================================================================ akis yerlesimi
B = 23          # ana metin punto
K = 20          # kucuk metin / sekil yazisi punto
KUTU_ARA = 1.0  # bloklar arasi temel bosluk (cm)


def kaydet_veya_olc(prs, ad, alt, kaydet_):
    if kaydet_:
        kaydet(prs, ad)
        print(f"  alt kenar: {alt:.1f} cm (sinir {H - M:.1f})")
    else:
        TASMA.clear()
    return alt


def doldur(f):
    """Once bos olcum yapar, kalan dikey boslugu bolum aralarina dagitip yeniden uretir."""
    alt, n = f(0.0, False)
    ek = max(0.0, (H - M - alt) / n)
    f(ek, True)


# ================================================================ POSTER 1 — sablona sadik
def poster_1(ek=0.0, kaydet_=True):
    prs, s = yeni_sunum()
    y0 = ust_bolum(s) + ek * 0.5
    sol_w = 27.0
    sag_x = M + sol_w + 2.0
    sag_w = W - M - sag_x
    # sol: ozet + giris
    y = bolum(s, M, y0, sol_w, "Özet")
    y = yazi(s, M + 0.3, y, sol_w - 0.3, None, OZET, boyut=B, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    y = bolum(s, M, y + KUTU_ARA + ek, sol_w, "Giriş")
    sol_alt = yazi(s, M + 0.3, y, sol_w - 0.3, None, GIRIS, boyut=B, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    # sag: yontem + adim akisi
    y = bolum(s, sag_x, y0, sag_w, "Materyal ve Yöntem")
    y = yazi(s, sag_x + 0.3, y, sag_w - 0.3, None, YONTEM, boyut=B, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    y = yazi(s, sag_x + 0.3, y + 1.0, sag_w - 0.3, None, "**Şekil 1.** Yöntemin adımları: ağdan final teste.",
             boyut=K).alt
    renkler = [RGBColor(0x9C, 0xCB, 0xEA), ACIKM, ORTA, LACI]
    adimlar = [("Ağ ve talep", "OpenStreetMap → SUMO ağı; düşük / orta / yüksek sentetik talep profili"),
               ("Durum ve ödül", "Duran / hareketli araç, kırmızı yaşı, komşu kuyruk; ödül: bekleme + basınç + açlık"),
               ("Kalkanlı eğitim", "≥ 90 s kırmızı + bekleyen araç → yeşil; 10 ajan aynı simülasyonda"),
               ("Final test", "3 trafik profili × 10 test senaryosu; %95 GA, Holm düzeltmesi")]
    ab = 1.0
    aw = (sag_w - 3 * ab) / 4
    ay = y + 0.8
    acik_h = max(olc(ac, aw, K, 1.03) for _, ac in adimlar)
    for i, ((ad, ac), renk) in enumerate(zip(adimlar, renkler)):
        ax = sag_x + i * (aw + ab)
        yazi(s, ax, ay, aw, 1.2, [(f"Adım {i + 1}", {"hiza": PP_ALIGN.CENTER})], boyut=B, kalin=True)
        kutu(s, ax, ay + 1.5, aw, 3.6, dolgu=renk, sekil=MSO_SHAPE.ROUNDED_RECTANGLE, yuvarlak=0.3)
        yazi(s, ax + 0.2, ay + 1.5, aw - 0.4, 3.6, [(ad, {"hiza": PP_ALIGN.CENTER})], boyut=22, kalin=True,
             renk=YAZI if i == 0 else BEYAZ, dikey=MSO_ANCHOR.MIDDLE)
        yazi(s, ax, ay + 5.5, aw, acik_h, ac, boyut=K, renk=YAZI2, satir=1.03)
        if i < 3:
            ok(s, ax + aw + 0.08, ay + 3.3, ax + aw + ab - 0.08, ay + 3.3, renk=ACIKM, kalinlik=6)
    sag_alt = ay + 5.5 + acik_h
    # kullanilan yazilim ve veri
    cy = yazi(s, sag_x + 0.3, sag_alt + 1.0, sag_w, None, "Kullanılan yazılım ve veri", boyut=22, kalin=True,
              renk=LACI).alt + 0.4
    cipler = ["SUMO 1.26 + TraCI", "Python · PyTorch", "OpenStreetMap", "Double DQN"]
    cw_ = (sag_w - 3 * 0.8) / 4
    for i, c in enumerate(cipler):
        cx = sag_x + i * (cw_ + 0.8)
        kutu(s, cx, cy, cw_, 2.2, dolgu=BUZ, cizgi=ACIKM, kalinlik=2, sekil=MSO_SHAPE.ROUNDED_RECTANGLE,
             yuvarlak=0.5)
        yazi(s, cx, cy, cw_, 2.2, [(c, {"hiza": PP_ALIGN.CENTER})], boyut=19, kalin=True, renk=LACI,
             dikey=MSO_ANCHOR.MIDDLE)
    sag_alt = cy + 2.2
    # bulgular
    y = bolum(s, M, max(sol_alt, sag_alt) + KUTU_ARA + ek, IC_W, "Bulgular ve Tartışma")
    tw = 36.0
    by = y
    y = yazi(s, M + 0.3, y, tw, None, BULGU, boyut=B, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    y = yazi(s, M + 0.3, y + 1.0, tw, None,
             "**Tablo 1.** Koridorda geçen ortalama süre ve sabit süreliye göre fark.", boyut=K).alt
    tablo(s, M + 0.3, y + 0.4, tw, [
        ["Trafik", "Sabit (dk)", "Önerilen (dk)", "Fark (s)", "Holm p"],
        ["Düşük", "20,5", "15,9", "−272,8", "0,001"],
        ["Orta*", "42,8", "29,1", "−837,2", "0,002"],
        ["Yüksek*", "51,5", "46,3", "−279,4", "0,030"]], [6.6, 7.2, 8.6, 7.4, 6.2], boyut=21, satir_h=1.6)
    y = yazi(s, M + 0.3, y + 0.4 + 6.4 + 0.3, tw, None,
             "* Düzeltilmiş talepte eğitilen 3 modelin ortalaması (7 test senaryosu)", boyut=18, renk=YAZI2).alt
    gx = M + tw + 1.5
    grafik(s, gx, by - 0.4, W - M - gx, y - by + 0.4, XL_CHART_TYPE.COLUMN_CLUSTERED, PROFIL,
           {"Sabit süreli": SURE["Sabit süreli"],
            "Kalkanlı Koridor DQN": SURE["Kalkanlı Koridor DQN"],
            "Düzeltilmiş talepte eğitim": SURE["Düzeltilmiş talepte eğitim"]},
           [ACIK_GRI, ORTA, LACI], baslik="Koridor süresi (dk)", eksen_max=60, bosluk=50, etiket_boyut=18,
           yazi_boyut=19)
    # sekil 2 bandi
    sy = y + KUTU_ARA + ek
    resim_w = 14.2
    resim_h = resim_w * 400 / 800
    band_h = resim_h + 2.0
    kutu(s, M, sy, IC_W, band_h, dolgu=ACIKM)
    kesitler = [("yesilyurt_avm_kavsak.png", (380, 120, 1180, 520), "p1_yesilyurt.png"),
                ("turgut_ozal_kavsak.png", (295, 80, 1095, 480), "p1_turgut.png"),
                ("atakent_kavsak.png", (300, 60, 1100, 460), "p1_atakent.png")]
    for i, (ad, kk, cik) in enumerate(kesitler):
        resim(s, kirp(ad, kk, cik), M + 1.0 + i * (resim_w + 0.6), sy + 1.0, w=resim_w)
    yx = M + 1.0 + 3 * (resim_w + 0.6) + 0.4
    yazi(s, yx, sy + 1.0, W - M - 1.0 - yx, resim_h,
         ["**Şekil 2.** SUMO sergi görünümü: Yeşilyurt AVM, Turgut Özal ve Atakent kavşakları.",
          ("Bina şekilleri ve simgeler OpenStreetMap verisinden eklendi; ölçümleri değiştirmez.", {"boyut": 18})],
         boyut=K, renk=BEYAZ, dikey=MSO_ANCHOR.MIDDLE, aralik=10)
    # sonuc + tesekkur/kaynakca
    ky = sy + band_h + KUTU_ARA + ek
    sw = 33.0
    y = bolum(s, M, ky, sw, "Sonuç ve Öneriler")
    sonuc_alt = yazi(s, M + 0.3, y, sw - 0.3, None, [
        ("Düşük trafikte koridor süresi **%22** kısaldı; ağ genelinde gecikme de azaldı.", {"madde": True}),
        ("Düzeltilmiş talepte eğitim orta trafikte **%32** kazanç sağladı.", {"madde": True}),
        ("Sarısız geçiş ve acil duruş **0**; 36/36 otomatik güvenlik testi geçti.", {"madde": True}),
        ("Başarı kuraldan değil öğrenmeden geliyor: kalkan müdahalesi %1,2–4,8.", {"madde": True}),
        ("**Sınırlar:** " + SINIR, {"once": 14}),
        ("**Öneri:** " + ONERI, {})], boyut=21, aralik=6, satir=1.04).alt
    kx = M + sw + 1.5
    kw = W - M - kx
    ty = yazi(s, kx + 1.0, ky + 0.9, kw - 2.0, None, "Teşekkür", boyut=28, kalin=True).alt
    ty = yazi(s, kx + 1.0, ty + 0.3, kw - 2.0, None,
              f"Çalışma boyunca yol gösteren danışmanım {DANISMAN}’na teşekkür ederim.", boyut=18).alt
    ty = yazi(s, kx + 1.0, ty + 0.8, kw - 2.0, None, "Kaynakça", boyut=28, kalin=True).alt
    ty = kaynakca(s, kx + 1.0, ty + 0.3, kw - 2.0, None, boyut=16).alt
    alt = max(sonuc_alt, ty + 0.8)
    kutu(s, kx, ky, kw, max(H - M, alt) - ky, dolgu=None, cizgi=LACI, kalinlik=3,
         sekil=MSO_SHAPE.ROUNDED_RECTANGLE, yuvarlak=0.03)
    return kaydet_veya_olc(prs, "poster_1_sablon.pptx", alt, kaydet_), 4.5


# ================================================================ POSTER 2 — koridor ve dongu
def poster_2(ek=0.0, kaydet_=True):
    prs, s = yeni_sunum()
    y0 = ust_bolum(s) + ek * 0.5
    y = bolum(s, M, y0, IC_W, "Özet", 1)
    h = olc(OZET, IC_W - 2.0, B, 1.05)
    kutu(s, M, y - 0.2, IC_W, h + 1.0, dolgu=BUZ, sekil=MSO_SHAPE.ROUNDED_RECTANGLE, yuvarlak=0.06)
    yazi(s, M + 1.0, y + 0.3, IC_W - 2.0, h, OZET, boyut=B, satir=1.05, hiza=PP_ALIGN.JUSTIFY)
    y = bolum(s, M, y + h + 0.8 + KUTU_ARA + ek, IC_W, "Giriş", 2)
    y = yazi(s, M + 0.3, y, IC_W - 0.3, None, GIRIS, boyut=B, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    y = koridor_semasi(s, M, y + 0.8, IC_W, boyut=K,
                       etiket="**Şekil 1.** Çalışma alanı: 10,3 km, 10 sinyalize kavşak, her birinde bir ajan.")
    # yontem
    y = bolum(s, M, y + KUTU_ARA + ek, IC_W, "Materyal ve Yöntem", 3)
    y = dongu_semasi(s, M + 0.5, y + 1.9, IC_W - 1.0, kutu_h=3.6)
    y = yazi(s, M + 0.3, y - 0.3, IC_W, None,
             "**Şekil 2.** Kontrol döngüsü: ajan önerir, kalkan denetler, ajan uygulanan eylemden öğrenir.",
             boyut=K, renk=YAZI2).alt
    kartlar = [("Durum", "Duran / hareketli araç, kırmızı yaşı, faz ve süresi, önceki ve sonraki kavşağın kuyruğu"),
               ("Birleşik ödül", "Bekleme + basınç (giren–çıkan dengesizliği) + açlık (60 s sonrası) + faz değiştirme"),
               ("Kalkan", "≥ 90 s kırmızı ve bekleyen araç → o yöne yeşil; eğitim sırasında da açık"),
               ("Eğitim ve test", "SUMO 1.26, PyTorch; 10 ajan, 30 bölüm × 19.000 s; 3 profil × 10 test senaryosu")]
    kw = (IC_W - 3 * 1.0) / 4
    ky = y + 0.8
    kh = max(olc([(a, {"boyut": 24, "kalin": True}), c], kw - 1.4, K, 1.03, 6) for a, c in kartlar) + 1.2
    for i, (ad, ac) in enumerate(kartlar):
        kx = M + i * (kw + 1.0)
        kutu(s, kx, ky, kw, kh, dolgu=BUZ, sekil=MSO_SHAPE.ROUNDED_RECTANGLE, yuvarlak=0.08)
        yazi(s, kx + 0.7, ky + 0.6, kw - 1.4, kh - 1.0, [(ad, {"boyut": 24, "kalin": True, "renk": LACI}), ac],
             boyut=K, aralik=6, satir=1.03)
    # bulgular
    y = bolum(s, M, ky + kh + KUTU_ARA + ek, IC_W, "Bulgular ve Tartışma", 4)
    gw = 37.0
    tx = M + gw + 1.2
    tw = W - M - tx
    by = y
    y = yazi(s, tx, y, tw, None, [
        ("Düşük trafikte önerilen yöntem sabit süreliden **272,8 s** hızlı (Holm p = 0,001).", {"madde": True}),
        ("Orta trafikte doğru talepte eğitim **837 s** kazanç sağladı (p = 0,002).", {"madde": True}),
        ("Yeşil dalga ve DQL + güvenlik katmanı sabitten hızlı değil.", {"madde": True}),
        ("Ağ geneli gecikme düşük trafikte 132,9 → 47,8 s.", {"madde": True})], boyut=21, aralik=8,
        satir=1.04).alt
    y = yazi(s, tx, y + 0.8, tw, None, "**Tablo 1.** Güvenlik, senaryo başına (ön ölçüm; DQL’de kural "
                                       "sonradan eklendi).", boyut=K).alt
    tablo(s, tx, y + 0.3, tw, [["", "DQL", "Önerilen"],
                               ["Acil duruş", "82", "0"],
                               ["Sarısız geçiş", "~2700", "0"],
                               ["Kural düzeltmesi", "885", "23"]], [10.6, 6.0, tw - 16.6], boyut=20, satir_h=1.4)
    y = y + 0.3 + 5.6
    gh = max(y - by, 14.0) + ek
    grafik(s, M, by - 0.4, gw, gh - 1.4, XL_CHART_TYPE.COLUMN_CLUSTERED, PROFIL,
           {k: SURE[k] for k in ["Sabit süreli", "Yeşil dalga", "DQL + güvenlik katmanı", "Kalkanlı Koridor DQN",
                                 "Düzeltilmiş talepte eğitim"]},
           [ACIK_GRI, GRI, KOYU_GRI, ORTA, LACI], eksen="Koridorda geçen süre (dk)", eksen_max=65, bosluk=40,
           etiket_boyut=15, yazi_boyut=18)
    y = yazi(s, M + 0.3, by + gh - 1.0, gw, None,
             "**Şekil 3.** Koridor süresi, 10 test senaryosu ortalaması.", boyut=K, renk=YAZI2).alt
    # sonuc ve kaynakca
    sy = max(y, by + gh) + KUTU_ARA + ek
    sw = 32.5
    y2 = bolum(s, M, sy, sw, "Sonuç ve Öneriler", 5)
    a1 = yazi(s, M + 0.3, y2, sw - 0.3, None, [
        ("Önerilen yöntem koridoru hızlandırırken güvenliği korudu; başarı öğrenmeden geliyor.", {}),
        ("**Sınırlar:** " + SINIR, {}),
        ("**Öneri:** " + ONERI, {})], boyut=21, aralik=10, satir=1.05).alt
    kx = M + sw + 1.5
    y2 = bolum(s, kx, sy, W - M - kx, "Kaynakça", 6)
    a2 = kaynakca(s, kx + 0.3, y2, W - M - kx - 0.3, None, boyut=15).alt
    return kaydet_veya_olc(prs, "poster_2_koridor.pptx", max(a1, a2), kaydet_), 4.5


# ================================================================ POSTER 3 — sayilarla
def poster_3(ek=0.0, kaydet_=True):
    prs, s = yeni_sunum()
    y0 = ust_bolum(s) + ek * 0.5
    y = bolum(s, M, y0, IC_W, "Özet")
    y = yazi(s, M + 0.3, y, IC_W - 0.3, None, OZET, boyut=B, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt + 0.9
    stat = [("%22", "daha kısa koridor süresi (düşük trafik)", LACI),
            ("%32", "kazanç: düzeltilmiş talepte eğitim (orta trafik)", ORTA),
            ("0", "sarısız geçiş ve acil duruş", YESIL),
            ("%1,2–4,8", "kalkanın ajan kararına müdahalesi", LACI)]
    sw = (IC_W - 3 * 1.0) / 4
    for i, (sayi, ac, renk) in enumerate(stat):
        sayi_kart(s, M + i * (sw + 1.0), y, sw, 8.0, sayi, ac, renk=renk,
                  sayi_boyut=80 if len(sayi) < 5 else 56, acik_boyut=K)
    y += 8.0 + KUTU_ARA + ek
    # giris: sorunlu eski model
    gw = 30.0
    yg = bolum(s, M, y, gw, "Giriş")
    g = yazi(s, M + 0.3, yg, gw - 0.3, None,
             "Sabit süreli ışıklar değişen talebe uyum sağlayamaz. Pekiştirmeli öğrenme ile ışıklar trafikten "
             "öğrenebilir; ancak yalnız bekleme süresini ödüllendiren bir DQL, ortalamada hızlı görünse de ön ölçümde "
             "üç ciddi sorun gösterdi:", boyut=21, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    sorunlar = [("52 dk", "kilitlenme: son kavşak koridoru kırmızıda tuttu"),
                ("82", "acil duruş / senaryo: sarısız geçiş"),
                ("187", "takılan araç / senaryo: yan yol açlığı")]
    for i, (sayi, ac) in enumerate(sorunlar):
        sy = g + 0.8 + i * 4.0
        kutu(s, M, sy, gw, 3.6, dolgu=TURUNCU_ACIK, sekil=MSO_SHAPE.ROUNDED_RECTANGLE, yuvarlak=0.15)
        yazi(s, M + 0.7, sy, 9.0, 3.6, sayi, boyut=48, kalin=True, renk=TURUNCU, dikey=MSO_ANCHOR.MIDDLE)
        yazi(s, M + 9.8, sy, gw - 10.4, 3.6, ac, boyut=K, dikey=MSO_ANCHOR.MIDDLE, satir=1.03)
    sol_alt = g + 0.8 + 3 * 4.0 - 0.4
    # yontem
    yx = M + gw + 2.0
    yw = W - M - yx
    ym = bolum(s, yx, y, yw, "Materyal ve Yöntem")
    ym = yazi(s, yx + 0.3, ym, yw - 0.3, None,
              "SUMO 1.26 + TraCI ile 10,3 km’lik koridor ve 10 kavşak; her kavşakta ayrı bir Double DQN ağı "
              "(PyTorch). Ajan 10 s’de bir faz seçer, kalkan denetler, her geçişte 5 s sarı yanar.",
              boyut=21, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    ah = max(sol_alt - ym - 2.0, 11.0)
    ag_mimarisi(s, yx, ym + 0.2, yw - 7.0, ah)
    sag_alt = yazi(s, yx + 0.3, ym + ah + 0.4, yw, None, "**Şekil 1.** Her kavşaktaki ajanın sinir ağı.",
                   boyut=K, renk=YAZI2).alt
    # durum / odul / kalkan seridi
    y = max(sol_alt, sag_alt) + KUTU_ARA
    ogeler = [("Durum", "duran / hareketli araç · kırmızı yaşı · komşu kavşak kuyruğu"),
              ("Ödül", "bekleme + basınç + açlık + faz değiştirme cezası"),
              ("Kalkan", "≥ 90 s kırmızı + bekleyen araç → o yöne yeşil")]
    ow = (IC_W - 2 * 1.0) / 3
    oh = max(olc([(a, {"boyut": 26, "kalin": True}), c], ow - 1.6, K, 1.03, 4) for a, c in ogeler) + 1.2
    for i, (ad, ac) in enumerate(ogeler):
        ox = M + i * (ow + 1.0)
        kutu(s, ox, y, ow, oh, dolgu=LACI, sekil=MSO_SHAPE.ROUNDED_RECTANGLE, yuvarlak=0.12)
        yazi(s, ox + 0.8, y, ow - 1.6, oh, [(ad, {"boyut": 26, "kalin": True}), ac], boyut=K, renk=BEYAZ,
             dikey=MSO_ANCHOR.MIDDLE, aralik=4, satir=1.03)
    # bulgular
    y = bolum(s, M, y + oh + KUTU_ARA + ek, IC_W, "Bulgular ve Tartışma")
    y = yazi(s, M + 0.3, y, IC_W - 0.3, None,
             "Önerilen yöntem düşük trafikte hem koridoru hem tüm ağı hızlandırdı (ağ geneli gecikme 132,9 → 47,8 s); "
             "orta trafikte düzeltilmiş talepte eğitim gecikmeyi 96 s azalttı. Kalkan, önerilen yöntemin kararlarına "
             "en az müdahale etti: iyi sonuç kuraldan değil, ajanın öğrendiği davranıştan geliyor.",
             boyut=B, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt + 0.5
    gw2 = (IC_W - 1.5) / 2
    gh = 14.5 + ek
    grafik(s, M, y, gw2, gh, XL_CHART_TYPE.COLUMN_CLUSTERED, PROFIL, GECIKME, [ACIK_GRI, ORTA, LACI],
           baslik="Tüm araçların ortalama gecikmesi (s)", bicim="0", eksen_max=400, bosluk=50, etiket_boyut=16,
           yazi_boyut=18)
    grafik(s, M + gw2 + 1.5, y, gw2, gh, XL_CHART_TYPE.COLUMN_CLUSTERED, PROFIL, MUDAHALE,
           [ACIK_GRI, GRI, KOYU_GRI, LACI], baslik="Kalkan müdahale oranı (%)", bicim="0.0", eksen_max=18,
           bosluk=45, etiket_boyut=14, yazi_boyut=18)
    y = yazi(s, M + 0.3, y + gh + 0.2, IC_W, None,
             "**Şekil 2.** Ağ geneli etki ve kalkana bağımlılık; 3 trafik profili, 10 test senaryosu.",
             boyut=K, renk=YAZI2).alt
    # sonuc + kaynakca
    y = y + KUTU_ARA + ek
    sw = 34.0
    y2 = bolum(s, M, y, sw, "Sonuç ve Öneriler")
    a1 = yazi(s, M + 0.3, y2, sw - 0.3, None, [
        ("Koridor farkındalıklı, kalkanlı DQN güvenliği korurken düşük trafikte belirgin kazanç sağladı.",
         {"madde": True}),
        ("Doğru talep ile eğitim orta ve yüksek trafikte sonucu iyileştirdi.", {"madde": True}),
        ("**Sınırlar:** " + SINIR, {"once": 10}),
        ("**Öneri:** " + ONERI, {})], boyut=21, aralik=6, satir=1.04).alt
    kx = M + sw + 1.5
    y2 = bolum(s, kx, y, W - M - kx, "Kaynakça")
    a2 = kaynakca(s, kx + 0.3, y2, W - M - kx - 0.3, None, boyut=15).alt
    return kaydet_veya_olc(prs, "poster_3_sayilar.pptx", max(a1, a2), kaydet_), 5.5


# ================================================================ POSTER 4 — once / sonra
def poster_4(ek=0.0, kaydet_=True):
    prs, s = yeni_sunum()
    y0 = ust_bolum(s) + ek * 0.5
    y = bolum(s, M, y0, IC_W, "Özet", 1)
    y = yazi(s, M + 0.3, y, IC_W - 0.3, None, OZET, boyut=B, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    # giris: once / sonra
    y = bolum(s, M, y + KUTU_ARA + ek, IC_W, "Giriş", 2)
    y = yazi(s, M + 0.3, y, IC_W - 0.3, None,
             "Sabit süreli ışıklar talebe uyum sağlayamaz. Yalnız bekleme süresini ödüllendiren bir yapay zekâ ise "
             "hızlı ama güvensiz olabilir; amaç, güvenliği ajanın kendisinin öğrenmesidir.", boyut=B, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt + 0.8
    cw = (IC_W - 4.0) / 2
    sx = M + cw + 4.0
    for x_, renk, ad in [(M, TURUNCU, "Önce: bekleme ödüllü DQL (ön ölçüm)"),
                         (sx, LACI, "Sonra: Kalkanlı Koridor DQN")]:
        kutu(s, x_, y, cw, 2.6, dolgu=renk, sekil=MSO_SHAPE.ROUNDED_RECTANGLE, yuvarlak=0.3)
        yazi(s, x_, y, cw, 2.6, [(ad, {"hiza": PP_ALIGN.CENTER})], boyut=28, kalin=True, renk=BEYAZ,
             dikey=MSO_ANCHOR.MIDDLE)
    satirlar = [("Kilitlenme: bir kavşakta 52 dk bekleme", "Kilitlenme yok; eğitim boşalma dönemini de kapsıyor"),
                ("82 acil duruş / senaryo (sarısız geçiş)", "0 acil duruş; her geçişte 5 s doğru sarı"),
                ("187 takılan araç (yan yol açlığı)", "Açlık cezası + 90 s kalkan ile 0"),
                ("Kural sonradan eklenince 885 düzeltme", "Kalkan eğitimde açık: yalnız 23 düzeltme")]
    for i, (a, b) in enumerate(satirlar):
        ry = y + 3.0 + i * 2.7
        kutu(s, M, ry, cw, 2.4, dolgu=TURUNCU_ACIK, sekil=MSO_SHAPE.ROUNDED_RECTANGLE, yuvarlak=0.2)
        yazi(s, M + 0.8, ry, cw - 1.6, 2.4, a, boyut=21, dikey=MSO_ANCHOR.MIDDLE)
        kutu(s, sx, ry, cw, 2.4, dolgu=BUZ, sekil=MSO_SHAPE.ROUNDED_RECTANGLE, yuvarlak=0.2)
        yazi(s, sx + 0.8, ry, cw - 1.6, 2.4, b, boyut=21, dikey=MSO_ANCHOR.MIDDLE)
        ok(s, M + cw + 0.6, ry + 1.2, sx - 0.6, ry + 1.2, renk=LACI, kalinlik=8)
    y = y + 3.0 + 4 * 2.7 - 0.3
    # yontem: adimlar + ekran goruntusu
    y = bolum(s, M, y + KUTU_ARA + ek, IC_W, "Materyal ve Yöntem", 3)
    lw = 36.0
    adimlar = [("Ağ", "OpenStreetMap → SUMO 1.26; 10 kavşak, 10,3 km"),
               ("Talep", "Düşük / orta / yüksek sentetik profil"),
               ("Ajan", "Double DQN (2 × 128); duran / hareketli araç, kırmızı yaşı, komşu kuyruk"),
               ("Eğitim", "Birleşik ödül + kalkan; 10 ajan, 30 bölüm × 19.000 s"),
               ("Test", "3 profil × 10 senaryo; %95 GA, Holm, Wilcoxon")]
    ay = y
    rx = M + lw + 1.5
    rw = W - M - rx
    rh = rw * 460 / 900
    rh = min(rh, 12.6)
    adim_ara = max((rh + 1.0) / 5, 2.75)
    for i, (ad, ac) in enumerate(adimlar):
        yy = ay + i * adim_ara
        d = kutu(s, M + 0.2, yy, 2.6, 2.6, dolgu=LACI, sekil=MSO_SHAPE.OVAL)
        tf = d.text_frame
        tf.margin_left = tf.margin_right = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        _runlar(tf.paragraphs[0], str(i + 1), 28, BEYAZ, True, FONT)
        if i < 4:
            cizgi(s, M + 1.5, yy + 2.6, M + 1.5, yy + adim_ara, renk=ACIKM, kalinlik=5)
        yazi(s, M + 3.6, yy - 0.1, lw - 3.6, adim_ara, [(ad, {"kalin": True, "renk": LACI, "boyut": 23}), ac],
             boyut=K, aralik=0, satir=1.0)
    ch = 900 * rh / rw
    resim(s, kirp("yesilyurt_avm_kavsak.png", (330, int(330 - ch / 2), 1230, int(330 + ch / 2)), "p4_yesilyurt.png"),
          rx, ay, w=rw, h=rh)
    kutu(s, rx, ay, rw, rh, cizgi=ACIK_GRI, kalinlik=2)
    y = yazi(s, rx, ay + rh + 0.3, rw, None,
             "**Şekil 1.** SUMO’da Yeşilyurt AVM göbeği; araçlar renkli çizgilerle görülüyor (bina şekilleri © OSM).",
             boyut=18, renk=YAZI2).alt
    y = max(y, ay + 5 * adim_ara)
    # bulgular: orman grafigi
    y = bolum(s, M, y + KUTU_ARA + ek, IC_W, "Bulgular ve Tartışma", 4)
    fw = 41.0
    tx = M + fw + 1.5
    ta = yazi(s, tx, y, W - M - tx, None, [
        ("**Düşük trafik:** önerilen yöntem 20,5 → 15,9 dk; tüm ağda gecikme 132,9 → 47,8 s.", {}),
        ("**Orta trafik:** eski talepte eğitilen modelde fark gösterilemedi; düzeltilmiş talepte eğitim −837 s.", {}),
        ("**Yüksek trafik:** sonuç eğitime bağlı; kesin üstünlük iddia edilmiyor.", {}),
        ("Kalkan müdahalesi **%1,2–4,8**; öğrenmesiz “yalnız kural” en yavaş yöntem.", {})],
        boyut=21, aralik=12, satir=1.05).alt
    fh = max(ta - y - 1.4, 12.0) + ek
    orman_grafigi(s, M, y, fw, fh)
    y = yazi(s, M + 0.3, y + fh + 0.3, fw, None,
             "**Şekil 2.** Sabit süreliye göre koridor süresi farkı ve %95 güven aralığı; * Holm p < 0,05.",
             boyut=18, renk=YAZI2).alt
    # sonuc ve kaynakca
    y = max(y, ta) + KUTU_ARA + ek
    sw = 34.0
    y2 = bolum(s, M, y, sw, "Sonuç ve Öneriler", 5)
    a1 = yazi(s, M + 0.3, y2, sw - 0.3, None, [
        ("Güvenliği ajanın kendisi öğrendi: hız kazancı kurala dayanmıyor.", {"madde": True}),
        ("Doğru talep ile eğitim orta ve yüksek trafikte kazancı artırdı.", {"madde": True}),
        ("**Sınırlar:** " + SINIR, {"once": 8}),
        ("**Öneri:** " + ONERI, {})], boyut=21, aralik=6, satir=1.04).alt
    kx = M + sw + 1.5
    y2 = bolum(s, kx, y, W - M - kx, "Kaynakça", 6)
    a2 = kaynakca(s, kx + 0.3, y2, W - M - kx - 0.3, None, boyut=15).alt
    return kaydet_veya_olc(prs, "poster_4_once_sonra.pptx", max(a1, a2), kaydet_), 5.5


# ================================================================ ek veriler (posterler 5-9)
# egitim gunlugu (DQL_koridor/egitimler/ana/egitim_log.csv, 30 bolum)
EGITIM_SURE = [295.8, 230.1, 182.4, 167.1, 161.3, 147.4, 147.2, 143.0, 132.4, 141.5, 128.0, 135.0, 126.0, 111.9,
               114.5, 117.7, 100.5, 106.6, 107.7, 104.5, 104.2, 103.7, 104.3, 102.2, 104.1, 107.5, 100.8, 101.2,
               105.3, 98.6]
EGITIM_MUDAHALE = [984, 942, 760, 593, 437, 319, 277, 274, 256, 202, 152, 163, 97, 116, 107, 131, 89, 85, 121, 98,
                   100, 86, 52, 77, 86, 95, 101, 82, 58, 59]
# orta trafik, 7 test senaryosu: fark = kosu - Kalkanli Koridor DQN (s), Holm p
ABLASYON = [("Yalnız bekleme ödülü", 2369.5, "0,029"),
            ("Sade durum (ayrım ve kırmızı yaşı yok)", 1534.7, "0,165"),
            ("Kalkansız eğitim, test kalkanı kapalı", 917.1, "0,077"),
            ("Kalkanlı eğitim, test kalkanı kapalı", 736.0, "1,000"),
            ("Kalkansız eğitim + ortak test kalkanı", 616.5, "0,862"),
            ("Komşu kavşak bilgisi yok", 370.2, "1,000")]


# ================================================================ ek cizim yardimcilari
def cizgi_grafik(s, x, y, w, h, kategoriler, seriler, renkler, baslik=None, bicim="0", eksen_min=None,
                 eksen_max=None, etiket=False, gosterge=True, kalinlik=4.5, isaret=9):
    cd = CategoryChartData()
    cd.categories = kategoriler
    for ad, deger in seriler.items():
        cd.add_series(ad, deger)
    ch = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Cm(x), Cm(y), Cm(w), Cm(h), cd).chart
    ch.font.size = Pt(18)
    ch.font.name = FONT
    ch.font.color.rgb = YAZI
    ch.has_title = bool(baslik)
    if baslik:
        ch.chart_title.text_frame.text = baslik
        r = ch.chart_title.text_frame.paragraphs[0].runs[0]
        r.font.size = Pt(22)
        r.font.bold = True
    ch.has_legend = gosterge
    if gosterge:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(18)
    from pptx.enum.chart import XL_MARKER_STYLE
    for seri, renk in zip(ch.plots[0].series, renkler):
        seri.smooth = False
        seri.format.line.color.rgb = renk
        seri.format.line.width = Pt(kalinlik)
        seri.marker.style = XL_MARKER_STYLE.CIRCLE
        seri.marker.size = isaret
        seri.marker.format.fill.solid()
        seri.marker.format.fill.fore_color.rgb = renk
        seri.marker.format.line.color.rgb = BEYAZ
    if etiket:
        p = ch.plots[0]
        p.has_data_labels = True
        p.data_labels.number_format = bicim
        p.data_labels.number_format_is_linked = False
        p.data_labels.font.size = Pt(16)
        p.data_labels.position = XL_LABEL_POSITION.ABOVE
    va = ch.value_axis
    va.major_gridlines.format.line.color.rgb = RGBColor(0xE3, 0xE3, 0xE3)
    va.format.line.fill.background()
    va.tick_labels.font.size = Pt(17)
    va.tick_labels.font.color.rgb = YAZI2
    va.tick_labels.number_format = bicim
    va.tick_labels.number_format_is_linked = False
    if eksen_min is not None:
        va.minimum_scale = eksen_min
    if eksen_max is not None:
        va.maximum_scale = eksen_max
    ca = ch.category_axis
    ca.tick_labels.font.size = Pt(18)
    ca.format.line.color.rgb = ACIK_GRI
    return ch


def halka(s, x, y, cap, oran, renk, merkez, alt_yazi):
    """Halka grafik: ajanin kendi karari / kalkan duzeltmesi."""
    cd = CategoryChartData()
    cd.categories = ["Ajanın kararı", "Kalkan düzeltmesi"]
    cd.add_series("Karar", [100 - oran, oran])
    ch = s.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT, Cm(x), Cm(y), Cm(cap), Cm(cap), cd).chart
    ch.has_legend = False
    ch.has_title = False
    plot = ch.plots[0]
    for i, r in enumerate([renk, TURUNCU]):
        pt = plot.series[0].points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = r
        pt.format.line.color.rgb = BEYAZ
    hs = plot._element.find(qn("c:holeSize"))
    if hs is not None:
        hs.set("val", "62")
    yazi(s, x, y + cap / 2 - 1.6, cap, 3.2, [(merkez, {"hiza": PP_ALIGN.CENTER})], boyut=36, kalin=True,
         renk=renk, dikey=MSO_ANCHOR.MIDDLE)
    return yazi(s, x - 1.0, y + cap + 0.2, cap + 2.0, None, [(alt_yazi, {"hiza": PP_ALIGN.CENTER})], boyut=20,
                kalin=True).alt


def dikey_koridor(s, x, y, h, boyut=20):
    """Koridoru yukaridan asagi cizer: Batipark (ust) -> Engiz (alt)."""
    yazi(s, x, y, 12, 1.2, "Batıpark", boyut=boyut + 2, kalin=True)
    bas, son = y + 2.0, y + h - 2.0
    ok(s, x + 1.1, bas - 0.5, x + 1.1, son + 1.0, renk=GRI, kalinlik=10)
    adim = (son - bas) / 9
    for i, (ad, tip) in enumerate(KAVSAK):
        cy = bas + i * adim
        r = 0.75
        sek = MSO_SHAPE.OVAL if tip == "g" else MSO_SHAPE.ISOSCELES_TRIANGLE
        kutu(s, x + 1.1 - r, cy - r, 2 * r, 2 * r, dolgu=BEYAZ, cizgi=ORTA, kalinlik=5, sekil=sek)
        yazi(s, x + 2.4, cy - 0.7, 10.5, 1.4, f"{i + 1}. {ad}", boyut=boyut, dikey=MSO_ANCHOR.MIDDLE)
    yazi(s, x, son + 1.2, 12, 1.2, "Engiz", boyut=boyut + 2, kalin=True)
    return son + 2.4


# ================================================================ POSTER 5 — iki sutun, dikey koridor
def poster_5(ek=0.0, kaydet_=True):
    prs, s = yeni_sunum()
    y0 = ust_bolum(s) + ek * 0.5
    cw = (IC_W - 2.0) / 2
    sx = M + cw + 2.0
    # sol sutun
    y = bolum(s, M, y0, cw, "Özet")
    y = yazi(s, M + 0.3, y, cw - 0.3, None, OZET, boyut=22, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    y = bolum(s, M, y + KUTU_ARA + ek, cw, "Giriş")
    y = yazi(s, M + 0.3, y, cw - 0.3, None, GIRIS, boyut=22, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    y = bolum(s, M, y + KUTU_ARA + ek, cw, "Materyal ve Yöntem")
    ky = y
    yontem = [("Benzetim", "SUMO 1.26 + TraCI; ağ OpenStreetMap’ten"),
              ("Ajan", "Her kavşakta Double DQN (2 × 128), 10 s’de bir faz seçimi, 5 s sarı"),
              ("Durum", "Duran / hareketli araç, kırmızı yaşı, komşu kavşak kuyruğu"),
              ("Ödül", "Bekleme + basınç + açlık + faz değiştirme cezası"),
              ("Kalkan", "≥ 90 s kırmızı + bekleyen araç → o yöne yeşil"),
              ("Test", "3 trafik profili × 10 senaryo; %95 GA, Holm")]
    lx = M + 14.0
    lw = M + cw - lx
    yy = ky
    for ad, ac in yontem:
        yy = yazi(s, lx, yy, lw, None, [(ad, {"kalin": True, "renk": LACI, "boyut": 23}), ac], boyut=21,
                  aralik=0, satir=1.02).alt + 1.3
    dh = max(yy - ky, 29.0)
    dikey_koridor(s, M + 0.3, ky, dh, boyut=19)
    sol_alt = yazi(s, M + 0.3, ky + dh + 0.3, cw, None,
                   "**Şekil 1.** Koridor (10,3 km): ○ göbek, △ üç yollu kavşak; her kavşakta bir ajan.",
                   boyut=19, renk=YAZI2).alt
    # sag sutun
    y = bolum(s, sx, y0, cw, "Bulgular ve Tartışma")
    y = yazi(s, sx + 0.3, y, cw - 0.3, None, BULGU, boyut=22, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt + 0.4
    ch = grafik(s, sx, y, cw, 23.0 + ek, XL_CHART_TYPE.BAR_CLUSTERED, PROFIL,
                {"Sabit süreli": SURE["Sabit süreli"], "Kalkanlı Koridor DQN": SURE["Kalkanlı Koridor DQN"],
                 "Düzeltilmiş talepte eğitim": SURE["Düzeltilmiş talepte eğitim"]},
                [ACIK_GRI, ORTA, LACI], baslik="Koridorda geçen süre (dk)", eksen_max=60, bosluk=45,
                etiket_boyut=17, yazi_boyut=19)
    ch.category_axis.reverse_order = True
    y = yazi(s, sx + 0.3, y + 23.2 + ek, cw, None, "**Şekil 2.** 10 test senaryosu ortalaması; kısa çubuk daha iyi.",
             boyut=19, renk=YAZI2).alt
    y = yazi(s, sx + 0.3, y + 0.8, cw, None, "**Tablo 1.** Tüm araçların ortalama gecikmesi (s).", boyut=20).alt
    tablo(s, sx, y + 0.3, cw, [["Trafik", "Sabit", "Önerilen", "Düzeltilmiş"],
                               ["Düşük", "132,9", "47,8", "54,1"],
                               ["Orta", "229,8", "223,5", "133,8"],
                               ["Yüksek", "309,1", "315,3", "288,0"]], [6.0, 7.5, 9.0, cw - 22.5],
          boyut=20, satir_h=1.6)
    y = y + 0.3 + 6.4
    y = bolum(s, sx, y + KUTU_ARA + ek, cw, "Sonuç ve Öneriler")
    y = yazi(s, sx + 0.3, y, cw - 0.3, None, [
        ("Düşük trafikte koridor %22, ağ geneli gecikme %64 azaldı.", {"madde": True}),
        ("Doğru talep ile eğitim orta trafikte %32 kazanç sağladı.", {"madde": True}),
        ("Sarısız geçiş ve acil duruş 0; kalkan müdahalesi %1,2–4,8.", {"madde": True}),
        ("**Sınırlar:** " + SINIR, {"once": 10}),
        ("**Öneri:** " + ONERI, {})], boyut=20, aralik=6, satir=1.04).alt
    y = bolum(s, sx, y + KUTU_ARA + ek, cw, "Kaynakça")
    sag_alt = kaynakca(s, sx + 0.3, y, cw - 0.3, None, boyut=15).alt
    return kaydet_veya_olc(prs, "poster_5_iki_sutun.pptx", max(sol_alt, sag_alt), kaydet_), 3.5


# ================================================================ POSTER 6 — kavsak galerisi
def poster_6(ek=0.0, kaydet_=True):
    prs, s = yeni_sunum()
    y0 = ust_bolum(s) + ek * 0.5
    cw = (IC_W - 2.0) / 2
    sx = M + cw + 2.0
    y = bolum(s, M, y0, cw, "Özet")
    a1 = yazi(s, M + 0.3, y, cw - 0.3, None, OZET, boyut=21, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    y = bolum(s, sx, y0, cw, "Giriş")
    a2 = yazi(s, sx + 0.3, y, cw - 0.3, None, GIRIS, boyut=21, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    # yontem: galeri
    y = bolum(s, M, max(a1, a2) + KUTU_ARA + ek, IC_W, "Materyal ve Yöntem")
    y = yazi(s, M + 0.3, y, IC_W - 0.3, None, YONTEM + " Ajan; duran / hareketli araçları, kırmızı süresini ve komşu "
             "kavşak kuyruğunu görür, bekleme + basınç + açlık cezalarını en aza indirmeye çalışır; 90 s’den uzun "
             "kırmızıyı kalkan önler.", boyut=21, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt + 0.6
    galeri = [("Atakum Lisesi", "atakum_lisesi", "1"), ("Yeşilyurt AVM", "yesilyurt_avm", "2"),
              ("Türkiş", "turkis", "4"), ("Yenimahalle", "yenimahalle", "7"), ("Pelitköy", "pelitkoy", "8"),
              ("Turgut Özal", "turgut_ozal", "10")]
    gw = (IC_W - 2 * 1.0) / 3
    gh = gw * 450 / 800
    for i, (ad, dosya, no) in enumerate(galeri):
        gx = M + (i % 3) * (gw + 1.0)
        gy = y + (i // 3) * (gh + 1.0)
        resim(s, kirp(f"{dosya}_kavsak.png", (295, 45, 1095, 495), f"p6_{dosya}.png"), gx, gy, w=gw, h=gh)
        kutu(s, gx, gy, gw, gh, cizgi=ACIK_GRI, kalinlik=1.5)
        kutu(s, gx, gy + gh - 2.0, gw, 2.0, dolgu=LACI)
        yazi(s, gx + 0.6, gy + gh - 2.0, gw - 1.2, 2.0, f"{no}. {ad}", boyut=21, kalin=True, renk=BEYAZ,
             dikey=MSO_ANCHOR.MIDDLE)
    y = yazi(s, M + 0.3, y + 2 * gh + 1.3, IC_W, None,
             "**Şekil 1.** Koridordaki 10 kavşaktan altısı SUMO’da (sergi görünümü; bina şekilleri © OpenStreetMap). "
             "Her kavşakta ayrı bir yapay zekâ ajanı ışığı yönetir.", boyut=19, renk=YAZI2).alt
    # bulgular: cizgi grafik
    y = bolum(s, M, y + KUTU_ARA + ek, IC_W, "Bulgular ve Tartışma")
    lw = 40.0
    tx = M + lw + 1.5
    ta = yazi(s, tx, y, W - M - tx, None, [
        ("Trafik arttıkça tüm yöntemlerde süre uzuyor; önerilen yöntem eğrisi her profilde sabit süreli ışıkların "
         "altında kalıyor.", {}),
        ("**Düşük:** 20,5 → 15,9 dk (Holm p = 0,001)", {"madde": True}),
        ("**Orta:** düzeltilmiş talepte eğitim 42,8 → 29,1 dk (p = 0,002)", {"madde": True}),
        ("**Yüksek:** 51,5 → 46,3 dk (p = 0,030)", {"madde": True}),
        ("Yeşil dalga sabit programdan hızlı değil.", {"once": 10})], boyut=21, aralik=6, satir=1.04).alt
    lh = max(ta - y, 15.0) + ek
    cizgi_grafik(s, M, y - 0.4, lw, lh, [p + " trafik" for p in PROFIL],
                 {k: SURE[k] for k in ["Sabit süreli", "Yeşil dalga", "Kalkanlı Koridor DQN",
                                       "Düzeltilmiş talepte eğitim"]},
                 [ACIK_GRI, GRI, ORTA, LACI], baslik="Koridorda geçen süre (dk)", bicim="0", eksen_min=10,
                 eksen_max=55, etiket=False, isaret=13, kalinlik=6)
    y = yazi(s, M + 0.3, y + lh - 0.2, lw, None, "**Şekil 2.** Trafik yoğunluğuna göre koridor süresi.", boyut=19,
             renk=YAZI2).alt
    # sonuc + kaynakca
    y = max(y, ta) + KUTU_ARA + ek
    sw = 33.5
    y2 = bolum(s, M, y, sw, "Sonuç ve Öneriler")
    b1 = yazi(s, M + 0.3, y2, sw - 0.3, None, [
        ("Kalkanlı Koridor DQN koridoru hızlandırdı ve güvenliği korudu; başarı öğrenmeden geliyor.", {}),
        ("**Sınırlar:** " + SINIR, {}),
        ("**Öneri:** " + ONERI, {})], boyut=20, aralik=8, satir=1.04).alt
    kx = M + sw + 1.5
    y2 = bolum(s, kx, y, W - M - kx, "Kaynakça")
    b2 = kaynakca(s, kx + 0.3, y2, W - M - kx - 0.3, None, boyut=15).alt
    return kaydet_veya_olc(prs, "poster_6_galeri.pptx", max(b1, b2), kaydet_), 4.5


# ================================================================ POSTER 7 — guvenlik ve bilesenler
def poster_7(ek=0.0, kaydet_=True):
    prs, s = yeni_sunum()
    y0 = ust_bolum(s) + ek * 0.5
    y = bolum(s, M, y0, IC_W, "Özet")
    y = yazi(s, M + 0.3, y, IC_W - 0.3, None, OZET, boyut=B, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    cw = (IC_W - 2.0) / 2
    sx = M + cw + 2.0
    yb = y + KUTU_ARA + ek
    y = bolum(s, M, yb, cw, "Giriş")
    a1 = yazi(s, M + 0.3, y, cw - 0.3, None, GIRIS, boyut=21, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    y = bolum(s, sx, yb, cw, "Materyal ve Yöntem")
    y = yazi(s, sx + 0.3, y, cw - 0.3, None, YONTEM, boyut=21, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt + 0.5
    y = yazi(s, sx + 0.3, y, cw, None, "Kuralların öncelik sırası", boyut=23, kalin=True, renk=LACI).alt + 0.3
    kurallar = ["Sarı kesilmez; sarı bitince hedef yeşile geçilir",
                "Asgari yeşil (20 s) kalkandan önce gelir",
                "Kararlar 10 s’lik anlarda verilir",
                "Kalkan: ≥ 90 s kırmızı + bekleyen araç → en uzun kırmızıya yeşil"]
    for i, k in enumerate(kurallar):
        d = kutu(s, sx + 0.3, y, 1.7, 1.7, dolgu=LACI, sekil=MSO_SHAPE.OVAL)
        tf = d.text_frame
        tf.margin_left = tf.margin_right = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        _runlar(tf.paragraphs[0], str(i + 1), 22, BEYAZ, True, FONT)
        h = olc(k, cw - 3.0, 20, 1.03)
        yazi(s, sx + 2.5, y + max(0, (1.7 - h) / 2), cw - 2.8, h, k, boyut=20, satir=1.03)
        y += max(1.7, h) + 0.5
    a2 = y - 0.5
    # kontrol dongusu tam genislik
    y = max(a1, a2) + 1.0
    y = dongu_semasi(s, M + 0.5, y + 1.9, IC_W - 1.0, kutu_h=3.6)
    y = yazi(s, M + 0.3, y - 0.3, IC_W, None, "**Şekil 1.** Kalkan, ajanın önerdiği eylemi denetler; ajan "
             "uygulanan eylemden öğrenir.", boyut=19, renk=YAZI2).alt
    # bulgular
    y = bolum(s, M, y + KUTU_ARA + ek, IC_W, "Bulgular ve Tartışma")
    kartlar = [("36/36", "otomatik güvenlik testi geçti", YESIL), ("524", "kalkan tetiklenmesi; çatışma ve temas 0", LACI),
               ("35 s", "tetikten yeşile en uzun süre", ORTA), ("%1,2–4,8", "önerilen yöntemde kalkan müdahalesi", LACI)]
    kw = (IC_W - 3 * 1.0) / 4
    for i, (sayi, ac, renk) in enumerate(kartlar):
        sayi_kart(s, M + i * (kw + 1.0), y, kw, 7.0, sayi, ac, renk=renk, sayi_boyut=64 if len(sayi) < 6 else 50,
                  acik_boyut=20)
    y += 7.8
    bw = 40.0
    tx = M + bw + 1.5
    ta = yazi(s, tx, y, W - M - tx, None, [
        ("Her satırda önerilen yöntemden tek bir parça çıkarılıp yeniden eğitildi (orta trafik).", {}),
        ("Holm düzeltmesinden sonra anlamlı kalan tek fark **yalnız bekleme ödülü**: basınç ve açlık cezaları "
         "belirgin katkı sağlıyor.", {}),
        ("Ortak test kalkanıyla kalkanlı / kalkansız eğitim farkı gösterilemedi.", {})],
        boyut=21, aralik=10, satir=1.04).alt
    bh = max(ta - y, 14.0) + ek
    ch = grafik(s, M, y - 0.3, bw, bh, XL_CHART_TYPE.BAR_CLUSTERED, [a for a, _, _ in ABLASYON],
                {"Fark (s)": [d for _, d, _ in ABLASYON]}, [ACIKM], baslik="Parça çıkarılınca süre ne kadar uzuyor? (s)",
                bicim="+#,##0", eksen_max=2800, bosluk=40, etiket_boyut=18, yazi_boyut=18, gosterge=False)
    ch.category_axis.reverse_order = True
    nokta = ch.plots[0].series[0].points[0]
    nokta.format.fill.solid()
    nokta.format.fill.fore_color.rgb = LACI
    y = yazi(s, M + 0.3, y + bh, bw, None, "**Şekil 2.** Ablasyon: önerilen yönteme göre fark, 7 test senaryosu.",
             boyut=19, renk=YAZI2).alt
    # sonuc + kaynakca
    y = max(y, ta) + KUTU_ARA + ek
    sw = 33.5
    y2 = bolum(s, M, y, sw, "Sonuç ve Öneriler")
    b1 = yazi(s, M + 0.3, y2, sw - 0.3, None, [
        ("Güvenlik kuralları hiç ihlal edilmedi; kalkana bağımlılık düşük.", {"madde": True}),
        ("Birleşik ödül, başarının en önemli parçası.", {"madde": True}),
        ("**Sınırlar:** Testler kuralın simülasyondaki davranışını doğrular; gerçek trafik güvenliği garantisi "
         "değildir. " + SINIR, {"once": 8}),
        ("**Öneri:** " + ONERI, {})], boyut=20, aralik=6, satir=1.04).alt
    kx = M + sw + 1.5
    y2 = bolum(s, kx, y, W - M - kx, "Kaynakça")
    b2 = kaynakca(s, kx + 0.3, y2, W - M - kx - 0.3, None, boyut=15).alt
    return kaydet_veya_olc(prs, "poster_7_guvenlik.pptx", max(b1, b2), kaydet_), 4.5


# ================================================================ POSTER 8 — ogrenme sureci
def poster_8(ek=0.0, kaydet_=True):
    prs, s = yeni_sunum()
    y0 = ust_bolum(s) + ek * 0.5
    cw = (IC_W - 2.0) / 2
    sx = M + cw + 2.0
    y = bolum(s, M, y0, cw, "Özet")
    a1 = yazi(s, M + 0.3, y, cw - 0.3, None, OZET, boyut=21, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    y = bolum(s, sx, y0, cw, "Giriş")
    a2 = yazi(s, sx + 0.3, y, cw - 0.3, None, GIRIS, boyut=21, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    # yontem: ok zinciri
    y = bolum(s, M, max(a1, a2) + KUTU_ARA + ek, IC_W, "Materyal ve Yöntem")
    y = yazi(s, M + 0.3, y, IC_W - 0.3, None, YONTEM, boyut=21, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt + 0.8
    adimlar = [("Ağ", "OSM → SUMO"), ("Talep", "3 profil"), ("Durum", "duran / hareketli, kırmızı yaşı, komşu"),
               ("Ödül", "bekleme + basınç + açlık"), ("Kalkanlı eğitim", "10 ajan, 30 bölüm"),
               ("Final test", "10 senaryo, %95 GA")]
    renk = [RGBColor(0x9C, 0xCB, 0xEA), RGBColor(0x7A, 0xB6, 0xDF), ACIKM, ORTA, RGBColor(0x2C, 0x70, 0xA8), LACI]
    n = len(adimlar)
    aw = (IC_W + 1.2 * (n - 1)) / n
    for i, (ad, ac) in enumerate(adimlar):
        ax = M + i * (aw - 1.2)
        sek = MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON
        k = kutu(s, ax, y, aw, 3.4, dolgu=renk[i], sekil=sek)
        k.adjustments[0] = 0.35
        yazi(s, ax + (1.3 if i else 0.5), y, aw - 2.6, 3.4, [(ad, {"hiza": PP_ALIGN.CENTER})], boyut=21, kalin=True,
             renk=YAZI if i < 2 else BEYAZ, dikey=MSO_ANCHOR.MIDDLE)
        yazi(s, ax + 0.6, y + 3.7, aw - 1.8, 2.6, [(ac, {"hiza": PP_ALIGN.CENTER})], boyut=19, renk=YAZI2, satir=1.0)
    y = yazi(s, M + 0.3, y + 6.3, IC_W, None, "**Şekil 1.** Çalışmanın adımları.", boyut=19, renk=YAZI2).alt
    # bulgular: ogrenme egrileri
    y = bolum(s, M, y + KUTU_ARA + ek, IC_W, "Bulgular ve Tartışma")
    y = yazi(s, M + 0.3, y, IC_W - 0.3, None,
             "Eğitim boyunca ajanlar hem trafiği hızlandırmayı hem de kurala gerek bırakmamayı öğrendi: 30 bölümde "
             "ortalama seyahat süresi **296 s’den 99 s’ye**, kalkanın düzeltmesi **984’ten 59’a** indi.",
             boyut=B, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt + 0.4
    gw2 = (IC_W - 1.5) / 2
    gh = 14.0 + ek
    kat = [str(i) if i in (1, 5, 10, 15, 20, 25, 30) else " " * (i % 7 + 1) for i in range(1, 31)]
    cizgi_grafik(s, M, y, gw2, gh, kat, {"Seyahat süresi (s)": EGITIM_SURE}, [ORTA],
                 baslik="Ortalama seyahat süresi (s)", eksen_min=0, eksen_max=320, gosterge=False, kalinlik=4,
                 isaret=7)
    cizgi_grafik(s, M + gw2 + 1.5, y, gw2, gh, kat, {"Kalkan düzeltmesi": EGITIM_MUDAHALE}, [TURUNCU],
                 baslik="Kalkan düzeltmesi (bölüm başına)", eksen_min=0, eksen_max=1000, gosterge=False,
                 kalinlik=4, isaret=7)
    y = yazi(s, M + 0.3, y + gh + 0.2, IC_W, None, "**Şekil 2.** Öğrenme eğrileri; yatay eksen: eğitim bölümü "
             "(19.000 s’lik simülasyon).", boyut=19, renk=YAZI2).alt
    y = yazi(s, M + 0.3, y + 0.9, IC_W, None, "**Tablo 1.** Final test: koridorda geçen süre (dk), eğitimden ayrı "
             "10 senaryo.", boyut=20).alt
    tablo(s, M, y + 0.3, IC_W, [["Trafik", "Sabit süreli", "Yeşil dalga", "Kalkanlı Koridor DQN",
                                 "Düzeltilmiş talepte eğitim"],
                                ["Düşük", "20,5", "23,7", "**15,9**", "19,8"],
                                ["Orta", "42,8", "44,1", "38,7", "**29,1**"],
                                ["Yüksek", "51,5", "51,7", "**46,0**", "46,3"]],
          [9.0, 11.0, 11.0, 17.0, IC_W - 48.0], boyut=20, satir_h=1.45)
    y = y + 0.3 + 5.8
    # sonuc + kaynakca
    y = y + KUTU_ARA + ek
    sw = 33.5
    y2 = bolum(s, M, y, sw, "Sonuç ve Öneriler")
    b1 = yazi(s, M + 0.3, y2, sw - 0.3, None, [
        ("Ajanlar güvenliği kuralla birlikte öğrendi; eğitim sonunda kalkana neredeyse gerek kalmadı.",
         {"madde": True}),
        ("Düşük trafikte %22, doğru talep ile eğitimde orta trafikte %32 kazanç.", {"madde": True}),
        ("**Sınırlar:** " + SINIR, {"once": 8}),
        ("**Öneri:** " + ONERI, {})], boyut=20, aralik=6, satir=1.04).alt
    kx = M + sw + 1.5
    y2 = bolum(s, kx, y, W - M - kx, "Kaynakça")
    b2 = kaynakca(s, kx + 0.3, y2, W - M - kx - 0.3, None, boyut=15).alt
    return kaydet_veya_olc(prs, "poster_8_ogrenme.pptx", max(b1, b2), kaydet_), 4.5


# ================================================================ POSTER 9 — buyuk mesaj
def poster_9(ek=0.0, kaydet_=True):
    prs, s = yeni_sunum()
    y0 = ust_bolum(s) + ek * 0.3
    # ana mesaj seridi
    hh = 14.8
    kutu(s, M, y0, IC_W, hh, dolgu=BUZ, sekil=MSO_SHAPE.ROUNDED_RECTANGLE, yuvarlak=0.05)
    rw = 27.0
    rh = hh - 2.6
    resim(s, kirp("turgut_ozal_kavsak.png", (395, 60, 1195, 60 + int(800 * rh / rw)), "p9_turgut.png"),
          W - M - rw - 1.0, y0 + 1.0, w=rw, h=rh)
    yazi(s, M + 1.2, y0 + 1.0, 30, 4.2, "%22", boyut=80, kalin=True, renk=LACI)
    yazi(s, M + 1.2, y0 + 5.3, 30, None, [
        ("daha kısa koridor süresi", {"boyut": 30, "kalin": True, "renk": LACI}),
        ("Düşük trafikte 20,5 → 15,9 dk (Holm p = 0,001)", {"boyut": 21})], aralik=6, satir=1.05)
    for i, (sayi, ac) in enumerate([("%32", "orta trafikte kazanç*"), ("0", "acil duruş"),
                                    ("10", "kavşakta ajan")]):
        mx = M + 1.2 + i * 10.6
        kutu(s, mx, y0 + 8.6, 9.8, 4.4, dolgu=BEYAZ, sekil=MSO_SHAPE.ROUNDED_RECTANGLE, yuvarlak=0.12)
        yazi(s, mx + 0.6, y0 + 8.8, 8.8, 2.4, sayi, boyut=48, kalin=True, renk=ORTA, dikey=MSO_ANCHOR.MIDDLE)
        yazi(s, mx + 0.6, y0 + 11.3, 8.8, 1.4, ac, boyut=19)
    yazi(s, W - M - rw - 1.0, y0 + hh - 0.95, rw, 0.9, "Sağda: Turgut Özal kavşağı (SUMO)   * düzeltilmiş talepte "
         "eğitim", boyut=15, renk=YAZI2)
    y = y0 + hh + KUTU_ARA + ek
    y = bolum(s, M, y, IC_W, "Özet")
    y = yazi(s, M + 0.3, y, IC_W - 0.3, None, OZET, boyut=B, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    cw = (IC_W - 2.0) / 2
    sx = M + cw + 2.0
    yb = y + KUTU_ARA + ek
    y = bolum(s, M, yb, cw, "Giriş")
    a1 = yazi(s, M + 0.3, y, cw - 0.3, None, GIRIS, boyut=21, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt
    y = bolum(s, sx, yb, cw, "Materyal ve Yöntem")
    y = yazi(s, sx + 0.3, y, cw - 0.3, None, YONTEM, boyut=21, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt + 0.5
    for ad, ac in [("Durum", "duran / hareketli araç, kırmızı yaşı, komşu kuyruk"),
                   ("Ödül", "bekleme + basınç + açlık + faz değiştirme"),
                   ("Kalkan", "≥ 90 s kırmızı + bekleyen araç → yeşil")]:
        kutu(s, sx, y, cw, 2.2, dolgu=BUZ, sekil=MSO_SHAPE.ROUNDED_RECTANGLE, yuvarlak=0.3)
        yazi(s, sx + 0.8, y, 6.0, 2.2, ad, boyut=22, kalin=True, renk=LACI, dikey=MSO_ANCHOR.MIDDLE)
        yazi(s, sx + 6.8, y, cw - 7.4, 2.2, ac, boyut=20, dikey=MSO_ANCHOR.MIDDLE)
        y += 2.6
    a2 = y - 0.4
    # bulgular: halkalar
    y = bolum(s, M, max(a1, a2) + KUTU_ARA + ek, IC_W, "Bulgular ve Tartışma")
    y = yazi(s, M + 0.3, y, IC_W - 0.3, None,
             "Kararların büyük çoğunluğunu ajanın kendisi veriyor; kalkan yalnız küçük bir kısmını düzeltiyor. "
             "Öğrenmesiz “yalnız kural” yöntemi ise kararların %14–15’ini düzeltmek zorunda kaldı ve en yavaş "
             "yöntem oldu.", boyut=B, satir=1.05, hiza=PP_ALIGN.JUSTIFY).alt + 0.6
    cap = 10.0
    hw = 3 * cap + 2 * 3.0
    alt = y
    for i, (profil, oran) in enumerate(zip(PROFIL, MUDAHALE["Kalkanlı Koridor DQN"])):
        hx = M + 1.0 + i * (cap + 3.0)
        alt = halka(s, hx, y, cap, oran, LACI, f"%{100 - oran:.1f}".replace(".", ","), f"{profil} trafik")
    lx = M + hw + 2.5
    lw_ = W - M - lx
    yazi(s, lx, y, lw_, None, "**Tablo 1.** Koridorda geçen süre (dk).", boyut=20)
    tablo(s, lx, y + 1.3, lw_, [["Trafik", "Sabit", "Önerilen"],
                               ["Düşük", "20,5", "15,9"],
                               ["Orta*", "42,8", "29,1"],
                               ["Yüksek*", "51,5", "46,3"]], [lw_ - 13.0, 6.0, 7.0], boyut=20, satir_h=1.45)
    ta = yazi(s, lx, y + 1.3 + 5.8 + 0.3, lw_, None, "* düzeltilmiş talepte eğitim (3 model ort.)", boyut=18,
              renk=YAZI2).alt
    y = yazi(s, M + 0.3, max(alt, ta) + 0.3, IC_W, None,
             "**Şekil 1.** Önerilen yöntemde ajanın kendi kararı (mavi) ve kalkan düzeltmesi (turuncu); 10 test "
             "senaryosu.", boyut=19, renk=YAZI2).alt
    # sonuc + kaynakca
    y = y + KUTU_ARA + ek
    sw = 33.5
    y2 = bolum(s, M, y, sw, "Sonuç ve Öneriler")
    b1 = yazi(s, M + 0.3, y2, sw - 0.3, None, [
        ("Hız kazancı kurala değil, ajanın öğrendiği davranışa dayanıyor.", {"madde": True}),
        ("Doğru talep ile eğitim orta trafikte %32 kazanç sağladı.", {"madde": True}),
        ("**Sınırlar:** " + SINIR, {"once": 8}),
        ("**Öneri:** " + ONERI, {})], boyut=20, aralik=6, satir=1.04).alt
    kx = M + sw + 1.5
    y2 = bolum(s, kx, y, W - M - kx, "Kaynakça")
    b2 = kaynakca(s, kx + 0.3, y2, W - M - kx - 0.3, None, boyut=15).alt
    return kaydet_veya_olc(prs, "poster_9_buyuk_mesaj.pptx", max(b1, b2), kaydet_), 4.3


TUM = (poster_1, poster_2, poster_3, poster_4, poster_5, poster_6, poster_7, poster_8, poster_9)

if __name__ == "__main__":
    import sys
    secim = [int(a) for a in sys.argv[1:]] or range(1, len(TUM) + 1)
    for i in secim:
        f = TUM[i - 1]
        print(f.__name__, "olcum alti:", round(f(0.0, False)[0], 1))
        doldur(f)
