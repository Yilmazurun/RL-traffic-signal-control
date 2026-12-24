"""Anlatimli bitirme sunumu -> rapor_kaynaklari/sunum_anlatim.pptx (+ .pdf)
ve sorulursa acilacak ek slaytlar -> rapor_kaynaklari/sunum_anlatim_ekstralar.pptx (+ .pdf)

Akis: proje tek bakista (ne, nerede, Double DQN, sonuc) -> yontem kisaca (bir kararin yolculugu) -> neden bu proje -> nasil yaptik -> calisma alani ve kavsaklar -> araclar ve yontemler ->
denediklerimiz ve neden gectik -> basarisiz olan DQL -> Kalkanli Koridor DQN (durum, ag, odul,
kalkan, karar ornekleri) -> parametreler ve nedenleri -> sureler -> sonuclar.
Sayilar final_rapor.docx ve egitim kayitlariyla aynidir. Yeni sekiller sunum_anlatim_gorseller.py ile uretilir.
Gerekir: python-pptx; PDF icin Microsoft PowerPoint + pywin32.
  python rapor_kaynaklari/sunum_anlatim_gorseller.py
  python rapor_kaynaklari/sunum_anlatim_olustur.py
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

BURASI = Path(__file__).resolve().parent
KOK = BURASI.parent
G = BURASI / "final_gorseller"
G2 = BURASI / "calisma_ozeti_gorseller"
G3 = BURASI / "sunum_anlatim_gorseller"
GP = KOK / "poster" / "gorseller" / "yeni"
import subprocess  # noqa: E402
import sys  # noqa: E402

# Betik iki sunum uretir: ana sunum ve hocalar sorarsa acilacak ek slaytlar.
MOD = sys.argv[1] if len(sys.argv) > 1 else None
if MOD is None:
    for _mod in ("ana", "ekstra"):
        subprocess.run([sys.executable, __file__, _mod], check=True)
    sys.exit(0)
CIKTI = BURASI / ("sunum_anlatim.pptx" if MOD == "ana" else "sunum_anlatim_ekstralar.pptx")
# Ek slaytlar sunumuna giden slaytlar (anahtar -> ana sunumda yer almaz)
EKSTRA = ["neden", "rl", "ag", "odul", "odul_pay", "kalkan", "karar", "param1", "param2"]

BASLIK = "Samsun Batıpark–Engiz Koridorunda Pekiştirmeli Öğrenme ile Trafik Işığı Kontrolü"
OGRENCI = "Yılmaz Berat Ürün"
DANISMAN = "Dr. Öğr. Üyesi Alper Talha Karadeniz"
BOLUM = "Yazılım Mühendisliği Bölümü"
FAKULTE = "Mühendislik ve Doğa Bilimleri Fakültesi"
TARIH = "Aralık 2026"

LACIVERT = RGBColor(0x13, 0x29, 0x4B)
MAVI = RGBColor(0x25, 0x7D, 0xE0)
KOYU_MAVI = RGBColor(0x0F, 0x4A, 0x96)
TURUNCU = RGBColor(0xF4, 0x72, 0x30)
SARI = RGBColor(0xF2, 0xB1, 0x1B)
YESIL = RGBColor(0x1E, 0x9E, 0x5A)
KIRMIZI = RGBColor(0xC6, 0x28, 0x28)
ACIK = RGBColor(0xF1, 0xF5, 0xFA)
ACIK_YESIL = RGBColor(0xE6, 0xF4, 0xEC)
ACIK_KIRMIZI = RGBColor(0xFB, 0xEA, 0xEA)
BEYAZ = RGBColor(0xFF, 0xFF, 0xFF)
YAZI = RGBColor(0x1E, 0x24, 0x2E)
GRI = RGBColor(0x5F, 0x66, 0x70)
ACIK_GRI = RGBColor(0xC9, 0xD1, 0xDC)
SOLUK = RGBColor(0xB8, 0xC7, 0xDD)
BASLIK_FONT, GOVDE_FONT = "Cambria", "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
W, H = 13.333, 7.5
BOS = prs.slide_layouts[6]
SAYFA = [0]
COP = Presentation()  # secilmeyen slaytlar buraya cizilir ve atilir
COP.slide_width, COP.slide_height = prs.slide_width, prs.slide_height


def dahil(k):
    ek = k in EKSTRA or k == "ekstra_kapak"
    return ek if MOD == "ekstra" else (not ek and k != "ekstra_kapak")


# ----------------------------------------------------------------------------- yardimcilar
def kutu(s, x, y, w, h, renk=ACIK, sekil=MSO_SHAPE.ROUNDED_RECTANGLE, cizgi=None, yuvarlak=0.06, kalinlik=1.25):
    sh = s.shapes.add_shape(sekil, Inches(x), Inches(y), Inches(w), Inches(h))
    if sekil == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = yuvarlak
    if renk is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = renk
    if cizgi is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = cizgi; sh.line.width = Pt(kalinlik)
    sh.shadow.inherit = False
    return sh


def _madde(p, renk=MAVI):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(0.28)))); pPr.set("indent", str(int(-Inches(0.24))))
    bc = pPr.makeelement(qn("a:buClr"), {})
    clr = bc.makeelement(qn("a:srgbClr"), {"val": str(renk)}); bc.append(clr)
    pPr.append(bc)
    pPr.append(pPr.makeelement(qn("a:buChar"), {"char": "•"}))


def metin(s, x, y, w, h, parcalar, boyut=16, renk=YAZI, font=GOVDE_FONT, kalin=False, hiza=PP_ALIGN.LEFT,
          dikey=MSO_ANCHOR.TOP, aralik=6, italik=False):
    """parcalar: str ya da paragraf listesi. '• ' ile baslayan paragraf maddedir; **...** kalin yazilir."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = dikey
    if isinstance(parcalar, str):
        parcalar = [parcalar]
    for i, par in enumerate(parcalar):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = hiza
        p.space_after = Pt(aralik)
        if par.startswith("• "):
            par = par[2:]
            _madde(p)
        for j, parca in enumerate(par.split("**")):
            if not parca:
                continue
            r = p.add_run(); r.text = parca
            f = r.font
            f.size = Pt(boyut); f.name = font; f.color.rgb = renk
            f.bold = kalin or (j % 2 == 1); f.italic = italik
    return tb


def kutu_yazi(s, x, y, w, h, yazi, renk=ACIK, yazi_renk=YAZI, boyut=16, kalin=False, sekil=MSO_SHAPE.ROUNDED_RECTANGLE,
              cizgi=None, hiza=PP_ALIGN.CENTER):
    sh = kutu(s, x, y, w, h, renk, sekil=sekil, cizgi=cizgi)
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.1)
    tf.margin_top = tf.margin_bottom = Inches(0.04)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    satirlar = yazi if isinstance(yazi, list) else [yazi]
    for i, satir in enumerate(satirlar):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = hiza
        for j, parca in enumerate(satir.split("**")):
            if not parca:
                continue
            r = p.add_run(); r.text = parca
            r.font.size = Pt(boyut); r.font.name = GOVDE_FONT; r.font.color.rgb = yazi_renk
            r.font.bold = kalin or (j % 2 == 1)
    return sh


def resim(s, dosya, x, y, w=None, h=None):
    """Oran korunarak (x, y, w, h) kutusuna sigdirilir ve ortalanir."""
    iw, ih = Image.open(dosya).size
    oran = iw / ih
    if w is not None and h is not None:
        if w / h > oran:
            gw, gh = h * oran, h
        else:
            gw, gh = w, w / oran
        x, y = x + (w - gw) / 2, y + (h - gh) / 2
    elif w is not None:
        gw, gh = w, w / oran
    else:
        gw, gh = h * oran, h
    return s.shapes.add_picture(str(dosya), Inches(x), Inches(y), Inches(gw), Inches(gh))


