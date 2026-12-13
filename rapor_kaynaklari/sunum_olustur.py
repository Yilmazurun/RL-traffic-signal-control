"""Hocaya gonderilecek ozet sunum -> rapor_kaynaklari/sunum_ozet.pptx

Gerekir: python-pptx (pip install python-pptx). Sayilar genel_rapor_icerik.md / final_rapor.docx ile aynidir.
  python rapor_kaynaklari/final_gorseller_olustur.py
  python rapor_kaynaklari/sunum_olustur.py
"""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BURASI = Path(__file__).resolve().parent
G = BURASI / "final_gorseller"
CIKTI = BURASI / "sunum_ozet.pptx"

LACIVERT = RGBColor(0x13, 0x29, 0x4B)
MAVI = RGBColor(0x25, 0x7D, 0xE0)
KOYU_MAVI = RGBColor(0x0F, 0x4A, 0x96)
AMBER = RGBColor(0xF2, 0xA6, 0x00)
TURUNCU = RGBColor(0xF4, 0x72, 0x30)
YESIL = RGBColor(0x1E, 0x9E, 0x5A)
ACIK = RGBColor(0xF3, 0xF6, 0xFA)
BEYAZ = RGBColor(0xFF, 0xFF, 0xFF)
YAZI = RGBColor(0x1E, 0x24, 0x2E)
GRI = RGBColor(0x5F, 0x66, 0x70)
BASLIK_FONT, GOVDE_FONT = "Cambria", "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BOS = prs.slide_layouts[6]
W = 13.333


def kutu(s, x, y, w, h, renk=None, sekil=MSO_SHAPE.ROUNDED_RECTANGLE, cizgi=None):
    sh = s.shapes.add_shape(sekil, Inches(x), Inches(y), Inches(w), Inches(h))
    if sekil == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = 0.08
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


