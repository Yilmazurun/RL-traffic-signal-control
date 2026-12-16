"""Calisma ozeti (kisisel gozden gecirme + hocaya anlatim icin) -> calisma_ozeti.docx / .pdf

Final rapordan bagimsizdir; ona dokunmaz.
  python rapor_kaynaklari/calisma_ozeti_gorseller.py
  python rapor_kaynaklari/calisma_ozeti_olustur.py
"""
import re
from pathlib import Path

import pandas as pd
import win32com.client
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BURASI = Path(__file__).resolve().parent
KOK = BURASI.parent
G1 = BURASI / "final_gorseller"
G2 = BURASI / "calisma_ozeti_gorseller"
DOCX = BURASI / "calisma_ozeti.docx"
PDF = BURASI / "calisma_ozeti.pdf"

LACIVERT = RGBColor(0x13, 0x29, 0x4B)
MAVI = RGBColor(0x25, 0x7D, 0xE0)
GRI = RGBColor(0x66, 0x66, 0x66)

doc = Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(2.0)

st = doc.styles["Normal"]
st.font.name = "Calibri"; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.15
for ad, boyut, renk, once in [("Heading 1", 18, LACIVERT, 18), ("Heading 2", 13.5, MAVI, 12), ("Heading 3", 11.5, LACIVERT, 8)]:
    h = doc.styles[ad]
    h.font.name = "Cambria"; h.font.size = Pt(boyut); h.font.bold = True; h.font.color.rgb = renk
    h.element.rPr.rFonts.set(qn("w:asciiTheme"), "") if False else None
    rf = h.element.rPr.rFonts
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), "Cambria")
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    h.paragraph_format.space_before = Pt(once); h.paragraph_format.space_after = Pt(6)
    h.paragraph_format.keep_with_next = True

SEKIL = [0]
TABLO = [0]


def yaz(p, metin, boyut=None, renk=None):
    """**kalin** isaretli metni run'lara boler."""
    for i, parca in enumerate(re.split(r"\*\*", metin)):
        if not parca:
            continue
        r = p.add_run(parca)
        r.bold = i % 2 == 1
        if boyut:
            r.font.size = Pt(boyut)
        if renk:
            r.font.color.rgb = renk
    return p


def P(metin, hizala=None, boyut=None, renk=None, sonra=None):
    p = yaz(doc.add_paragraph(), metin, boyut, renk)
    if hizala:
        p.alignment = hizala
    if sonra is not None:
        p.paragraph_format.space_after = Pt(sonra)
    return p


def H(metin, seviye=1, yeni_sayfa=False):
    p = doc.add_heading(metin, seviye)
    if yeni_sayfa:
        p.paragraph_format.page_break_before = True
    return p


def M(maddeler, numarali=False):
    for i, m in enumerate(maddeler, 1):
        p = doc.add_paragraph(style="List Number" if False else "List Bullet")
        if numarali:
            p.style = doc.styles["Normal"]
            p.paragraph_format.left_indent = Cm(0.8)
            p.paragraph_format.first_line_indent = Cm(-0.6)
            yaz(p, f"{i}.  " + m)
        else:
            yaz(p, m)
        p.paragraph_format.space_after = Pt(3)


def golge(hucre, renk):
    tc = hucre._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), renk)
    tc.append(sh)


def kenarlik(tablo, renk="BFBFBF"):
    tblPr = tablo._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for kenar in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{kenar}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), renk)
        b.append(e)
    tblPr.append(b)


def T(satirlar, genislik, baslik=None, boyut=9.5, ilk_kalin=False, vurgu=()):
    if baslik:
        TABLO[0] += 1
        p = P(f"**Tablo {TABLO[0]}.** {baslik}", boyut=10, sonra=3)
        p.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=len(satirlar), cols=len(satirlar[0]))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    kenarlik(t)
    for i, satir in enumerate(satirlar):
        for j, deger in enumerate(satir):
            c = t.cell(i, j)
            c.width = Cm(genislik[j])
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(1); p.paragraph_format.line_spacing = 1.0
            yaz(p, str(deger), boyut, RGBColor(0xFF, 0xFF, 0xFF) if i == 0 else None)
            if i == 0:
                golge(c, "13294B")
                for r in p.runs:
                    r.bold = True
            elif i in vurgu:
                golge(c, "E3EEFB")
            elif i % 2 == 0:
                golge(c, "F5F7FA")
            if ilk_kalin and j == 0 and i > 0:
                for r in p.runs:
                    r.bold = True
            if j > 0 and i > 0 and re.fullmatch(r"[\s\d.,%+−\-–…()/sdk]+", str(deger) or "x"):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for j, g in enumerate(genislik):
        t.columns[j].width = Cm(g)
    for satir in t.rows[:-1]:  # tablo sayfa sonunda bolunmesin
        for c in satir.cells:
            for p in c.paragraphs:
                p.paragraph_format.keep_with_next = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def S(dosya, aciklama, genislik=16.0):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(dosya), width=Cm(genislik))
    SEKIL[0] += 1
    c = P(f"**Şekil {SEKIL[0]}.** {aciklama}", WD_ALIGN_PARAGRAPH.CENTER, boyut=9.5, renk=GRI, sonra=10)
    return c