def ok(s, x1, y1, x2, y2, renk=GRI, kalinlik=2.5):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = renk
    c.line.width = Pt(kalinlik)
    ln = c.line._get_or_add_ln()
    ln.append(ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"}))
    return c


def slayt(k, baslik_yazisi=None, alt=None, koyu=False, notlar=None):
    if dahil(k):
        s = prs.slides.add_slide(BOS)
        SAYFA[0] += 1
    else:
        s = COP.slides.add_slide(COP.slide_layouts[6])
    if koyu:
        kutu(s, 0, 0, W, H, LACIVERT, sekil=MSO_SHAPE.RECTANGLE)
    if baslik_yazisi:
        metin(s, 0.6, 0.35, W - 1.2, 0.75, baslik_yazisi, boyut=30, font=BASLIK_FONT, kalin=True,
              renk=BEYAZ if koyu else LACIVERT)
    if alt:
        metin(s, 0.62, 1.07, W - 1.2, 0.45, alt, boyut=16, renk=SOLUK if koyu else GRI)
    if not koyu:
        alt_yazi = "Bitirme Projesi" if MOD == "ana" else "Bitirme Projesi · Ek slaytlar"
        no = str(SAYFA[0]) if MOD == "ana" else f"Ek {SAYFA[0] - 1}"
        metin(s, 0.6, H - 0.42, 6, 0.3, f"{OGRENCI}  ·  {alt_yazi}", boyut=10, renk=GRI)
        metin(s, W - 1.6, H - 0.42, 1.0, 0.3, no, boyut=10, renk=GRI, hiza=PP_ALIGN.RIGHT)
    if notlar:
        s.notes_slide.notes_text_frame.text = notlar
    return s


def rakam(s, x, y, w, deger, etiket, renk=MAVI, zemin=ACIK, h=1.45, boyut=40):
    kutu(s, x, y, w, h, zemin)
    metin(s, x + 0.2, y + 0.12, w - 0.4, 0.75, deger, boyut=boyut, font=BASLIK_FONT, kalin=True, renk=renk)
    metin(s, x + 0.2, y + 0.12 + boyut / 72 * 1.25, w - 0.4, h - 0.3 - boyut / 72 * 1.25, etiket, boyut=14,
          renk=GRI if zemin != LACIVERT else SOLUK)


def rozet(s, x, y, yazi, renk=MAVI, cap=0.5, boyut=16):
    o = kutu(s, x, y, cap, cap, renk, sekil=MSO_SHAPE.OVAL)
    tf = o.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = yazi
    r.font.size = Pt(boyut); r.font.bold = True; r.font.color.rgb = BEYAZ; r.font.name = GOVDE_FONT
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    return o


def isik(s, x, y, yanan, olcek=1.0):
    """Kucuk trafik isigi simgesi (sunumun ortak motifi). yanan: 0 kirmizi, 1 sari, 2 yesil."""
    w, h = 0.36 * olcek, 0.92 * olcek
    kutu(s, x, y, w, h, RGBColor(0x0A, 0x18, 0x30), yuvarlak=0.3, cizgi=SOLUK)
    for i, renk in enumerate((KIRMIZI, SARI, YESIL)):
        cap = 0.22 * olcek
        kutu(s, x + (w - cap) / 2, y + 0.07 * olcek + i * 0.28 * olcek, cap, cap,
             renk if i == yanan else RGBColor(0x3A, 0x48, 0x60), sekil=MSO_SHAPE.OVAL)


def kaynak(s, yazi):
    metin(s, 0.6, H - 0.75, W - 1.2, 0.3, yazi, boyut=10, renk=GRI, italik=True)


def tablo(s, x, y, genislikler, satirlar, satir_h=0.5, boyut=14, baslik_renk=LACIVERT):
    """Kutularla cizilen sade tablo: ilk satir baslik."""
    for i, satir in enumerate(satirlar):
        yy = y + i * satir_h
        if i == 0:
            kutu(s, x, yy, sum(genislikler), satir_h, baslik_renk, sekil=MSO_SHAPE.RECTANGLE)
        elif i % 2 == 1:
            kutu(s, x, yy, sum(genislikler), satir_h, ACIK, sekil=MSO_SHAPE.RECTANGLE)
        xx = x
        for j, (hucre, gw) in enumerate(zip(satir, genislikler)):
            renk = BEYAZ if i == 0 else (LACIVERT if j == 0 else YAZI)
            kalin = i == 0 or j == 0
            if isinstance(hucre, tuple):
                hucre, renk = hucre
                kalin = True
            metin(s, xx + 0.1, yy, gw - 0.15, satir_h, hucre, boyut=boyut, renk=renk, kalin=kalin,
                  dikey=MSO_ANCHOR.MIDDLE, aralik=0)
            xx += gw


# ============================================================================= 1 KAPAK
s = slayt("kapak", koyu=True, notlar=(
    "[~20 sn] Merhaba, ben Yılmaz Berat Ürün. Bitirme projemde Samsun’daki Batıpark–Engiz koridorundaki 10 "
    "trafik ışıklı kavşağı, pekiştirmeli öğrenme ile, yani deneyerek öğrenen bir yapay zekâ ile yönettim. "
    f"Danışmanım {DANISMAN}."))
kutu(s, 0.6, 0.6, 1.35, 1.35, BEYAZ, sekil=MSO_SHAPE.OVAL)
resim(s, G / "samu_logo.png", 0.68, 0.68, 1.19, 1.19)
metin(s, 2.15, 0.78, 8, 1.0, ["SAMSUN ÜNİVERSİTESİ", f"{FAKULTE}  ·  {BOLUM}"], boyut=15, renk=SOLUK, aralik=2)
metin(s, 0.6, 2.45, 10.3, 2.0, BASLIK, boyut=40, font=BASLIK_FONT, kalin=True, renk=BEYAZ, aralik=0)
metin(s, 0.62, 4.6, 10, 0.5, "Bitirme Projesi Sunumu", boyut=20, renk=RGBColor(0x8F, 0xC1, 0xFF))
metin(s, 0.62, 5.6, 7, 1.2, [f"**{OGRENCI}**", f"Danışman: {DANISMAN}"], boyut=17, renk=BEYAZ, aralik=4)
metin(s, W - 3.6, 6.15, 3.0, 0.5, TARIH, boyut=16, renk=SOLUK, hiza=PP_ALIGN.RIGHT)
for i, yanan in enumerate((0, 1, 2)):
    isik(s, 11.2 + i * 0.62, 2.7, yanan, olcek=1.35)

# ============================================================================= EK SLAYTLAR KAPAGI (yalniz ekstra)
s = slayt("ekstra_kapak", koyu=True, notlar="Sorulara göre ilgili ek slayta geçilir.")
kutu(s, 0.6, 0.6, 1.1, 1.1, BEYAZ, sekil=MSO_SHAPE.OVAL)
resim(s, G / "samu_logo.png", 0.66, 0.66, 0.98, 0.98)
metin(s, 1.95, 0.8, 9, 0.8, BASLIK, boyut=14, renk=SOLUK)
metin(s, 0.6, 1.95, 10, 0.9, "Ek Slaytlar", boyut=40, font=BASLIK_FONT, kalin=True, renk=BEYAZ)
metin(s, 0.62, 2.85, 10, 0.5, "Sorulursa açılacak ayrıntılar", boyut=18, renk=RGBColor(0x8F, 0xC1, 0xFF))
icindekiler = ["Neden bu proje?", "Pekiştirmeli öğrenme nasıl çalışır?", "Sinir ağı: neden 128 × 128 ve 3 çıkış?",
               "Ödül–ceza sistemi", "Ödülün parçaları ve oranları", "Güvenlik kalkanı", "Hangi durumda ne karar veriyor?",
               "Parametreler (1/2): trafik ve güvenlik", "Parametreler (2/2): öğrenme"]
for i, b in enumerate(icindekiler):
    x = 0.6 + (i // 5) * 6.2
    y = 3.7 + (i % 5) * 0.62
    rozet(s, x, y, f"Ek {i + 1}", MAVI, cap=0.5, boyut=10)
    metin(s, x + 0.65, y + 0.04, 5.4, 0.45, b, boyut=17, renk=BEYAZ)

# ============================================================================= 2 PROJE TEK BAKISTA
s = slayt("proje", "Projem Tek Bakışta",
          notlar=(
              "[~45 sn] Projemi tek cümleyle özetleyeyim: Samsun’da Batıpark’tan Turgut Özal kavşağına kadar uzanan "
              "yaklaşık 10 kilometrelik koridordaki 10 trafik ışığını, o anki trafiğe bakarak karar veren yapay zekâ "
              "ajanlarıyla yönettim; amaç araçların koridordan geçiş süresini kısaltmak. Her kavşakta ayrı bir ajan "
              "var. Ajan her 10 saniyede kavşağa bakıyor ve üç seçenekten birini seçiyor: örneğin ana yola, dönüşe "
              "ya da yan yola yeşil yakmak. Kullandığım yöntem Double DQN, yani derin pekiştirmeli öğrenme; ajan "
              "kararlarını deneme-yanılmayla, cezayı azaltarak öğreniyor. Üstüne bir güvenlik kalkanı ekledim. Sonuçta "
              "koridor süresi düşük trafikte yüzde 22, orta trafikte yüzde 32, yüksek trafikte yüzde 9 kısaldı ve hiç "
              "acil fren olmadı. Şimdi yöntemi kısaca, sonra da detayları anlatacağım."))
kutu(s, 0.6, 1.2, 12.13, 0.95, LACIVERT)
metin(s, 0.9, 1.2, 11.6, 0.95, "Batıpark’tan Turgut Özal’a kadar **10 ışıklı kavşağı**, o anki trafiğe bakarak karar veren "
      "**yapay zekâ ajanlarıyla** yönettim; amaç koridordan geçiş süresini **kısaltmak**.", boyut=19, renk=BEYAZ,
      dikey=MSO_ANCHOR.MIDDLE)
resim(s, G3 / "koridor_harita.png", 0.6, 2.3, w=12.13, h=2.35)
kart4 = [("10 kavşak = 10 ajan", "Her kavşakta kendi sinir ağı olan ayrı bir ajan; komşu kavşakların kuyruğunu da görür", MAVI),
         ("Her 10 s’de 3 seçenek", "", YESIL),
         ("Yöntem: Double DQN", "Derin pekiştirmeli öğrenme: ajan cezayı azaltarak öğrenir; üstünde güvenlik kalkanı", KOYU_MAVI),
         ("Sonuç", "Koridor süresi düşük trafikte **−%22**, orta **−%32**, yüksek **−%9**; **0** acil fren", TURUNCU)]
for i, (b, a, r) in enumerate(kart4):
    x = 0.6 + i * 3.1
    kutu(s, x, 4.8, 2.95, 2.0, ACIK)
    kutu(s, x + 0.2, 4.98, 0.3, 0.3, r, sekil=MSO_SHAPE.OVAL)
    metin(s, x + 0.6, 4.9, 2.3, 0.45, b, boyut=17, kalin=True, renk=LACIVERT)
    if a:
        metin(s, x + 0.2, 5.42, 2.6, 1.35, a, boyut=14, renk=YAZI)
secenek = [("Ana yol", 2), ("Dönüş", 2), ("Yan yol", 2)]
for j, (ad, _) in enumerate(secenek):
    xx = 3.9 + j * 0.92
    isik(s, xx + 0.23, 5.45, 2, olcek=0.75)
    metin(s, xx - 0.05, 6.18, 0.92, 0.3, ad, boyut=12, renk=YAZI, hiza=PP_ALIGN.CENTER)
metin(s, 3.9, 6.45, 2.75, 0.3, "(fazın yeşilini yakar; sarı otomatik)", boyut=11, renk=GRI, hiza=PP_ALIGN.CENTER)

# ============================================================================= 3 YONTEM KISACA
s = slayt("yontem", "Yöntem Kısaca: Double DQN",
          "Bir kararın yolculuğu: kavşağı oku → sinir ağı her seçeneği puanlar → en iyisi yanar",
          notlar=(
              "[~40 sn] Yöntemi tek resimde göstereyim. Ajan her 10 saniyede kavşaktaki dedektörlerden 15 ile 23 "
              "arasında sayı okuyor: kaç araç duruyor, kaç araç geliyor, hangi yön ne zamandır kırmızıda. Bu sayılar "
              "sinir ağına giriyor; ağ her seçenek için bir puan, yani Q değeri üretiyor: bu fazı seçersem gelecekte ne "
              "kadar ceza alırım. En iyi puanlı faz yanıyor. Neden Double DQN? Seçenek az, üç faz, ama trafik durumu "
              "sonsuz çeşitlilikte; tablo yetmiyor, sinir ağı gerekiyor. Double DQN de klasik DQN’in puanları olduğundan "
              "iyimser tahmin etme sorununu azaltıyor. Ayrıntıları ilerleyen slaytlarda anlatacağım."))
adimlar3 = [("1 · Oku", "Durum: 15–23 sayı", "duran / gelen araç, kırmızı yaşı, faz, komşu kuyruğu"),
            ("2 · Puanla", "Sinir ağı", "giriş → 128 → 128 → 3"),
            ("3 · Karşılaştır", "3 Q değeri", "“bu fazı seçersem ne kadar ceza?”"),
            ("4 · Uygula", "En iyi faz yanar", "değişiyorsa önce 5 s sarı")]
for i, (b, a, c) in enumerate(adimlar3):
    x = 0.6 + i * 3.1
    kutu(s, x, 1.65, 2.75, 3.15, ACIK)
    metin(s, x + 0.2, 1.75, 2.4, 0.4, b, boyut=17, kalin=True, renk=MAVI)
    metin(s, x + 0.2, 3.85, 2.4, 0.4, a, boyut=16, kalin=True, renk=LACIVERT)
    metin(s, x + 0.2, 4.2, 2.4, 0.6, c, boyut=13, renk=GRI)
    if i < 3:
        ok(s, x + 2.8, 3.0, x + 3.05, 3.0, MAVI, 3)
resim(s, G3 / "kavsak_04.png", 0.75, 2.25, w=2.45, h=1.55)
resim(s, G2 / "sekil_mimari.png", 3.85, 2.25, w=2.45, h=1.55)
qd = [("Ana", -0.96, True), ("Dönüş", -1.05, False), ("Yan", -1.20, False)]
for j, (ad, v, sec) in enumerate(qd):
    hh = 0.3 + (v + 1.30) * 1.9
    xx = 7.15 + j * 0.78
    kutu(s, xx, 3.55 - hh, 0.55, hh, YESIL if sec else ACIK_GRI, sekil=MSO_SHAPE.RECTANGLE)
    metin(s, xx - 0.15, 3.55 - hh - 0.3, 0.85, 0.3, f"{v:.2f}".replace(".", ","), boyut=12, kalin=sec,
          renk=LACIVERT, hiza=PP_ALIGN.CENTER)
    metin(s, xx - 0.15, 3.56, 0.85, 0.28, ad, boyut=12, renk=YAZI, hiza=PP_ALIGN.CENTER)
isik(s, 10.6, 2.3, 2, olcek=1.45)
metin(s, 11.25, 2.75, 1.4, 0.6, "Ana yol yeşil", boyut=14, kalin=True, renk=YESIL)
metin(s, 0.6, 5.0, 6, 0.4, "Neden Double DQN?", boyut=20, font=BASLIK_FONT, kalin=True, renk=LACIVERT)
neden = [("Seçenek az, durum sonsuz", "3 faz arasından seçim; ama trafik durumu sayılamayacak kadar çeşitli"),
         ("Tablo yetmedi", "İlk denediğimiz Q-tablosu 192 kaba durumla trafiği iyi ayırt edemedi"),
         ("Daha dengeli puan", "Double DQN, klasik DQN’in Q değerlerini fazla iyimser tahmin etmesini azaltır")]
for i, (b, a) in enumerate(neden):
    x = 0.6 + i * 4.14
    kutu(s, x, 5.45, 3.86, 1.35, ACIK_YESIL)
    rozet(s, x + 0.18, 5.6, str(i + 1), YESIL, cap=0.42, boyut=14)
    metin(s, x + 0.72, 5.55, 3.05, 0.4, b, boyut=15, kalin=True, renk=LACIVERT)
    metin(s, x + 0.72, 5.92, 3.05, 0.85, a, boyut=13, renk=YAZI)

# ============================================================================= 4 NEDEN BU PROJE
s = slayt("neden", "Neden Bu Proje?", "Sabit süreli ışıklar, o anki trafiğe bakmadan aynı programı tekrar eder",
          notlar=(
              "[~40 sn] Bugün kavşaklardaki ışıkların çoğu sabit süreli çalışıyor: yeşil ve kırmızı süreleri önceden "
              "belirlenmiş, o anda yolda kaç araç olduğuna bakmıyor. Boş bir yan yola yeşil yanarken ana yolda "
              "kuyruk birikebiliyor. Bizim koridorda 10 ışıklı kavşak art arda dizili; bir kavşaktaki yanlış karar "
              "bir sonrakine kuyruk olarak taşınıyor. Simülasyon modelimizde sabit programla bir araç 10 km’lik "
              "koridoru ortalama 20 dakikada geçiyor. Amacımız, ışığın o anki trafiğe bakarak kendisi karar "
              "vermesini sağlamak; ama bunu güvenli biçimde, sarı ışığı atlamadan ve yan yolları unutmadan yapmak."))
resim(s, GP / "gobek.png", 0.6, 1.6, w=4.9, h=5.2)
metin(s, 0.6, 6.72, 4.9, 0.3, "Temsilî göbek kavşak: kırmızı/yeşil çizgiler durma çizgileri", boyut=11, renk=GRI,
      hiza=PP_ALIGN.CENTER, italik=True)
sorunlar = [("Talebe tepki yok", "Faz süreleri sabit; yol boşken de dolu iken de aynı süre yanar", TURUNCU),
            ("Kavşaklar birbirini etkiler", "10 kavşak art arda; birindeki kuyruk diğerine taşar", TURUNCU),
            ("Uzun geçiş süresi", "Modelde sabit programla koridor ~20 dk sürüyor (düşük trafikte bile)", TURUNCU)]
for i, (b, a, r) in enumerate(sorunlar):
    y = 1.65 + i * 1.05
    rozet(s, 5.95, y + 0.12, "!", r, cap=0.55, boyut=18)
    metin(s, 6.7, y, 6.0, 0.4, b, boyut=18, kalin=True, renk=LACIVERT)
    metin(s, 6.7, y + 0.42, 6.0, 0.5, a, boyut=15, renk=GRI)
kutu(s, 5.95, 4.95, 6.78, 1.85, LACIVERT)
metin(s, 6.3, 5.08, 6.2, 0.45, "Amaç", boyut=20, font=BASLIK_FONT, kalin=True, renk=BEYAZ)
metin(s, 6.3, 5.55, 6.2, 1.2, "Her kavşakta ışığı **o anki trafiğe bakarak** yöneten, koridor süresini kısaltan ve "
      "**güvenli** (sarı ışık, kilitlenme yok, yan yol unutulmaz) bir yapay zekâ kontrolü geliştirmek",
      boyut=16, renk=BEYAZ)

# ============================================================================= 3 NE YAPTIK
s = slayt("nasil", "Nasıl Yaptık? Dört Adımda Proje",
          "Gerçek koridoru simülasyonda kurduk, her kavşağa öğrenen bir ajan koyduk, eğittik ve test ettik",
          notlar=(
              "[~40 sn] Projeyi dört adımda özetleyebilirim. Birincisi: koridoru OpenStreetMap haritasından SUMO "
              "trafik simülatörüne aktardık ve kavşakları elle düzenledik. İkincisi: her kavşağa ayrı bir yapay zekâ "
              "ajanı koyduk; bu ajan her 10 saniyede trafiğe bakıp üç yeşil fazdan birini seçiyor. Üçüncüsü: on ajanı "
              "aynı simülasyonda birlikte, 30 bölüm boyunca eğittik. Dördüncüsü: eğitimde hiç görmediği 10 farklı "
              "senaryoda ve üç trafik yoğunluğunda sabit süreli ışıklarla karşılaştırdık."))
adimlar = [("1", "Modelle", "Koridoru OpenStreetMap’ten SUMO’ya aktar, 10 kavşağı ve dedektörleri düzenle",
            G3 / "kavsak_02.png"),
           ("2", "Ajan koy", "Her kavşağa bir sinir ağı: trafiğe bak, 3 yeşil fazdan birini seç", G2 / "sekil_mimari.png"),
           ("3", "Eğit", "10 ajan aynı simülasyonda birlikte; 30 bölüm, deneme-yanılma ile", G / "sekil_ogrenme.png"),
           ("4", "Test et", "Hiç görülmemiş 10 senaryo × 3 yoğunluk; sabit ışıkla karşılaştır", G / "sekil_final_sure.png")]
for i, (n, b, a, gorsel) in enumerate(adimlar):
    x = 0.6 + i * 3.1
    kutu(s, x, 1.7, 2.85, 5.0, ACIK)
    rozet(s, x + 0.25, 1.9, n, KOYU_MAVI, cap=0.6, boyut=20)
    metin(s, x + 1.0, 1.98, 1.8, 0.5, b, boyut=21, kalin=True, renk=LACIVERT)
    kutu(s, x + 0.15, 2.7, 2.55, 2.4, BEYAZ)
    resim(s, gorsel, x + 0.2, 2.75, w=2.45, h=2.3)
    metin(s, x + 0.25, 5.25, 2.4, 1.4, a, boyut=15, renk=YAZI)
    if i < 3:
        ok(s, x + 2.88, 2.2, x + 3.07, 2.2, MAVI, 3)

# ============================================================================= 4 CALISMA ALANI
s = slayt("alan", "Çalışma Alanı: Batıpark–Engiz Koridoru",
          "Atatürk Bulvarı boyunca 10 ışıklı kavşak (haritada Batıpark sağda: 1 → 10), her birinde ayrı bir ajan",
          notlar=(
              "[~30 sn] Çalışma alanımız Batıpark’tan Engiz’e uzanan yaklaşık 10,3 kilometrelik koridor. Üzerinde "
              "beş göbek, beş üç yollu olmak üzere on ışıklı kavşak var. Her kavşağın ışık programı altı fazlı: üç "
              "yeşil faz ve her birinin sarı geçişi. Bir senaryoda ağa yaklaşık 110 bin araç giriyor. Talep gerçek "
              "sayım değil, sentetik; bunu sonuçlarda sınırlama olarak belirtiyoruz."))
resim(s, G3 / "koridor_harita.png", 0.6, 1.5, w=12.1, h=3.45)
bilgi = [("10,3 km", "koridor uzunluğu"), ("10", "ışıklı kavşak\n5 göbek + 5 üç yollu"),
         ("3 + 3", "faz: 3 yeşil + 3 sarı\najan 3 yeşilden birini seçer"), ("~110.000", "araç / senaryo\n(sentetik talep)")]
for i, (d, e) in enumerate(bilgi):
    rakam(s, 0.6 + i * 3.1, 5.05, 2.85, d, e, renk=KOYU_MAVI, h=1.75, boyut=32)
kaynak(s, "Harita verisi: © OpenStreetMap katkıcıları (ODbL). Işık renkleri simülasyondan bir anlık görüntüdür.")

# ============================================================================= 5 KAVSAKLAR SIRALI
s = slayt("kavsaklar", "Kavşakların Sıralı Görünümü (SUMO Simülasyonu)",
          "Batıpark’tan Engiz’e: 1 → 10. Siyah çizgiler yollar, renkli noktalar simülasyondaki araçlar",
          notlar=(
              "[~30 sn] Bunlar simülasyondan gerçek ekran görüntüleri, Batıpark’tan Engiz’e sırayla. Üst sırada ilk beş, "
              "alt sırada son beş kavşak. Sergi için her kavşağa adını ve yanındaki bilinen yerleri ekledik: Yeşilyurt "
              "AVM, Mimar Sinan İlkokulu, CityMall, Turgut Özal yurdu gibi. Yuvarlak olanlar göbek, T şeklinde olanlar "
              "üç yollu kavşak."))
adlar = ["Atakum Lisesi", "Yeşilyurt AVM", "Mimar Sinan", "Türkiş", "Ömürevleri", "Atakent", "Yenimahalle",
         "Pelitköy", "Körfez", "Turgut Özal"]
tipler = ["göbek", "göbek", "üç yollu", "üç yollu", "üç yollu", "üç yollu", "göbek", "göbek", "üç yollu", "göbek"]
for i in range(10):
    sut, sat = i % 5, i // 5
    x = 0.6 + sut * 2.45
    y = 1.6 + sat * 2.6
    kutu(s, x, y, 2.3, 2.42, ACIK)
    resim(s, G3 / f"kavsak_{i + 1:02d}.png", x + 0.07, y + 0.07, w=2.16, h=1.62)
    rozet(s, x + 0.1, y + 1.82, str(i + 1), KOYU_MAVI if tipler[i] == "göbek" else MAVI, cap=0.45, boyut=14)
    metin(s, x + 0.6, y + 1.76, 1.7, 0.35, adlar[i], boyut=14, kalin=True, renk=LACIVERT)
    metin(s, x + 0.6, y + 2.05, 1.7, 0.3, tipler[i], boyut=11, renk=GRI)
kaynak(s, "Görüntüler: sumo-gui sergi görünümü (gorsel/sergi_goster.py). Bina şekilleri © OpenStreetMap katkıcıları.")

# ============================================================================= 6 ARACLAR VE YONTEMLER
s = slayt("araclar", "Kullandığımız Araçlar ve Yöntemler",
          "Simülasyon, kontrol ve öğrenme için açık kaynak araçlar; yöntemler literatürden derlendi",
          notlar=(
              "[~40 sn] Araç tarafında: trafiği Eclipse SUMO ile simüle ettik; Python’dan TraCI arayüzüyle her saniye "
              "ışıkları kontrol ettik. Harita OpenStreetMap’ten geldi, netedit ile düzenledik. Ajan kavşağı E2 alan "
              "dedektörleriyle görüyor; gerçekte bunlar kamera ya da döngü sensörüne karşılık geliyor. Sinir ağlarını "
              "PyTorch ile yazdık. Yöntem tarafında temel algoritma Double DQN; üstüne literatürden dört fikir ekledik: "
              "eğitimde açık güvenlik kalkanı, basınç ödülü, duran-hareketli araç ayrımı ve komşu kavşak bilgisi."))
metin(s, 0.6, 1.6, 6, 0.4, "Araçlar", boyut=20, font=BASLIK_FONT, kalin=True, renk=LACIVERT)
araclar = [("SUMO 1.26", "Mikroskobik trafik simülatörü: her aracı tek tek yürütür"),
           ("TraCI", "Python’dan simülasyona bağlanıp ışıkları değiştirme"),
           ("OpenStreetMap + netedit", "Gerçek yol ağını alma ve kavşakları elle düzenleme"),
           ("E2 dedektörleri", "Kavşak yaklaşımlarında araç sayan sanal sensörler"),
           ("Python + PyTorch", "Ajanlar, sinir ağları, eğitim; scipy ile istatistik")]
for i, (b, a) in enumerate(araclar):
    y = 2.1 + i * 0.92
    kutu(s, 0.6, y, 5.9, 0.8, ACIK)
    rozet(s, 0.75, y + 0.15, str(i + 1), MAVI, cap=0.5, boyut=15)
    metin(s, 1.4, y + 0.04, 5.0, 0.35, b, boyut=16, kalin=True, renk=LACIVERT)
    metin(s, 1.4, y + 0.38, 5.0, 0.4, a, boyut=14, renk=GRI)
metin(s, 6.9, 1.6, 6, 0.4, "Yöntemler", boyut=20, font=BASLIK_FONT, kalin=True, renk=LACIVERT)
yontemler = [("Pekiştirmeli öğrenme", "Deneme-yanılma ile ödülü en büyük yapan davranışı öğrenme", "temel"),
             ("Double DQN", "Q değerlerini sinir ağıyla tahmin; aşırı iyimser tahmini azaltır", "van Hasselt 2016"),
             ("Kalkanlı öğrenme", "Güvenlik kuralı eğitim sırasında da açık", "Alshiekh 2018"),
             ("Basınç ödülü", "Giren − çıkan araç: aracı dolu yola gönderme", "PressLight 2019"),
             ("Duran / hareketli ayrımı", "Kuyruk ile yaklaşan aracı ayrı görme", "Advanced-XLight 2022"),
             ("Komşu kuyruğu", "Önceki ve sonraki kavşağın ana yol kuyruğu", "CoLight 2019")]
for i, (b, a, k) in enumerate(yontemler):
    y = 2.1 + i * 0.77
    kutu(s, 6.9, y, 5.83, 0.68, ACIK_YESIL if i < 2 else ACIK)
    metin(s, 7.05, y + 0.02, 3.3, 0.33, b, boyut=15, kalin=True, renk=LACIVERT)
    metin(s, 10.2, y + 0.04, 2.45, 0.3, k, boyut=11, renk=GRI, hiza=PP_ALIGN.RIGHT, italik=True)
    metin(s, 7.05, y + 0.33, 5.6, 0.33, a, boyut=14, renk=YAZI)

# ============================================================================= 7 RL NASIL CALISIR
s = slayt("rl", "Pekiştirmeli Öğrenme Nasıl Çalışır?",
          "Ajan her 10 saniyede trafiğe bakar, bir karar verir, sonucuna göre ceza alır ve zamanla öğrenir",
          notlar=(
              "[~45 sn] Pekiştirmeli öğrenmeyi bir sürücü kursu gibi düşünebiliriz. Ajan önce trafiğe bakıyor: buna "
              "durum diyoruz, yani hangi yönde kaç araç duruyor, hangi yön ne zamandır kırmızıda. Sonra bir karar "
              "veriyor: üç yeşil fazdan hangisi yansın. Simülasyon 10 saniye ilerliyor ve ajan bir puan alıyor: "
              "araçlar ne kadar beklediyse o kadar ceza. Başta kararlar rastgele; ajan milyonlarca kararın sonucunu "
              "hafızasında tutup cezayı azaltan kararları öğreniyor. Kimse ona kural yazmıyor; davranışı kendisi buluyor."))
kutu_yazi(s, 0.8, 2.2, 3.2, 2.6, ["**AJAN**", "Sinir ağı", "(her kavşakta bir tane)"], renk=MAVI, yazi_renk=BEYAZ,
          boyut=18)
kutu(s, 7.6, 1.75, 5.1, 3.6, ACIK)
resim(s, G3 / "kavsak_04.png", 7.75, 1.9, w=4.8, h=2.8)
metin(s, 7.75, 4.75, 4.8, 0.5, "ORTAM: SUMO’daki trafik", boyut=17, kalin=True, renk=LACIVERT, hiza=PP_ALIGN.CENTER)
ok(s, 4.1, 2.55, 7.5, 2.55, MAVI, 3.5)
metin(s, 4.2, 1.95, 3.2, 0.6, "**EYLEM:** 3 yeşil fazdan biri", boyut=15, renk=MAVI, hiza=PP_ALIGN.CENTER)
ok(s, 7.5, 3.55, 4.1, 3.55, KOYU_MAVI, 3.5)
metin(s, 4.2, 3.0, 3.2, 0.55, "**DURUM:** kuyruklar, süreler", boyut=15, renk=KOYU_MAVI, hiza=PP_ALIGN.CENTER)
ok(s, 7.5, 4.5, 4.1, 4.5, TURUNCU, 3.5)
metin(s, 4.2, 3.95, 3.2, 0.55, "**ÖDÜL / CEZA:** bekleme ne kadar", boyut=15, renk=TURUNCU, hiza=PP_ALIGN.CENTER)
adim = [("1", "Bak", "Durum vektörünü oku (15–23 sayı)"), ("2", "Seç", "Q değeri en yüksek fazı seç; başta bazen rastgele dene"),
        ("3", "Uygula", "10 s simüle et; faz değişiyorsa 5 s sarı"), ("4", "Öğren", "(durum, eylem, ceza) hafızaya; ağı güncelle")]
for i, (n, b, a) in enumerate(adim):
    x = 0.6 + i * 3.1
    kutu(s, x, 5.65, 2.95, 1.15, ACIK)
    rozet(s, x + 0.15, 5.83, n, LACIVERT, cap=0.45, boyut=14)
    metin(s, x + 0.72, 5.75, 2.15, 0.35, b, boyut=16, kalin=True, renk=LACIVERT)
    metin(s, x + 0.72, 6.08, 2.15, 0.7, a, boyut=13, renk=GRI)

# ============================================================================= 8 YOL HARITASI
s = slayt("yol", "Denediklerimiz ve Neden Bir Sonrakine Geçtik",
          "Tek kavşakta tablo ile başladık, sorunları ölçerek adım adım asıl yönteme ulaştık",
          notlar=(
              "[~60 sn] Projeye doğrudan son yöntemle başlamadık. Önce Türkiş kavşağında klasik Q-tablosu denedik; "
              "kuyrukları dört seviyeye bölmek zorunda kaldık, 192 durumla trafik çok kaba temsil ediliyordu, bu "
              "yüzden sinir ağına geçtik. DQL’i yine tek kavşakta kuyruk ödülüyle kurduk, sonra ödülü bekleme süresine "
              "çevirip on kavşağa genişlettik. Koridor ölçümünde bu model ortalamada iyi göründü ama üç ciddi sorun "
              "çıktı; birazdan anlatacağım. Önce modele sonradan kural ekledik; işe yaradı ama iyi sonucu çoğunlukla "
              "kural sağlıyordu. Öğrenmesiz Max-Pressure yöntemini de denedik, bu koridorda başarısız oldu. Sonunda "
              "asıl yöntemimiz Kalkanlı Koridor DQN’i geliştirdik. Son olarak test trafiğinde bir hata bulduk, "
              "düzelttik ve modeli doğru trafikte yeniden eğitip final testi yaptık."))
yol = [("Q-tablosu", "Türkiş, tek kavşak", "192 durumluk tablo trafiği çok kaba gösteriyor → sinir ağı", GRI),
       ("DQL – kuyruk", "Türkiş, tek kavşak", "Sinir ağı çalıştı → ödülü bekleme yapıp 10 kavşağa yay", GRI),
       ("DQL – bekleme", "10 kavşak, ayrı ayrı", "%17 hızlı ama kilitlenme, sarısız geçiş, açlık", KIRMIZI),
       ("DQL + kural", "Sonradan güvenlik katmanı", "Sorun çözüldü ama kural 885 kez/senaryo devrede", TURUNCU),
       ("Max-Pressure", "Öğrenmesiz yöntem", "Bu koridorda 97 dk: yan yollar tıkandı", TURUNCU),
       ("Kalkanlı Koridor DQN", "Asıl yöntem", "Kuralı eğitime kattık, 10 ajan birlikte öğrendi", MAVI),
       ("Final test", "Hata düzeltildi", "Giriş kuyruğu hatası bulundu; doğru trafikte yeniden eğitim", YESIL)]
for i, (b, alt_b, neden, renk) in enumerate(yol):
    x = 0.6 + i * 1.78
    if i < len(yol) - 1:
        ok(s, x + 0.95, 2.05, x + 1.78 + 0.35, 2.05, ACIK_GRI, 3)
    rozet(s, x + 0.35, 1.75, str(i + 1), renk, cap=0.6, boyut=18)
    kutu(s, x, 2.6, 1.68, 3.3, ACIK)
    metin(s, x + 0.1, 2.7, 1.5, 0.8, b, boyut=16, kalin=True, renk=LACIVERT)
    metin(s, x + 0.1, 3.5, 1.5, 0.7, alt_b, boyut=13, renk=GRI, italik=True)
    metin(s, x + 0.1, 4.25, 1.5, 1.6, neden, boyut=14, renk=YAZI)
kutu(s, 0.6, 6.1, 12.13, 0.7, LACIVERT)
metin(s, 0.9, 6.1, 11.6, 0.7, "Her geçişin sebebi bir ölçüm: sorunu önce sayıyla gördük, sonra yöntemi değiştirdik",
      boyut=17, renk=BEYAZ, dikey=MSO_ANCHOR.MIDDLE, hiza=PP_ALIGN.CENTER)

# ============================================================================= 9 BASARISIZLIK -> COZUM
s = slayt("sorun", "Neyde Başarısız Olduk? İlk Modelin (DQL) Üç Sorunu",
          "Ortalama süre %17 kısaldı ama ayrıntılı ölçümde kabul edilemez davranışlar çıktı",
          notlar=(
              "[~60 sn] İlk DQL modelimiz ortalamada sabit ışıktan yüzde 17 hızlı görünüyordu, ama ayrıntıya bakınca üç "
              "sorun vardı. Bir: kilitlenme. Ajanları 12 bin saniyelik bölümlerle eğitmiştik; trafik ise boşalana "
              "kadar 17-19 bin saniye sürüyordu. Ajan bu dönemi hiç görmediği için Turgut Özal kavşağı koridoru "
              "kırmızıda tuttu, araçlar 52 dakika bekledi. İki: ışık sarı yanmadan yeşilden kırmızıya geçiyordu; "
              "senaryo başına 82 acil fren. Üç: bazı yan yollar hiç yeşil almadı, takılan araçları simülasyon zorla "
              "taşıdı. Sağ tarafta her sorun için yeni yöntemde ne değiştirdiğimiz var."))
satir = [("Kilitlenme", "52 dk", "Turgut Özal koridoru kırmızıda tuttu; eğitim 3,3 saatte (12.000 s) bitiyordu, trafik 5,3 saat (19.000 s) sürüyordu",
          "Bölümü **5,3 saate (19.000 s)** uzattık: ajan trafiğin boşalmasını da görüyor"),
         ("Güvensiz geçiş", "82", "Acil fren / senaryo; sarı yanmadan yeşilden kırmızıya 2686 geçiş",
          "Her geçişte doğru **5 s sarı**; sarı hiçbir zaman atlanmıyor"),
         ("Yan yol açlığı", "187", "Takılan araç / senaryo: yan yollar yeşil alamadı, simülasyon aracı zorla taşıdı",
          "**Açlık cezası** + eğitimde açık **90 s kalkan**")]
for i, (b, d, a, c) in enumerate(satir):
    y = 1.65 + i * 1.75
    kutu(s, 0.6, y, 6.6, 1.55, ACIK_KIRMIZI)
    metin(s, 0.85, y + 0.12, 1.9, 0.9, d, boyut=38, font=BASLIK_FONT, kalin=True, renk=KIRMIZI)
    metin(s, 2.75, y + 0.12, 4.3, 0.4, b, boyut=18, kalin=True, renk=LACIVERT)
    metin(s, 2.75, y + 0.52, 4.3, 1.0, a, boyut=14, renk=YAZI)
    ok(s, 7.3, y + 0.78, 7.85, y + 0.78, YESIL, 3.5)
    kutu(s, 7.95, y, 4.78, 1.55, ACIK_YESIL)
    metin(s, 8.15, y + 0.1, 4.4, 0.35, "Çözüm", boyut=13, kalin=True, renk=YESIL)
    metin(s, 8.15, y + 0.45, 4.4, 1.05, c, boyut=16, renk=YAZI)

# ============================================================================= 10 KALKANLI KORIDOR DQN
s = slayt("kkdqn", "Asıl Yöntem: Kalkanlı Koridor DQN",
          "Ajan önerir, kalkan denetler, ışık uygulanır; ajan gerçekte uygulanan karardan öğrenir",
          notlar=(
              "[~45 sn] Asıl yöntemimizin döngüsü bu. SUMO’dan durum okunuyor, ajan bir faz öneriyor, bu öneri önce "
              "güvenlik kalkanından geçiyor, sonra 5 saniyelik sarıyla ışığa uygulanıyor. Ajan ödülü alıyor ve "
              "hafızasına gerçekte uygulanan kararı yazıyor. Eski modele göre dört şey değişti: ajan daha fazla şey "
              "görüyor, ödül dört parçalı, kalkan eğitimde de açık ve on ajan aynı simülasyonda birlikte eğitiliyor. "
              "Sinir ağının yapısını bilerek değiştirmedik, böylece iyileşmenin nereden geldiği net."))
dongu = [("Trafik\n(SUMO + TraCI)", GRI), ("Ajan\n(Double DQN)", MAVI), ("Kalkan\n(güvenlik kuralı)", KOYU_MAVI),
         ("Trafik ışığı\n(5 s sarı)", GRI)]
etiket = ["durum", "önerilen faz", "uygulanan faz"]
for i, (b, r) in enumerate(dongu):
    x = 0.8 + i * 3.15
    kutu_yazi(s, x, 1.85, 2.45, 1.1, b.split("\n"), renk=r, yazi_renk=BEYAZ, boyut=17, kalin=True)
    if i < 3:
        ok(s, x + 2.5, 2.4, x + 3.1, 2.4, GRI, 3)
        metin(s, x + 2.05, 1.52, 1.5, 0.32, etiket[i], boyut=12, renk=GRI, hiza=PP_ALIGN.CENTER)
c1 = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(11.27), Inches(2.95), Inches(11.27), Inches(3.4))
c1.line.color.rgb = TURUNCU; c1.line.width = Pt(3)
c2 = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(11.27), Inches(3.4), Inches(2.02), Inches(3.4))
c2.line.color.rgb = TURUNCU; c2.line.width = Pt(3)
ok(s, 2.02, 3.4, 2.02, 3.0, TURUNCU, 3)
metin(s, 3.0, 3.42, 7.5, 0.4, "ödül / ceza  ·  hafızaya “uygulanan” faz yazılır", boyut=14, renk=TURUNCU,
      hiza=PP_ALIGN.CENTER, kalin=True)
