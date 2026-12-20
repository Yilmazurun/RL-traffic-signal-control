"""Bitirme projesi savunma sunumu -> rapor_kaynaklari/sunum_savunma.pptx (+ .pdf)

Sayilar final_rapor.docx ile aynidir; sekiller final_gorseller/ ve calisma_ozeti_gorseller/ altindadir.
Gerekir: python-pptx; PDF icin Microsoft PowerPoint + pywin32.
  python rapor_kaynaklari/sunum_savunma_olustur.py
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

BURASI = Path(__file__).resolve().parent
G = BURASI / "final_gorseller"
G2 = BURASI / "calisma_ozeti_gorseller"
CIKTI = BURASI / "sunum_savunma.pptx"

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
YESIL = RGBColor(0x1E, 0x9E, 0x5A)
KIRMIZI = RGBColor(0xC6, 0x28, 0x28)
ACIK = RGBColor(0xF1, 0xF5, 0xFA)
BEYAZ = RGBColor(0xFF, 0xFF, 0xFF)
YAZI = RGBColor(0x1E, 0x24, 0x2E)
GRI = RGBColor(0x5F, 0x66, 0x70)
SOLUK = RGBColor(0xB8, 0xC7, 0xDD)
BASLIK_FONT, GOVDE_FONT = "Cambria", "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
W, H = 13.333, 7.5
BOS = prs.slide_layouts[6]
SAYFA = [0]


# ----------------------------------------------------------------------------- yardimcilar
def kutu(s, x, y, w, h, renk=ACIK, sekil=MSO_SHAPE.ROUNDED_RECTANGLE, cizgi=None, yuvarlak=0.06):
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
        sh.line.color.rgb = cizgi; sh.line.width = Pt(1)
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


def slayt(baslik_yazisi=None, alt=None, koyu=False, notlar=None):
    s = prs.slides.add_slide(BOS)
    SAYFA[0] += 1
    if koyu:
        kutu(s, 0, 0, W, H, LACIVERT, sekil=MSO_SHAPE.RECTANGLE)
    if baslik_yazisi:
        metin(s, 0.6, 0.35, W - 1.2, 0.75, baslik_yazisi, boyut=30, font=BASLIK_FONT, kalin=True,
              renk=BEYAZ if koyu else LACIVERT)
    if alt:
        metin(s, 0.62, 1.07, W - 1.2, 0.45, alt, boyut=16, renk=SOLUK if koyu else GRI)
    if not koyu:
        metin(s, 0.6, H - 0.42, 6, 0.3, f"{OGRENCI}  ·  Bitirme Projesi", boyut=10, renk=GRI)
        metin(s, W - 1.6, H - 0.42, 1.0, 0.3, str(SAYFA[0]), boyut=10, renk=GRI, hiza=PP_ALIGN.RIGHT)
    if notlar:
        s.notes_slide.notes_text_frame.text = notlar
    return s


def rakam(s, x, y, w, deger, etiket, renk=MAVI, zemin=ACIK, h=1.45, boyut=40):
    """Buyuk sayi + kucuk etiket karti."""
    kutu(s, x, y, w, h, zemin)
    metin(s, x + 0.2, y + 0.12, w - 0.4, 0.75, deger, boyut=boyut, font=BASLIK_FONT, kalin=True, renk=renk)
    metin(s, x + 0.2, y + 0.12 + boyut / 72 * 1.25, w - 0.4, h - 0.3 - boyut / 72 * 1.25, etiket, boyut=13,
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


def kart(s, x, y, w, h, no, baslik_yazisi, govde, renk=MAVI, boyut=14):
    kutu(s, x, y, w, h, ACIK)
    rozet(s, x + 0.25, y + 0.25, no, renk)
    metin(s, x + 0.9, y + 0.27, w - 1.1, 0.5, baslik_yazisi, boyut=17, kalin=True, renk=LACIVERT)
    metin(s, x + 0.25, y + 0.9, w - 0.5, h - 1.0, govde, boyut=boyut, renk=YAZI, aralik=4)


def kaynak(s, yazi):
    metin(s, 0.6, H - 0.75, W - 1.2, 0.3, yazi, boyut=10, renk=GRI, italik=True)


# ============================================================================= 1 KAPAK
s = slayt(koyu=True, notlar=(
    "Merhaba, ben Yılmaz Berat Ürün. Bitirme projemde Samsun’daki Batıpark–Engiz koridorundaki 10 sinyalize "
    "kavşağın trafik ışıklarını pekiştirmeli öğrenme ile kontrol eden bir yöntem geliştirdim. Danışmanım "
    f"{DANISMAN}."))
kutu(s, 0.6, 0.6, 1.35, 1.35, BEYAZ, sekil=MSO_SHAPE.OVAL)
resim(s, G / "samu_logo.png", 0.68, 0.68, 1.19, 1.19)
metin(s, 2.15, 0.78, 8, 1.0, ["SAMSUN ÜNİVERSİTESİ", f"{FAKULTE}  ·  {BOLUM}"], boyut=15, renk=SOLUK, aralik=2)
metin(s, 0.6, 2.45, 11.6, 2.0, BASLIK, boyut=40, font=BASLIK_FONT, kalin=True, renk=BEYAZ, aralik=0)
metin(s, 0.62, 4.6, 11, 0.5, "Bitirme Projesi Sunumu", boyut=20, renk=RGBColor(0x8F, 0xC1, 0xFF))
metin(s, 0.62, 5.6, 7, 1.2, [f"**{OGRENCI}**", f"Danışman: {DANISMAN}"], boyut=17, renk=BEYAZ, aralik=4)
metin(s, W - 3.6, 6.15, 3.0, 0.5, TARIH, boyut=16, renk=SOLUK, hiza=PP_ALIGN.RIGHT)

# ============================================================================= 2 SUNUM AKISI
s = slayt("Sunum Akışı", notlar="Sunumu altı başlıkta anlatacağım: problem, çalışma alanı, ilk yöntem DQL ve "
          "sorunları, geliştirdiğim Kalkanlı Koridor DQN, sonuçlar ve son olarak sınırlamalar ile sonuç.")
akis = [("Problem ve amaç", "Sabit süreli ışıklar ve araştırma soruları"),
        ("Çalışma alanı", "10,3 km koridor, 10 kavşak, SUMO modeli"),
        ("İlk yöntem: DQL", "Ne işe yaradı, neler bozuldu"),
        ("Kalkanlı Koridor DQN", "Durum, ödül, kalkan ve birlikte eğitim"),
        ("Sonuçlar", "Ön ölçüm, final test, güvenlik, ablasyon"),
        ("Sınırlamalar ve sonuç", "Neyi iddia ediyoruz, neyi etmiyoruz")]
for i, (b, a) in enumerate(akis):
    x = 0.6 + (i % 3) * 4.1
    y = 1.65 + (i // 3) * 2.55
    kutu(s, x, y, 3.8, 2.2, ACIK)
    rozet(s, x + 0.3, y + 0.3, str(i + 1), KOYU_MAVI if i < 3 else MAVI, cap=0.6, boyut=18)
    metin(s, x + 0.3, y + 1.05, 3.3, 0.5, b, boyut=19, kalin=True, renk=LACIVERT)
    metin(s, x + 0.3, y + 1.5, 3.3, 0.6, a, boyut=14, renk=GRI)

# ============================================================================= 3 PROBLEM
s = slayt("Problem: Sabit Süreli Işıklar Trafiğe Uyum Sağlayamıyor",
          "Mevcut programla koridor modelinde ölçülen değerler (ön ölçüm, 5 senaryo × 100 test aracı)",
          notlar=("Sabit süreli programlar önceden belirlenmiş faz süreleriyle çalışır; talep değiştiğinde bazı yönlerde "
                  "gereksiz bekleme, bazılarında kuyruk taşması olur. Modelimizde bir araç koridoru sabit programla "
                  "ortalama 20,9 dakikada geçiyor, en yavaş araç 53,4 dakika harcıyor. Yeşil dalga da sabit talep "
                  "varsayar, yan yollardaki değişime tepki veremez."))
rakam(s, 0.6, 1.75, 3.85, "20,9 dk", "Sabit programla ortalama koridor geçişi", renk=TURUNCU)
rakam(s, 4.74, 1.75, 3.85, "53,4 dk", "En yavaş aracın koridor süresi", renk=TURUNCU)
rakam(s, 8.88, 1.75, 3.85, "10", "Ardışık sinyalize kavşak, koordinasyon güç", renk=TURUNCU)
metin(s, 0.6, 3.6, 6.2, 3.2, [
    "• Faz süreleri sabit; gün içinde değişen talebe **tepki vermez**",
    "• Yeşil dalga ana yönü kollar, ama **sabit talep** varsayar",
    "• Öğrenen kontrolcüler süreyi kısaltabilir; fakat sarı geçiş, kilitlenme ve yan yol açlığını "
    "**kendiliğinden gözetmeyebilir**"], boyut=17, aralik=12)
kutu(s, 7.2, 3.65, 5.53, 2.9, LACIVERT)
metin(s, 7.55, 3.85, 4.9, 0.5, "Amaç", boyut=20, font=BASLIK_FONT, kalin=True, renk=BEYAZ)
metin(s, 7.55, 4.4, 4.9, 2.0,
      "10 kavşak için koridor süresini kısaltan, **güvenli** (sarı geçişli, kilitlenmesiz, yan yolu aç "
      "bırakmayan) ve **kurala değil öğrenmeye dayanan** bir sinyal kontrolü geliştirmek",
      boyut=16, renk=BEYAZ)

# ============================================================================= 4 ARASTIRMA SORULARI
s = slayt("Araştırma Soruları", notlar=("Çalışma dört soruya yanıt arıyor. Sunumun sonunda her birine sayısal "
                                         "bir yanıtla döneceğim."))
sorular = [("Ne kadar kısalır?", "RL tabanlı kontrol, sabit süreli ve yeşil dalga programlarına göre koridor "
            "süresini ne kadar kısaltır?"),
           ("Sorunlar nasıl çözülür?", "İlk denenen DQL’de görülen kilitlenme, güvensiz geçiş ve yan yol açlığı "
            "nasıl giderilir?"),
           ("Hangi parça ne katıyor?", "Kalkanlı Koridor DQN’in her bileşeninin sonuca katkısı nedir (ablasyon)?"),
           ("Her koşulda geçerli mi?", "Sonuç farklı trafik yoğunluklarında ve ağın genelinde de geçerli mi?")]
for i, (b, a) in enumerate(sorular):
    x = 0.6 + (i % 2) * 6.17
    y = 1.6 + (i // 2) * 2.6
    kart(s, x, y, 5.9, 2.3, f"S{i + 1}", b, a, renk=KOYU_MAVI, boyut=16)

# ============================================================================= 5 CALISMA ALANI
s = slayt("Çalışma Alanı: Batıpark–Engiz Koridoru",
          "Atatürk Bulvarı, yaklaşık 10,3 km · 5 göbek (dönel) + 5 üç yollu kavşak · hepsi 6 fazlı (3 yeşil + 3 sarı)",
          notlar=("Koridor Batıpark’tan Engiz’e uzanıyor. Beş göbek, beş üç yollu kavşak var. Ağ OpenStreetMap "
                  "verisinden türetilip SUMO netedit ile düzenlendi. Alttaki görüntü sergi görünümünden Yeşilyurt "
                  "AVM göbeği. Not: talep gerçek sayım değil, sentetik."))
resim(s, G / "sekil_koridor.png", 0.6, 1.6, w=12.1, h=2.2)
resim(s, G / "yesilyurt_avm_kavsak.png", 0.6, 3.95, w=5.6, h=2.85)
metin(s, 6.6, 4.05, 6.1, 2.9, [
    "• **Simülatör:** Eclipse SUMO 1.26, Python/TraCI ile kontrol",
    "• **Ajanlar:** PyTorch ile Derin Q-Ağları, her kavşakta bir ajan",
    "• **Trafik:** senaryo başına ~110.000 araç (sentetik talep)",
    "• **Algılama:** kavşak yaklaşımlarında E2 (alan) detektörleri",
    "• **Ana metrik:** 100 test aracının koridorda geçen süresi"], boyut=16, aralik=9)
kaynak(s, "Harita verisi: © OpenStreetMap katkıcıları (ODbL). Görsel: Yeşilyurt AVM göbeği, sergi görünümü.")

# ============================================================================= 6 YOL HARITASI
s = slayt("Projenin Gelişimi", "Tek kavşakta tablo tabanlı Q-öğrenmeden 10 ajanlı kalkanlı yönteme",
          notlar=("Proje tek kavşakta Q-tablosuyla başladı, sonra DQL’e, 10 kavşağa ve koridor ölçümüne geçti. "
                  "Ölçümler DQL’in sorunlarını gösterince önce kural katmanı, sonra Kalkanlı Koridor DQN geliştirildi. "
                  "Ara rapordan sonra talep düzeltildi ve final test yapıldı."))
resim(s, G2 / "sekil_yol_haritasi.png", 1.4, 1.6, w=10.5, h=5.2)

# ============================================================================= 7 DQL SORUNLARI
s = slayt("İlk Yöntem DQL: Hızlı Ama Güvensiz",
          "Her kavşakta ayrı DQN, ödül = bekleme süresi · ortalamada sabit programdan %17 hızlı (1040 s)",
          notlar=("İlk yöntemde her kavşağa ayrı eğitilmiş bir DQL ajanı koyduk. Ortalama süre %17 kısaldı ama "
                  "ayrıntılı bakınca üç ciddi sorun çıktı. Ajanlar 12.000 s’lik bölümlerle eğitildiği için talep sonrası "
                  "boşalma dönemini hiç görmemişti; bu dönemde Turgut Özal kavşağı koridor yönüne yeşil vermedi. "
                  "Sarı fazlar serbest faz sırasına uygun değildi. Azami kırmızı olmadığı için yan yollar aç kaldı."))
sorun = [("Kilitlenme", "52 dk", "Turgut Özal kavşağında talep sonrası boşalma döneminde koridor yönüne yeşil "
          "verilmedi; en kötü araç 96 dk"),
         ("Güvensiz geçiş", "2686", "Senaryo başına sarı yanmadan yeşilden kırmızıya geçiş; 82 acil duruş"),
         ("Yan yol açlığı", "187", "Senaryo başına uzun süre yeşil alamayıp simülasyonca zorla taşınan araç")]
for i, (b, d, a) in enumerate(sorun):
    x = 0.6 + i * 4.14
    kutu(s, x, 1.75, 3.86, 3.55, ACIK)
    metin(s, x + 0.3, 1.95, 3.3, 0.45, b, boyut=18, kalin=True, renk=LACIVERT)
    metin(s, x + 0.3, 2.45, 3.3, 0.9, d, boyut=46, font=BASLIK_FONT, kalin=True, renk=KIRMIZI)
    metin(s, x + 0.3, 3.55, 3.3, 1.6, a, boyut=14, renk=YAZI)
kutu(s, 0.6, 5.6, 12.13, 1.05, LACIVERT)
metin(s, 0.95, 5.6, 11.5, 1.05,
      "Ortalama yanıltıcı: medyan araç 693 s’de geçerken senaryolar arası sapma ±272 s (diğer yöntemlerin 3–25 katı)",
      boyut=17, renk=BEYAZ, dikey=MSO_ANCHOR.MIDDLE)

# ============================================================================= 8 KURAL KATMANI
s = slayt("Kural Eklemek Sorunu Çözdü, Ama Başarı Kimin?",
          "DQL modellerinin üstüne, yeniden eğitim yapılmadan güvenlik katmanı (doğru sarı + 90 s azami kırmızı)",
          notlar=("Kural katmanı eklenince kilitlenme, acil duruş ve açlık sıfırlandı, süre %46 kısaldı. Ama kural "
                  "senaryo başına yaklaşık 885 kez ajanın kararını değiştiriyordu. Yani iyi sonucun önemli bir kısmı "
                  "öğrenilmiş davranıştan değil, sonradan eklenen kuraldan geliyordu. Hedefimiz aynı sonucu ajanın "
                  "kendisinin öğrenmesiydi."))
kutu(s, 0.6, 1.75, 5.7, 4.9, ACIK)
metin(s, 0.95, 1.95, 5.0, 0.45, "DQL", boyut=20, kalin=True, renk=LACIVERT)
metin(s, 0.95, 2.5, 5.0, 3.9, ["Koridor süresi: **1040 s**", "Acil duruş / senaryo: **82**",
                               "Takılan araç / senaryo: **187**", "Sarısız geçiş / senaryo: **2686**"],
      boyut=18, aralik=14)
ok = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(6.45), Inches(3.75), Inches(0.5), Inches(0.6))
ok.fill.solid(); ok.fill.fore_color.rgb = MAVI; ok.line.fill.background()
kutu(s, 7.1, 1.75, 5.63, 4.9, ACIK)
metin(s, 7.45, 1.95, 5.0, 0.45, "DQL + güvenlik katmanı", boyut=20, kalin=True, renk=LACIVERT)
metin(s, 7.45, 2.5, 5.0, 2.2, ["Koridor süresi: **677 s** (%46 daha hızlı)", "Acil duruş, takılan araç: **0**"],
      boyut=18, aralik=14)
kutu(s, 7.45, 4.1, 4.95, 2.25, TURUNCU)
metin(s, 7.75, 4.2, 4.4, 0.95, "885", boyut=48, font=BASLIK_FONT, kalin=True, renk=BEYAZ)
metin(s, 7.75, 5.15, 4.4, 1.1, "Kuralın senaryo başına ajanın kararını değiştirdiği sayı: iyi sonucu çoğunlukla "
      "kural sağlıyor", boyut=14, renk=BEYAZ)

# ============================================================================= 9 KALKANLI KORIDOR DQN
s = slayt("Önerilen Yöntem: Kalkanlı Koridor DQN",
          "Kalkan eğitim sırasında da açık; ajan, gerçekte uygulanan eylemden öğrenir",
          notlar=("Her kavşakta bir Double DQN ajanı var. Ajan durumu okuyor, eylem öneriyor; kalkan bunu güvenlik "
                  "kuralına göre denetliyor; uygulanan eylem 5 saniyelik doğru sarı geçişle ışığa uygulanıyor. "
                  "Önemli fark: kalkan eğitimde de açık, böylece ajan kalkanı tetiklemeyen davranışı kendisi öğreniyor."))
resim(s, G / "sekil_dongu.png", 0.9, 1.55, w=11.5, h=2.4)
parca = [("Zengin durum", "Duran / hareketli araç ayrımı, kırmızı yaşı, komşu kavşak kuyruğu"),
         ("Birleşik ödül", "Bekleme + basınç + açlık + faz değiştirme"),
         ("Kalkan", "90 s kırmızıda bekleyen varsa ona yeşil; 20 s asgari yeşil, 5 s sarı"),
         ("Birlikte eğitim", "10 Double DQN ajanı aynı simülasyonda, 19.000 s’lik bölümler")]
for i, (b, a) in enumerate(parca):
    x = 0.6 + i * 3.08
    kutu(s, x, 4.25, 2.88, 2.45, ACIK)
    rozet(s, x + 0.25, 4.45, str(i + 1), MAVI, cap=0.45, boyut=14)
    metin(s, x + 0.82, 4.47, 1.95, 0.45, b, boyut=16, kalin=True, renk=LACIVERT)
    metin(s, x + 0.25, 5.05, 2.45, 1.55, a, boyut=14)

# ============================================================================= 10 DURUM VE ODUL
s = slayt("Durum, Ödül ve Ağ Mimarisi", "Literatürden derlenen fikirler tek bir yöntemde birleştirildi",
          notlar=("Durumda duran ve hareketli araçları ayırmak Advanced-XLight’tan, basınç terimi PressLight’tan, "
                  "komşu kuyruğu CoLight’ın sade bir hâlinden geliyor. Ödül dört terimin ölçeklenmiş negatifi. "
                  "Ağ DQL ile aynı: 2 gizli katman, 128 nöron. Böylece fark yalnızca durum, ödül ve eğitimden geliyor."))
resim(s, G2 / "sekil_durum.png", 0.6, 1.6, w=6.4, h=2.3)
resim(s, G2 / "sekil_mimari.png", 0.6, 4.05, w=6.4, h=2.8)
kutu(s, 7.3, 1.6, 5.43, 2.45, LACIVERT)
metin(s, 7.6, 1.75, 4.9, 0.45, "Ödül", boyut=18, kalin=True, renk=BEYAZ)
metin(s, 7.6, 2.25, 4.9, 1.0, ["maliyet = B/1000 + |P|/100 + A + 0,5·F", "ödül = max(−10, −0,1 · maliyet)"],
      boyut=16, font="Cambria Math", renk=BEYAZ, aralik=4)
metin(s, 7.6, 3.25, 4.9, 0.7, "B: bekleme · P: basınç · A: açlık · F: faz değişti", boyut=13, renk=SOLUK)
metin(s, 7.3, 4.3, 5.43, 2.5, [
    "• **Duran/hareketli ayrımı** – Advanced-XLight",
    "• **Basınç ödülü** – PressLight",
    "• **Komşu kuyruğu** – CoLight’ın sade hâli",
    "• **Kalkanlı öğrenme** – Alshiekh vd. (2018)",
    "• **Double DQN** – aşırı iyimser Q tahminini azaltır"], boyut=15, aralik=7)

# ============================================================================= 11 EGITIM
s = slayt("Eğitim: Ajan Öğrendikçe Kalkana Daha Az İhtiyaç Duyuyor",
          "Ana model: 30 bölüm × 19.000 s simülasyon, her bölümde 110.000+ araç, toplam ~9,9 saat",
          notlar=("Öğrenme eğrilerinde ağdaki tüm araçların ortalama seyahat süresi 296 saniyeden 99 saniyeye "
                  "iniyor, bölüm başına kalkan müdahalesi 984’ten 59’a düşüyor. Yaklaşık 20. bölümden sonra eğriler "
                  "düzleşiyor. Eğitim tohumları ölçüm tohumlarıyla çakışmıyor."))
resim(s, G / "sekil_ogrenme.png", 0.6, 1.6, w=7.6, h=5.2)
rakam(s, 8.6, 1.7, 4.13, "296 → 99 s", "Tüm araçların ortalama seyahat süresi (1. → 30. bölüm)", renk=MAVI, boyut=34)
rakam(s, 8.6, 3.4, 4.13, "984 → 59", "Bölüm başına kalkan müdahalesi", renk=YESIL, boyut=34)
rakam(s, 8.6, 5.1, 4.13, "~20. bölüm", "Sonrasında eğriler düzleşiyor", renk=KOYU_MAVI, boyut=34)

# ============================================================================= 12 ON OLCUM
s = slayt("Ön Ölçüm: Aynı Hız, Çok Daha Az Kural",
          "Eğitim talebiyle, 5 senaryo × 100 test aracı",
          notlar=("Ön ölçümde Kalkanlı Koridor DQN sabit programa göre %47 hızlı. DQL + güvenlik katmanı ile "
                  "arasındaki 12 saniyelik fark anlamlı değil (p = 0,15); ama kural müdahalesi 885’ten 23’e iniyor. "
                  "Ayrıca bu ölçümde test araçlarının girişte ~37 dakika beklediğini fark ettik; bu yapay kuyruk "
                  "final testte düzeltildi."))
resim(s, G / "sekil_on_olcum.png", 0.6, 1.6, w=7.4, h=3.6)
rakam(s, 8.4, 1.7, 4.33, "%47", "Sabit programa göre daha kısa koridor süresi (1254 s → 665 s)", renk=MAVI)
rakam(s, 8.4, 3.35, 4.33, "885 → 23", "Kuralın ajanı düzeltme sayısı (DQL + katman → Kalkanlı Koridor DQN)",
      renk=YESIL, boyut=36)
kutu(s, 0.6, 5.45, 12.13, 1.25, ACIK)
metin(s, 0.9, 5.5, 11.6, 1.15,
      "**Fark edilen sorun:** test araçları girişte ~37 dk bekliyordu (araç ekleme ayarları ve hatalı bitişli 5 akış). "
      "Bu yüzden final değerlendirme düzeltilmiş talep profilleriyle yeniden yapıldı.", boyut=15,
      dikey=MSO_ANCHOR.MIDDLE)

# ============================================================================= 13 FINAL PROTOKOL
s = slayt("Final Test Protokolü", "Adil karşılaştırma için tüm yöntemler aynı kurallarla ölçüldü",
          notlar=("Final testte giriş kuyruğu giderilmiş talepten üç profil ürettik. Test tohumları eğitimde ve model "
                  "seçiminde hiç kullanılmadı. Tüm uyarlamalı yöntemler aynı karar aralığı, asgari yeşil ve sarı "
                  "kurallarıyla ölçüldü. İstatistik birimi araç değil senaryo; Holm düzeltmesi uygulandı."))
prof = [("Düşük", "Ana yol ×0,5 · yan yol ×0,8", YESIL),
        ("Orta", "Ana yol ×0,7 · yan yol ×1,0", TURUNCU),
        ("Yüksek", "Ana yol ×1,0 · yan yol ×1,3 (bilerek aşırı doygun)", KIRMIZI)]
for i, (b, a, r) in enumerate(prof):
    x = 0.6 + i * 4.14
    kutu(s, x, 1.7, 3.86, 1.55, ACIK)
    rozet(s, x + 0.25, 1.95, "", r, cap=0.42)
    metin(s, x + 0.82, 1.92, 2.9, 0.45, b + " trafik", boyut=18, kalin=True, renk=LACIVERT)
    metin(s, x + 0.25, 2.5, 3.4, 0.7, a, boyut=14)
satirlar = [("Test senaryoları", "10 test tohumu (101–110); eğitim ve model seçimi tohumlarıyla çakışmaz"),
            ("Test araçları", "Koridoru baştan sona geçen 100 araç, 0–12.000 s arasına dağıtılmış"),
            ("Ortak kurallar", "Karar aralığı 10 s, asgari yeşil 20 s, her geçişte 5 s sarı, kalkanda 90 s"),
            ("Eğitim tekrarı", "Yöntem 3 kez eski talepte + 3 kez düzeltilmiş talepte bağımsız eğitildi"),
            ("İstatistik", "Birim = senaryo; eşleştirilmiş t-testi, %95 güven aralığı, Holm düzeltmesi")]
for i, (b, a) in enumerate(satirlar):
    y = 3.55 + i * 0.64
    kutu(s, 0.6, y, 12.13, 0.54, ACIK if i % 2 == 0 else BEYAZ)
    metin(s, 0.85, y, 2.6, 0.54, b, boyut=15, kalin=True, renk=LACIVERT, dikey=MSO_ANCHOR.MIDDLE)
    metin(s, 3.5, y, 9.1, 0.54, a, boyut=15, dikey=MSO_ANCHOR.MIDDLE)

# ============================================================================= 14 FINAL SURE
s = slayt("Final Test: Koridor Süresi", "Üç trafik profilinde koridorda geçen süre (dk)",
          notlar=("Düşük trafikte Kalkanlı Koridor DQN sabit programa göre %22 hızlı ve üç bağımsız eğitimin üçü de "
                  "anlamlı biçimde hızlı. Orta trafikte eski talepte eğitilen modelde fark gösterilemedi; aynı yöntem "
                  "düzeltilmiş talepte yeniden eğitilince süre ortalama 837 saniye kısaldı. Yüksek trafik bilerek aşırı "
                  "doygun; orada kesin üstünlük iddia etmiyoruz."))
resim(s, G / "sekil_final_sure.png", 0.6, 1.6, w=7.6, h=5.2)
rakam(s, 8.6, 1.7, 4.13, "%22", "Düşük trafik: 1230 s → 957 s (Holm p = 0,001)", renk=YESIL)
rakam(s, 8.6, 3.35, 4.13, "−837 s", "Orta trafik, düzeltilmiş talepte eğitim: ~%32 (Holm p = 0,002)", renk=MAVI)
kutu(s, 8.6, 5.0, 4.13, 1.8, ACIK)
metin(s, 8.85, 5.1, 3.7, 1.6, "**Yüksek trafik:** sonuçlar eğitime bağlı ve değişken; sabit programa kesin "
      "üstünlük iddia edilmiyor.", boyut=14, dikey=MSO_ANCHOR.MIDDLE)

# ============================================================================= 15 FARK VE AG GENELI
s = slayt("Fark Gerçek mi? Güven Aralıkları ve Ağ Geneli",
          "Sabit programa göre eşleştirilmiş fark ve %95 güven aralığı (negatif = daha hızlı)",
          notlar=("Grafikte her nokta sabit programa göre fark, çizgiler %95 güven aralığı. Yıldızlılar Holm "
                  "düzeltmesinden sonra anlamlı. Düşük trafikte iyileşme ağın geneline de yayılıyor: tüm araçların "
                  "ortalama gecikmesi 133 saniyeden 48 saniyeye iniyor. Orta trafikte düzeltilmiş eğitim ağ geneli "
                  "gecikmeyi 96 saniye azaltıyor."))
resim(s, G / "sekil_fark_ga.png", 0.6, 1.6, w=7.8, h=4.1)
rakam(s, 8.75, 1.7, 3.98, "133 → 48 s", "Düşük trafikte tüm araçların ortalama gecikmesi (~110.000 araç)",
      renk=YESIL, boyut=34)
rakam(s, 8.75, 3.35, 3.98, "−96 s", "Orta trafikte ağ geneli gecikme (düzeltilmiş eğitim, Holm p = 0,027)",
      renk=MAVI, boyut=34)
kutu(s, 0.6, 5.9, 12.13, 0.85, ACIK)
metin(s, 0.9, 5.9, 11.6, 0.85, "Eski talepte eğitilen model orta ve yüksek trafikte yan yolları sabit programdan "
      "uzun bekletiyor (orta: 210 s → 279 s).", boyut=15, dikey=MSO_ANCHOR.MIDDLE)

# ============================================================================= 16 GUVENLIK
s = slayt("Güvenlik: Başarı Kuraldan Değil Öğrenmeden",
          "(a) Yan yollarda ortalama bekleme · (b) kalkanın ajan kararını değiştirme oranı",
          notlar=("Kalkanlı Koridor DQN’de sarısız geçiş ve acil duruş sıfır. Kalkan kararların yalnız %1,2 ile 4,8’ine "
                  "müdahale ediyor. Ajansız, yalnız kuralla çalışan kontrolde bu oran %14–15 ve en uzun süreleri veriyor. "
                  "Yani başarı kuraldan değil öğrenmeden geliyor. 36 otomatik testin hepsi geçiyor."))
resim(s, G / "sekil_yan_yol_mudahale.png", 0.6, 1.6, w=8.0, h=3.4)
rakam(s, 8.95, 1.7, 3.78, "0", "Sarısız geçiş ve acil duruş (her profilde)", renk=YESIL)
rakam(s, 8.95, 3.35, 3.78, "%1,2–4,8", "Kalkan müdahale oranı (yalnız kural: %14–15)", renk=MAVI, boyut=36)
kutu(s, 0.6, 5.25, 12.13, 1.5, LACIVERT)
metin(s, 0.95, 5.3, 11.5, 1.4, [
    "**36/36 otomatik test geçiyor.** Gerçek ağda, yüksek talepte, hep ana yolu isteyen “inatçı” ajanla 1800 s’lik "
    "senaryoda 524 kalkan tetiklenmesi: geçersiz ışık, sarısız geçiş, fiziksel çarpışma ve acil duruş = 0."],
    boyut=15, renk=BEYAZ, dikey=MSO_ANCHOR.MIDDLE)

# ============================================================================= 17 ABLASYON
s = slayt("Ablasyon: Hangi Parça Ne Katıyor?",
          "Her koşuda tek bir parça çıkarılıp model sıfırdan eğitildi (orta trafik, 7 test tohumu)",
          notlar=("Final testte Holm düzeltmesinden sonra anlamlı kalan tek ablasyon yalnız bekleme ödülü: basınç ve "
                  "açlık terimleri çıkarılınca süre 2370 saniye uzuyor. Ortak test kalkanı açıkken kalkanlı ve "
                  "kalkansız eğitim arasında fark gösterilemedi; ön ölçümdeki anlamlı fark eğitim ve test kalkanının "
                  "birlikte değişmesinden etkilenmişti."))
resim(s, G2 / "sekil_ablasyon.png", 0.6, 1.75, w=8.1, h=3.5)
kutu(s, 8.95, 1.7, 3.78, 3.55, ACIK)
metin(s, 9.2, 1.9, 3.3, 3.3, [
    "**Birleşik ödül belirleyici:** yalnız bekleme ödülüyle +2370 s (Holm p = 0,029)",
    "**Kalkanlı / kalkansız eğitim:** ortak test kalkanıyla fark gösterilemedi (p = 0,86)",
    "**Komşu bilgisi, sade durum:** anlamlı değil"], boyut=15, aralik=10)
kutu(s, 0.6, 5.45, 12.13, 1.3, ACIK)
metin(s, 0.9, 5.45, 11.6, 1.3, "Anlamlı olmayan farklar “aynı” değil, “fark gösterilemedi” olarak yorumlandı; "
      "sonuçlar tek eğitime değil üç bağımsız eğitime dayanıyor.", boyut=15, dikey=MSO_ANCHOR.MIDDLE)

# ============================================================================= 18 SERGI GORUNUMU
s = slayt("Sergi Görünümü", "SUMO arayüzünde koridor, bilinen yerler ve kavşak tabelalarıyla canlı izlenebiliyor",
          notlar=("Sergi için SUMO görünümüne koridordaki bilinen yerleri ve kavşak tabelalarını ekledik. Solda "
                  "Turgut Özal kavşağı ve öğrenci yurdu, sağda Türkiş kavşağı ve CityMall AVM görülüyor."))
resim(s, G / "turgut_ozal_kavsak.png", 0.6, 1.9, w=5.95)
resim(s, G / "turkis_kavsak.png", 6.78, 1.9, w=5.95)
metin(s, 0.6, 5.05, 5.95, 0.4, "Turgut Özal kavşağı ve Turgut Özal Öğrenci Yurdu", boyut=13, renk=GRI,
      hiza=PP_ALIGN.CENTER)
metin(s, 6.78, 5.05, 5.95, 0.4, "Türkiş kavşağı ve CityMall AVM", boyut=13, renk=GRI, hiza=PP_ALIGN.CENTER)
kutu(s, 0.6, 5.65, 12.13, 1.05, ACIK)
metin(s, 0.9, 5.65, 11.6, 1.05, "Koridordaki kavşaklara bilinen yerler (AVM, okul, park, cami, otel, hastane) ve kavşak "
      "tabelaları eklendi; ziyaretçi, yapay zekânın ışıkları nasıl yönettiğini simülasyonda canlı izleyebiliyor.",
      boyut=15, dikey=MSO_ANCHOR.MIDDLE)

# ============================================================================= 19 SINIRLAMALAR
s = slayt("Sınırlamalar", "Sonuçları yorumlarken akılda tutulması gerekenler",
          notlar=("Tüm sonuçlar SUMO simülasyonu, talep sentetik. Üstünlük düşük trafikte açık, orta ve yüksekte "
                  "eğitime bağlı. Aynı yöntemin üç eğitimi farklı sonuç verebiliyor. Kalkan bir kural katmanı, gerçek bir "
                  "güvenlik garantisi değil; saha uygulaması ancak yetkili kurumlarla değerlendirilebilir."))
sinir = [("Simülasyon", "Tüm sonuçlar SUMO’da; talep gerçek sayıma değil sentetik akışlara dayanıyor"),
         ("Trafik düzeyi", "Üstünlük düşük trafikte açık; orta ve yüksek trafikte eğitime bağlı"),
         ("Eğitim değişkenliği", "Üç bağımsız eğitim orta trafikte 2192–2925 s arasında sonuç verdi"),
         ("Işınlanma", "Uyarlamalı yöntemlerde ağ geneli gecikme iyimser ölçülmüş olabilir (koridor etkilenmiyor)"),
         ("Ağ geometrisi", "OSM’den türetildi; ~1 km kayma var, kavşak sırası ve şeritler korunuyor"),
         ("Güvenlik", "Kalkan bir kural katmanıdır; gerçek bir trafik güvenliği garantisi değildir")]
for i, (b, a) in enumerate(sinir):
    x = 0.6 + (i % 3) * 4.14
    y = 1.7 + (i // 3) * 2.55
    kutu(s, x, y, 3.86, 2.3, ACIK)
    rozet(s, x + 0.25, y + 0.25, "!", TURUNCU, cap=0.42, boyut=15)
    metin(s, x + 0.82, y + 0.25, 2.9, 0.45, b, boyut=17, kalin=True, renk=LACIVERT)
    metin(s, x + 0.25, y + 0.85, 3.4, 1.4, a, boyut=14)

# ============================================================================= 20 SONUC
s = slayt("Sonuç", koyu=True, notlar=(
    "Özetle: düşük trafikte koridor süresi %22 kısaldı ve ağın geneli de iyileşti; düzeltilmiş talepte eğitilen "
    "modeller orta trafikte koridoru 837 saniye kısalttı. DQL’in sorunları uzun bölümler, doğru sarı, eğitimde açık "
    "kalkan ve birleşik ödülle giderildi. Kalkan kararların yalnız %1,2–4,8’ine müdahale ediyor; başarı kuraldan değil "
    "öğrenmeden geliyor. Gelecek çalışma olarak sergi görünümünde her kavşakta bekleyen araç sayısının canlı "
    "gösterilmesini planlıyoruz."))
cevap = [("S1", "Düşük trafikte koridor süresi **%22** kısaldı; düzeltilmiş eğitimle orta trafikte **−837 s**"),
         ("S2", "Uzun bölümler, doğru 5 s sarı, eğitimde açık kalkan ve birleşik ödülle **sarısız geçiş ve acil duruş 0**"),
         ("S3", "**Birleşik ödül** belirleyici; kalkan kararların yalnız **%1,2–4,8**’ine müdahale ediyor"),
         ("S4", "Düşük trafikte ağ geneli de iyileşti (**133 → 48 s**); orta ve yüksekte sonuç eğitime bağlı")]
for i, (n, a) in enumerate(cevap):
    y = 1.5 + i * 1.08
    rozet(s, 0.65, y + 0.12, n, MAVI, cap=0.62, boyut=16)
    metin(s, 1.5, y, 11.2, 0.86, a, boyut=19, renk=BEYAZ, dikey=MSO_ANCHOR.MIDDLE)
kutu(s, 0.6, 5.95, 12.13, 0.9, KOYU_MAVI)
metin(s, 0.95, 5.95, 11.5, 0.9, "**Gelecek çalışma:** sergi görünümünde her kavşakta o anda bekleyen araç sayısının "
      "canlı gösterilmesi", boyut=17, renk=BEYAZ, dikey=MSO_ANCHOR.MIDDLE)

# ============================================================================= 21 TESEKKUR
s = slayt(koyu=True, notlar="Dinlediğiniz için teşekkür ederim. Sorularınızı yanıtlamaya hazırım.")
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
import subprocess

pdf = CIKTI.with_suffix(".pdf")
komut = ("$pp = New-Object -ComObject PowerPoint.Application; "
         f"$d = $pp.Presentations.Open('{CIKTI}', $true, $false, $false); "
         f"$d.SaveAs('{pdf}', 32); $d.Close(); $pp.Quit()")
r = subprocess.run(["powershell", "-NoProfile", "-Command", komut], capture_output=True, text=True)
print("yazildi:", pdf) if r.returncode == 0 else print("PDF uretilemedi:", r.stderr.strip()[:300])