def KUTU(satirlar, renk="EAF2FC", kenar="257DE0"):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    kenarlik(t, kenar)
    c = t.cell(0, 0); c.width = Cm(16.6); golge(c, renk)
    ilk = True
    for s in satirlar:
        p = c.paragraphs[0] if ilk else c.add_paragraph()
        ilk = False
        p.paragraph_format.space_after = Pt(4)
        yaz(p, s, 10.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def alan(p, kod):
    r = p.add_run()
    a = OxmlElement("w:fldChar"); a.set(qn("w:fldCharType"), "begin"); r._r.append(a)
    r = p.add_run()
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = kod; r._r.append(it)
    r = p.add_run()
    a = OxmlElement("w:fldChar"); a.set(qn("w:fldCharType"), "separate"); r._r.append(a)
    p.add_run("(Word ile güncellenir)")
    r = p.add_run()
    a = OxmlElement("w:fldChar"); a.set(qn("w:fldCharType"), "end"); r._r.append(a)


def tr(x, n=0):
    return f"{x:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".").replace("-", "−")


# ------------------------------------------------------------------ veri
veri = pd.read_csv(KOK / "analiz/sonuclar/final_ozet_ve_farklar.csv")
ozet = veri[veri.karsilastirma.isna()].set_index(["profil", "yontem"])


def d(p, y, s="test_mean_network_time_ort"):
    if y == "duz":
        return sum(float(ozet.loc[(p, f"dqlk_duz_t{i}"), s]) for i in (1, 2, 3)) / 3
    return float(ozet.loc[(p, y), s])


# ------------------------------------------------------------------ kapak
for _ in range(6):
    P("")
P("Samsun Batıpark–Engiz Koridorunda", WD_ALIGN_PARAGRAPH.CENTER, 24, LACIVERT, sonra=0)
P("Pekiştirmeli Öğrenme ile Trafik Işığı Kontrolü", WD_ALIGN_PARAGRAPH.CENTER, 24, LACIVERT, sonra=18)
P("Çalışma Özeti: ne yaptık, hangi algoritmayı nasıl kurduk, ne bulduk", WD_ALIGN_PARAGRAPH.CENTER, 14, MAVI, sonra=40)
P("Yılmaz Berat Ürün", WD_ALIGN_PARAGRAPH.CENTER, 13, sonra=2)
P("Bitirme projesi – kişisel gözden geçirme ve hocaya anlatım notu", WD_ALIGN_PARAGRAPH.CENTER, 11, GRI, sonra=2)
P("Aralık 2026", WD_ALIGN_PARAGRAPH.CENTER, 11, GRI)
for _ in range(8):
    P("")
P("Bu belge, resmî final raporunun yerine geçmez; projenin baştan sona özetidir. Tüm sayılar depodaki "
  "ölçüm dosyalarından (koridor_olcumleri/final_sonuclar, analiz/sonuclar) alınmıştır.",
  WD_ALIGN_PARAGRAPH.CENTER, 9.5, GRI)

# içindekiler
p = doc.add_paragraph(); p.add_run().add_break(WD_BREAK.PAGE)
P("İçindekiler", boyut=18, renk=LACIVERT)
alan(doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u')

# ------------------------------------------------------------------ 0
H("1. Önce kısa cevaplar", yeni_sayfa=True)
H("Çalışmada eksik bir şey kaldı mı?", 3)
P("**Teknik olarak hayır.** Hocanın final önerilerinde istenen her şey yapıldı: düzeltilmiş talep, eğitimden ayrı test "
  "tohumları, üç trafik yoğunluğu, ağ geneli ölçütler, istatistik (güven aralığı, Holm düzeltmesi), ablasyon, güvenlik "
  "testleri, tekrarlanabilir yazılım. Bunların üstüne izleme paneli ve sergi görünümü de eklendi. Sunum ve final raporu "
  "hazır, her şey GitHub’da.")
P("Sadece senin doldurman gereken kişisel bilgiler kaldı (final raporunda köşeli parantezle duruyor):")
M(["Bölüm adı", "Danışmanın unvanı ve adı", "Jüri üyeleri", "Onay tarihi",
   "Özgeçmiş bilgileri (doğum yeri/yılı, e-posta, yabancı dil, okul yılları)"])
P("İsteğe bağlı tek iş, sunumda “gelecek çalışma” olarak yazdığımız şey: sergi görünümünde her kavşakta o an bekleyen "
  "araç sayısının gösterilmesi. Bu zorunlu değil.")

H("Yeşil dalgadan iyi miyiz? Mantıken de öyle mi?", 3)
P("**Evet.** Final testte (düzeltilmiş talep, eğitimde hiç görülmemiş test senaryoları) modelimiz üç trafik "
  "yoğunluğunda da yeşil dalgadan hızlı:")
T([["Trafik", "Yeşil dalga", "KK-DQN (ana model)", "Fark", "p", "Düzeltilmiş talepte eğitim (3 ort.)", "Fark", "p"],
   ["Düşük", "24,2 dk", "15,7 dk", "−%35", "< 0,001", "19,8 dk", "−%18", "< 0,001"],
   ["Orta", "44,4 dk", "36,5 dk", "−%18", "0,085", "29,1 dk", "−%34", "0,006"],
   ["Yüksek", "52,2 dk", "42,9 dk", "−%18", "0,014", "46,3 dk", "−%11", "0,045"]],
  [1.7, 1.9, 2.3, 1.4, 1.5, 3.4, 1.4, 1.5],
  "Koridor geçiş süresi: yeşil dalga ile karşılaştırma (aynı 7 test tohumu 101–107, tohum bazında eşleştirilmiş t-testi)")
P("Tek istisna: orta trafikte ana model ortalamada 8 dakika hızlı ama bu fark istatistiksel olarak kesin değil "
  "(p = 0,085). Orada en iyi sonucu düzeltilmiş talepte eğitilen modeller veriyor (%34 daha hızlı, anlamlı).")
P("**Mantıken de beklenen sonuç bu.** Yeşil dalga sabit bir plandır: bütün ışıklar aynı 120 s çevrimde çalışır, "
  "ofsetler aracın 80 km/sa ile ve yalnızca Batıpark → Engiz yönünde gittiği varsayımıyla hesaplanır. Gerçekte (simülasyonda) "
  "koridordaki ortalama hız düşük trafikte bile yaklaşık 25–40 km/sa; araçlar kavşaklara planlanan anda ulaşmıyor, "
  "ters yön ve yan yollar zaten koordine değil. Bu yüzden final testte yeşil dalga sabit programdan bile iyi değil "
  "(düşük trafikte 3 dk daha yavaş). Bizim ajanımız ise plana göre değil, **o anki kuyruğa ve komşu kavşağa bakarak** "
  "karar veriyor; trafik değişince davranışı da değişiyor. Uyarlamalı kontrolün sabit koordinasyondan iyi olması "
  "literatürde de beklenen bir sonuç.")
KUTU(["**Dürüst not:** Eski (ön) ölçümde yeşil dalga sabit programdan %12 iyi görünüyordu. Bu ölçüm, sonradan bulunan "
      "yapay giriş kuyruğu içeren eski talep ve 5 tohumla yapılmıştı. Düzeltilmiş talep ve yeni test tohumlarında bu "
      "avantaj kayboldu. Hocan sorarsa: ana sonuçlar final testtir; ön ölçüm yalnız yöntem geliştirme aşamasıdır."],
     renk="FFF4DC", kenar="F2A600")

H("Yapmam gereken başka bir çalışma var mı?", 3)
P("**Hayır.** Deney, analiz, rapor ve sunum tamam. Yapman gerekenler: yer tutucuları doldurmak, bu belgeyi okuyup "
  "projeyi kendi cümlelerinle anlatabilecek hale gelmek ve Bölüm 9’daki olası sorulara göz atmak.")

# ------------------------------------------------------------------ 1
H("2. Proje bir bakışta", yeni_sayfa=True)
P("**Amaç:** Samsun’da Batıpark’tan Engiz’e uzanan yaklaşık 10,3 km’lik koridordaki 10 sinyalize kavşağın trafik "
  "ışıklarını yapay zekâ (pekiştirmeli öğrenme) ile yönetmek ve koridordan geçiş süresini, bugünkü sabit süreli ışıklara "
  "ve yeşil dalgaya göre kısaltmak. Bunu yaparken güvenlikten (sarı ışık, uzun kırmızı) ve yan yollardan ödün vermemek.")
S(G1 / "sekil_koridor.png", "Batıpark–Engiz koridorundaki 10 sinyalize kavşak (soldan sağa trafik yönü)")
T([["Konu", "Değer"],
   ["Simülatör", "SUMO 1.26.0; Python’dan adım adım kontrol için TraCI"],
   ["Ağ", "OpenStreetMap’ten alınıp netedit ile düzenlendi (yeni_normal_sure.net.xml); ~1 km kayık ama kavşak sırası ve mesafeler tutarlı"],
   ["Kavşaklar", "Atakum Lisesi, Yeşilyurt AVM, Mimar Sinan, Türkiş, Ömürevleri, Atakent, Yenimahalle, Pelitköy, Körfez, Turgut Özal"],
   ["Trafik", "Sentetik talep, senaryo başına ~110.000 araç; talep 12.000 s (3 sa 20 dk) boyunca üretiliyor"],
   ["Ana ölçüt", "Koridoru baştan sona geçen 100 test aracının ağda geçirdiği süre (koridor geçiş süresi)"],
   ["Yapay zekâ", "PyTorch ile Double DQN; her kavşakta ayrı bir ajan (toplam 10 sinir ağı)"],
   ["Yazılım", "Python 3.13, torch 2.11, numpy 2.3, scipy 1.16; kod GitHub deposunda"]],
  [3.0, 13.6], "Çalışmanın temel bilgileri", ilk_kalin=True)

# ------------------------------------------------------------------ 2
H("3. Yol haritası: baştan sona ne yaptık?", yeni_sayfa=True)
S(G2 / "sekil_yol_haritasi.png", "Projenin aşamaları (gri: ara denemeler, turuncu: sorunların bulunduğu ölçüm, mavi: geliştirilen yöntem)")

H("3.1. Q-öğrenme (ilk deneme, tek kavşak)", 2)
P("Türkiş kavşağında klasik, tablo tabanlı **Q-öğrenme** denendi (QL/QL.py). Ana yol, dönüş ve yan yol kuyrukları "
  "dört seviyeye ayrıldı (≤5, ≤15, ≤30, >30 araç) ve şu anki faz eklendi: 4 × 4 × 4 × 3 = **192 durum**, 3 eylem. "
  "Öğrenme oranı α = 0,1, indirim γ = 0,9, keşif ε 0,3’ten 0,02’ye; 20 bölüm × 12.000 s. Karar her 10 s, asgari yeşil "
  "20 s, sarı 3 s. Bu aşama yöntemi öğrenmek içindi; durum uzayı kaba olduğundan derin öğrenmeye geçildi.")

H("3.2. DQL (Derin Q-Öğrenme): önce kuyruk, sonra bekleme süresi", 2)
P("Q-tablosu yerine sinir ağı kullanan **Derin Q-Ağı (DQN)** kuruldu. Önce yine Türkiş’te ödül = −(toplam kuyruk) ile "
  "denendi (DQL_kuyruk_uzunlugu). Sonra 10 kavşağın her biri için ayrı ayrı, ödülü **bekleme süresi** olan model "
  "eğitildi (DQL_bekleme_suresi). Bu modele raporlarda **“DQL”** diyoruz:")
M(["**Durum:** her dedektör grubundaki kuyruk (÷40) + şu anki faz (tek-sıcak kodlama)",
   "**Ödül:** −(dedektörlerdeki araçların toplam bekleme süresi ÷ 1000) − 0,5 (faz değiştiyse)",
   "**Ağ:** 2 gizli katman × 128 nöron, ReLU (KK-DQN ile aynı mimari)",
   "**Öğrenme:** standart DQN (hedef = hedef ağın en büyük Q’su), Adam lr = 0,001, γ = 0,95, mini-yığın 64, bellek 50.000, "
   "hedef ağ her 5 bölümde kopyalanır, ε 1 → 0,05 (her kararda ×0,995), 10 bölüm × 12.000 s, Huber kaybı"])

H("3.3. Koridor ölçümü ve bulunan sorunlar", 2)
P("Sabit süreli program, yeşil dalga ve DQL koridor boyunca 100 test aracıyla ölçüldü. Bu sırada yeşil dalga "
  "kodunda ofsetin **işaret hatası** bulundu ve düzeltildi. DQL ortalamada sabitten %17 hızlı görünüyordu ama "
  "ayrıntıda üç ciddi sorun vardı:")
T([["Sorun", "Ne oluyordu?", "Nedeni"],
   ["Kilitlenme (52 dk)", "Turgut Özal koridor yönüne uzun süre yeşil vermedi; bir tohumda 3143 s bekleme",
    "Eğitim bölümleri 12.000 s’de bitiyordu, trafiğin boşaldığı ~17.000–19.000 s dönemini ajan hiç görmemişti"],
   ["Güvensiz geçiş (82 acil duruş)", "Yeşilden kırmızıya sarısız geçiş (~2700 / senaryo)",
    "Sarı fazlar yalnız döngüdeki sıradaki faza göre tanımlıydı; ajan serbest faz seçince sarı atlanıyordu"],
   ["Yan yol açlığı (187 ışınlanma)", "Yeşilyurt AVM ve Pelitköy yan yolları çok uzun kırmızıda kaldı",
    "Azami kırmızı süresi yoktu; ödül yalnız toplam beklemeye bakıyordu"]],
  [3.4, 6.0, 7.2], "Eski DQL’de ön ölçümde bulunan sorunlar", ilk_kalin=True)
P("“Işınlanma”: SUMO’nun 300 s’den uzun takılan aracı ileri taşıması; trafiğin kilitlendiğinin işaretidir.", boyut=9.5, renk=GRI)

H("3.4. Ara çözümler: DQL + güvenlik katmanı ve Max-Pressure", 2)
P("Yeniden eğitmeden, ölçüm sırasında DQL’in kararlarının üstüne kural koyduk (**DQL + güvenlik katmanı**): her "
  "geçişte doğru 5 s sarı ve 90 s azami kırmızı. Süre 677 s’ye indi, acil duruş ve ışınlanma sıfırlandı. **Ama kural "
  "senaryo başına ~885 kez ajanın kararını değiştiriyordu**, yani iyi sonucu çoğunlukla kural sağlıyordu. Öğrenmesiz "
  "**Max-Pressure** de denendi; bu koridorda başarısız oldu (97 dk, kalkanla 33 dk).")
P("**Hedef:** aynı güvenliği ajanın kendisinin öğrenmesi. Bu da asıl yöntemimizi doğurdu.")

H("3.5. Kalkanlı Koridor DQN (KK-DQN): asıl yöntem", 2)
P("DQL’e göre dört şey değişti (ağ mimarisi aynı kaldı): **durum** zenginleştirildi, **ödül** birleşik hale getirildi, "
  "**kalkan** eğitimin içine alındı, **eğitim** 10 ajanın aynı simülasyonda birlikte ve boşalma dönemi dahil "
  "yapıldığı hale getirildi. Ayrıntılar Bölüm 4’te. Her bileşenin katkısı ablasyonla ölçüldü.")

H("3.6. Giriş kuyruğu sorununun bulunması ve final test", 2)
P("Sonuçları incelerken test araçlarının ağa **girmek için** ortalama ~2200 s (36,6 dk) beklediği görüldü; bu her "
  "yöntemde aynıydı ve yapaydı. Üç neden bulundu ve düzeltildi:")
M(["departLane / departSpeed tanımsızdı: araçlar en sağ şeritten 0 hızla sokuluyordu → departLane=\"best\", departSpeed=\"max\"",
   "Beş akışta end yerine number=\"12000\" yazılmıştı; akışlar 12.000 s’de bitmiyordu → end=\"12000\"",
   "Eğitim talebi bazı girişlerde (özellikle Turgut Özal) kapasiteyi aşıyordu → düşük / orta / yüksek profiller"])
P("Düzeltmeden sonra giriş gecikmesi orta profilde 58 s’ye indi. Hocanın önerileri doğrultusunda **final test "
  "protokolü** kuruldu (Bölüm 6) ve KK-DQN, düzeltilmiş talepte üç kez daha sıfırdan eğitildi.")

H("3.7. Testler, izleme paneli ve sergi görünümü", 2)
P("Kalkan ve faz kurallarını doğrulayan **36 otomatik test** yazıldı (hepsi geçiyor). Canlı **izleme paneli** "
  "(panel/izleme_paneli.py) ve sergi için **sumo-gui görünümü** (kavşak tabelaları, AVM, okul, park, hastane, cami, "
  "otel, yurt gibi bilinen yerler; gorsel/sergi_goster.py) hazırlandı. Bunlar ölçümleri değiştirmez (Bölüm 8).")

# ------------------------------------------------------------------ 3
H("4. Kullanılan algoritma: ayrıntılı", yeni_sayfa=True)
H("4.1. Pekiştirmeli öğrenme kısaca", 2)
P("Her kavşakta bir **ajan** var. Ajan her 10 saniyede trafiğe bakar (**durum**, s), üç yeşil fazdan birini seçer "
  "(**eylem**, a), sonra bu seçimin ne kadar iyi olduğunu gösteren bir **ödül** (r) alır. Amaç uzun vadede toplam ödülü "
  "en büyük yapmaktır. Bunun için her durum–eylem çiftinin “değeri” olan **Q(s, a)** öğrenilir: “bu durumda bu fazı "
  "seçersem bundan sonra ne kadar iyi olur?”. Karar anında en büyük Q değerli faz seçilir.")
P("Q değerleri Bellman denklemine göre güncellenir: Q(s, a) ≈ r + γ · maxₐ′ Q(s′, a′). γ = 0,95 gelecekteki ödüllerin "
  "bugünkü ağırlığıdır (10 s’lik adımlarla yaklaşık 3 dakikalık ufuk).")

H("4.2. Neden Double DQN?", 2)
P("Kavşakta durum sayısı sonsuz (kuyruklar, süreler) olduğu için Q değerleri bir tabloda değil, bir **sinir ağında** "
  "tutulur: buna Derin Q-Ağı (DQN) denir. Biz bunun geliştirilmiş hali olan **Double DQN**’i kullandık:")
M(["**İki ağ:** öğrenen ağ (policy) ve hedef ağ (target). Hedef ağ her 1000 öğrenme adımında öğrenen ağın kopyasıyla "
   "güncellenir; bu öğrenmeyi kararlı hale getirir.",
   "**Double hedef:** bir sonraki eylemi öğrenen ağ seçer, değerini hedef ağ verir: "
   "y = r + γ · Q_hedef(s′, argmaxₐ′ Q_öğrenen(s′, a′)). Standart DQN’in Q değerlerini olduğundan büyük tahmin etme "
   "eğilimini azaltır. (Eski DQL standart DQN kullanıyordu.)",
   "**Deneyim belleği:** her geçiş (s, a, r, s′) 50.000’lik bir belleğe yazılır; öğrenme bu bellekten rastgele 64’lük "
   "mini-yığınlarla yapılır. Ardışık, birbirine çok benzeyen örneklerin öğrenmeyi bozması önlenir.",
   "**Huber kaybı** (smooth L1) ve gradyan kırpma (norm 10): büyük hatalarda patlamayı engeller.",
   "**ε-açgözlü keşif:** ajan ε olasılıkla rastgele faz dener, yoksa en iyi bildiğini seçer. ε her bölümde ×0,85 "
   "azalır: 1,0 → 0,05 (19. bölümden sonra 0,05’te sabit)."])

H("4.3. Sinir ağının yapısı (katmanlar ve nöronlar)", 2)
S(G2 / "sekil_mimari.png", "Her kavşaktaki Q-ağı: giriş → 128 → 128 → 3, tam bağlantılı katmanlar, ReLU")
P("Her kavşakta **ayrı ve aynı yapıda** bir ağ vardır (parametre paylaşımı yok). Katmanlar:")
T([["Katman", "Nöron sayısı", "Etkinleştirme", "Açıklama"],
   ["Giriş", "15, 21 veya 23", "–", "Durum vektörü; kavşaktaki dedektör grubu sayısına göre değişir"],
   ["Gizli katman 1", "128", "ReLU", "Tam bağlantılı (Linear)"],
   ["Gizli katman 2", "128", "ReLU", "Tam bağlantılı (Linear)"],
   ["Çıkış", "3", "yok (doğrusal)", "Her yeşil faz için bir Q değeri; en büyüğü seçilir"]],
  [3.0, 2.8, 2.8, 8.0], "Q-ağının katmanları", ilk_kalin=True)
P("Parametre sayısı = (giriş × 128 + 128) + (128 × 128 + 128) + (128 × 3 + 3). Örneğin 23 girişli bir göbek kavşakta "
  "3.072 + 16.512 + 387 = **19.971** ağırlık ve sapma (bias) vardır.")
T([["Kavşak", "Dedektör grubu", "Giriş", "Çıkış", "Parametre"],
   ["Atakum Lisesi, Yenimahalle, Pelitköy, Turgut Özal (göbek)", "7", "23", "3", "19.971"],
   ["Yeşilyurt AVM (göbek)", "6", "21", "3", "19.715"],
   ["Mimar Sinan, Türkiş, Ömürevleri, Atakent, Körfez", "3", "15", "3", "18.947"],
   ["**Toplam (10 ağ)**", "", "", "", "**194.334**"]],
  [7.6, 2.4, 1.6, 1.6, 2.4], "Kavşak başına ağ boyutları")
P("Ağ bilerek küçük tutuldu: girişler az sayıda ve önceden normalize edilmiş özelliklerden oluşuyor; küçük ağ hızlı "
  "öğreniyor ve CPU’da gerçek zamandan çok hızlı karar veriyor. Mimari eski DQL ile aynı bırakıldı ki iyileşmenin "
  "kaynağı ağ değil, durum/ödül/kalkan/eğitim değişiklikleri olsun.")

H("4.4. Durum: ajan neyi görüyor?", 2)
S(G2 / "sekil_durum.png", "Durum vektörünün bileşenleri (sayılar = o bileşenin kaç giriş nöronu olduğu)")
T([["Bileşen", "Boyut", "Hesap ve normalizasyon"],
   ["Duran araç sayısı", "grup başına 1", "Dedektör grubundaki durmuş araç ÷ 40"],
   ["Hareketli araç sayısı", "grup başına 1", "(Toplam − duran) ÷ 40"],
   ["Kırmızı yaşı", "3", "Her fazın son yeşil yanışından beri geçen süre ÷ 120"],
   ["Şu anki faz", "3", "Tek-sıcak kodlama (1, 0, 0) gibi"],
   ["Faz süresi", "1", "Şu anki fazın kaç saniyedir yandığı ÷ 60"],
   ["Komşu kuyruğu", "2", "Önceki ve sonraki kavşağın ana yol kuyruğu ÷ 40 (koridor farkındalığı)"]],
  [3.6, 2.6, 10.4], "Durum vektörü (tüm değerler 0–5 aralığına kırpılır)", ilk_kalin=True)
P("Duran/hareketli ayrımı Advanced-XLight, basınç PressLight, komşu bilgisi CoLight çalışmalarından esinlenmiştir "
  "(CoLight’taki dikkat ağı yerine sade hali: yalnızca iki komşunun kuyruğu).")

H("4.5. Eylem ve faz kuralları", 2)
M(["**Eylem:** üç yeşil fazdan biri (ağ dosyasındaki faz 0, 2 ve 4). Genelde 0 = koridor ana yolu, diğerleri dönüş / yan yol.",
   "**Karar aralığı 10 s**, **asgari yeşil 20 s**: bir faz en az 20 s yanar.",
   "**Doğru sarı (5 s):** yeşilden kırmızıya dönen her bağlantı 5 s sarı yanar; sarı kesilmez, bitince hedef yeşile geçilir.",
   "Aynı faz seçilirse ışık değişmez (yeşil uzar)."])

H("4.6. Ödül: ajan neyle ödüllendiriliyor?", 2)
P("Ajan bir **maliyeti** azaltmaya çalışır; ödül maliyetin eksi işaretlisidir:")
KUTU(["maliyet = 1 · (bekleme ÷ 1000) + 1 · (|basınç| ÷ 100) + 1 · açlık + 0,5 · (faz değiştiyse 1)",
      "ödül = max(−10, −0,1 · maliyet)"], renk="F3F6FA", kenar="BFBFBF")
M(["**Bekleme:** kavşağın dedektörlerindeki araçların toplam bekleme süresi (s).",
   "**Basınç:** kavşağa giren şeritlerdeki araç − çıkış şeritlerindeki araç. “Aracı dolu bir yola gönderme” cezası (PressLight).",
   "**Açlık:** bekleyen aracı olan bir bağlantı 60 s’den uzun kırmızıdaysa (en uzun kırmızı − 60) ÷ 30. Yan yolların unutulmasını önler.",
   "**Faz değiştirme cezası (0,5):** gereksiz sık geçişi, dolayısıyla sarıda kaybedilen zamanı azaltır."])

H("4.7. Kalkan (güvenlik kuralı)", 2)
P("Bir bağlantı **90 s’dir kırmızı ve orada bekleyen araç varsa**, ajan ne önerirse önersin o bağlantıya yeşil veren faz "
  "uygulanır. Kalkan **eğitim sırasında da açıktır** ve belleğe ajanın önerdiği değil, **gerçekten uygulanan** eylem "
  "yazılır. Böylece ajan kuralın olduğu dünyada öğrenir ve zamanla kuralı tetiklemeyen davranışı kendisi öğrenir "
  "(müdahale ilk bölümde 984 → son bölümde 59). Kuralların öncelik sırası: sarı kesilmez → asgari yeşil → 10 s karar anı → kalkan. "
  "Bu yüzden 90 s bir tetik eşiğidir; en uzun kırmızı 2 eylemli kavşakta 105 s, 3 eylemli kavşakta 125 s olabilir.")

H("4.8. Eğitim süreci", 2)
S(G1 / "sekil_dongu.png", "Bir karar döngüsü: SUMO → durum → ajan → kalkan → trafik ışığı → ödül", 15)
T([["Hiperparametre", "Değer"],
   ["Bölüm sayısı × uzunluk", "30 bölüm × 19.000 s (talep 12.000 s + boşalma dönemi)"],
   ["Ajanlar", "10 ajan aynı simülasyonda birlikte; her birinin kendi ağı, belleği ve optimizer’ı"],
   ["Optimizer / öğrenme oranı", "Adam, 0,0005"],
   ["İndirim faktörü γ", "0,95"],
   ["Mini-yığın / bellek", "64 / 50.000 geçiş (ajan başına); öğrenme 1000 geçişten sonra başlar"],
   ["Hedef ağ güncellemesi", "Her 1000 öğrenme adımında sert kopya"],
   ["Keşif ε", "1,0 → 0,05; bölüm başına ×0,85"],
   ["Kayıp / gradyan kırpma", "Huber (smooth L1) / norm 10"],
   ["Bölüm tohumu", "Eğitim tohumu × 1000 + bölüm (ör. 1001–1030); test tohumlarıyla (101–110) çakışmaz"],
   ["Süre", "Bir bölüm ~16–24 dk; bir eğitim ~8–12 saat; 10 eğitim toplam ~102 saat"]],
  [4.6, 12.0], "KK-DQN eğitim ayarları", ilk_kalin=True)
S(G1 / "sekil_ogrenme.png", "Ana eğitimin öğrenme eğrileri: seyahat süresi düşüyor, ödül artıyor, kalkan müdahalesi azalıyor")
T([["Eğitim", "Talep", "Amaç"],
   ["ana (t1), ana_t2, ana_t3", "Eski eğitim talebi", "Ana model ve bağımsız tekrarları (tohum 1, 2, 3)"],
   ["duz_t1, duz_t2, duz_t3", "Düzeltilmiş talep (orta profil)", "Doğru talepte yeniden eğitim (tohum 11, 12, 13)"],
   ["abl_durum_sade, abl_odul_bekleme, abl_komsusuz, abl_kalkansiz", "Eski eğitim talebi",
    "Ablasyon: her birinde tek bileşen çıkarıldı"]],
  [5.6, 4.0, 7.0], "Yapılan 10 eğitim")

H("4.9. Eski DQL ile KK-DQN farkı tek tabloda", 2)
T([["", "Eski DQL", "Kalkanlı Koridor DQN"],
   ["Algoritma", "Standart DQN", "Double DQN"],
   ["Ağ", "2 × 128, ReLU", "2 × 128, ReLU (aynı)"],
   ["Durum", "Kuyruk + faz", "Duran/hareketli, kırmızı yaşı, faz, faz süresi, komşu kuyruğu"],
   ["Ödül", "Bekleme + faz değiştirme", "Bekleme + basınç + açlık + faz değiştirme"],
   ["Güvenlik", "Yok (sarı atlanabiliyordu)", "Doğru 5 s sarı + eğitimde açık kalkan (90 s)"],
   ["Eğitim", "Her kavşak ayrı, 10 bölüm × 12.000 s", "10 ajan birlikte, 30 bölüm × 19.000 s"],
   ["Hedef ağ / ε", "Her 5 bölümde / karar başına azalma", "Her 1000 adımda / bölüm başına azalma"]],
  [3.0, 5.6, 8.0], "DQL ve KK-DQN karşılaştırması", ilk_kalin=True)

# ------------------------------------------------------------------ 4
H("5. Karşılaştırılan yöntemler", yeni_sayfa=True)
T([["Yöntem", "Nasıl çalışır?"],
   ["Sabit süreli", "Mevcut program; her faz sabit sürede döner"],
   ["Yeşil dalga", "Ortak 120 s çevrim, ofsetler 80 km/sa’e göre (Batıpark → Engiz); ofset hatası düzeltilmiş hali"],
   ["Yalnız kural", "Model yok; mevcut fazda kalır, yalnız kalkan (90 s azami kırmızı) geçiş yaptırır"],
   ["Max-Pressure", "Öğrenmesiz uyarlamalı; her kararda “giren − çıkan” araç farkı en büyük fazı seçer (kalkanlı/kalkansız)"],
   ["Eski DQL", "Bölüm 3.2’deki model, eğitildiği haliyle (3 s sarı, kalkansız)"],
   ["DQL + güvenlik katmanı", "Eski DQL + ölçümde doğru sarı ve azami kırmızı"],
   ["KK-DQN", "Asıl yöntem (ana model ve tekrarları)"],
   ["KK-DQN, düzeltilmiş talep", "Aynı yöntem, düzeltilmiş talepte yeniden eğitilmiş 3 model"]],
  [4.4, 12.2], "Final testte karşılaştırılan yöntemler", ilk_kalin=True)
P("Adil karşılaştırma için eski DQL dışındaki tüm uyarlamalı yöntemler aynı kurallarla çalışır: karar 10 s, asgari yeşil "
  "20 s, 5 s sarı ve (kalkanlılarda) 90 s azami kırmızı. Bu eşitlik otomatik testle doğrulanır.")

# ------------------------------------------------------------------ 5
H("6. Sonuçlar", yeni_sayfa=True)
H("6.1. Ön ölçüm (yöntem geliştirme aşaması)", 2)
S(G1 / "sekil_on_olcum.png", "Ön ölçüm: eski talep, tohum 1–5, 100 test aracı (giriş kuyruğu hariç koridor süresi)")
P("Bu ölçümde KK-DQN sabite göre %47 hızlı çıkmıştı. **Ancak** bu ölçüm yapay giriş kuyruğu olan eski talep ile ve "
  "yöntem seçiminde kullanılan tohumlarla yapıldı; bu yüzden ana sonuç olarak kullanılmıyor.")

H("6.2. Final test protokolü", 2)
T([["Koşul", "Değer"],
   ["Talep profilleri", "Düşük (ana yol ×0,5, yan yol ×0,8), orta (×0,7 / ×1,0), yüksek (×1,0 / ×1,3; bilerek aşırı doygun)"],
   ["Test tohumları", "101–110 (10 tohum); ek eğitimler ve ablasyon 101–107 (7 tohum). Eğitimde hiç kullanılmadı"],
   ["Test araçları", "100 araç, ayrı kalkış planı (RNG 2026), koridoru baştan sona geçer"],
   ["Ölçülenler", "Giriş gecikmesi, ağda geçen süre (ana ölçüt), toplam süre; ağ geneli gecikme ve p95, ana/yan yol, "
    "yan yol beklemesi, kuyruk, ışınlanma, sarısız geçiş, acil duruş, kalkan müdahale oranı"],
   ["İstatistik", "Tohum bazında eşleştirilmiş fark, %95 güven aralığı, t-testi, Holm düzeltmesi, Wilcoxon"]],
  [3.4, 13.2], "Final test protokolü", ilk_kalin=True)

H("6.3. Koridor geçiş süresi", 2)
satirlar = [["Yöntem", "Düşük (dk)", "Orta (dk)", "Yüksek (dk)"]]
for ad, y in [("Sabit süreli", "sabit"), ("Yeşil dalga", "yesil_dalga"), ("Yalnız kural", "kural"),
              ("Max-Pressure", "max_pressure"), ("Max-Pressure + kalkan", "max_pressure_kalkan"),
              ("Eski DQL (güvensiz, bkz. 6.6)", "dql"), ("DQL + güvenlik katmanı", "dql_kalkan"),
              ("**KK-DQN (ana model)**", "dqlk_ana"), ("**KK-DQN, düzeltilmiş talep (3 ort.)**", "duz")]:
    satirlar.append([ad] + [tr(d(p, y) / 60, 1) for p in ("dusuk", "orta", "yuksek")])
T(satirlar, [7.0, 3.2, 3.2, 3.2], "Koridor geçiş süresi, final test (tüm 10 test tohumu; düzeltilmiş talep 7 tohum). Tablo 1 ve Şekil 8 ortak 7 tohumu kullandığı için sayılar biraz farklıdır", vurgu=(8, 9))
S(G2 / "sekil_yesil_dalga.png", "Sabit, yeşil dalga ve KK-DQN (aynı 7 test tohumu; hata çubuğu = tohumlar arası standart sapma)")
P("**Yorum:** Düşük trafikte KK-DQN açık ara en hızlısı (sabite göre %22, yeşil dalgaya göre %35). Orta trafikte en iyi "
  "sonuç düzeltilmiş talepte eğitilen modellerde (sabite göre %32 daha hızlı, ortalama 837 s kazanç). Yüksek trafikte "
  "ana model ve düzeltilmiş talep modelleri sabitten ve yeşil dalgadan hızlı, ancak eğitimden eğitime değişkenlik var.")
S(G1 / "sekil_fark_ga.png", "Sabit programa göre fark ve %95 güven aralığı (sıfırın solu = daha hızlı)")

H("6.4. Ağ geneli ve yan yollar", 2)
satirlar = [["Yöntem", "Tüm araç gecikmesi D / O / Y (s)", "Yan yol beklemesi D / O / Y (s)"]]
for ad, y in [("Sabit süreli", "sabit"), ("Yeşil dalga", "yesil_dalga"), ("KK-DQN (ana)", "dqlk_ana"),
              ("KK-DQN, düzeltilmiş (3 ort.)", "duz")]:
    satirlar.append([ad, " / ".join(tr(d(p, y, "mean_time_loss_all_ort")) for p in ("dusuk", "orta", "yuksek")),
                     " / ".join(tr(d(p, y, "mean_waiting_side_ort")) for p in ("dusuk", "orta", "yuksek"))])
T(satirlar, [5.0, 5.8, 5.8], "Ağdaki tüm araçlar ve yan yollar (D: düşük, O: orta, Y: yüksek)")
S(G1 / "sekil_yan_yol_mudahale.png", "(a) Yan yol ortalama beklemesi, (b) kalkanın kararlara müdahale oranı")
P("Koridoru hızlandırırken başka yolları cezalandırıyor muyuz? **Düşük trafikte hayır:** ağdaki tüm araçların ortalama "
  "gecikmesi 133 s’den 48 s’ye iniyor, yan yollar da daha az bekliyor. **Düzeltilmiş talepte eğitilen modeller** orta "
  "trafikte de yan yolları sabitten az bekletiyor (210 s → 108 s). Eski talepte eğitilen ana model ise orta ve yüksek "
  "trafikte yan yolları sabitten uzun bekletiyor; bu, doğru talepte eğitimin neden önemli olduğunu gösteriyor.")
P("Kalkan, KK-DQN’in kararlarının yalnız **%1,2–4,8**’ine müdahale ediyor (DQL + güvenlik katmanında %5–8, yalnız "
  "kuralda %14–15). Yani hızlı sonucu kural değil, ajanın öğrendiği davranış sağlıyor.")

H("6.5. Ablasyon: hangi parça ne kattı?", 2)
S(G2 / "sekil_ablasyon.png", "Ablasyon, orta trafik, final test: her satırda tek bileşen çıkarılıp model yeniden eğitildi")
T([["Çıkarılan bileşen", "Fark (s)", "%95 GA (s)", "Holm p"],
   ["Komşu bilgisi", "+370", "−421 … +1161", "1,000"],
   ["Kalkanlı eğitim", "+917", "+395 … +1440", "0,077"],
   ["Duran/hareketli ayrımı + kırmızı yaşı", "+1535", "+483 … +2586", "0,165"],
   ["Basınç + açlık cezası (yalnız bekleme ödülü)", "+2370", "+1302 … +3437", "**0,029**"]],
  [7.6, 2.4, 3.8, 2.4], "Ablasyon farkları (yöntem − tam KK-DQN; pozitif = daha yavaş)")
P("Her bileşen çıkarıldığında model ortalamada yavaşlıyor. Holm düzeltmesinden sonra da anlamlı kalan en net katkı "
  "**birleşik ödül** (basınç + açlık). 7 tohumla diğer farklar yön olarak tutarlı ama istatistiksel olarak kesin değil.")

H("6.6. Güvenlik", 2)
S(G2 / "sekil_guvenlik.png", "Orta trafik, final test, koşu başına (10 tohum ortalaması)")
P("Eski DQL final testte bazı yoğunluklarda hızlı görünüyor (düşükte 14,7 dk) **ama** koşu başına binlerce sarısız "
  "yeşil→kırmızı geçiş, onlarca acil duruş ve yüzlerce ışınlanma üretiyor; gerçek hayatta kabul edilemez. Bu yüzden "
  "kazanan sayılmıyor. KK-DQN’de sarısız geçiş ve acil duruş **sıfır**.")
T([["Test", "Sonuç"],
   ["Otomatik testler", "36/36 geçiyor (birim testleri, gerçek ağ senaryosu, hata durumları)"],
   ["İnatçı ajan stres testi", "Yüksek talep, 1800 s: kalkan 524 kez tetiklendi; çatışma, sarısız geçiş, temas 0"],
   ["Tetikten yeşile süre", "En uzun 35 s (3 eylemli kavşak; sınır 35 s)"],
   ["Tek minGap olayı", "Yeşilyurt AVM göbeği içinde acil şerit değişimi, 1,7 m boşluk, temas yok"]],
  [4.6, 12.0], "Güvenlik testleri", ilk_kalin=True)

# ------------------------------------------------------------------ 6
H("7. Sonuçların özeti", yeni_sayfa=True)
KUTU(["**1.** Düşük trafikte koridor sabite göre **%22**, yeşil dalgaya göre **%35** daha hızlı; ağdaki tüm araçların "
      "gecikmesi 133 s → 48 s.",
      "**2.** Düzeltilmiş talepte eğitilen modeller orta trafikte sabite göre **%32**, yeşil dalgaya göre **%34** daha hızlı; "
      "ağ geneli gecikme 96 s azaldı.",
      "**3.** Sarısız geçiş ve acil duruş **0**; kalkan kararların yalnız %1,2–4,8’ine müdahale ediyor.",
      "**4.** Yalnız kural orta ve yüksek trafikte en kötü sonucu verdi: başarı kuraldan değil öğrenmeden geliyor.",
      "**5.** Orta ve yüksek trafikte sonuç eğitime bağlı; bu yüzden 3 bağımsız eğitim raporlandı.",
      "**6.** Tüm sonuçlar sentetik talep altında SUMO simülasyonudur."])

# ------------------------------------------------------------------ 7
H("8. Yazılım, izleme paneli ve sergi görünümü")
T([["Adım", "Komut (proje kökünden)"],
   ["Talep profilleri", "python arac_talepleri\\talep_profilleri.py"],
   ["KK-DQN eğitimi", "python DQL_koridor\\train_koridor.py --run ana --episodes 30"],
   ["Testler", "python -m pytest testler -q"],
   ["Final ölçümler", "python koridor_olcumleri\\final_test.py --plan ana --jobs 5"],
   ["İstatistik", "python analiz\\istatistik.py"],
   ["İzleme paneli", "python panel\\izleme_paneli.py"],
   ["Sergi görünümü", "python gorsel\\sergi_goster.py"]],
  [3.6, 13.0], "Önemli komutlar", ilk_kalin=True)
P("**İzleme paneli:** talep profili ve kontrol yöntemi seçilip simülasyon canlı başlatılır; her kavşakta mevcut faz, "
  "kuyruklar, ajanın önerdiği ve kalkanın uyguladığı eylem, ana ve yan yol gecikmeleri canlı grafikle izlenir.")
P("**Sergi görünümü:** sumo-gui’de 10 kavşağın tabelası, OMÜ yön tabelası ve koridordaki bilinen yerler (Yeşilyurt "
  "AVM, CityMall, Atakum Kentpark, hastane, okul, cami, otel, Turgut Özal Öğrenci Yurdu) OpenStreetMap bina şekilleri ve "
  "simgelerle eklendi. Ağ ~1 km kayık olduğu için her yer gerçek yola göre konumu korunarak taşındı.")
S(G1 / "yesilyurt_avm_kavsak.png", "Sergi görünümü: Yeşilyurt AVM göbeği", 14)
S(G1 / "turgut_ozal_kavsak.png", "Sergi görünümü: Turgut Özal kavşağı", 14)

# ------------------------------------------------------------------ 8
H("9. Hocaya anlatırken: olası sorular ve kısa cevaplar", yeni_sayfa=True)
for soru, cevap in [
    ("Hangi algoritmayı kullandın?",
     "Double DQN. Her kavşakta ayrı bir ajan; ağ giriş → 128 → 128 → 3, ReLU. 10 ajan aynı simülasyonda birlikte "
     "eğitildi. Üstüne güvenlik kalkanı (90 s azami kırmızı) eğitimde de açık."),
    ("Neden Double DQN, neden PPO/A2C değil?",
     "Eylem uzayı küçük ve ayrık (3 faz); DQN ailesi bu problemde literatürde standart. Double DQN, DQN’in Q değerini "
     "fazla tahmin etme sorununu azaltıyor. Deneyim belleği sayesinde örnek verimliliği yüksek."),
    ("Ağ neden bu kadar küçük?",
     "Girişler 15–23 tane, önceden normalize edilmiş anlamlı özellikler. Büyük ağ gerekmiyor; küçük ağ daha hızlı ve "
     "kararlı öğreniyor. Ayrıca mimariyi eski DQL ile aynı bıraktık ki iyileşmenin kaynağı net görülsün."),
    ("Yeşil dalgadan iyi misiniz?",
     "Evet, final testte üç yoğunlukta da; düşük trafikte %35. Yeşil dalga sabit hız (80 km/sa) ve tek yön varsayıyor; "
     "gerçek hız çok daha düşük olduğu için koordinasyon tutmuyor. Bizim ajan anlık kuyruğa göre karar veriyor."),
    ("Eski DQL bazı yerlerde daha hızlı değil mi?",
     "Evet ama sarı ışığı atlayarak: koşu başına binlerce sarısız geçiş, acil duruşlar ve ışınlanmalar var. Gerçekte "
     "uygulanamaz. Aynı güvenlik kurallarıyla (DQL + güvenlik katmanı) ise KK-DQN’den yavaş ve çok daha değişken."),
    ("İyi sonucu kural mı sağlıyor?",
     "Hayır. Yalnız kural orta ve yüksek trafikte en kötü sonucu veriyor (orta: 67 dk); KK-DQN’de kalkan kararların yalnız %1,2–4,8’ine müdahale ediyor."),
    ("Sonuçlar ne kadar güvenilir?",
     "Test senaryoları eğitimde hiç kullanılmadı (101–110), 10 tohum, tohum bazında eşleştirilmiş istatistik, Holm "
     "düzeltmesi. Sınır: talep sentetik, sonuçlar simülasyon; orta/yüksek trafikte eğitime bağlı değişkenlik var."),
    ("%47 nereye gitti?",
     "O sayı ön ölçümdendi; yapay giriş kuyruğu olan eski talep ve yöntem seçiminde kullanılan tohumlarla ölçülmüştü. "
     "Hatayı biz bulduk, düzelttik ve final testi yeniden yaptık; ana sonuçlar final testtir."),
    ("Gerçekte uygulanabilir mi?",
     "Bu çalışma simülasyon. Karar süresi milisaniyeler düzeyinde, donanım açısından sorun yok; ama sahaya geçmeden önce "
     "gerçek sayım verisiyle kalibrasyon ve yetkili kurumlarla kontrollü test gerekir.")]:
    P(f"**S: {soru}**", sonra=1)
    P(cevap, sonra=8)

H("10. Sözlük")
T([["Terim", "Anlamı"],
   ["Ajan", "Bir kavşağın ışığını yöneten yapay zekâ"],
   ["Durum / eylem / ödül", "Ajanın gördüğü / seçtiği faz / seçimin iyiliğini gösteren sayı"],
   ["Q değeri", "Bir durumda bir eylemi seçmenin beklenen uzun vadeli ödülü"],
   ["Bölüm (episode)", "Baştan sona bir eğitim simülasyonu (19.000 s)"],
   ["Tohum (seed)", "Rastgele trafiğin başlangıç sayısı; farklı tohum = farklı senaryo"],
   ["ε (epsilon)", "Ajanın rastgele deneme yapma olasılığı"],
   ["Kalkan", "Ajanın kararını gerektiğinde değiştiren güvenlik kuralı"],
   ["Ablasyon", "Bir bileşeni çıkarıp etkisini ölçme"],
   ["Işınlanma", "SUMO’nun 300 s’den uzun takılan aracı ileri taşıması (kilitlenme belirtisi)"],
   ["%95 GA / Holm p", "Farkın güven aralığı / çoklu karşılaştırma için düzeltilmiş p değeri"]],
  [4.2, 12.4], "Kısa sözlük", ilk_kalin=True)

# sayfa numarası
alt = doc.sections[0].footer.paragraphs[0]
alt.alignment = WD_ALIGN_PARAGRAPH.CENTER
alan(alt, "PAGE")
doc.sections[0].different_first_page_header_footer = True

doc.core_properties.title = "Çalışma Özeti – Samsun Koridoru Trafik Işığı Kontrolü"
doc.core_properties.author = "Yılmaz Berat Ürün"
doc.save(DOCX)
print("yazildi:", DOCX)

word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    w = word.Documents.Open(str(DOCX))
    for _ in range(2):
        w.Fields.Update()
        for i in range(1, w.TablesOfContents.Count + 1):
            w.TablesOfContents(i).Update()
    w.Save()
    w.ExportAsFixedFormat(str(PDF), 17)
    print("sayfa:", w.ComputeStatistics(2))
    w.Close(False)
finally:
    word.Quit()
print("yazildi:", PDF)