yeni = [("Daha çok görüyor", "Duran / hareketli araç, kırmızı yaşı, komşu kavşak kuyruğu", "DQL: yalnız kuyruk + faz"),
        ("Dört parçalı ödül", "Bekleme + basınç + açlık + faz değiştirme", "DQL: bekleme + faz değiştirme"),
        ("Kalkan eğitimde açık", "90 s kırmızıda bekleyen varsa ona yeşil; ajan bununla öğrenir", "DQL: kural yok"),
        ("Birlikte eğitim", "10 ajan aynı simülasyonda, 5,3 saatlik (19.000 s) bölümler", "DQL: tek tek, 3,3 saat (12.000 s)")]
for i, (b, a, eski) in enumerate(yeni):
    x = 0.6 + i * 3.1
    kutu(s, x, 4.1, 2.95, 2.65, ACIK)
    rozet(s, x + 0.2, 4.28, str(i + 1), MAVI, cap=0.45, boyut=14)
    metin(s, x + 0.75, 4.3, 2.1, 0.45, b, boyut=16, kalin=True, renk=LACIVERT)
    metin(s, x + 0.2, 4.9, 2.6, 1.2, a, boyut=14, renk=YAZI)
    metin(s, x + 0.2, 6.2, 2.6, 0.45, eski, boyut=12, renk=GRI, italik=True)