def metin(s, x, y, w, h, parcalar, boyut=16, renk=YAZI, font=GOVDE_FONT, kalin=False, hiza=PP_ALIGN.LEFT,
          dikey=MSO_ANCHOR.TOP, aralik=6):
    """parcalar: str veya [str | (str, {ops})] listesi; her eleman bir paragraf. '• ' ile baslayan madde."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    tf.vertical_anchor = dikey
    if isinstance(parcalar, str):
        parcalar = [parcalar]
    for i, par in enumerate(parcalar):
        ops = {}
        if isinstance(par, tuple):
            par, ops = par
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = ops.get("hiza", hiza)
        p.space_after = Pt(ops.get("aralik", aralik))
        madde = par.startswith("• ")
        if madde:
            par = par[2:]
            _madde(p)
        # **kalin** destegi
        for j, parca in enumerate(par.split("**")):
            if not parca:
                continue
            r = p.add_run(); r.text = parca
            f = r.font
            f.name = ops.get("font", font); f.size = Pt(ops.get("boyut", boyut))
            f.bold = ops.get("kalin", kalin) or (j % 2 == 1)
            f.italic = ops.get("italik", False)
            f.color.rgb = ops.get("renk", renk)
    return tb


def _madde(p):
    from pptx.oxml.ns import qn
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(0.25)))); pPr.set("indent", str(int(-Inches(0.22))))
    bu = pPr.makeelement(qn("a:buChar"), {"char": "•"})
    pPr.append(bu)


def baslik(s, yazi, alt=None, koyu=False):
    metin(s, 0.6, 0.38, W - 1.2, 0.8, yazi, boyut=32, font=BASLIK_FONT, kalin=True,
          renk=BEYAZ if koyu else LACIVERT)
    if alt:
        metin(s, 0.6, 1.12, W - 1.2, 0.5, alt, boyut=15, renk=RGBColor(0xC9, 0xD6, 0xEA) if koyu else GRI)


def zemin(s, renk):
    s.background.fill.solid(); s.background.fill.fore_color.rgb = renk


def resim(s, dosya, x, y, w=None, h=None):
    return s.shapes.add_picture(str(dosya), Inches(x), Inches(y),
                                Inches(w) if w else None, Inches(h) if h else None)


def rozet(s, x, y, yazi, renk=MAVI, cap=0.55, boyut=16):
    c = kutu(s, x, y, cap, cap, renk, sekil=MSO_SHAPE.OVAL)
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = yazi
    r.font.size = Pt(boyut); r.font.bold = True; r.font.color.rgb = BEYAZ; r.font.name = GOVDE_FONT
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    return c


def kart(s, x, y, w, h, ust, alt, renk=MAVI, zemin_renk=ACIK, ust_boyut=40, alt_boyut=16):
    kutu(s, x, y, w, h, zemin_renk)
    metin(s, x + 0.25, y + 0.2, w - 0.5, 0.9, ust, boyut=ust_boyut, font=BASLIK_FONT, kalin=True, renk=renk)
    metin(s, x + 0.25, y + 0.2 + ust_boyut / 72 * 1.25, w - 0.5, h - 0.4 - ust_boyut / 72 * 1.25, alt,
          boyut=alt_boyut, renk=YAZI)


def tablo(s, x, y, w, satirlar, genislik, boyut=12, satir_h=0.36):
    t = s.shapes.add_table(len(satirlar), len(satirlar[0]), Inches(x), Inches(y), Inches(w),
                           Inches(satir_h * len(satirlar))).table
    for j, g in enumerate(genislik):
        t.columns[j].width = Inches(g)
    for i, satir in enumerate(satirlar):
        for j, deger in enumerate(satir):
            h = t.cell(i, j)
            h.margin_left = h.margin_right = Inches(0.08)
            h.margin_top = h.margin_bottom = Inches(0.03)
            h.fill.solid()
            h.fill.fore_color.rgb = LACIVERT if i == 0 else (ACIK if i % 2 == 0 else BEYAZ)
            tf = h.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]
            kalin_mi = deger.startswith("**")
            r = p.add_run(); r.text = deger.strip("*")
            r.font.size = Pt(boyut); r.font.name = GOVDE_FONT
            r.font.bold = i == 0 or kalin_mi
            r.font.color.rgb = BEYAZ if i == 0 else YAZI
    return t


def not_ekle(s, yazi):
    s.notes_slide.notes_text_frame.text = yazi


def yeni(koyu=False):
    s = prs.slides.add_slide(BOS)
    zemin(s, LACIVERT if koyu else BEYAZ)
    return s


def kaynak(s, yazi, koyu=False):
    metin(s, 0.6, 7.0, W - 1.2, 0.35, yazi, boyut=10, renk=RGBColor(0x9F, 0xB3, 0xCF) if koyu else GRI)


# ------------------------------------------------------------------ 1 kapak
s = yeni(koyu=True)
kp = resim(s, G / "yesilyurt_avm_kavsak.png", 7.35, 0, w=W - 7.35, h=7.5)
kp.crop_left = kp.crop_right = 0.29
metin(s, 0.7, 1.4, 6.3, 0.5, "BİTİRME PROJESİ · FİNAL ÖZETİ", boyut=14, renk=AMBER, kalin=True)
metin(s, 0.7, 1.95, 6.3, 2.6, "Samsun Batıpark–Engiz Koridorunda Pekiştirmeli Öğrenme ile Trafik Işığı Kontrolü",
      boyut=34, font=BASLIK_FONT, kalin=True, renk=BEYAZ)
metin(s, 0.7, 4.55, 6.3, 0.8, "Kalkanlı, çok metrikli, koridor farkındalıklı Derin Q-Ağı (Kalkanlı Koridor DQN)",
      boyut=16, renk=RGBColor(0xC9, 0xD6, 0xEA))
metin(s, 0.7, 5.75, 6.3, 0.9, ["Yılmaz Berat Ürün", ("Aralık 2026", {"boyut": 14, "renk": RGBColor(0xC9, 0xD6, 0xEA)})],
      boyut=18, renk=BEYAZ, kalin=True, aralik=2)
kaynak(s, "Görsel: sumo-gui sergi görünümü, Yeşilyurt AVM göbeği (bina şekilleri © OpenStreetMap katkıcıları, ODbL)", koyu=True)
not_ekle(s, "Bu sunum, ara rapor değerlendirmesindeki final önerilerine göre yapılan çalışmaların özetidir. "
            "Ayrıntılar final_rapor.docx / final_rapor.pdf dosyasındadır.")

# ------------------------------------------------------------------ 2 ozet
s = yeni()
baslik(s, "Final testte öne çıkan üç sonuç", "Düzeltilmiş sentetik talep, 3 trafik profili, eğitimden ayrı 10 test tohumu, ortak güvenlik kuralları")
kart(s, 0.6, 1.85, 3.9, 3.3, "%22", "**Düşük trafikte daha hızlı.** Koridor süresi sabit programa göre 1230 s → 957 s "
     "(fark −272,8 s, %95 GA −372,7 … −173,0; Holm p = 0,001). Ağdaki tüm araçların ortalama gecikmesi 133 s → 48 s.")
kart(s, 4.72, 1.85, 3.9, 3.3, "%32", "**Doğru talepte eğitim önemli.** Düzeltilmiş talepte yeniden eğitilen 3 model orta "
     "trafikte koridor süresini sabite göre ortalama 837 s kısalttı (Holm p = 0,002); ağ geneli gecikme 96 s azaldı.",
     renk=KOYU_MAVI)
kart(s, 8.84, 1.85, 3.9, 3.3, "0", "**Sarısız geçiş ve acil duruş yok.** Kalkan kararların yalnız %1,2–4,8’ine müdahale "
     "ediyor. Öğrenmesiz “yalnız kural” en kötü sonucu verdi: başarı kuraldan değil öğrenmeden geliyor.", renk=YESIL)
kutu(s, 0.6, 5.45, 12.14, 1.1, RGBColor(0xFF, 0xF4, 0xDC))
metin(s, 0.85, 5.55, 11.7, 0.85, "**Sınırlar:** Orta ve yüksek trafikte eski talepte eğitilen modelin sonucu eğitime bağlı ve "
      "değişken; yüksek trafikte yan yollarda sıkışma görülüyor. Talep sentetiktir; tüm sonuçlar SUMO simülasyonudur, "
      "gerçek sahada denenmemiştir.", boyut=14, dikey=MSO_ANCHOR.MIDDLE)
not_ekle(s, "Ana sonuçlar final test protokolüne dayanır (raporda Bölüm 8). Ön ölçümdeki %47 kazanç yapay giriş kuyruğu "
            "içeren eğitim talebiyle ölçülmüştü; ana sonuç olarak kullanılmıyor.")

# ------------------------------------------------------------------ 3 hocanin onerileri
s = yeni()
baslik(s, "Final önerileri: ne istendi, ne yapıldı", "Ara rapor değerlendirmesindeki zorunlu çalışmaların tamamı yapıldı")
satirlar = [["Öneri", "Yapılan", "Raporda"],
    ["Giriş kuyruğunu düzelt, yeniden ölç", "3 neden bulundu ve düzeltildi; giriş gecikmesi ~2200 s → 58 s (kalibrasyon). departDelay, ağ içi ve toplam süre ayrı", "2.5, 8.1, 8.3"],
    ["Farklı trafik koşulları", "Düşük / orta / yüksek profil; 10 test tohumu (101–110); 3+3 bağımsız eğitim tohumu", "8.1, 8.2, 8.8"],
    ["Adil karşılaştırma", "Max-Pressure ve DQL aynı faz, 20 s asgari yeşil, 5 s sarı kurallarıyla; yalnız kural eklendi; ortak test kalkanı; müdahale oranı", "3, 8.5, 8.6"],
    ["Ağ geneli etkiler", "Yan yol beklemesi, tamamlanan araç oranı, kuyruk, p95 gecikme, ışınlanma analizi", "8.4, 8.7"],
    ["Güvenlik sınırları", "Öncelik kuralları yazıldı; 36/36 otomatik test (çoklu açlık, geçiş çatışması); garanti iddiası yok", "5.5, 8.9"],
    ["İstatistik düzeltmeleri", "%95 GA, Holm, Wilcoxon; p = 0,15 / 0,18 yorumları; medyan, toplam ve faz değiştirme terimi ham kayıtla kontrol", "2.4, 5.4, 7"],
    ["Tekrarlanabilir yazılım", "README, sabit sürümler, deney yapılandırması, ağırlıklar, ham CSV, komutlar, hata testleri", "Ek E"],
    ["Kaynakça", "Wei 2019a/2019b, DOI ve tam yazarlar; SUMO belgeleri; OSM harita kaynağı; talep yöntemi", "Kaynakça"],
    ["İsteğe bağlı: izleme paneli", "Profil + yöntem seçimi; faz, kuyruk, ajan önerisi ve kalkan eylemi canlı", "Ek D"]]
tablo(s, 0.6, 1.75, 12.14, satirlar, [3.0, 7.64, 1.5], boyut=12, satir_h=0.5)
not_ekle(s, "Bölüm numaraları final_rapor.docx içindeki numaralardır.")

# ------------------------------------------------------------------ 4 koridor
s = yeni()
baslik(s, "Çalışma alanı: 10,3 km, 10 sinyalize kavşak", "Her kavşakta ayrı bir ajan; 3 yeşil faz arasından seçim, karar aralığı 10 s")
resim(s, G / "sekil_koridor.png", 1.17, 1.8, w=11.0)
for i, (bas, ac) in enumerate([
        ("SUMO 1.26 + TraCI", "Python’dan adım adım kontrol; PyTorch ile Double DQN"),
        ("~110.000 araç / senaryo", "Koridoru baştan sona geçen 100 test aracı ana metriği verir"),
        ("OpenStreetMap ağı", "netedit ile düzenlendi; ~1 km kaymış, kavşak sırası ve mesafe oranları tutarlı")]):
    x = 0.6 + i * 4.12
    kutu(s, x, 5.0, 3.9, 1.65, ACIK)
    rozet(s, x + 0.25, 5.25, str(i + 1))
    metin(s, x + 0.95, 5.2, 2.8, 1.4, [(bas, {"kalin": True, "renk": LACIVERT}), (ac, {"boyut": 13})], boyut=15, aralik=3)

# ------------------------------------------------------------------ 5 DQL sorunlari
s = yeni()
baslik(s, "Başlangıç noktası: DQL ortalamada hızlı ama güvensizdi", "Bekleme süresi ödüllü DQL, ön ölçümde sabit süreliden %17 hızlı (1040 s); ayrıntıda üç sorun")
for i, (sayi, bas, ac, renk) in enumerate([
        ("52 dk", "Kilitlenme", "12.000 s eğitim bölümleri boşalma dönemini görmedi; Turgut Özal koridor yönüne yeşil vermedi (tohum 4: 3143 s bekleme)", TURUNCU),
        ("82", "Acil duruş / senaryo", "Sarı fazlar yalnız döngüdeki sonraki faza göreydi; serbest faz seçiminde ~2686 sarısız geçiş", TURUNCU),
        ("187", "Işınlanma / senaryo", "Azami kırmızı yoktu; Yeşilyurt AVM ve Pelitköy yan yolları uzun süre yeşil almadı", TURUNCU)]):
    kart(s, 0.6 + i * 4.12, 1.85, 3.9, 2.85, sayi, f"**{bas}.** {ac}", renk=renk, ust_boyut=40, alt_boyut=16)
kutu(s, 0.6, 5.0, 12.14, 1.6, ACIK)
metin(s, 0.85, 5.12, 11.7, 1.45, ["**DQL + güvenlik katmanı** (yeniden eğitim yok, ölçümde doğru sarı + azami kırmızı): 677 s, acil duruş ve "
      "ışınlanma 0. Ancak kural senaryo başına ~885 kez ajanın kararını değiştiriyordu: iyi sonucu çoğunlukla kural sağlıyordu.",
      "Hedef: aynı güvenliği ajanın kendisinin öğrenmesi → **Kalkanlı Koridor DQN**"], boyut=15, aralik=6)

# ------------------------------------------------------------------ 6 yontem
s = yeni()
baslik(s, "Kalkanlı Koridor DQN: dört değişiklik", "Ağ mimarisi DQL ile aynı (2 × 128); fark durum, ödül, kalkan ve eğitim ortamından geliyor")
resim(s, G / "sekil_dongu.png", 1.42, 1.7, w=10.5)
for i, (bas, ac) in enumerate([
        ("Durum", "Duran / hareketli araç ayrımı, kırmızı yaşı, önceki ve sonraki kavşağın ana yol kuyruğu"),
        ("Birleşik ödül", "Bekleme + basınç + açlık (60 s sonrası) + faz değiştirme; ölçek 0,1, kırpma −10"),
        ("Kalkan", "≥ 90 s kırmızı ve bekleyen araç → o bağlantıya yeşil; eğitimde de açık, ajan uygulanan eylemle öğrenir"),
        ("Eğitim", "10 ajan aynı simülasyonda, 30 bölüm × 19.000 s (boşalma dahil), Double DQN, 5 s doğru sarı")]):
    x = 0.6 + i * 3.07
    kutu(s, x, 5.0, 2.9, 1.85, ACIK)
    metin(s, x + 0.15, 5.1, 2.6, 1.7, [(bas, {"kalin": True, "renk": KOYU_MAVI, "boyut": 16}), (ac, {"boyut": 14})], aralik=3)

# ------------------------------------------------------------------ 7 giris kuyrugu
s = yeni()
baslik(s, "Giriş kuyruğu bulundu ve düzeltildi", "Ön ölçümde test araçları ağa girmek için ortalama ~2200 s (36,6 dk) bekliyordu; tüm yöntemlerde aynı")
kart(s, 0.6, 1.85, 3.7, 2.3, "~2200 s", "Eski talepte giriş gecikmesi (2197–2209 s, yöntemden bağımsız)", renk=TURUNCU, ust_boyut=36)
kart(s, 0.6, 4.35, 3.7, 2.3, "58 s", "Düzeltilmiş talepte, sabit programda ana yol ×0,7 ile (orta profil kalibrasyonu)", renk=YESIL, ust_boyut=36)
metin(s, 4.75, 1.85, 8.0, 0.5, "Bulunan üç neden", boyut=20, font=BASLIK_FONT, kalin=True, renk=LACIVERT)
for i, ac in enumerate([
        "departLane / departSpeed tanımsızdı: SUMO araçları en sağ şeritten 0 hızla sokuyordu; Batıpark girişinde zirvede 0,65 araç/s sokulamıyordu → **departLane=\"best\", departSpeed=\"max\"**",
        "Beş akışta end yerine number=\"12000\" yazılmıştı; akışlar 12.000 s’de bitmiyordu → **end=\"12000\"**",
        "Eğitim talebi bazı sinyalli girişlerde (özellikle Turgut Özal) kapasiteyi aşıyordu → **düşük / orta / yüksek profiller**"]):
    rozet(s, 4.75, 2.55 + i * 1.35, str(i + 1), renk=KOYU_MAVI)
    metin(s, 5.5, 2.48 + i * 1.35, 7.25, 1.3, ac, boyut=14)
kaynak(s, "Düzeltme yalnız ölçüm için değil eğitim için de gerekliydi: düzeltilmiş talepte eğitilen modeller orta trafikte belirgin biçimde daha iyi.")

# ------------------------------------------------------------------ 8 protokol
s = yeni()
baslik(s, "Final test protokolü", "Model seçiminde kullanılan tohumlardan ve eğitim tohumlarından ayrı test senaryoları")
for i, (ad, ac, renk) in enumerate([("Düşük", "ana yol ×0,5 · yan yol ×0,8", YESIL),
                                    ("Orta", "ana yol ×0,7 · yan yol ×1,0", AMBER),
                                    ("Yüksek", "ana yol ×1,0 · yan yol ×1,3 (bilerek aşırı doygun)", TURUNCU)]):
    x = 0.6 + i * 4.12
    kutu(s, x, 1.85, 3.9, 1.45, ACIK)
    rozet(s, x + 0.25, 2.3, ad[0], renk=renk)
    metin(s, x + 0.95, 2.0, 2.8, 1.2, [(ad + " trafik", {"kalin": True, "renk": LACIVERT, "boyut": 17}), (ac, {"boyut": 13})], aralik=2)
tablo(s, 0.6, 3.6, 12.14, [
    ["Koşul", "Değer"],
    ["Test tohumları", "101–110 (10 tohum); ek eğitimler ve ablasyonlar 101–107 (7 tohum)"],
    ["Eğitim tohumları", "Kalkanlı Koridor DQN: eski talepte 3 eğitim (t1–t3) + düzeltilmiş talepte 3 eğitim (t11–t13)"],
    ["Ortak kurallar", "Tüm uyarlamalı yöntemlerde karar 10 s, asgari yeşil 20 s, her geçişte 5 s sarı; kalkanlılarda 90 s azami kırmızı"],
    ["Ölçülenler", "Giriş gecikmesi, ağda geçen süre (ana), toplam süre; ağ geneli gecikme, p95, yan yol beklemesi, kuyruk, ışınlanma"],
    ["İstatistik", "Tohum bazında eşleştirilmiş fark, %95 GA, t-testi, Holm düzeltmesi, Wilcoxon (birim: tohum, araç değil)"]],
    [2.6, 9.54], boyut=13, satir_h=0.5)

# ------------------------------------------------------------------ 9 koridor suresi
s = yeni()
baslik(s, "Koridor süresi: düşük trafikte açık kazanç", "Ağda geçen süre, test araçları (dk); DQL güvensiz olduğu için grafiğe alınmadı")
resim(s, G / "sekil_final_sure.png", 0.5, 1.7, w=8.2)
metin(s, 9.0, 1.85, 3.8, 5.0, [
    ("Okuma", {"kalin": True, "renk": LACIVERT, "boyut": 18, "font": BASLIK_FONT}),
    "• **Düşük:** Kalkanlı Koridor DQN 20,5 → 15,9 dk; üç eğitimin üçü de sabitten anlamlı biçimde hızlı",
    "• **Orta:** eski talepte eğitilen modelde fark gösterilemedi (±764 s); düzeltilmiş talepte eğitilen modeller 29,1 dk",
    "• **Yüksek:** sonuç eğitime bağlı; kesin üstünlük iddia edilmiyor",
    "• DQL + güvenlik katmanı her profilde sabitten yavaş"], boyut=14, aralik=8)
kaynak(s, "Düzeltilmiş eğitim: t11–t13 ortalaması, 7 test tohumu. Diğerleri 10 test tohumu.")

# ------------------------------------------------------------------ 10 fark ve GA
s = yeni()
baslik(s, "Sabit programa göre fark ve güven aralıkları", "Anlamlı olmayan farklar “aynı” değil, “fark gösterilemedi” olarak yorumlandı")
resim(s, G / "sekil_fark_ga.png", 0.5, 1.7, w=8.2)
tablo(s, 9.0, 1.85, 3.75, [["Karşılaştırma", "Fark (s)", "Holm p"],
                           ["D · t1", "−272,8", "0,001"], ["D · 3 eğitim", "−289,1", "< 0,001"],
                           ["O · düzeltilmiş", "−837,2", "0,002"], ["O · t1", "−246,5", "1,000"],
                           ["Y · düzeltilmiş", "−279,4", "0,030"], ["Y · 3 eğitim", "+363,4", "0,236"]],
      [1.55, 1.1, 1.1], boyut=12, satir_h=0.42)
metin(s, 9.0, 5.05, 3.75, 1.8, "Negatif değer daha hızlı demektir. Holm düzeltmesi her tabloda ayrı aile olarak uygulandı.",
      boyut=13, renk=GRI)

# ------------------------------------------------------------------ 11 ag geneli
s = yeni()
baslik(s, "Ağ geneli: koridordaki kazanç her profilde yayılmıyor", "Hocanın uyarısı doğrultusunda yalnız koridor süresinden ağ geneli sonuç çıkarılmadı")
resim(s, G / "sekil_yan_yol_mudahale.png", 0.5, 1.7, w=8.4)
metin(s, 9.15, 1.85, 3.6, 5.0, [
    ("Bulgular", {"kalin": True, "renk": LACIVERT, "boyut": 18, "font": BASLIK_FONT}),
    "• **Düşük:** tüm araçların gecikmesi 132,9 → 47,8 s (−85,2 s, Holm p < 0,001)",
    "• **Orta:** eski model yan yolları uzun bekletiyor (210 → 279 s); düzeltilmiş eğitim −95,5 s (Holm p = 0,027)",
    "• **Işınlanma:** test araçlarında en çok 0,4/100 → koridor sonucu etkilenmiyor; ağ geneli değerler iyimser olabilir"],
    boyut=14, aralik=8)
kaynak(s, "(a) yan yol ortalama beklemesi, (b) kalkanın ajan kararını değiştirme oranı (müdahale / toplam karar).")

# ------------------------------------------------------------------ 12 guvenlik
s = yeni()
baslik(s, "Güvenlik: kurallar ve otomatik testler", "Testler kuralın simülasyondaki davranışını doğrular; gerçek bir trafik güvenliği garantisi değildir")
kart(s, 0.6, 1.85, 2.85, 2.2, "36/36", "otomatik test geçiyor (birim, gerçek ağ senaryosu, hata durumları)", renk=YESIL, ust_boyut=34, alt_boyut=13)
kart(s, 3.6, 1.85, 2.85, 2.2, "524", "kalkan tetiklenmesi: inatçı ajan, yüksek talep, 1800 s; çatışma / sarısız geçiş / temas 0", renk=KOYU_MAVI, ust_boyut=34, alt_boyut=13)
kart(s, 6.6, 1.85, 2.85, 2.2, "35 s", "tetikten yeşile en uzun süre (3 eylemli kavşak; sınır 35 s)", renk=MAVI, ust_boyut=34, alt_boyut=13)
kart(s, 9.6, 1.85, 3.14, 2.2, "%1,2–4,8", "Kalkanlı Koridor DQN müdahale oranı (DQL + güvenlik katmanı %5,1–7,8; yalnız kural %14–15)", renk=MAVI, ust_boyut=30, alt_boyut=13)
metin(s, 0.6, 4.35, 6.0, 0.5, "Kuralların öncelik sırası", boyut=18, font=BASLIK_FONT, kalin=True, renk=LACIVERT)
for i, ac in enumerate(["Sarı kesilmez; sarı bitince hedef yeşile geçilir",
                        "Asgari yeşil (20 s) kalkandan önce gelir",
                        "Kararlar 10 s’lik anlarda verilir",
                        "Kalkan: ≥ 90 s kırmızı ve bekleyen araç → en uzun kırmızıya yeşil"]):
    rozet(s, 0.6, 4.95 + i * 0.5, str(i + 1), cap=0.38, boyut=12, renk=KOYU_MAVI)
    metin(s, 1.1, 4.95 + i * 0.5, 5.4, 0.42, ac, boyut=14, dikey=MSO_ANCHOR.MIDDLE)
kutu(s, 6.9, 4.4, 5.84, 2.05, ACIK)
metin(s, 7.1, 4.5, 5.5, 2.3, ["**90 s bir tetik eşiğidir, kesin üst sınır değildir:** en uzun kırmızı 2 eylemli kavşakta "
      "90 + 10 + 5 = 105 s, 3 eylemli kavşakta 90 + 30 + 5 = 125 s olabilir.",
      "Tek minGap olayı: Yeşilyurt AVM göbeği içinde acil şerit değişimi, 1,7 m boşluk, temas yok; test yalnız fiziksel teması sayar."],
      boyut=13, aralik=6)

# ------------------------------------------------------------------ 13 adil karsilastirma / ablasyon
s = yeni()
baslik(s, "Adil karşılaştırma ve ablasyon (orta trafik, 7 test tohumu)", "Fark = yöntem − Kalkanlı Koridor DQN, ağda geçen süre")
tablo(s, 0.6, 1.85, 7.6, [["Koşu", "Fark (s)", "%95 GA", "Holm p"],
    ["Kalkansız eğitim + ortak test kalkanı", "+616,5", "−119,1 … +1352,1", "0,862"],
    ["Kalkanlı eğitim, test kalkanı kapalı", "+736,0", "−372,1 … +1844,2", "1,000"],
    ["Kalkansız eğitim, test kalkanı kapalı", "+917,1", "+394,5 … +1439,6", "0,077"],
    ["**Ablasyon: yalnız bekleme ödülü**", "**+2369,5**", "+1301,8 … +3437,2", "**0,029**"],
    ["Ablasyon: sade durum", "+1534,7", "+483,4 … +2586,1", "0,165"],
    ["Ablasyon: komşusuz", "+370,2", "−420,6 … +1161,0", "1,000"]], [3.4, 1.2, 2.1, 0.9], boyut=13, satir_h=0.55)
metin(s, 8.6, 1.85, 4.15, 5.0, [
    ("Yorum", {"kalin": True, "renk": LACIVERT, "boyut": 18, "font": BASLIK_FONT}),
    "• Ortak test kalkanıyla kalkanlı / kalkansız eğitim farkı **gösterilemedi**; ön ölçümdeki anlamlı fark eğitim ve test kalkanının birlikte değişmesinden etkilenmişti",
    "• Holm sonrası anlamlı kalan tek ablasyon **yalnız bekleme ödülü**: basınç + açlık terimleri orta trafikte belirgin katkı sağlıyor",
    "• Max-Pressure’ın basınç hesabı ve faz seçimi birim testleriyle doğrulandı"], boyut=14, aralik=8)

# ------------------------------------------------------------------ 14 yazilim ve panel
s = yeni()
baslik(s, "Tekrarlanabilir yazılım ve izleme paneli", "Kod, ağ/talep dosyaları, ağırlıklar, ham CSV ve README GitHub deposunda")
tablo(s, 0.6, 1.85, 7.3, [["Adım", "Komut"],
    ["Talep profilleri", "python arac_talepleri\\talep_profilleri.py"],
    ["Testler", "python -m pytest testler -q"],
    ["Final ölçümler", "python koridor_olcumleri\\final_test.py --plan ana ..."],
    ["İstatistik", "python analiz\\istatistik.py"],
    ["Işınlanma", "python analiz\\isinlanma_analizi.py"],
    ["İzleme paneli", "python panel\\izleme_paneli.py"],
    ["Sergi görünümü", "python gorsel\\sergi_goster.py"]], [2.0, 5.3], boyut=12, satir_h=0.5)
kutu(s, 8.3, 1.85, 4.44, 4.0, ACIK)
metin(s, 8.55, 2.0, 4.0, 4.7, [
    ("İzleme paneli (isteğe bağlı öneri)", {"kalin": True, "renk": LACIVERT, "boyut": 17, "font": BASLIK_FONT}),
    "• Talep profili ve kontrol yöntemi seçilip simülasyon canlı başlatılır",
    "• Her kavşakta mevcut faz, kuyruklar, **ajanın önerdiği** ve **kalkanın uyguladığı** eylem",
    "• Ana ve yan yol gecikmeleri canlı grafik",
    "• İstenirse sumo-gui penceresi de açılır",
    ("Sürümler: Python 3.13, SUMO 1.26.0, torch 2.11.0, numpy 2.3.5, scipy 1.16.3 (requirements.txt)", {"boyut": 12, "renk": GRI})],
    boyut=14, aralik=7)

# ------------------------------------------------------------------ 15 sergi gorunumu
s = yeni()
baslik(s, "Ek: sergi görünümü (sumo-gui)", "Koridordaki gerçek yerler OpenStreetMap bina şekilleri ve simgelerle eklendi; ölçümleri değiştirmez")
resim(s, G / "yesilyurt_avm_kavsak.png", 0.6, 1.75, w=6.0)
resim(s, G / "turgut_ozal_kavsak.png", 6.74, 1.75, w=6.0)
metin(s, 0.6, 4.88, 6.0, 0.35, "Yeşilyurt AVM göbeği: Yeşilyurt AVM ve Atakum Kentpark", boyut=12, renk=GRI)
metin(s, 6.74, 4.88, 6.0, 0.35, "Turgut Özal kavşağı: Turgut Özal Öğrenci Yurdu", boyut=12, renk=GRI)
for i, (bas, ac) in enumerate([
        ("10 kavşak tabelası", "Her kavşağın üstünde adı; OMÜ kampüs yön tabelası"),
        ("Bilinen yerler", "AVM’ler (Yeşilyurt, CityMall), park, hastane, okul, cami, otel, yurt; türe göre simge"),
        ("Gerçek konuma sadık", "Ağ ~1 km kaymış; her yer gerçek yola göre konumu korunarak SUMO yoluna taşındı, yollara binmiyor")]):
    x = 0.6 + i * 4.12
    kutu(s, x, 5.4, 3.9, 1.4, ACIK)
    metin(s, x + 0.2, 5.48, 3.5, 1.3, [(bas, {"kalin": True, "renk": KOYU_MAVI, "boyut": 15}), (ac, {"boyut": 12})], aralik=2)
kaynak(s, "python gorsel\\sergi_goster.py · bina şekilleri © OpenStreetMap katkıcıları, ODbL")

# ------------------------------------------------------------------ 16 sonuc
s = yeni(koyu=True)
baslik(s, "Sonuç ve sonraki adımlar", koyu=True)
metin(s, 0.6, 1.4, 6.1, 5.4, [
    ("Sonuç", {"kalin": True, "renk": AMBER, "boyut": 22}),
    "• Düşük trafikte koridor %22 hızlı, ağ geneli de iyileşiyor",
    "• Düzeltilmiş talepte eğitim orta trafikte koridoru 837 s, ağ genelini 96 s iyileştiriyor",
    "• Sarısız geçiş ve acil duruş sıfır; kalkan müdahalesi %1,2–4,8",
    "• Orta ve yüksek trafikte sonuç eğitime bağlı; üç bağımsız eğitim raporlandı",
    "• Tüm sonuçlar sentetik talep altında SUMO simülasyonu"], boyut=18, renk=BEYAZ, aralik=14)
metin(s, 7.0, 1.4, 5.75, 5.4, [
    ("Gelecek çalışmalar", {"kalin": True, "renk": AMBER, "boyut": 22}),
    "• Gerçek trafik sayımıyla kalibrasyon",
    "• Farklı talep düzeylerini birlikte içeren eğitim",
    "• Yan yol beklemesi ve ışınlanmayı cezalandıran ödül terimi",
    "• Daha fazla eğitim ve test tohumu",
    "• Yaya geçişi, toplu taşıma önceliği; tam CoLight",
    "• Saha öncesi donanım-içinde-döngü testi (yalnızca yetkili kurumlarla)"], boyut=18, renk=BEYAZ, aralik=14)
kaynak(s, "Ayrıntılı rapor: rapor_kaynaklari/final_rapor.pdf (SAMÜ bitirme projesi yazım kılavuzuna göre)", koyu=True)

prs.core_properties.title = "Samsun Batıpark–Engiz Koridorunda Pekiştirmeli Öğrenme ile Trafik Işığı Kontrolü – Final Özeti"
prs.core_properties.author = "Yılmaz Berat Ürün"
prs.save(CIKTI)
print("yazildi:", CIKTI, len(prs.slides), "slayt")