# ============================================================================= 11 DURUM / GIRIS NORONLARI
s = slayt("durum", "Ajan Ne Görüyor? Kavşak Başına Giriş Nöronları",
          "Giriş sayısı kavşaktaki dedektör grubu sayısına bağlı: üç yollu 15, göbek 21–23 giriş",
          notlar=(
              "[~45 sn] Her kavşaktaki ajanın gördüğü sayıların listesi bu. Her dedektör grubu için iki sayı var: "
              "duran araç ve hareket eden araç. Üç yollu kavşakta 3 grup, göbekte 6 ya da 7 grup olduğu için giriş "
              "sayısı farklı. Bunlara her faz için ‘kaç saniyedir yeşil almadı’ bilgisi, şu anki faz, fazın kaç "
              "saniyedir yandığı ve önceki ile sonraki kavşağın ana yol kuyruğu ekleniyor. Böylece üç yollu "
              "kavşakta 15, Yeşilyurt’ta 21, diğer göbeklerde 23 giriş nöronu oluyor. Tüm değerler 0 ile 1 civarına "
              "ölçekleniyor ki ağ daha kolay öğrensin."))
resim(s, G3 / "giris_noron.png", 0.5, 1.55, w=8.4, h=5.25)
kutu(s, 9.15, 1.6, 3.58, 5.2, ACIK)
metin(s, 9.35, 1.72, 3.2, 0.4, "Hesap (göbek, 7 grup)", boyut=16, kalin=True, renk=LACIVERT)
hesap = [("7 × 2", "duran + hareketli"), ("+ 3", "kırmızı yaşı"), ("+ 3", "şu anki faz (1-0-0)"),
         ("+ 1", "faz süresi"), ("+ 2", "komşu kuyruğu"), ("= 23", "giriş nöronu")]
for i, (d, e) in enumerate(hesap):
    y = 2.22 + i * 0.5
    metin(s, 9.35, y, 1.0, 0.45, d, boyut=17, kalin=True, renk=MAVI if i < 5 else LACIVERT, font=BASLIK_FONT)
    metin(s, 10.4, y + 0.04, 2.3, 0.45, e, boyut=14, renk=YAZI)
metin(s, 9.35, 5.3, 3.25, 1.45, ["**Ölçekleme:** araç ÷ 40,", "kırmızı yaşı ÷ 120 s,", "faz süresi ÷ 60 s"],
      boyut=14, renk=GRI, aralik=2)

# ============================================================================= 12 SINIR AGI
s = slayt("ag", "Sinir Ağı: Neden 128 × 128 ve Neden 3 Çıkış?",
          "Her kavşakta ayrı ağ: giriş (15–23) → 128 → 128 → 3 · tam bağlantılı katmanlar, ReLU",
          notlar=(
              "[~45 sn] Her kavşakta aynı yapıda ama ayrı bir ağ var. Çıkış 3 nöron, çünkü her kavşağın ışık programında "
              "üç yeşil faz var ve ajan bunlardan birini seçiyor; her çıkış ‘bu fazı seçersem gelecekte ne kadar ceza "
              "alırım’ tahmini. Gizli katmanlar 128’er nöron. Bunu ilk DQL modelinden aldık ve bilerek değiştirmedik: "
              "girişler zaten az sayıda ve anlamlı, büyük bir ağa gerek yok, küçük ağ hızlı ve kararlı öğreniyor. "
              "Asıl sebep adil karşılaştırma: ağı aynı bırakınca iyileşmenin ağdan değil, durum, ödül ve kalkandan "
              "geldiği görülüyor. Ayrı bir ağ boyutu taraması yapmadık. Bir göbek ağında yaklaşık 20 bin parametre var."))
resim(s, G2 / "sekil_mimari.png", 0.5, 1.55, w=7.6, h=3.7)
kutu(s, 8.4, 1.6, 4.33, 1.95, ACIK)
metin(s, 8.6, 1.7, 4.0, 0.4, "Neden 3 çıkış?", boyut=18, kalin=True, renk=LACIVERT)
metin(s, 8.6, 2.12, 4.0, 1.4, "Her kavşağın programı 6 fazlı: **3 yeşil + 3 sarı**. Ajan yalnız yeşili seçer; sarıyı "
      "sistem otomatik ekler. Her çıkış bir fazın Q değeri.", boyut=14)
kutu(s, 8.4, 3.7, 4.33, 3.1, ACIK)
metin(s, 8.6, 3.8, 4.0, 0.4, "Neden 128 × 128?", boyut=18, kalin=True, renk=LACIVERT)
metin(s, 8.6, 4.22, 4.0, 2.55, [
    "• Girişler az (15–23) ve önceden ölçeklenmiş; büyük ağa gerek yok",
    "• Küçük ağ hızlı, kararlı öğrenir; karar milisaniyeler sürer",
    "• **Eski DQL ile aynı** bırakıldı: fark ağdan değil yöntemden gelsin",
    "• Boyut taraması yapılmadı"], boyut=14, aralik=4)
tablo(s, 0.6, 5.45, [3.6, 1.2, 1.2, 1.6],
      [["Kavşak tipi", "Giriş", "Çıkış", "Parametre"],
       ["Göbek (4 kavşak)", "23", "3", "19.971"],
       ["Yeşilyurt AVM (göbek)", "21", "3", "19.715"]], satir_h=0.42, boyut=14)
metin(s, 0.6, 6.75, 7.6, 0.3, "Üç yollu (5 kavşak): 15 giriş, 18.947 parametre · 10 ağın toplamı 194.334", boyut=12,
      renk=GRI)

# ============================================================================= 13 ODUL-CEZA
s = slayt("odul", "Ödül–Ceza Sistemi: Ödül Ne?",
          "Ödül, cezanın eksi işaretlisidir: ajan cezayı küçültmeye çalışır, en iyi ödül 0’dır",
          notlar=(
              "[~60 sn] ‘Cezayı azaltmak amaç’ dedik; peki ödül ne? Bizde ayrı bir artı puan yok: ödül, cezanın "
              "eksi işaretlisi. Her 10 saniyede dört parçalı bir maliyet hesaplıyoruz: araçların bekleme süresi, "
              "kavşağa giren ile çıkan araç farkı yani basınç, bir yön 60 saniyeden uzun kırmızıda kalırsa açlık "
              "cezası ve faz değiştirdiyse yarım puan. Ödül bu maliyetin onda birinin eksisi. Yani ödül hiçbir zaman "
              "pozitif değil; en iyi durum sıfır, yani hiç bekleyen araç yok. Ajan ödülü büyütmeye, yani sıfıra "
              "yaklaştırmaya çalışıyor. Ağırlıkları bire bir aldık çünkü her terimi önceden aynı ölçeğe getirdik."))
kutu(s, 0.6, 1.65, 12.13, 1.3, LACIVERT)
metin(s, 0.95, 1.72, 11.5, 0.55, "maliyet = 1·(bekleme ÷ 1000) + 1·(|basınç| ÷ 100) + 1·açlık + 0,5·(faz değişti)",
      boyut=22, font="Cambria Math", renk=BEYAZ, hiza=PP_ALIGN.CENTER)
metin(s, 0.95, 2.3, 11.5, 0.55, "ödül = max(−10 ; −0,1 × maliyet)      →      en iyi ödül = 0 (hiç bekleme yok)",
      boyut=20, font="Cambria Math", renk=RGBColor(0x8F, 0xC1, 0xFF), hiza=PP_ALIGN.CENTER)
terim = [("Bekleme", "Kavşak dedektörlerindeki araçların toplam bekleme süresi (s)", "Uzun beklemeyi", MAVI, "DQL’de vardı"),
         ("Basınç", "Giriş şeritlerindeki araç − çıkış şeritlerindeki araç", "Aracı dolu yola göndermeyi", LACIVERT, "yeni"),
         ("Açlık", "Bekleyen aracı olan yön 60 s’den uzun kırmızıysa: (süre − 60) ÷ 30", "Yan yolun unutulmasını",
          TURUNCU, "yeni"),
         ("Faz değiştirme", "Faz değiştiyse sabit 0,5", "Gereksiz sık geçişi (sarıda zaman kaybı)", GRI, "DQL’de vardı")]
for i, (b, tanim, engel, r, durum) in enumerate(terim):
    x = 0.6 + i * 3.1
    kutu(s, x, 3.2, 2.95, 3.55, ACIK)
    kutu(s, x + 0.2, 3.38, 0.32, 0.32, r, sekil=MSO_SHAPE.OVAL)
    metin(s, x + 0.62, 3.3, 2.25, 0.45, b, boyut=18, kalin=True, renk=LACIVERT)
    metin(s, x + 0.2, 3.85, 2.6, 1.3, tanim, boyut=14, renk=YAZI)
    metin(s, x + 0.2, 5.2, 2.6, 0.35, "Neyi engeller?", boyut=12, kalin=True, renk=GRI)
    metin(s, x + 0.2, 5.5, 2.6, 0.75, engel, boyut=14, renk=YAZI)
    metin(s, x + 0.2, 6.3, 2.6, 0.35, durum, boyut=12, renk=YESIL if durum == "yeni" else GRI, kalin=True)

# ============================================================================= 14 ODUL ORANLARI
s = slayt("odul_pay", "Ödülün Parçaları: Hangi Ceza Ne Kadar Yer Tutuyor?",
          "Ana eğitimin ilk ve son bölümünde maliyetin dağılımı (10 ajanın tüm kararlarının ortalaması)",
          notlar=(
              "[~45 sn] Bu grafik eğitim kayıtlarından: maliyetin dört parçasının payı. İlk bölümde ajan rastgele "
              "davranıyor, karar başına maliyet yaklaşık 4. Otuzuncu bölümde 1,1’e iniyor; yüzde 73 azalma. En büyük "
              "pay basınç: ajan araçları dolu yola göndermemeyi öğrenmek zorunda. Bekleme payı yüzde 36’dan 18’e "
              "düşüyor. Açlık cezası küçük ama önemli: yan yol beklerken 60. saniyede başlıyor ve kalkan 90. saniyede "
              "devreye girmeden ajanı uyarıyor. Ablasyonda bu iki terimi çıkarınca orta trafikte süre 2370 saniye uzadı."))
resim(s, G3 / "odul_pay.png", 0.5, 1.55, w=8.6, h=3.6)
rakam(s, 9.35, 1.65, 3.38, "4,07 → 1,12", "Karar başına maliyet (1. → 30. bölüm), %73 azaldı", renk=YESIL, boyut=30)
rakam(s, 9.35, 3.4, 3.38, "−0,41 → −0,11", "Ortalama ödül (0’a yaklaşıyor)", renk=MAVI, boyut=30)
kutu(s, 0.6, 5.4, 6.0, 1.4, ACIK)
metin(s, 0.85, 5.4, 5.6, 1.4, [
    "**Neden 60 s açlık, 90 s kalkan?** Ceza kalkandan 30 s önce başlar; ajan kalkan devreye girmeden yan yola "
    "yeşil vermeyi öğrenir."], boyut=15)
kutu(s, 6.85, 5.4, 5.88, 1.4, ACIK)
metin(s, 7.1, 5.4, 5.45, 1.4, [
    "**Neden ×0,1 ve −10 sınırı?** Ödülü küçük bir aralıkta tutup öğrenmeyi kararlı yapmak; aşırı uç bir an ağı "
    "bozmasın."], boyut=15)

# ============================================================================= 15 KALKAN
s = slayt("kalkan", "Güvenlik Kalkanı: Kural Ne Zaman Devreye Giriyor?",
          "Kural eğitimde de açık; ajan kuralı tetiklemeyen davranışı kendisi öğreniyor",
          notlar=(
              "[~45 sn] Kalkan basit bir kural: bir yön 90 saniyedir kırmızıysa ve orada bekleyen araç varsa, ajan ne "
              "derse desin o yöne yeşil veriliyor. Önemli olan bu kuralın eğitim sırasında da açık olması ve hafızaya "
              "gerçekte uygulanan kararın yazılması. Böylece ajan, kalkana ihtiyaç bırakmayan davranışı öğreniyor: "
              "ilk bölümde kalkan 984 kez devreye girerken son bölümde 59 kez giriyor. Final testte kalkan kararların "
              "yalnızca yüzde 1 ile 5’ine müdahale ediyor; yani başarıyı kural değil öğrenilen davranış sağlıyor."))
kutu_yazi(s, 0.7, 1.75, 3.0, 0.95, "Ajan bir faz önerir", renk=MAVI, yazi_renk=BEYAZ, boyut=17, kalin=True)
ok(s, 2.2, 2.72, 2.2, 3.05, GRI, 3)
kutu_yazi(s, 0.35, 3.1, 3.7, 1.7, ["Bir yön **≥ 90 s** kırmızı", "VE orada bekleyen", "araç var mı?"],
          renk=SARI, yazi_renk=LACIVERT, boyut=15, sekil=MSO_SHAPE.DIAMOND)
ok(s, 4.05, 3.95, 4.75, 3.95, GRI, 3)
metin(s, 4.0, 3.5, 0.8, 0.4, "Hayır", boyut=13, kalin=True, renk=GRI, hiza=PP_ALIGN.CENTER)
kutu_yazi(s, 4.8, 3.45, 2.6, 1.0, "Ajanın önerisi uygulanır", renk=ACIK_YESIL, yazi_renk=YAZI, boyut=15)
ok(s, 2.2, 4.82, 2.2, 5.3, GRI, 3)
metin(s, 2.3, 4.88, 0.8, 0.4, "Evet", boyut=13, kalin=True, renk=GRI)
kutu_yazi(s, 0.7, 5.35, 3.0, 1.1, "O yöne yeşil veren faz uygulanır", renk=KOYU_MAVI, yazi_renk=BEYAZ, boyut=15)
ok(s, 3.75, 5.9, 4.75, 5.9, GRI, 3)
ok(s, 6.1, 4.47, 6.1, 5.35, GRI, 3)
kutu_yazi(s, 4.8, 5.4, 2.6, 1.05, ["Faz değişiyorsa", "**5 s sarı**"], renk=SARI, yazi_renk=LACIVERT, boyut=15)
ok(s, 7.45, 5.9, 7.95, 5.9, GRI, 3)
kutu_yazi(s, 8.0, 5.3, 4.73, 1.25, ["Uygulanan faz hafızaya yazılır:", "**ajan bundan öğrenir**"], renk=LACIVERT,
          yazi_renk=BEYAZ, boyut=15)
rakam(s, 8.0, 1.7, 4.73, "984 → 59", "Eğitimde bölüm başına kalkan müdahalesi (1. → 30. bölüm)", renk=YESIL, boyut=36)
rakam(s, 8.0, 3.35, 4.73, "%1,2 – 4,8", "Final testte kararların kalkanca değiştirilen oranı", renk=MAVI, boyut=36)

# ============================================================================= 16 KARAR ORNEKLERI
s = slayt("karar", "Hangi Durumda Ne Karar Veriyor?",
          "Eğitilmiş modele (Türkiş kavşağı) elle kurulmuş dört trafik durumu verildi; çubuklar ağın gerçek çıktısı",
          notlar=(
              "[~50 sn] Ajanın nasıl düşündüğünü görmek için eğitilmiş Türkiş modeline dört durum verdik. Çubuklar "
              "ağın gerçek çıktısı: her fazın Q değeri, yani ‘bu fazı seçersem gelecekte toplam ne kadar ceza alırım’ "
              "tahmini. Değerler negatif; sıfıra en yakın olan seçiliyor. Ana yolda 25 araç varken ana yolu açık "
              "tutuyor. Yan yolda 12 araç 80 saniyedir beklerken, yani kalkanın 90 saniyesinden önce, yan yolu açıyor. "
              "Dönüşte kuyruk birikince dönüşü açıyor. Yan yol boşalınca ana yola geri dönüyor. Bunların hiçbiri "
              "kural olarak yazılmadı; ajan cezadan öğrendi."))
resim(s, G3 / "karar.png", 0.5, 1.6, w=12.33, h=3.85)
kutu(s, 0.6, 5.65, 12.13, 1.15, ACIK)
metin(s, 0.9, 5.7, 11.6, 1.05, [
    "**Q değeri** = “bu fazı seçersem bundan sonra toplam ne kadar ceza alırım” tahmini. Hepsi negatif; **0’a en yakın** "
    "olan seçilir (yeşil). Kararların hiçbiri elle yazılmış kural değil, cezadan öğrenildi."], boyut=15,
    dikey=MSO_ANCHOR.MIDDLE)

# ============================================================================= 17 PARAMETRELER 1
s = slayt("param1", "Parametreler Neden Bu Değerde? (1/2) Trafik ve Güvenlik",
          "Çoğu değer gözlenen bir sorundan ya da mevcut sinyal programından geliyor; deneme-yanılma ile değil",
          notlar=(
              "[~45 sn] Parametreleri neden böyle seçtik? Trafik tarafındakilerin çoğu bir sebebe dayanıyor. Sarı 5 "
              "saniye, çünkü mevcut programda sarı 5 saniye; eski modelde 3 saniyeydi ve acil frenlere yol açtı. "
              "Bölüm 19 bin saniye, çünkü trafiğin boşalması o kadar sürüyor; 12 bin saniyede bitince kilitlenme "
              "olmuştu. 90 saniyelik kalkan yan yol açlığını kırmak için, açlık cezası ondan 30 saniye önce başlıyor. "
              "Karar aralığı ve asgari yeşil ilk denemeden beri aynı; fazın anlamsız kısa yanmasını önlüyor."))
tablo(s, 0.6, 1.65, [2.7, 1.6, 6.0, 1.83], [
    ["Parametre", "Değer", "Neden?", "Dayanak"],
    ["Sarı süresi", "5 s", "Mevcut sinyal programındaki sarı; eski DQL’deki 3 s acil frene yol açtı",
     ("Mevcut program", KOYU_MAVI)],
    ["Bölüm uzunluğu", "19.000 s", "Trafik 17.000–19.000 s’de boşalıyor; 12.000 s’de kesince kilitlenme oldu",
     ("Gözlenen sorun", TURUNCU)],
    ["Kalkan (azami kırmızı)", "90 s", "Yan yol açlığını (187 takılan araç) kırmak için tetik eşiği",
     ("Gözlenen sorun", TURUNCU)],
    ["Açlık cezası eşiği", "60 s", "Ceza kalkandan 30 s önce başlasın; ajan kurala gelmeden öğrensin",
     ("Tasarım", YESIL)],
    ["Karar aralığı", "10 s", "İlk denemeden beri sabit; sık karar ama gereksiz titreşim yok", ("Tasarım", YESIL)],
    ["Asgari yeşil", "20 s", "Bir faz anlamsız kısa yanmasın; araç kalkıp geçebilsin", ("Tasarım", YESIL)],
    ["Ölçekleme", "÷40, ÷120, ÷60", "Sayıları benzer büyüklüğe getirmek: 20 araç, 60 s kırmızı, 30 s faz → hepsi 0,5", ("Ölçek", GRI)],
], satir_h=0.62, boyut=14)

# ============================================================================= 18 PARAMETRELER 2
s = slayt("param2", "Parametreler Neden Bu Değerde? (2/2) Öğrenme",
          "Öğrenme ayarları DQN literatüründe yaygın değerler; bazıları ilk modeldeki sorunlara göre düzeltildi",
          notlar=(
              "[~45 sn] Öğrenme tarafında dürüst olmak gerekirse sistematik bir hiperparametre taraması yapmadık; "
              "bir eğitim yaklaşık 10 saat sürüyor. Öğrenme oranı, mini-yığın, bellek boyutu DQN çalışmalarında yaygın "
              "değerler. Bazılarını eski modelde gördüğümüz sorunlara göre düzelttik: keşif oranı eskiden ilk bölümün "
              "yarısında bitiyordu, şimdi bölüm başına azalıyor ve yaklaşık 19 bölümde tabana iniyor. 30 bölüm "
              "seçtik çünkü öğrenme eğrileri 20. bölüm civarında düzleşiyor. Gamma 0,95 yaklaşık 3 dakikalık bir "
              "gelecek ufku demek, bu da bir-iki sinyal döngüsüne denk geliyor. Her bileşenin etkisini ise ablasyonla, "
              "yani tek tek çıkarıp yeniden eğiterek ölçtük."))
tablo(s, 0.6, 1.65, [2.7, 1.9, 5.7, 1.83], [
    ["Parametre", "Değer", "Neden?", "Dayanak"],
    ["İndirim (γ)", "0,95", "≈ 20 karar × 10 s ≈ 3 dk ileriye bakar; 1–2 sinyal döngüsü", ("Hesap", YESIL)],
    ["Keşif (ε)", "1 → 0,05", "Bölüm başına ×0,85; eskisi ilk bölümün yarısında bitiyordu", ("Gözlenen sorun", TURUNCU)],
    ["Bölüm sayısı", "30", "Eğriler ~20. bölümde düzleşiyor; pay bırakıldı", ("Gözlenen sorun", TURUNCU)],
    ["Hedef ağ", "1000 adımda", "DQN’de yaygın adım bazlı güncelleme (eskisi 5 bölümde birdi)", ("Literatür", KOYU_MAVI)],
    ["Öğrenme oranı", "0,0005", "DQN’de yaygın aralık (10⁻⁴–10⁻³); taranmadı", ("Literatür", KOYU_MAVI)],
    ["Mini-yığın / bellek", "64 / 50.000", "Yaygın DQN değerleri; ilk DQL ile aynı", ("Literatür", KOYU_MAVI)],
    ["Ödül ağırlıkları", "1 : 1 : 1 : 0,5", "Terimler önceden aynı ölçeğe getirildi; faz cezası DQL’den",
     ("Ölçek", GRI)],
], satir_h=0.6, boyut=14)
kutu(s, 0.6, 6.55, 12.13, 0.5, ACIK_YESIL)
metin(s, 0.85, 6.55, 11.7, 0.5, "Bileşenlerin etkisi **ablasyonla** ölçüldü: her parça tek tek çıkarılıp model sıfırdan "
      "eğitildi.", boyut=14, dikey=MSO_ANCHOR.MIDDLE)

# ============================================================================= 19 SURELER
s = slayt("sureler", "Süreler: Simülasyon, Eğitim ve Test",
          "Bir bölüm 5 saatlik trafiği ~20 dakikada simüle ediyor; tüm eğitimler ~100 saat sürdü",
          notlar=(
              "[~40 sn] Sürelerden bahsedeyim. Simülasyon saniye saniye ilerliyor, ajan 10 saniyede bir karar veriyor. "
              "Bir eğitim bölümü 19 bin saniye, yani yaklaşık 5 saatlik trafik; bu bilgisayarda yaklaşık 20 dakika "
              "sürüyor. Bir eğitim 30 bölüm, 8 ile 12 saat arası. Ana model, bağımsız tekrarlar, düzeltilmiş trafikte "
              "eğitimler ve ablasyonlarla toplam 10 eğitim yaptık, yaklaşık 102 saat. Final testte 387 ayrı simülasyon "
              "koşturduk, toplam yaklaşık 127 saat. Sağdaki eğrilerde eğitim boyunca seyahat süresinin 296 saniyeden "
              "99 saniyeye indiğini görüyorsunuz."))
sure = [("10 s", "karar aralığı\n(simülasyon adımı 1 s)"), ("~20 dk", "bir bölüm: 19.000 s ≈ 5,3 saat trafik"),
        ("~10 saat", "bir eğitim: 30 bölüm\n(8–12 saat arası)"), ("~102 saat", "10 eğitimin toplamı\n(ana, tekrarlar, ablasyon)"),
        ("~127 saat", "final test: 387 simülasyon\n(5 paralel)")]
for i, (d, e) in enumerate(sure):
    y = 1.6 + i * 1.04
    kutu(s, 0.6, y, 4.6, 0.92, ACIK)
    metin(s, 0.8, y + 0.1, 1.9, 0.7, d, boyut=24, font=BASLIK_FONT, kalin=True, renk=KOYU_MAVI,
          dikey=MSO_ANCHOR.MIDDLE)
    metin(s, 2.75, y + 0.06, 2.4, 0.8, e, boyut=13, renk=GRI, dikey=MSO_ANCHOR.MIDDLE, aralik=0)
resim(s, G / "sekil_ogrenme.png", 5.5, 1.55, w=7.25, h=5.25)

# ============================================================================= 20 SONUCLAR
s = slayt("sonuclar", "Sonuçlar: Final Test",
          "Eğitimde hiç kullanılmamış 10 senaryo × 3 trafik yoğunluğu; koridoru baştan sona geçen 100 test aracı",
          notlar=(
              "[~50 sn] Final testte yöntemleri eğitimde hiç görülmemiş on senaryoda ve üç yoğunlukta karşılaştırdık. "
              "Üç yoğunlukta da koridor süresi sabit programa göre kısaldı. Düşük trafikte yüzde 22: 20,5 dakikadan 15,9 "
              "dakikaya. Orta trafikte doğru talepte yeniden eğitilen modellerle yüzde 32: 43 dakikadan 29 dakikaya, "
              "yani yaklaşık 14 dakika. Yüksek trafikte yüzde 9: 51 dakikadan 46 dakikaya; yüksek trafik bilerek aşırı "
              "yoğun tutuldu, orada ana modelin farkı istatistiksel olarak anlamlı değil ama doğru talepte eğitilen "
              "modellerinki anlamlı. Güvenlik tarafında sarısız geçiş ve acil fren sıfır."))
resim(s, G / "sekil_final_sure.png", 0.5, 1.6, w=7.6, h=4.9)
seviye = [("−%22", "Düşük trafik", "20,5 dk (1230 s) → 15,9 dk (957 s)",
           "Ana model · anlamlı (p\u00a0=\u00a00,001)", YESIL),
          ("−%32", "Orta trafik", "43,0 dk (2582 s) → 29,1 dk (1745 s)",
           "~14 dk (837 s) daha kısa · doğru talepte eğitim · anlamlı (p\u00a0=\u00a00,002)", MAVI),
          ("−%9", "Yüksek trafik", "51,0 dk (3059 s) → 46,3 dk (2779 s)",
           "Doğru talepte eğitim · anlamlı (p\u00a0=\u00a00,030); ana model −%11, anlamlı değil", KOYU_MAVI)]
for i, (d, b, sure_y, ek, r) in enumerate(seviye):
    y = 1.6 + i * 1.62
    kutu(s, 8.35, y, 4.38, 1.48, ACIK)
    metin(s, 8.5, y + 0.12, 1.45, 0.7, d, boyut=30, font=BASLIK_FONT, kalin=True, renk=r)
    metin(s, 9.95, y + 0.08, 2.75, 0.35, b, boyut=16, kalin=True, renk=LACIVERT)
    metin(s, 9.95, y + 0.42, 2.75, 0.35, sure_y, boyut=13, renk=YAZI)
    metin(s, 8.5, y + 0.82, 4.15, 0.62, ek, boyut=12, renk=GRI, aralik=0)
kutu(s, 0.6, 6.6, 12.13, 0.45, ACIK_YESIL)
metin(s, 0.85, 6.6, 11.7, 0.45, "Her yoğunlukta sarısız geçiş ve acil fren **0**. Oranlar sabit süreli programa göre; "
      "doğru talepte eğitilen modeller aynı 7 test senaryosunda karşılaştırıldı.", boyut=13, dikey=MSO_ANCHOR.MIDDLE)

# ============================================================================= 21 SONUC
s = slayt("sonuc", "Sonuç", koyu=True, notlar=(
    "[~30 sn] Özetle: deneyerek öğrenen bir trafik ışığı kontrolü geliştirdik. İlk modelin kilitlenme, sarısız "
    "geçiş ve yan yol açlığı sorunlarını ölçüp tek tek çözdük. Koridor süresi düşük trafikte yüzde 22, orta trafikte "
    "yüzde 32, yüksek trafikte yüzde 9 kısaldı; güvenlik ihlali sıfır ve başarıyı kural değil öğrenme "
    "sağlıyor. Sınırlamamız: sonuçlar simülasyon ve talep sentetik. Teşekkür ederim."))
bulgu = [("Ne yaptık?", "10 kavşaklı koridorda her ışığı kendi kararını veren, birlikte eğitilmiş yapay zekâ ajanları"),
         ("Neyi çözdük?", "İlk modelin kilitlenme, sarısız geçiş ve yan yol açlığı sorunları → 0 acil fren, 0 sarısız geçiş"),
         ("Ne kazandık?", "Koridor süresi düşük trafikte **%22**, orta **%32** (~14 dk), yüksek **%9** kısaldı"),
         ("Kim karar veriyor?", "Kalkan kararların yalnız **%1,2–4,8**’ine dokunuyor: başarı öğrenmeden geliyor")]
for i, (b, a) in enumerate(bulgu):
    y = 1.45 + i * 1.05
    rozet(s, 0.65, y + 0.14, str(i + 1), [KIRMIZI, SARI, YESIL, MAVI][i], cap=0.6, boyut=18)
    metin(s, 1.5, y + 0.05, 3.0, 0.8, b, boyut=19, kalin=True, renk=RGBColor(0x8F, 0xC1, 0xFF),
          dikey=MSO_ANCHOR.MIDDLE)
    metin(s, 4.4, y + 0.05, 8.3, 0.8, a, boyut=18, renk=BEYAZ, dikey=MSO_ANCHOR.MIDDLE)
kutu(s, 0.6, 5.85, 12.13, 0.95, KOYU_MAVI)
metin(s, 0.95, 5.85, 11.5, 0.95, "**Sınırlama:** tüm sonuçlar SUMO simülasyonu, talep sentetik. Gerçek sayım verisiyle "
      "kalibrasyon ve kontrollü saha testi sonraki adım.", boyut=16, renk=BEYAZ, dikey=MSO_ANCHOR.MIDDLE)

# ============================================================================= 22 TESEKKUR
s = slayt("tesekkur", koyu=True, notlar="Dinlediğiniz için teşekkür ederim. Sorularınızı yanıtlamaya hazırım.")
kutu(s, W / 2 - 0.75, 1.2, 1.5, 1.5, BEYAZ, sekil=MSO_SHAPE.OVAL)
resim(s, G / "samu_logo.png", W / 2 - 0.66, 1.29, 1.32, 1.32)
metin(s, 0.6, 3.05, W - 1.2, 1.0, "Teşekkürler", boyut=48, font=BASLIK_FONT, kalin=True, renk=BEYAZ,
      hiza=PP_ALIGN.CENTER)
metin(s, 0.6, 4.1, W - 1.2, 0.6, "Sorularınız?", boyut=24, renk=RGBColor(0x8F, 0xC1, 0xFF), hiza=PP_ALIGN.CENTER)
metin(s, 0.6, 5.4, W - 1.2, 1.0, [f"**{OGRENCI}**", f"Danışman: {DANISMAN}"], boyut=16, renk=SOLUK,
      hiza=PP_ALIGN.CENTER, aralik=3)

prs.core_properties.title = BASLIK
prs.core_properties.author = OGRENCI
prs.save(CIKTI)
print("yazildi:", CIKTI, "slayt:", len(prs.slides))

# ----------------------------------------------------------------------------- PDF (PowerPoint varsa)

pdf = CIKTI.with_suffix(".pdf")
komut = ("$pp = New-Object -ComObject PowerPoint.Application; "
         f"$d = $pp.Presentations.Open('{CIKTI}', $true, $false, $false); "
         f"$d.SaveAs('{pdf}', 32); $d.Close(); $pp.Quit()")
r = subprocess.run(["powershell", "-NoProfile", "-Command", komut], capture_output=True, text=True)
print("yazildi:", pdf) if r.returncode == 0 else print("PDF uretilemedi:", r.stderr.strip()[:300])
