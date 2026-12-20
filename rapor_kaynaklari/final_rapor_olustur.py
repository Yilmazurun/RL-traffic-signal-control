"""Final bitirme raporu (Word) -> rapor_kaynaklari/final_rapor.docx

SAMU Muhendislik Fakultesi Bitirme Projesi Yazim Kilavuzu'na (final_sablon.docx) gore:
A4, kenar bosluklari sol 3 / diger 2,5 cm, Times New Roman 12, iki yana yasli, ilk satir 1 cm,
1,5 satir araligi, paragraf once/sonra 6 nk; tablo/sekil 10 punto, tablo basligi ustte, sekil
basligi altta; on sayfalar Roma, Giris'ten itibaren Arap rakami (Giris'in ilk sayfasinda gizli).

Icerik: genel_rapor_icerik.md (sayilar aynen), sekiller: final_gorseller_olustur.py.
Icindekiler ve listeler alan (field) olarak eklenir; Word'de acilinca F9 ile ya da
final_rapor_pdf.py ile guncellenir.

  python rapor_kaynaklari/final_gorseller_olustur.py
  python rapor_kaynaklari/final_rapor_olustur.py
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BURASI = Path(__file__).resolve().parent
GORSEL = BURASI / "final_gorseller"
CIKTI = BURASI / "final_rapor.docx"

BASLIK = "Samsun Batıpark–Engiz Koridorunda Pekiştirmeli Öğrenme ile Trafik Işığı Kontrolü"
BASLIK_EN = "Reinforcement Learning Based Traffic Signal Control on the Batıpark–Engiz Corridor in Samsun"
OGRENCI = "Yılmaz Berat ÜRÜN"
BOLUM = "Yazılım Mühendisliği"
BOLUM_EN = "Software Engineering"
DANISMAN = "Dr. Öğr. Üyesi Alper Talha KARADENİZ"
DANISMAN_EN = "Asst. Prof. Dr. Alper Talha KARADENİZ"
FAKULTE = "Mühendislik ve Doğa Bilimleri Fakültesi"
FAKULTE_EN = "Faculty of Engineering and Natural Sciences"
NOKTA = "......................................................"
TARIH = "Aralık 2026"
FONT = "Times New Roman"

doc = Document()


def tr_buyuk(metin):
    """Turkce buyuk harf (i -> İ, ı -> I)."""
    return metin.replace("i", "İ").replace("ı", "I").upper()


# ----------------------------------------------------------------------------- stil
def stil_ayarla():
    st = doc.styles["Normal"]
    st.font.name = FONT
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    pf = st.paragraph_format
    pf.space_before = Pt(6)
    pf.space_after = Pt(6)
    pf.line_spacing = 1.5
    for ad, girinti, onc in (("Heading 1", 0, True), ("Heading 2", 0.5, False), ("Heading 3", 1.0, False)):
        h = doc.styles[ad]
        h.font.name = FONT
        h.font.size = Pt(12)
        h.font.bold = True
        h.font.italic = False
        h.font.color.rgb = RGBColor(0, 0, 0)
        rpr = h.element.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts"); rpr.append(rf)
        for k in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rf.set(qn(k), FONT)
        for k in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if rf.get(qn(k)) is not None:
                del rf.attrib[qn(k)]
        p = h.paragraph_format
        p.left_indent = Cm(girinti)
        p.first_line_indent = Cm(0)
        p.space_before = Pt(6)
        p.space_after = Pt(6)
        p.line_spacing = 1.5
        p.keep_with_next = True
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    cap = doc.styles["Caption"]
    cap.font.name = FONT
    cap.font.size = Pt(10)
    cap.font.bold = False
    cap.font.italic = False
    cap.font.color.rgb = RGBColor(0, 0, 0)
    cp = cap.paragraph_format
    cp.line_spacing = 1.0
    cp.first_line_indent = Cm(0)
    from docx.enum.style import WD_STYLE_TYPE
    for ad in ("Tablo Basligi", "Sekil Basligi"):
        y = doc.styles.add_style(ad, WD_STYLE_TYPE.PARAGRAPH)
        y.base_style = cap
        y.font.name = FONT; y.font.size = Pt(10); y.font.color.rgb = RGBColor(0, 0, 0)
    for ad in ("List Bullet", "List Number"):
        s = doc.styles[ad]
        s.font.name = FONT
        s.font.size = Pt(12)
        s.paragraph_format.line_spacing = 1.5
        s.paragraph_format.space_before = Pt(3)
        s.paragraph_format.space_after = Pt(3)


def kenar(section, sol=3.0):
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.left_margin = Cm(sol)
    section.right_margin = section.top_margin = section.bottom_margin = Cm(2.5)
    section.footer_distance = Cm(1.25)


def sayfa_no_bicimi(section, fmt, baslangic=None):
    sp = section._sectPr
    eski = sp.find(qn("w:pgNumType"))
    if eski is not None:
        sp.remove(eski)
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:fmt"), fmt)
    if baslangic is not None:
        pg.set(qn("w:start"), str(baslangic))
    sp.append(pg)


def alan(paragraf, kod, yer_tutucu=""):
    """Word alani (PAGE, TOC, SEQ ...)."""
    r = paragraf.add_run()
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin"); r._r.append(f1)
    r2 = paragraf.add_run()
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {kod} "; r2._r.append(it)
    r3 = paragraf.add_run()
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate"); r3._r.append(f2)
    r4 = paragraf.add_run(yer_tutucu)
    r5 = paragraf.add_run()
    f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end"); r5._r.append(f3)
    return [r, r2, r3, r4, r5]


def altbilgi_sayfa(section):
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in alan(p, "PAGE", "1"):
        r.font.name = FONT; r.font.size = Pt(11)


def altbilgi_bos(footer):
    footer.is_linked_to_previous = False
    for p in footer.paragraphs:
        for r in p.runs:
            r.text = ""


# ----------------------------------------------------------------------------- metin
SATIR_ICI = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*)")


def yaz(p, metin, boyut=None, kalin=False):
    for parca in SATIR_ICI.split(metin):
        if not parca:
            continue
        if parca.startswith("**"):
            r = p.add_run(parca[2:-2]); r.bold = True
        elif parca.startswith("*"):
            r = p.add_run(parca[1:-1]); r.italic = True
        else:
            r = p.add_run(parca)
        if kalin:
            r.bold = True
        if boyut:
            r.font.size = Pt(boyut)
    return p


def P(metin, girinti=True, hiza=WD_ALIGN_PARAGRAPH.JUSTIFY, tek=False):
    p = doc.add_paragraph()
    p.alignment = hiza
    p.paragraph_format.first_line_indent = Cm(1) if girinti else Cm(0)
    if tek:
        p.paragraph_format.line_spacing = 1.0
    return yaz(p, metin)


def M(maddeler, numarali=False):
    for i, m in enumerate(maddeler, 1):
        if numarali:
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Cm(1.0); pf.first_line_indent = Cm(-0.6)
            pf.space_before = Pt(3); pf.space_after = Pt(3)
            p.add_run(f"{i}.\t")
            pf.tab_stops.add_tab_stop(Cm(1.0))
        else:
            p = doc.add_paragraph(style="List Bullet")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        yaz(p, m)


def H(metin, seviye=1, yeni_sayfa=None):
    h = doc.add_heading(level=seviye)
    yaz(h, metin)
    if yeni_sayfa if yeni_sayfa is not None else seviye == 1:
        h.paragraph_format.page_break_before = True
    return h


def ortali_baslik(metin, yeni_sayfa=True, boyut=12):
    """Icindekilere girmeyen ortali, kalin sayfa basligi."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.page_break_before = yeni_sayfa
    r = p.add_run(metin); r.bold = True; r.font.size = Pt(boyut)
    return p


def icindekiler_basligi(metin):
    """Ortali, kalin ve icindekilerde gorunen (Heading 1, ortali) baslik."""
    h = H(metin, 1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return h


SAYAC = {"Tablo": 0, "Sekil": 0}
STIL = {"Tablo": "Tablo Basligi", "Sekil": "Sekil Basligi"}


def baslik_yazisi(tur, metin, ust=True):
    """Tablo/Sekil basligi: 'Tablo N.' kalin, baslik normal, 10 punto. Numara sabit yazilir;
    listeler TOC \\t ile bu stillerden uretilir."""
    SAYAC[tur] += 1
    p = doc.add_paragraph(style=STIL[tur])
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(0) if ust else Pt(6)
    pf.space_after = Pt(6)
    pf.keep_with_next = ust
    etiket = {"Tablo": "Tablo", "Sekil": "Şekil"}[tur]
    r = p.add_run(f"{etiket} {SAYAC[tur]}. "); r.bold = True; r.font.size = Pt(10)
    yaz(p, metin, boyut=10)
    return p


def golgele(hucre, renk):
    tcPr = hucre._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), renk)
    tcPr.append(shd)


def T(baslik, satirlar, genislik=None, not_=None):
    """Ilk satir baslik satiri. genislik: cm cinsinden sutun genislikleri."""
    bosluk = doc.add_paragraph()
    bosluk.paragraph_format.space_before = Pt(0); bosluk.paragraph_format.space_after = Pt(0)
    bosluk.paragraph_format.keep_with_next = True
    if baslik:
        baslik_yazisi("Tablo", baslik, ust=True)
    n = len(satirlar[0])
    t = doc.add_table(rows=len(satirlar), cols=n)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    if genislik is None:
        genislik = [15.5 / n] * n
    for i, satir in enumerate(satirlar):
        for j, deger in enumerate(satir):
            h = t.cell(i, j)
            h.width = Cm(genislik[j])
            p = h.paragraphs[0]
            pf = p.paragraph_format
            pf.space_before = Pt(1); pf.space_after = Pt(1); pf.line_spacing = 1.0
            pf.first_line_indent = Cm(0)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            yaz(p, str(deger), boyut=10, kalin=(i == 0))
            if i == 0:
                golgele(h, "E7EEF7")
    # baslik satiri her sayfada tekrar etsin, satirlar bolunmesin
    tr0 = t.rows[0]._tr.get_or_add_trPr()
    e = OxmlElement("w:tblHeader"); e.set(qn("w:val"), "true"); tr0.append(e)
    for r in t.rows:
        trp = r._tr.get_or_add_trPr()
        c = OxmlElement("w:cantSplit"); c.set(qn("w:val"), "true"); trp.append(c)
    if not_:
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(3)
        yaz(p, not_, boyut=10)
    else:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(0)
    return t


def S(dosya, baslik, genislik_cm=15.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.line_spacing = 1.0
    p.add_run().add_picture(str(dosya), width=Cm(genislik_cm))
    baslik_yazisi("Sekil", baslik, ust=False)


def S2(dosya1, dosya2, baslik):
    """Iki gorsel yan yana."""
    t = doc.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for h, d in zip(t.rows[0].cells, (dosya1, dosya2)):
        p = h.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.0
        p.add_run().add_picture(str(d), width=Cm(7.5))
    baslik_yazisi("Sekil", baslik, ust=False)


def E(metin, no):
    """Esitlik: ortali, tek satir, sagda numara."""
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.tab_stops.add_tab_stop(Cm(7.75), alignment=WD_TAB_ALIGNMENT.CENTER)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(15.5), alignment=WD_TAB_ALIGNMENT.RIGHT)
    r = p.add_run("\t" + metin + "\t" + f"({no})")
    r.italic = False
    return p


def sayfa_sonu():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def bos(n=1):
    for _ in range(n):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(0)


def yeni_bolum(fmt=None, baslangic=None):
    s = doc.add_section(WD_SECTION.NEW_PAGE)
    kenar(s)
    if fmt:
        sayfa_no_bicimi(s, fmt, baslangic)
    return s


# ============================================================================= ON SAYFALAR
stil_ayarla()
s1 = doc.sections[0]
kenar(s1, sol=2.5)  # dis kapak

# --- Dis kapak (EK-1): tum satirlar 12 punto kalin, ortali, sayfanin alt kisminda
def kapak_satiri(metin, once=0, sonra=0, kalin=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0); pf.line_spacing = 1.0
    pf.space_before = Pt(once); pf.space_after = Pt(sonra)
    r = p.add_run(metin); r.bold = kalin; r.font.size = Pt(12)
    return p


kapak_satiri(tr_buyuk(BASLIK), once=440, sonra=2)
kapak_satiri("Bitirme Projesi", sonra=8)
kapak_satiri(OGRENCI, sonra=8)
kapak_satiri("SAMSUN ÜNİVERSİTESİ", sonra=8)
kapak_satiri(tr_buyuk(FAKULTE), sonra=8)
kapak_satiri("Samsun " + TARIH.split()[-1])

# --- Ic kapak (EK-2), onay (EK-3), bildirim (EK-4): Roma, numara gizli
s2 = yeni_bolum("upperRoman", 1)
altbilgi_bos(s2.footer)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Cm(0); p.paragraph_format.space_before = Pt(0)
p.add_run().add_picture(str(GORSEL / "samu_logo.png"), width=Cm(2.6))
kapak_satiri("SAMSUN ÜNİVERSİTESİ", once=36, sonra=6)
kapak_satiri(tr_buyuk(FAKULTE))
kapak_satiri(tr_buyuk(BASLIK), once=60)
kapak_satiri(OGRENCI, once=60)
kapak_satiri("BİTİRME PROJESİ", once=60)
kapak_satiri(BOLUM + " Bölümü", once=20, sonra=6)
kapak_satiri("Danışman: " + DANISMAN)
kapak_satiri(TARIH, once=96)

ortali_baslik("BİTİRME PROJESİ ONAYI", yeni_sayfa=True)
bos(1)
P(f"{OGRENCI}’ün “{BASLIK}” başlıklı bitirme projesi .../.../20.. tarihinde aşağıdaki jüri "
  "tarafından değerlendirilerek “Samsun Üniversitesi Mühendislik Fakültesi Eğitim-Öğretim ve Sınav "
  f"Yönetmeliği’nin ilgili maddeleri uyarınca, {BOLUM} Bölümünde Bitirme Projesi olarak kabul edilmiştir.")
bos(4)
juri = doc.add_table(rows=4, cols=3)
juri.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, (uye, ad, imza) in enumerate((("Jüri Üyeleri", "Unvanı Adı Soyadı", "İmza"),
                                     ("Üye (Danışman)", ": " + DANISMAN, "......................."),
                                     ("Üye", ":" + NOKTA, "......................."),
                                     ("Üye", ":" + NOKTA, "......................."))):
    for j, (deger, gen) in enumerate(zip((uye, ad, imza), (3.9, 8.6, 3.5))):
        h = juri.cell(i, j); h.width = Cm(gen)
        q = h.paragraphs[0]; qf = q.paragraph_format
        qf.first_line_indent = Cm(0); qf.line_spacing = 1.0; qf.space_before = Pt(4); qf.space_after = Pt(4)
        q.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j == 2 else WD_ALIGN_PARAGRAPH.LEFT
        r = q.add_run(deger)
        if i == 0:
            r.bold = True; r.underline = True
bos(3)
for satir in (NOKTA, "(Unvanı, Adı ve SOYADI)", "Bölüm Başkanı"):
    q = P(satir, girinti=False, hiza=WD_ALIGN_PARAGRAPH.RIGHT, tek=True)
    q.paragraph_format.space_before = Pt(2); q.paragraph_format.space_after = Pt(2)

q = P("..../..../20....", girinti=False, hiza=WD_ALIGN_PARAGRAPH.RIGHT)
q.paragraph_format.page_break_before = True
bos(1)
ortali_baslik("ETİK İLKE VE KURALLARA UYGUNLUK BEYANNAMESİ", yeni_sayfa=False)
bos(1)
P("Bu bitirme projesinin bana ait, özgün bir çalışma olduğunu; çalışmamın hazırlık, veri toplama, analiz ve "
  "bilgilerin sunumu olmak üzere tüm aşamalarında bilimsel etik ilke ve kurallara uygun davrandığımı; bu "
  "çalışma kapsamında elde edilen tüm veri ve bilgiler için kaynak gösterdiğimi ve bu kaynaklara kaynakçada "
  "yer verdiğimi; bu çalışmanın Samsun Üniversitesi tarafından kullanılan “bilimsel intihal tespit "
  "programı”yla tarandığını ve hiçbir şekilde “intihal içermediğini” beyan ederim. Herhangi bir zamanda, "
  "çalışmamla ilgili yaptığım bu beyana aykırı bir durumun saptanması durumunda, ortaya çıkacak tüm ahlaki "
  "ve hukuki sonuçları kabul ettiğimi bildiririm.")
bos(2)
for satir in ("...........................", "(İmza)", OGRENCI):
    q = P(satir, girinti=False, hiza=WD_ALIGN_PARAGRAPH.CENTER, tek=True)
    q.paragraph_format.left_indent = Cm(8)

# --- Onsoz ve sonrasi (Roma, gorunur)
s3 = yeni_bolum("upperRoman")
altbilgi_sayfa(s3)
h = icindekiler_basligi("Önsöz"); h.paragraph_format.page_break_before = False
P("Bu çalışmada Samsun’daki Batıpark–Engiz koridorunda yer alan on sinyalize kavşağın trafik ışıklarının "
  "pekiştirmeli öğrenme ile kontrol edilmesi amaçlanmıştır. Koridor SUMO trafik simülatöründe modellenmiş; "
  "sabit süreli program, yeşil dalga, Max-Pressure ve Derin Q-Öğrenme gibi yöntemler aynı koşullarda "
  "karşılaştırılmış ve güvenlik kalkanlı, çok ajanlı bir Derin Q-Ağı yöntemi (Kalkanlı Koridor DQN) "
  "geliştirilmiştir. Ara rapor değerlendirmesinde yapılan öneriler doğrultusunda talep düzeltilmiş, "
  "üç trafik profilinde bağımsız test senaryolarıyla final değerlendirmesi yapılmış, ağ geneli etkiler ve "
  "güvenlik kuralları otomatik testlerle incelenmiştir.")
P(f"Çalışmanın her aşamasında bilgi, eleştiri ve önerileriyle yol gösteren danışmanım {DANISMAN}’e; "
  "SUMO simülatörünü ve OpenStreetMap harita verisini açık olarak sunan topluluklara teşekkür ederim.")
bos(1)
P(OGRENCI, girinti=False, hiza=WD_ALIGN_PARAGRAPH.RIGHT)
P(TARIH, girinti=False, hiza=WD_ALIGN_PARAGRAPH.LEFT)

ortali_baslik("İÇİNDEKİLER", yeni_sayfa=True)
p = doc.add_paragraph(); p.paragraph_format.line_spacing = 1.0
alan(p, 'TOC \\o "1-3" \\h \\z \\u', "İçindekiler tablosunu güncellemek için F9 tuşuna basın.")

# --- Ozet
ozet_metni = (
    "Bu çalışmada Samsun’daki Batıpark–Engiz koridoru (yaklaşık 10,3 km, 10 sinyalize kavşak) SUMO 1.26 "
    "simülatöründe modellenmiş ve her kavşağa bir pekiştirmeli öğrenme ajanı yerleştirilmiştir. Bekleme süresi "
    "ödüllü Derin Q-Öğrenme (DQL) ile yapılan ilk denemelerde kilitlenme, sarı ışıksız güvensiz faz geçişleri ve "
    "yan yol açlığı gözlenmiştir. Bu sorunları gidermek için Kalkanlı Koridor DQN geliştirilmiştir: duran ve "
    "hareketli araç ayrımı, kırmızı yaşı ve komşu kavşak kuyruğunu içeren durum; bekleme, basınç, açlık ve faz "
    "değiştirme terimlerinden oluşan birleşik ödül; eğitim sırasında da açık olan bir güvenlik kalkanı ve aynı "
    "simülasyonda birlikte eğitilen on Double DQN ajanı. Yöntemler, yapay giriş kuyruğu giderilmiş sentetik "
    "talepten üretilen düşük, orta ve yüksek trafik profillerinde, eğitimden ayrı on test tohumuyla ve ortak "
    "faz, sarı ve asgari yeşil kurallarıyla karşılaştırılmıştır. Düşük trafikte koridor süresi sabit süreli "
    "programa göre %22 kısalmış (1230 s’den 957 s’ye; Holm p = 0,001), ağdaki tüm araçların ortalama gecikmesi "
    "133 s’den 48 s’ye inmiştir. Düzeltilmiş talepte yeniden eğitilen modeller orta trafikte koridor süresini "
    "sabit programa göre ortalama 837 s (yaklaşık %32) kısaltmıştır. Kalkanlı Koridor DQN’de sarısız geçiş ve acil "
    "duruş görülmemiş, kalkan kararların %1,2–4,8’ine müdahale etmiştir. Orta ve yüksek trafikte sonuçların "
    "eğitime bağlı ve değişken olduğu görülmüştür. Tüm sonuçlar sentetik talep altında SUMO simülasyonuna "
    "dayanmaktadır; gerçek sahada denenmemiştir.")
abstract_metni = (
    "In this study, the Batıpark–Engiz corridor in Samsun (about 10.3 km, 10 signalized intersections) was "
    "modelled in the SUMO 1.26 simulator and a reinforcement learning agent was placed at each intersection. "
    "First experiments with waiting-time based Deep Q-Learning (DQL) showed deadlocks, unsafe phase changes "
    "without yellow and starvation of side roads. To solve these problems, the Shielded Corridor DQN was "
    "developed: a state that separates halting and moving vehicles and includes red time and neighbouring "
    "queues; a combined reward of waiting, pressure, starvation and phase-change terms; a safety shield that is "
    "also active during training; and ten Double DQN agents trained together in one simulation. The methods "
    "were compared under low, medium and high traffic profiles generated from a corrected synthetic demand "
    "without the artificial entry queue, using ten test seeds separate from training and common phase, yellow "
    "and minimum green rules. Under low traffic, corridor travel time fell by 22% compared with the fixed-time "
    "plan (from 1230 s to 957 s; Holm p = 0.001) and the mean delay of all vehicles fell from 133 s to 48 s. "
    "Models retrained on the corrected demand reduced corridor time under medium traffic by 837 s on average "
    "(about 32%). The Shielded Corridor DQN produced no yellowless switches or emergency stops, and the shield "
    "overrode 1.2–4.8% of decisions. Under medium and high traffic the results depended on the training run. "
    "All results are SUMO simulations with synthetic demand and were not tested in the field.")

for baslik, kafa, metin, anahtar in (
    ("Özet", ["ÖZET", tr_buyuk(BASLIK), OGRENCI, BOLUM + " Bölümü",
              f"Samsun Üniversitesi, {FAKULTE}, {TARIH}", f"Danışman: {DANISMAN}"], ozet_metni,
     "**Anahtar Sözcükler:** Pekiştirmeli Öğrenme, Trafik Sinyal Kontrolü, Derin Q-Ağı, Güvenlik Kalkanı, SUMO."),
    ("Abstract", ["ABSTRACT", BASLIK_EN.upper(), "Yılmaz Berat ÜRÜN", "Department of " + BOLUM_EN,
                  f"Samsun University, {FAKULTE_EN}, December 2026", f"Supervisor: {DANISMAN_EN}"],
     abstract_metni,
     "**Keywords:** Reinforcement Learning, Traffic Signal Control, Deep Q-Network, Safety Shield, SUMO.")):
    h = H(baslik, 1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, satir in enumerate(kafa[1:]):
        p = P(satir, girinti=False, hiza=WD_ALIGN_PARAGRAPH.CENTER, tek=True)
        if i == 0:
            for r in p.runs:
                r.bold = True
    p = P(metin, tek=True)
    P(anahtar, girinti=False, tek=True)

# --- Listeler
for baslik, seq in (("Tablolar Listesi", "Tablo"), ("Şekiller Listesi", "Sekil")):
    icindekiler_basligi(baslik)
    p = doc.add_paragraph(); p.paragraph_format.line_spacing = 1.0
    alan(p, f'TOC \\h \\z \\t "{STIL[seq]};1"', "Listeyi güncellemek için F9 tuşuna basın.")

icindekiler_basligi("Simgeler ve Kısaltmalar")
kisaltmalar = [
    ("ε", "Epsilon (keşif oranı)"), ("γ", "İndirim faktörü"),
    ("D / O / Y", "Düşük / orta / yüksek trafik profili"),
    ("DQL", "Derin Q-Öğrenme (bu çalışmada bekleme süresi ödüllü ilk yöntem)"),
    ("DQN", "Deep Q-Network (Derin Q-Ağı)"), ("E2", "SUMO alan (şerit) detektörü"),
    ("GA", "Güven aralığı"), ("ODbL", "Open Database License (Açık Veritabanı Lisansı)"),
    ("OSM", "OpenStreetMap"), ("p95", "95. yüzdelik değer"), ("RL", "Reinforcement Learning (Pekiştirmeli Öğrenme)"),
    ("s", "Saniye"), ("sd", "Standart sapma"), ("SUMO", "Simulation of Urban MObility"),
    ("t1, t2, t3", "Kalkanlı Koridor DQN’in eski talepte 1., 2., 3. eğitim tohumu"),
    ("t11, t12, t13", "Düzeltilmiş talepte (orta profil) yapılan eğitimler"),
    ("TraCI", "Traffic Control Interface (SUMO’yu Python’dan kontrol arayüzü)"),
    ("UTM", "Universal Transverse Mercator projeksiyonu"),
]
for k, a in kisaltmalar:
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(2); p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(3))
    p.add_run(k + "\t: " + a)

# ============================================================================= ANA METIN
s4 = yeni_bolum("decimal", 1)
s4.different_first_page_header_footer = True
altbilgi_sayfa(s4)
altbilgi_bos(s4.first_page_footer)

h = H("Giriş", 1, yeni_sayfa=False)
P("Kentsel koridorlarda sabit süreli sinyal programları trafik talebindeki değişime uyum sağlayamaz ve ardışık "
  "kavşaklar arasında koordinasyon güçtür. Pekiştirmeli öğrenme (RL), bir ajanın trafikle etkileşerek “hangi "
  "durumda hangi faza geçilmeli” sorusunun yanıtını kendi deneyiminden öğrenmesini sağlar. Son yıllarda derin "
  "Q-ağları, basınç tabanlı ödüller ve komşu kavşak bilgisi kullanan çok sayıda çalışma yayımlanmıştır "
  "(Mnih vd., 2015; Wei vd., 2019a; Wei vd., 2019b; Zhang vd., 2022). Ancak öğrenen bir kontrolcünün "
  "ortalama süreyi kısaltması tek başına yeterli değildir; sarı geçişlerin doğru yapılması, kilitlenme olmaması "
  "ve yan yolların aç bırakılmaması da gerekir.")
P("Bu çalışmanın amacı, Samsun’daki Batıpark–Engiz koridorunda (Atatürk Bulvarı) yer alan 10 sinyalize kavşak "
  "için koridordan geçiş süresini kısaltan, güvenli (sarı geçişli, kilitlenmesiz, yan yolları aç bırakmayan) "
  "ve kurallara değil öğrenmeye dayanan bir sinyal kontrolü geliştirmektir. Çalışmada aşağıdaki araştırma "
  "sorularına yanıt aranmıştır:")
M(["RL tabanlı kontrol, sabit süreli ve yeşil dalga programlarına göre koridor süresini ne kadar kısaltır?",
   "İlk denenen DQL yönteminde görülen sorunlar (kilitlenme, güvensiz geçiş, açlık) nasıl giderilir?",
   "Geliştirilen Kalkanlı Koridor DQN’in her bileşeni sonuca ne katmaktadır (ablasyon)?",
   "Sonuç farklı trafik yoğunluklarında ve ağın geneli için de geçerli midir?"], numarali=True)
P("Yöntem olarak koridor, OpenStreetMap verisinden türetilen bir ağ üzerinde SUMO simülatöründe modellenmiş "
  "(Lopez vd., 2018), kontrol yöntemleri Python ve TraCI ile uygulanmıştır. Anlatım bir gelişim sırası "
  "izlemektedir: önce DQL kullanılmış ve sorunları ölçülmüş, ardından DQL modellerine kural tabanlı bir güvenlik "
  "katmanı eklenmiş, son olarak Kalkanlı Koridor DQN geliştirilmiştir. İlk (ön) ölçümler eğitim talebiyle ve "
  "5 tohumla yapılmıştır. Bu ölçümlerde bulunan yapay giriş kuyruğu giderildikten sonra final değerlendirme, "
  "üç trafik profili, eğitimden ayrı 10 test tohumu, ağ geneli metrikler ve ortak güvenlik kurallarıyla "
  "yeniden yapılmıştır. Çalışmanın ana sonuçları bu final teste dayanmaktadır.")
P("Çalışmanın temel sınırlılıkları şunlardır: talep gerçek trafik sayımına dayanmayan **sentetik** bir "
  "taleptir; tüm sonuçlar **SUMO simülasyonudur** ve gerçek sahada denenmemiştir; güvenlik kalkanı bir kural "
  "katmanıdır ve gerçek bir trafik güvenliği garantisi değildir.")
P("Rapor şu şekilde düzenlenmiştir: Birinci bölümde kuramsal çerçeve ve ilgili çalışmalar, ikinci bölümde çalışma "
  "alanı ve simülasyon ortamı, üçüncü bölümde karşılaştırılan yöntemler, dördüncü bölümde DQL’in sorunları, "
  "beşinci bölümde geliştirilen Kalkanlı Koridor DQN, altıncı bölümde eğitim süreci, yedinci bölümde ön ölçüm, "
  "sekizinci bölümde final test sonuçları ve dokuzuncu bölümde tartışma ve sınırlamalar verilmiştir. Sonuç ve "
  "öneriler bölümünü kaynakça ve ekler izlemektedir.")

# --- 1
H("1. Kuramsal Çerçeve ve İlgili Çalışmalar")
H("1.1. Pekiştirmeli Öğrenme ve Derin Q-Ağı", 2)
P("Pekiştirmeli öğrenmede ajan her adımda ortamın durumunu gözler, bir eylem seçer ve bir ödül alır; amaç "
  "uzun vadeli toplam ödülü en çoklayan politikayı öğrenmektir. Q-öğrenmede her durum–eylem çifti için beklenen "
  "toplam ödül Q(s, a) ile ifade edilir. Derin Q-Ağı (DQN), Q(s, a) değerini bir sinir ağıyla tahmin eder; "
  "deneyim belleği (replay memory) ve belirli aralıklarla güncellenen bir hedef ağ kullanarak öğrenmeyi "
  "kararlı hâle getirir (Mnih vd., 2015).")
P("DQN’de hedef değer, sonraki durumdaki en büyük Q değeriyle hesaplandığı için Q değerleri sistematik olarak "
  "iyimser tahmin edilebilir. Double DQN, eylemi politika ağıyla seçip değerini hedef ağla ölçerek bu aşırı "
  "iyimserliği azaltır (van Hasselt vd., 2016). Bu çalışmada geliştirilen yöntemde Double DQN kullanılmıştır.")
H("1.2. Trafik Sinyal Kontrolünde Uyarlamalı ve Öğrenen Yöntemler", 2)
P("Max-Pressure, her karar anında giriş ve çıkış şeritlerindeki araç sayısı farkı (basınç) en yüksek olan fazı "
  "seçen, öğrenme gerektirmeyen uyarlamalı bir yöntemdir (Varaiya, 2013). PressLight, bu basınç kavramını "
  "pekiştirmeli öğrenmenin ödülüne taşıyarak bir arter üzerindeki kavşakların koordinasyonunu hedeflemiştir "
  "(Wei vd., 2019a). CoLight, komşu kavşakların bilgisini graf dikkat ağıyla birleştirerek ağ düzeyinde iş "
  "birliği öğrenmeyi önermiştir (Wei vd., 2019b). Zhang vd. (2022), durum temsilinde duran ve hareket eden "
  "araçların ayrılması gibi basit ama etkili ifadelerin RL tabanlı sinyal kontrolünün başarımını belirgin "
  "biçimde artırabildiğini göstermiştir (Advanced-XLight). Bu çalışmada basınç ödülü PressLight’tan, komşu "
  "kavşak bilgisi CoLight’ın sade bir hâlinden ve duran/hareketli araç ayrımı Advanced-XLight’tan "
  "esinlenmiştir.")
H("1.3. Kalkanlı Pekiştirmeli Öğrenme", 2)
P("Öğrenen bir ajanın keşif sırasında veya öğrenme sonrasında güvensiz eylemler seçmesi, güvenliğin önemli "
  "olduğu uygulamalarda temel bir sorundur. Kalkanlı öğrenmede ajanın önerdiği eylem bir kalkan tarafından "
  "denetlenir; güvenlik kuralını ihlal eden eylem güvenli bir eylemle değiştirilir ve ajan, uygulanan eylemle "
  "öğrenmeye devam eder (Alshiekh vd., 2018). Bu çalışmada kalkan, uzun süre kırmızıda bekleyen yaklaşımlara "
  "yeşil verilmesini sağlayan bir kural olarak hem eğitimde hem testte kullanılmıştır.")
H("1.4. SUMO Trafik Simülatörü", 2)
P("Eclipse SUMO, açık kaynaklı, mikroskobik ve çok kipli bir trafik simülatörüdür (Lopez vd., 2018). TraCI "
  "arayüzü ile simülasyon adım adım ilerletilebilir, detektör değerleri okunabilir ve trafik ışığı fazları "
  "değiştirilebilir. Bu çalışmada SUMO 1.26.0 kullanılmıştır. SUMO’nun araç ekleme (vehicle insertion) "
  "kuralları, final testte düzeltilen yapay giriş kuyruğunun nedenlerinden biridir (Bölüm 2.5).")

# --- 2
H("2. Çalışma Alanı ve Simülasyon Ortamı")
H("2.1. Koridor ve Kavşaklar", 2)
P("Çalışma alanı, Samsun’da Batıpark’tan Engiz’e uzanan yaklaşık **10,3 km** uzunluğundaki Atatürk Bulvarı "
  "koridorudur. Koridorda **10 sinyalize kavşak** vardır ve her birine ayrı bir yapay zekâ ajanı "
  "yerleştirilmiştir (Şekil 1, Tablo 1). Kavşaklar üç yollu ve göbek (dönel) tiptedir; hepsi 6 fazlı sinyal "
  "programına sahiptir (3 yeşil faz ve her birinin sarı geçiş fazı). Ajan her kavşakta 3 eylemden (3 yeşil "
  "faz) birini seçer.")
S(GORSEL / "sekil_koridor.png", "Batıpark–Engiz koridorundaki 10 sinyalize kavşak (soldan sağa, trafik akış yönü)")
T("Koridordaki kavşaklar ve tipleri", [["Sıra", "Kavşak", "Tip"],
    ["1", "Atakum Lisesi", "Göbek (dönel)"], ["2", "Yeşilyurt AVM", "Göbek (dönel)"],
    ["3", "Mimar Sinan", "Üç yollu"], ["4", "Türkiş", "Üç yollu"], ["5", "Ömürevleri", "Üç yollu"],
    ["6", "Atakent", "Üç yollu"], ["7", "Yenimahalle", "Göbek (dönel)"], ["8", "Pelitköy", "Göbek (dönel)"],
    ["9", "Körfez", "Üç yollu"], ["10", "Turgut Özal", "Göbek (dönel)"]], [2, 7, 5])
H("2.2. Ağ Geometrisi Kaynağı", 2)
P("SUMO ağı **OpenStreetMap** verisinden türetilmiş (© OpenStreetMap katkıcıları, ODbL) ve SUMO netedit 1.26 "
  "ile düzenlenmiştir (kavşak fazları, şeritler, detektörler). Ağ dosyasında UTM 37N projeksiyonu ve "
  "35,98–36,27° D / 41,34–41,54° K sınırları kayıtlıdır; yol tipleri OSM etiketleridir (ör. highway.trunk). "
  "Düzenleme sırasında koridor gerçek konumuna göre yaklaşık 1 km kaymış ve yer yer biçimi bozulmuştur. Kavşak "
  "sırası ve aralarındaki mesafe oranları gerçek Atatürk Bulvarı ile tutarlıdır (Ek D).")
H("2.3. Simülasyon Ortamı", 2)
M(["Simülatör: Eclipse **SUMO 1.26.0**, Python ile **TraCI** üzerinden kontrol",
   "Ajanlar: PyTorch ile yazılmış Derin Q-Ağları",
   "Arka plan trafiği: senaryo başına **yaklaşık 110.000 araç**",
   "Durum bilgisi: kavşak yaklaşımlarına yerleştirilmiş **E2 (alan) detektörleri**"])
H("2.4. Ölçüm Metrikleri", 2)
P("Ana metrik **koridorda (ağda) geçen süredir**: koridoru baştan sona geçen bir test aracının ağa girdiği andan "
  "koridorun sonuna vardığı ana kadar geçen süre. Bunun yanında senaryo başına şu güvenlik metrikleri "
  "ölçülmüştür:")
M(["**Acil duruş:** aracın kırmızıya dönen ışıkta fiziksel sınırın ötesinde fren yapması",
   "**Işınlanma:** SUMO’nun çok uzun süre (300 s) kilitli kalan aracı zorla ileri taşıması (sıkışma / açlık belirtisi)",
   "**Sarısız geçiş:** bir bağlantının sarı yanmadan yeşilden kırmızıya dönmesi",
   "**Kural müdahalesi:** güvenlik kalkanının ajanın kararını değiştirme sayısı; final testte toplam karar "
   "sayısına bölünerek **müdahale oranı** olarak verilmiştir"])
P("İstatistik birimi **senaryodur (tohum)**. Örneğin 5 tohum × 100 araç = 500 araç yolculuğu, bağımsız 500 "
  "senaryo değildir; p değerleri ve güven aralıkları tohum ortalamaları üzerinden hesaplanmıştır. Farklar "
  "eşleştirilmiş t-testi ve %95 güven aralığıyla verilmiş, çoklu karşılaştırmalarda Holm düzeltmesi "
  "uygulanmıştır. Anlamlı olmayan farklar “aynı” olarak değil, “fark gösterilemedi” olarak yorumlanmıştır.")
H("2.5. Ön Ölçüm Düzeni ve Giriş Kuyruğu Sorunu", 2)
P("İlk ölçümler eğitimde kullanılan taleple yapılmıştır (Tablo 2). Bu ölçümlerin sonuçları Bölüm 7’de “ön "
  "ölçüm” olarak verilmiştir.")
T("Ön ölçüm düzeni (eğitim talebi)", [["Koşul", "Değer"],
    ["Ağ", "Aynı ağ dosyası; yeşil dalgada yalnızca faz süreleri ve ofsetler farklı"],
    ["Arka plan trafiği", "Aynı talep dosyası"],
    ["Test araçları", "Koridoru baştan sona geçen **100 test aracı**, aynı kalkış planı"],
    ["Rastgelelik", "**5 farklı SUMO tohumu** (1–5); istatistik birimi tohumdur (n = 5), araç değil"],
    ["Tamamlanma", "Tüm koşularda 500/500 araç vardı"],
    ["Eğitim/ölçüm ayrımı", "Eğitim tohumları 1001, 1002, …; ölçüm tohumları (1–5) ile çakışmaz"]], [4, 11.5])
P("Bu ölçümde test araçlarının planlanan zamanda ağa giremediği ve girişte ortalama **yaklaşık 2200 s "
  "(36,6 dk)** beklediği görülmüştür; bu değer yöntemler arasında neredeyse aynıdır (2197–2209 s). İnceleme "
  "sonucunda üç neden bulunmuştur: (1) talep akışlarında departLane ve departSpeed tanımsız olduğu için SUMO "
  "araçları en sağ şeritten ve 0 hızla sokmaktadır; Batıpark girişinde zirvede 0,65 araç/s bu yolla "
  "sokulamamaktadır; (2) beş akışta end yerine number=\"12000\" yazılmış, bu akışlar 12.000 s’de "
  "bitmemektedir; (3) eğitim talebi bazı sinyalli girişlerde (özellikle Turgut Özal yaklaşımları) kapasiteyi "
  "aşmaktadır. Bu nedenle final değerlendirme düzeltilmiş talep profilleriyle ayrıca yapılmış ve giriş "
  "gecikmesi, ağda geçen süre ve toplam süre ayrı verilmiştir (Bölüm 8). Talep gerçek sayıma dayanmaz, "
  "sentetiktir.")

# --- 3
H("3. Karşılaştırılan Kontrol Yöntemleri")
P("Karşılaştırılan yöntemler Tablo 3’te özetlenmiştir. Öğrenmesiz yöntemler, kural katmanı eklenmiş yöntemler "
  "ve öğrenen yöntemler aynı ağ ve talep altında ölçülmüştür.")
T("Karşılaştırılan kontrol yöntemleri", [["Yöntem", "Kısa açıklama", "Öğrenme"],
    ["Sabit süreli (mevcut)", "Her kavşakta önceden belirlenmiş sabit faz süreleri", "Hayır"],
    ["Yeşil dalga", "Ardışık kavşakların yeşil başlangıçları ofsetlerle kaydırılır (ofset işareti hatası düzeltilmiş sürüm)", "Hayır"],
    ["Max-Pressure", "Her karar anında giren – çıkan araç basıncı en yüksek fazı seçer (Varaiya, 2013)", "Hayır"],
    ["Max-Pressure + kalkan", "Aynı yöntem, Kalkanlı Koridor DQN ile aynı kurallarla: 20 s asgari yeşil, 5 s sarı, 90 s azami kırmızı", "Hayır + kural"],
    ["Yalnız kural", "Ajan yok: mevcut faz korunur, yalnız kalkan (90 s azami kırmızı) devreye girer", "Hayır + kural"],
    ["DQL", "Her kavşakta ayrı DQN; durum = detektör kuyrukları + faz, ödül = bekleme süresi; her ajan tek başına eğitildi", "Evet"],
    ["DQL + güvenlik katmanı", "Aynı DQL modelleri, ölçümde üstlerine güvenlik kuralı (doğru sarı + azami kırmızı); yeniden eğitim yok", "Evet + kural"],
    ["**Kalkanlı Koridor DQN**", "Kalkanlı, çok metrikli, koridor farkındalıklı Double DQN (Bölüm 5)", "Evet"]], [4, 9, 2.5])
P("“Yalnız kural” yöntemi, başarının kuraldan mı yoksa öğrenmeden mi geldiğini ayırmak için eklenmiştir. "
  "Max-Pressure ve DQL, final testte Kalkanlı Koridor DQN ile aynı faz, asgari yeşil ve 5 s sarı kurallarıyla da "
  "ölçülmüştür (“+ kalkan” ve “+ güvenlik katmanı” satırları).")

# --- 4
H("4. DQL: Sonuçlar ve Tespit Edilen Sorunlar")
P("İlk olarak her kavşakta ayrı bir DQL ajanı eğitilmiştir (durum: detektör kuyrukları ve aktif faz; ödül: "
  "kavşaktaki toplam bekleme süresi; her ajan, diğer kavşaklar sabit programdayken tek başına ve 12.000 s’lik "
  "bölümlerle eğitilmiştir). DQL ön ölçümde ortalama **1040 s (17,3 dk)** ile sabit süreliden %17 hızlı "
  "çıkmıştır. Ancak ayrıntılı ölçümde üç sorun görülmüştür.")
H("4.1. Kilitlenme: Turgut Özal Kavşağında 52 Dakika Bekleme", 2)
P("Ajanlar 12.000 s’lik bölümlerle eğitilmiş, giriş kuyruğu nedeniyle trafik ise yaklaşık 17.000 s "
  "sürmektedir. “Talep bitti, kuyruk boşalıyor” dönemini ajanlar hiç görmemiştir. Bu dönemde son kavşak "
  "Turgut Özal, koridor yönüne yeşil veren fazı neredeyse hiç seçmemiştir. Araçlar ağa giriş zamanına göre "
  "ayrıldığında sorun açıkça görülmektedir (Tablo 4, Tablo 5).")
T("Ağa giriş zamanına göre ortalama koridor süresi (ön ölçüm, 5 tohum)", [
    ["Yöntem", "0–12.000 s arasında girenler (n≈354)", "12.000 s sonrası girenler (n≈146)"],
    ["Sabit süreli", "1150 s", "1507 s"], ["Yeşil dalga (düzeltilmiş)", "1071 s", "1168 s"],
    ["DQL", "789 s", "**1653 s** (en kötü 96 dk)"], ["DQL + güvenlik katmanı", "693 s", "640 s"]], [5, 5.25, 5.25])
T("Tohum 4’te DQL koridor süresinin ayrıntısı", [
    ["Giriş zamanı", "DQL koridor süresi", "Bunun Turgut Özal’da beklenen kısmı"],
    ["0–12.000 s", "~600 s", "~13 s"], ["12.000–15.000 s", "4102 s", "**3143 s (52 dk)**"]], [5, 5, 5.5])
H("4.2. Güvensiz Geçiş", 2)
P("Ağdaki sarı fazlar yalnızca döngüdeki **bir sonraki** faza göre tasarlanmıştı. Ajan fazları serbest sırayla "
  "seçince (ör. 0→4) bazı bağlantılar sarı yanmadan kırmızıya geçmiştir. Ayrıca DQL eğitiminde sarı süresi 3 s, "
  "mevcut programda ise 5 s’dir. Sonuç olarak senaryo başına **yaklaşık 2686 sarısız geçiş** ve **82 acil "
  "duruş** ölçülmüştür.")
H("4.3. Yan Yol Açlığı", 2)
P("Ödül yalnızca yerel bekleme olduğundan ve azami kırmızı süresi tanımlı olmadığından bazı yan yollar (ör. "
  "Yeşilyurt AVM ve Pelitköy yan yolları) uzun süre yeşil almamıştır. Takılan araçlar simülasyon tarafından "
  "zorla taşınmış ve senaryo başına **187 ışınlanma** ölçülmüştür.")
H("4.4. DQL Ortalamasının Yanıltıcılığı", 2)
P("Medyan araç DQL’de 693 s’de, güvenlik katmanlı sürümde 671 s’de koridoru geçmektedir. Ortalamayı yükselten, "
  "kilitlenme dönemindeki çok uzun bekleyen araçlardır. Tohumlar arası sapma ±272 s’dir (diğer yöntemlerin "
  "3–25 katı).")
H("4.5. DQL + Güvenlik Katmanı", 2)
P("Bu sorunlar için DQL modellerinin üstüne, yeniden eğitim yapılmadan kural tabanlı bir güvenlik katmanı "
  "eklenmiş ve aynı koşullarda ölçülmüştür (Tablo 6).")
T("DQL’e eklenen güvenlik kurallarının etkisi (ön ölçüm)", [
    ["Yöntem", "Ort. koridor süresi", "Acil duruş / koşu", "Işınlanma / koşu"],
    ["DQL", "1040 s", "82", "187"],
    ["Sadece sarı düzeltmesi", "ort. 1229 s (907–1679 s)", "~0", "~200"],
    ["Sarı + azami kırmızı (DQL + güvenlik katmanı)", "677 s", "0", "0"]], [6, 4, 2.75, 2.75])
P("Sarı düzeltmesi acil duruşları sıfırlamakta ancak süreyi iyileştirmemektedir. Azami kırmızı kuralı "
  "kilitlenmeyi ve açlığı kırmaktadır; kazancın neredeyse tamamı buradan gelmektedir. **Ancak** kural senaryo "
  "başına yaklaşık **885 kez** ajanın kararını değiştirmektedir (kararların kabaca %5’i). Yani iyi sonucu "
  "çoğunlukla kural sağlamaktadır. Hedef, aynı sonucun ajanın kendisi tarafından öğrenilmesiydi; bu durum "
  "Kalkanlı Koridor DQN’in çıkış noktası olmuştur.")

# --- 5
H("5. Kalkanlı Koridor DQN")
H("5.1. Genel Mimari", 2)
P("Kalkanlı Koridor DQN’de her kavşakta bir Double DQN ajanı bulunur. Ajan SUMO’dan durumu okur ve bir eylem "
  "önerir; kalkan bu öneriyi güvenlik kuralına göre denetler; uygulanan eylem 5 s’lik doğru sarı geçişle "
  "trafik ışığına uygulanır ve ajan, uygulanan eylem ile aldığı ödülden öğrenir (Şekil 2). Her ajandan bir "
  "önceki ve bir sonraki kavşağın ana yol kuyruğu durum vektörüne eklenir; 10 ajan aynı simülasyonda birlikte "
  "eğitilir.")
S(GORSEL / "sekil_dongu.png", "Kalkanlı Koridor DQN karar döngüsü")
H("5.2. Durum", 2)
P("Ajanın kavşak başına gözlediği bilgiler Tablo 7’de verilmiştir.")
T("Durum vektörünün bileşenleri", [
    ["Bileşen", "Normalizasyon", "DQL’de var mı?", "Esin kaynağı"],
    ["Her detektör grubunda **duran** araç sayısı", "/40", "Kısmen (yalnızca kuyruk)", "Advanced-XLight"],
    ["Her detektör grubunda **hareket eden** araç sayısı", "/40", "Hayır, **eklendi**", "Advanced-XLight"],
    ["Her eylem için kaç saniyedir yeşil almadığı (**kırmızı yaşı**)", "/120", "Hayır, **eklendi**", "–"],
    ["Mevcut faz (one-hot) ve fazın süresi", "/60", "Faz var", "–"],
    ["Koridordaki **önceki ve sonraki kavşağın** ana yol kuyruğu", "/40", "Hayır, **eklendi**", "CoLight (sade hâli)"]],
  [6.5, 2.5, 3.5, 3])
H("5.3. Eylem", 2)
M(["Her kavşakta 3 eylem = 3 yeşil faz.",
   "Karar aralığı 10 s; bir faz en az 20 s yeşil kalır (asgari yeşil).",
   "Faz değişirken yeşilden kırmızıya dönen **her** bağlantı 5 s sarı yanar (doğru sarı geçiş)."])
H("5.4. Ödül", 2)
P("Ödül, dört terimden oluşan bir maliyetin ölçeklenmiş ve kırpılmış negatifidir (Eşitlik 1 ve 2; "
  "B: bekleme, P: basınç, A: açlık, F: faz değiştiyse 1; w_b = w_p = w_a = 1,0):", girinti=False)
E("maliyet = w_b · B/1000 + w_p · |P|/100 + w_a · A + 0,5 · F", 1)
E("ödül = max(−10, −0,1 · maliyet)", 2)
T("Ödül terimleri", [
    ["Terim", "Tanım", "Neyi engeller", "DQL’de var mı?"],
    ["**Bekleme**", "Detektör alanındaki araçların toplam bekleme süresi", "Uzun bekleme", "Vardı"],
    ["**Basınç**", "Tüm kontrollü bağlantılar için (giriş şeridi araç − çıkış şeridi araç) toplamı", "Aracı dolu yola gönderme, kavşaklar arası tıkanma", "**Eklendi** (PressLight)"],
    ["**Açlık**", "Bekleyen aracı olan en uzun kırmızı bağlantının 60 s’yi aşan kısmı (/30)", "Yan yolun hiç yeşil almaması", "**Eklendi**"],
    ["**Faz değiştirme**", "Faz değiştiyse 0,5", "Gereksiz sık geçiş", "Vardı"]], [2.8, 5.7, 4, 3])
P("Faz değiştirme teriminin DQL’de bulunup bulunmadığı ham kayıtlarla doğrulanmıştır: DQL’in ödülü eğitim "
  "kodunda ödül = −bekleme/1000 − 0,5·[seçilen eylem ≠ önceki eylem] olarak tanımlıdır (SWITCH_PENALTY = 0.5; "
  "15 Mayıs 2026 tarihli 52372aa kaydından beri, DQL modelleri bundan sonra eğitilmiştir). Yani faz değiştirme "
  "terimi DQL’de **vardır** ve ölçeklenmeden 0,5’tir. Kalkanlı Koridor DQN’de aynı 0,5 maliyetin içindedir ve "
  "0,1 ölçekle çarpıldığı için ödüle etkisi 0,05’tir.")
H("5.5. Kalkan ve Kuralların Öncelik Sırası", 2)
P("Kalkan kuralı şudur: bir bağlantı **90 s**’dir kırmızıysa ve onu kullanmak için bekleyen araç varsa, ajanın "
  "seçimi o bağlantıya yeşil veren eylemle değiştirilir. Her geçişte 5 s sarı her zaman uygulanır. “DQL + "
  "güvenlik katmanı”nda kural yalnızca ölçümde, sonradan eklenmişti. Kalkanlı Koridor DQN’de ise kalkan "
  "**eğitim sırasında da açıktır**; ajan, kalkanın gerçekte uyguladığı eylemle öğrenir (Alshiekh vd., 2018). "
  "Böylece ajan kalkanı tetiklemeyen davranışı kendisi öğrenir. 90 s azami kırmızı, 20 s asgari yeşil ve 5 s "
  "sarı birlikteyken kuralların öncelik sırası şöyledir:")
M(["**Sarı kesilmez.** Sarı süren bir kavşakta karar verilmez; sarı bitince hedef yeşile geçilir.",
   "**Asgari yeşil kalkandan önce gelir.** Bir faz 20 s dolmadan ne ajan ne kalkan karar verebilir.",
   "**Kararlar 10 s’lik anlarda verilir.**",
   "**Kalkan:** karar anında, ≥ 90 s kırmızı ve durarak bekleyen aracı olan bağlantılar arasından en uzun "
   "süredir kırmızı olan seçilir. Ajanın önerisi ona yeşil veriyorsa değiştirilmez; vermiyorsa, aç bağlantılardan "
   "en çoğuna yeşil veren eylem uygulanır (eşitlikte küçük indeks).",
   "Faz değişirse yeşilden kırmızıya dönen her bağlantı 5 s sarı yanar; iki fazda da yeşil olan bağlantılar yeşil "
   "kalır, yeni yeşil sarıdan sonra yanar."], numarali=True)
P("Bu nedenle 90 s **bir tetik eşiğidir, kesin üst sınır değildir**: bekleyen aracı olan bir yaklaşımın en uzun "
  "kırmızısı 2 eylemli kavşakta 90 + 10 + 5 = **105 s**, 3 eylemli kavşakta (başka bir aç yaklaşım önce hizmet "
  "alırsa) 90 + 30 + 5 = **125 s** olabilir. Bu sınırlar otomatik testlerle doğrulanmıştır (Bölüm 8.9). Testler "
  "kuralın simülasyondaki davranışını doğrular; **gerçek bir güvenlik garantisi iddia edilmez.**")
H("5.6. Öğrenme Algoritması: Double DQN", 2)
P("DQL’de kullanılan DQN hedefi (Eşitlik 3) ile Kalkanlı Koridor DQN’de kullanılan Double DQN hedefi "
  "(Eşitlik 4) aşağıda verilmiştir:", girinti=False)
E("y = r + γ · max_a′ Q_hedef(s′, a′)", 3)
E("y = r + γ · Q_hedef(s′, argmax_a′ Q_politika(s′, a′))", 4)
P("Ağ mimarisi DQL ile **aynıdır** (2 gizli katman × 128 nöron, ReLU); böylece fark yalnızca durum, ödül ve "
  "eğitim ortamından gelir. Her kavşakta ayrı bir ağ (10 ajan) vardır ve hepsi aynı simülasyonda eş zamanlı "
  "eğitilir. İki yöntemin farkları Tablo 9’da, hiperparametreler Ek A’da verilmiştir.")
T("DQL ile Kalkanlı Koridor DQN’in karşılaştırması", [
    ["Konu", "DQL", "Kalkanlı Koridor DQN"],
    ["Algoritma", "DQN", "**Double DQN**, Huber kaybı"],
    ["Durum", "Detektör kuyrukları + faz", "+ duran/hareketli ayrımı, kırmızı yaşı, komşu kavşak kuyruğu"],
    ["Ödül", "Bekleme (+ faz değiştirme)", "**Birleşik:** bekleme + basınç + açlık + faz değiştirme"],
    ["Eğitim ortamı", "Her ajan tek başına, diğerleri sabit programda", "**10 ajan aynı simülasyonda birlikte**"],
    ["Bölüm uzunluğu", "12.000 s (boşalma dönemi yok)", "**19.000 s** (talep sonrası boşalma dahil)"],
    ["Güvenlik kuralı", "Yok (sonradan eklenebiliyor)", "**Kalkan eğitimde de açık**"],
    ["Sarı süresi", "3 s, yalnızca döngüdeki sonraki faza göre", "**5 s, her geçişte doğru sarı**"],
    ["Epsilon azalması", "Adım başına (ilk bölümün ortasında 0,05’e iniyordu)", "**Bölüm başına** (1,0 → 0,05, ~20 bölüm)"],
    ["Öğrenme oranı", "0,001", "0,0005"],
    ["Hedef ağ güncellemesi", "5 bölümde bir", "1000 adımda bir"],
    ["Ağ", "2 × 128", "2 × 128 (aynı)"]], [4, 5.5, 6])

# --- 6
H("6. Eğitim Süreci")
P("Ana model **30 bölüm** boyunca eğitilmiştir; her bölüm 19.000 s simülasyon ve 110.000’den fazla araç "
  "içermektedir. Ana koşunun toplam eğitim süresi **yaklaşık 9,9 saattir** (bölüm başına ~20 dk). Eğitim, kaldığı "
  "yerden devam ettirilebilen kayıt noktalarıyla parça parça yapılmıştır. Eğitim tohumları 1001–1030’dur ve "
  "ölçüm tohumlarıyla çakışmaz.")
P("Öğrenme eğrileri Şekil 3’te, bölüm bölüm değerler Ek B’de verilmiştir. Ağdaki tüm araçların ortalama seyahat "
  "süresi 295,77 s’den 98,55 s’ye düşmüş, ortalama ödül −0,4075’ten −0,1117’ye yükselmiş, bölüm başına kalkan "
  "müdahalesi 984’ten 59’a inmiştir. Ajan ilerledikçe hem trafik akışı iyileşmekte hem de güvenlik kalkanına "
  "daha az ihtiyaç duyulmaktadır; yaklaşık 20. bölümden sonra eğriler düzleşmektedir. Bu tablodaki seyahat "
  "süresi ağdaki tüm araçların ortalamasıdır (eğitim göstergesi); koridor test araçlarının süresi değildir.")
S(GORSEL / "sekil_ogrenme.png", "Ana eğitim koşusunun öğrenme eğrileri (x ekseni: bölüm 1–30)")
P("Final test için aynı yöntem eski talepte iki ek eğitim tohumuyla (t2, t3) ve düzeltilmiş talepte (orta "
  "profil) üç yeni eğitim tohumuyla (t11, t12, t13) yeniden eğitilmiştir. Ablasyon modelleri de aynı koşullarda "
  "(30 bölüm) sıfırdan eğitilmiştir.")

# --- 7
H("7. Ön Ölçüm Sonuçları")
P("Bu bölümdeki sonuçlar eğitim talebiyle (yapay giriş kuyruğu içeren) ve 5 tohumla yapılan **ön ölçümdür**; "
  "yöntemin gelişim sürecini göstermek için verilmiştir. Ana sonuçlar Bölüm 8’dedir.")
H("7.1. Koridor Geçiş Süresi", 2)
T("Ön ölçümde koridor geçiş süresi (5 senaryo × 100 araç; ± = senaryolar arası standart sapma)", [
    ["Yöntem", "Süre (s)", "Süre (dk)", "± (s)", "Medyan", "En yavaş araç", "Sabit süreliye göre"],
    ["Sabit süreli (mevcut)", "1254", "20,9", "99", "1203 s", "3206 s", "referans"],
    ["Yeşil dalga (düzeltilmiş)", "1099", "18,3", "43", "1070 s", "1842 s", "%12 daha hızlı"],
    ["DQL", "1040", "17,3", "272", "693 s", "5786 s", "%17 daha hızlı, tutarsız"],
    ["DQL + güvenlik katmanı", "677", "11,3", "15", "671 s", "933 s", "%46 daha hızlı"],
    ["**Kalkanlı Koridor DQN**", "**665**", "**11,1**", "**10**", "**658 s**", "**1058 s**", "**%47 daha hızlı**"],
    ["Max-Pressure (öğrenmesiz)", "5842", "97,4", "242", "5508 s", "12018 s", "%366 daha yavaş"],
    ["Max-Pressure + kural", "1967", "32,8", "812", "1738 s", "9173 s", "%57 daha yavaş"]],
  [4.2, 1.6, 1.6, 1.3, 1.9, 2.2, 2.7], not_="Not: Medyan sütunu 500 aracın birleşik medyanıdır.")
S(GORSEL / "sekil_on_olcum.png", "Ön ölçümde koridorda geçen süre (Max-Pressure grafiğe alınmamıştır: 97,4 dk; kurallı sürümü 32,8 dk)", 14)
P("Kalkanlı Koridor DQN ile “DQL + güvenlik katmanı” arasındaki eşleştirilmiş fark +11,9 s, %95 güven aralığı "
  "−6,6 … +30,5 s, p = 0,15’tir (n = 5 tohum). Fark gösterilememiştir; bu **eşitlik kanıtı değildir**: güven "
  "aralığı, Kalkanlı Koridor DQN lehine 30 s’ye kadar bir farkı da dışlamamaktadır.")
H("7.2. Giriş Kuyruğu Dahil Toplam Süre", 2)
T("Ön ölçümde toplam yolculuk süresi (giriş kuyruğu dahil)", [
    ["Yöntem", "Giriş kuyruğu", "Koridorda", "Toplam", "Sabit süreliye göre"],
    ["Sabit süreli", "2199 s", "1254 s", "3453 s (57,5 dk)", "–"],
    ["Yeşil dalga (düzeltilmiş)", "2198 s", "1099 s", "3297 s (55,0 dk)", "−%4,5"],
    ["DQL", "2198 s", "1040 s", "3238 s (54,0 dk)", "−%6,2"],
    ["DQL + güvenlik katmanı", "2198 s", "677 s", "2875 s (47,9 dk)", "−%16,7"],
    ["**Kalkanlı Koridor DQN**", "2200 s", "665 s", "**2866 s (47,8 dk)**", "**−%17,0**"]],
  [4.5, 2.5, 2.5, 3.5, 2.5],
  not_="Not: Toplam, araç bazında (varış − planlanan kalkış) ortalamasıdır. Yuvarlanmış sütunlar toplanınca 1 s fark "
       "görülebilir: Kalkanlı Koridor DQN için ham değerler 2200,45 + 665,34 = 2865,8 ≈ 2866 s (ham CSV ile doğrulandı).")
H("7.3. Güvenlik Göstergeleri", 2)
T("Ön ölçümde senaryo başına güvenlik göstergeleri", [
    ["Senaryo başına", "Sabit süreli", "Yeşil dalga", "DQL", "DQL + güvenlik katmanı", "Kalkanlı Koridor DQN"],
    ["Acil duruş", "0", "0", "82", "0", "**0**"],
    ["Takılan araç (ışınlanma)", "0", "0", "187", "0", "**0**"],
    ["Sarısız yeşil→kırmızı geçiş", "0", "0", "2686", "0", "**0**"],
    ["Kuralın ajanı düzeltmesi", "–", "–", "–", "885", "**23**"]], [4.5, 2, 2, 1.8, 2.6, 2.6])
P("“DQL + güvenlik katmanı” ile Kalkanlı Koridor DQN arasında süre farkı gösterilememiştir; ancak ilkinde kural "
  "ajanı 885 kez düzeltirken Kalkanlı Koridor DQN’de yalnızca 23 kez düzeltmektedir. Müdahale oranı (müdahale / "
  "karar) karşılaştırması final testte verilmiştir (Bölüm 8.5).")
H("7.4. Ablasyon Çalışması (Ön Ölçüm)", 2)
P("Her satırda Kalkanlı Koridor DQN’den **tek bir parça** çıkarılmış, model sıfırdan aynı koşullarda (30 bölüm) "
  "yeniden eğitilmiş ve aynı 5 tohumla ölçülmüştür (Tablo 13). Fark, tam yönteme göre eşleştirilmiş ortalama "
  "fark ve %95 güven aralığıdır; p (Holm), dört ablasyon karşılaştırması için Holm–Bonferroni düzeltmeli "
  "eşleştirilmiş t-testidir.")
T("Ön ölçüm ablasyon sonuçları (n = 5 tohum)", [
    ["Koşu", "Çıkarılan parça", "Koridor süresi", "Işınlanma", "Kalkan müdahalesi", "Fark (%95 GA)", "p (Holm)"],
    ["**Tam yöntem**", "–", "**665 ± 10 s**", "0", "23", "–", "–"],
    ["Sade durum", "Duran/hareketli ayrımı + kırmızı yaşı", "666 ± 7 s", "0", "260", "+0,3 (−11,9 … +12,5)", "0,95"],
    ["Kalkansız", "Kalkanlı eğitim (eğitimde ve ölçümde kalkan yok)", "718 ± 17 s", "1", "0", "+52,5 (+29,4 … +75,6)", "**0,013**"],
    ["Yalnız bekleme ödülü", "Basınç + açlık cezası", "723 ± 56 s", "5", "1065", "+57,1 (−5,0 … +119,3)", "0,19"],
    ["Komşusuz", "Komşu kavşak bilgisi", "879 ± 291 s", "85", "50", "+213,5 (−149,8 … +576,9)", "0,36"]],
  [2.6, 3.6, 2.2, 1.6, 1.8, 2.5, 1.2])
P("Holm düzeltmesinden sonra yalnız **kalkansız** eğitimin farkı anlamlı kalmıştır. Bekleme ödülü (düzeltmesiz "
  "p = 0,063) ve komşusuz (düzeltmesiz p = 0,18) anlamlı **değildir**. Komşu bilgisi kapatıldığında bir senaryoda "
  "kilitlenme (1398 s, 423 ışınlanma) görülmüş, diğer dört tohumda yaklaşık 80 s daha yavaş sonuç alınmıştır; "
  "ortalama fark tek bir kötü senaryoya dayanmaktadır. Duran/hareketli ayrımı ve kırmızı yaşı çıkarıldığında süre "
  "farkı görülmemiş, ancak kalkan müdahalesi 23 yerine 260 olmuştur. Kalkansız karşılaştırmasında eğitim ve test "
  "kalkanı birlikte değiştiği için ortak test kalkanıyla yapılan karşılaştırma Bölüm 8.6’da verilmiştir; final "
  "testte sonuç farklıdır.")

# --- 8
H("8. Final Test Sonuçları")
P("Ön ölçümdeki yapay giriş kuyruğu ve tek talep düzeyi nedeniyle final değerlendirme ayrı bir protokolle yeniden "
  "yapılmıştır. Bu bölümdeki sonuçlar çalışmanın **ana sonuçlarıdır**.")
H("8.1. Protokol", 2)
T("Final test protokolü", [
    ["Koşul", "Değer"],
    ["Talep", "Eğitim talebinden türetilmiş **sentetik** profiller; departLane=\"best\", departSpeed=\"max\", beş akışta hatalı number=\"12000\" yerine end=\"12000\""],
    ["Profiller", "**Düşük:** ana yol ×0,5 · yan yol ×0,8; **Orta:** ana yol ×0,7 · yan yol ×1,0; **Yüksek:** ana yol ×1,0 · yan yol ×1,3 (eğitim düzeyi, bilerek aşırı doygun)"],
    ["Gün içi yapı", "0–3000 s sakin, 3000–7000 s zirve, 7000–12000 s normal; talep 12.000 s’de biter, simülasyon araçlar boşalana kadar (en çok 24.000 s) sürer"],
    ["Kalibrasyon", "Sabit programla ana yol çarpanı taraması: 0,7’de test araçlarının giriş gecikmesi 58 s (eski talepte ~2200 s); orta profil bu yüzden 0,7"],
    ["Test araçları", "100 koridor test aracı, kalkışlar 0–12.000 s arasına dağıtılmış (sabit RNG tohumu 2026)"],
    ["Test tohumları", "**101–110** (ana plan, 10 tohum); ek eğitim tohumları ve ablasyonlar için 101–107 (7 tohum). Model seçiminde kullanılan tohumlar (1–5) ve eğitim tohumları (1001+, 11001+ …) ile çakışmaz"],
    ["Ortak kurallar", "Tüm uyarlamalı yöntemlerde karar aralığı 10 s, asgari yeşil 20 s, her geçişte **5 s** sarı; kalkanlı sürümlerde azami kırmızı 90 s"],
    ["Eğitim tohumları", "Kalkanlı Koridor DQN için **3 bağımsız eğitim** (t1, t2, t3; eski talep) + düzeltilmiş talepte (orta profil) **3 yeni eğitim** (t11, t12, t13)"],
    ["İstatistik", "Tohum bazında eşleştirilmiş fark, %95 GA (t), eşleştirilmiş t-testi, Holm düzeltmesi (tablo başına aile), Wilcoxon işaretli sıra testi"]],
  [3.5, 12])
P("Ayrı raporlanan süreler şunlardır: **giriş gecikmesi** (planlanan kalkış → ağa giriş, departDelay), **ağda "
  "geçen süre** (ağa giriş → varış; ana metrik) ve **toplam süre** (ikisinin toplamı).")
H("8.2. Koridor Süresi", 2)
T("Final testte koridor süresi (ağda geçen süre, test araçları, s; ort. ± tohumlar arası sd)", [
    ["Yöntem", "Düşük", "Orta", "Yüksek"],
    ["Sabit süreli", "1229,6 ± 93,1", "2570,0 ± 96,4", "3091,2 ± 131,0"],
    ["Yeşil dalga (ofset düzeltilmiş)", "1422,2", "2643,5", "3099,2"],
    ["Max-Pressure", "1754,3", "2606,7", "3788,4 (845/1000 vardı)"],
    ["Max-Pressure + kalkan (ortak kurallar)", "3106,8 (940/1000)", "3189,7 (939/1000)", "3554,0 (959/1000)"],
    ["Yalnız kural (öğrenmesiz kalkan)", "3067,2", "4048,5", "4687,2"],
    ["DQL (eğitildiği hâliyle, 3 s sarı)*", "879,7", "1766,8", "2660,3"],
    ["DQL + güvenlik katmanı", "1644,9", "3321,7", "3125,2"],
    ["**Kalkanlı Koridor DQN** (t1)", "**956,7 ± 121,1**", "2323,5 ± 763,9 (973/1000)", "2758,7 ± 348,4 (982/1000)"],
    ["Kalkanlı Koridor DQN, t2 / t3", "1043,0 / 961,1", "2925,3 / 2442,7", "4121,2 / 3571,2"],
    ["**Düzeltilmiş talepte eğitim**, t11 / t12 / t13", "1413,7 / 925,6 / 1222,2", "**1827,3 / 1592,0 / 1814,9**", "2237,4 / 2820,2 / 3279,5"]],
  [5.5, 3.2, 3.4, 3.4],
  not_="* DQL’in kısa süreleri güvensiz sürüşle elde edilmektedir: koşu başına 35–65 acil duruş ve 2087–3830 sarısız "
       "yeşil→kırmızı geçiş (Bölüm 8.5). Bu nedenle kabul edilebilir bir yöntem olarak değerlendirilmemiş, tabloda "
       "referans olarak tutulmuştur. Ek eğitimler (t2, t3, t11–t13) 7 test tohumuyla ölçülmüştür.")
S(GORSEL / "sekil_final_sure.png", "Üç trafik profilinde koridorda geçen süre (düzeltilmiş eğitim: üç eğitimin ortalaması, 7 test tohumu)")
T("Sabit süreli programa göre eşleştirilmiş fark (ağda geçen süre)", [
    ["Karşılaştırma", "Profil", "Fark (s)", "%95 GA", "p (Holm)"],
    ["Kalkanlı Koridor DQN (t1) − Sabit", "Düşük", "**−272,8**", "−372,7 … −173,0", "**0,001**"],
    ["Kalkanlı Koridor DQN, 3 eğitimin ort. − Sabit", "Düşük", "**−289,1**", "−359,7 … −218,5", "**< 0,001**"],
    ["Düzeltilmiş talepte eğitim, 3 eğitimin ort. − Sabit", "Düşük", "−83,7", "−159,1 … −8,3", "0,070"],
    ["Kalkanlı Koridor DQN (t1) − Sabit", "Orta", "−246,5", "−787,3 … +294,3", "1,000"],
    ["Kalkanlı Koridor DQN, 3 eğitimin ort. − Sabit", "Orta", "−61,8", "−428,6 … +304,9", "1,000"],
    ["**Düzeltilmiş talepte eğitim, 3 eğitimin ort. − Sabit**", "Orta", "**−837,2**", "−1072,8 … −601,5", "**0,002**"],
    ["Kalkanlı Koridor DQN (t1) − Sabit", "Yüksek", "−332,6", "−571,4 … −93,7", "0,117"],
    ["Kalkanlı Koridor DQN, 3 eğitimin ort. − Sabit", "Yüksek", "+363,4", "+39,1 … +687,8", "0,236"],
    ["Düzeltilmiş talepte eğitim, 3 eğitimin ort. − Sabit", "Yüksek", "**−279,4**", "−419,4 … −139,5", "**0,030**"]],
  [6.3, 1.7, 2, 3.4, 2.1])
S(GORSEL / "sekil_fark_ga.png", "Sabit süreli programa göre eşleştirilmiş fark ve %95 güven aralığı (negatif değer daha hızlı demektir)")
P("**Düşük trafikte** Kalkanlı Koridor DQN’in üç eğitimi de sabit programdan anlamlı biçimde hızlıdır (~%22). "
  "Yeşil dalga bu profilde sabitten yavaştır (+192,6 s). **Orta trafikte** eski talepte eğitilen model ile sabit "
  "program arasında fark **gösterilememiştir**; tohumlar arası sapma çok büyüktür (±764 s). Aynı yöntem "
  "düzeltilmiş talepte yeniden eğitilince fark anlamlı hâle gelmekte ve sapma küçülmektedir. Bu, eğitim "
  "talebindeki yapay kuyruğun modelin öğrendiği davranışı bozduğunu göstermektedir; düzeltme yalnız ölçüm için "
  "değil **eğitim için de** gereklidir. **Yüksek trafikte** (bilerek aşırı doygun) sonuçlar eğitime bağlı ve "
  "tutarsızdır; sabit programa kesin bir üstünlük iddia edilmemektedir.")
H("8.3. Giriş Gecikmesi ve Toplam Süre", 2)
T("Giriş gecikmesi, ağda geçen süre ve toplam süre (s)", [
    ["Yöntem", "Profil", "Giriş gecikmesi", "Ağda geçen", "Toplam"],
    ["Sabit süreli", "Düşük", "0,5", "1229,6", "1230,1"],
    ["Sabit süreli", "Orta", "96,3", "2570,0", "2666,2"],
    ["Sabit süreli", "Yüksek", "**1803,4**", "3091,2", "**4894,6**"],
    ["Kalkanlı Koridor DQN (t1)", "Yüksek", "0,5", "2758,7", "2759,2"],
    ["Max-Pressure", "Orta / Yüksek", "640,8 / 3401,5", "2606,7 / 3788,4", "3247,6 / 7189,9"]],
  [4.6, 2.6, 2.9, 2.9, 2.5])
P("Düşük ve orta profilde giriş gecikmesi artık küçüktür (eski talepte ~2200 s). Yüksek profilde sabit programda "
  "koridor girişindeki kuyruk geri taşıp yeni araçların ağa girmesini engellemektedir (1803 s). Uyarlamalı "
  "yöntemlerde bu gecikme yoktur, ancak bunun bedeli yan yollarda sıkışma ve ışınlanmadır (Bölüm 8.7). Bu yüzden "
  "yüksek profildeki toplam süre farkı (4895 s → 2759 s) tek başına ana sonuç olarak sunulmamıştır.")
H("8.4. Ağ Geneli Etkiler", 2)
T("Ağ geneli metrikler (tüm ~110.000 araç; tohum ortalaması)", [
    ["Metrik", "Profil", "Sabit süreli", "Kalkanlı Koridor DQN (t1)", "Düzeltilmiş eğitim (t11 / t12 / t13)"],
    ["Tamamlanan araç oranı", "D / O / Y", "1,000 / 1,000 / 0,996", "1,000 / 0,994 / 0,992", "≥ 0,991"],
    ["Ort. gecikme, tüm araçlar (s)", "Düşük", "132,9", "**47,8**", "60,3 / 46,9 / 55,0"],
    ["", "Orta", "229,8", "223,5", "**138,2 / 122,3 / 141,0**"],
    ["", "Yüksek", "309,1", "315,3", "226,8 / 306,4 / 330,9"],
    ["p95 gecikme, tüm araçlar (s)", "Düşük", "639,9", "135,4", "199,4 / 155,6 / 231,1"],
    ["", "Orta", "862,2", "738,7", "675,4 / 547,4 / 575,2"],
    ["", "Yüksek", "1070,9", "903,4", "839,4 / 1021,9 / 1071,8"],
    ["Ort. bekleme, yan yol (s)", "Düşük", "150,7", "42,2", "36,7 / 42,9 / 37,6"],
    ["", "Orta", "210,0", "278,5", "108,0 / 92,3 / 122,7"],
    ["", "Yüksek", "252,4", "383,8", "145,7 / 313,1 / 365,8"],
    ["Ort. duran araç (kuyruk)", "Düşük", "315,0", "146,5", "165,1 / 143,5 / 157,6"],
    ["", "Orta", "518,5", "591,4", "375,7 / 334,1 / 370,8"],
    ["", "Yüksek", "881,1", "998,8", "670,5 / 994,2 / 1087,1"]],
  [4.2, 1.9, 3.1, 3.0, 3.3])
P("Sabit programa göre tüm araçların ortalama gecikmesindeki eşleştirilmiş fark düşük profilde Kalkanlı Koridor "
  "DQN için −85,2 s’dir (%95 GA −90,7 … −79,7; Holm p < 0,001); orta profilde −6,2 s’dir (−79,8 … +67,3; anlamlı "
  "değil). Düzeltilmiş eğitimin 3 eğitim ortalaması orta profilde −95,5 s (−139,4 … −51,6; Holm p = 0,027), "
  "yüksek profilde −15,1 s’dir (−25,4 … −4,8; Holm p = 0,092).")
S(GORSEL / "sekil_yan_yol_mudahale.png", "(a) Yan yollarda ortalama bekleme ve (b) kalkan müdahale oranı")
P("**Koridor süresindeki iyileşme her profilde ağın geneline yayılmamaktadır.** Düşük trafikte ağ geneli de "
  "iyileşmektedir. Orta ve yüksek trafikte eski talepte eğitilen model yan yollarda sabitten daha uzun "
  "bekletmektedir (ör. orta profilde yan yol beklemesi 210 → 279 s). Düzeltilmiş talepte eğitilen modeller orta "
  "profilde hem koridoru hem ağ genelini iyileştirmektedir.")
H("8.5. Güvenlik ve Kalkan Müdahale Oranı", 2)
P("Müdahale oranı, kalkanın ajanın kararını değiştirdiği sayının toplam karar sayısına bölünmesiyle "
  "hesaplanmıştır (Tablo 19).")
T("Koşu başına güvenlik göstergeleri ve müdahale oranı (D = düşük, O = orta, Y = yüksek)", [
    ["Yöntem", "Sarısız geçiş (D / O / Y)", "Acil duruş (D / O / Y)", "Müdahale oranı (D / O / Y)"],
    ["DQL", "2086,9 / 2655,7 / 3829,5", "35,3 / 57,7 / 64,6", "– (kalkan yok)"],
    ["DQL + güvenlik katmanı", "2,3 / 14,2 / 5,5", "0 / 0 / 0", "%6,6 / %5,1 / %7,8"],
    ["Max-Pressure + kalkan", "0 / 0 / 0", "0 / 0 / 0", "%9,8 / %10,5 / %12,0"],
    ["Yalnız kural", "0 / 0 / 0", "0 / 0 / 0", "%14,1 / %14,0 / %15,4"],
    ["**Kalkanlı Koridor DQN (t1)**", "**0 / 0 / 0**", "**0 / 0 / 0**", "**%1,2 / %2,7 / %4,8**"],
    ["Düzeltilmiş talepte eğitim (t11–t13)", "0 (bir koşuda 0,4)", "0", "%2,1–2,8 / %1,6–1,8 / %2,1–3,6"]],
  [4.8, 3.6, 3.2, 3.9])
P("DQL + güvenlik katmanında koşu başına birkaç sarısız geçiş kalmaktadır (2,3 / 14,2 / 5,5); Kalkanlı Koridor "
  "DQN’de hiç yoktur. Kalkanlı Koridor DQN’de kalkan kararların yalnız %1,2–4,8’ine müdahale ederken öğrenmesiz "
  "“yalnız kural” kontrolünde bu oran %14–15’tir ve bu yöntem en uzun koridor sürelerini vermiştir. Başarının "
  "kuraldan değil öğrenmeden geldiği buradan görülmektedir.")
H("8.6. Adil Karşılaştırma, Kalkan Etkisi ve Ablasyon", 2)
P("Orta profilde, 7 test tohumunda eşleştirilmiş fark (yöntem − Kalkanlı Koridor DQN, ağda geçen süre) Tablo "
  "20’de verilmiştir.")
T("Ortak test kalkanı ve final ablasyon karşılaştırması (orta profil, n = 7)", [
    ["Koşu", "Fark (s)", "%95 GA", "p (Holm)"],
    ["Kalkansız eğitim + **ortak test kalkanı**", "+616,5", "−119,1 … +1352,1", "0,862"],
    ["Kalkanlı eğitim, test kalkanı kapalı", "+736,0", "−372,1 … +1844,2", "1,000"],
    ["Kalkansız eğitim, test kalkanı kapalı", "+917,1", "+394,5 … +1439,6", "0,077"],
    ["Ablasyon: yalnız bekleme ödülü", "**+2369,5**", "+1301,8 … +3437,2", "**0,029**"],
    ["Ablasyon: sade durum", "+1534,7", "+483,4 … +2586,1", "0,165"],
    ["Ablasyon: komşusuz", "+370,2", "−420,6 … +1161,0", "1,000"]], [7, 2.5, 3.8, 2.2])
P("Eğitimde kalkan var/yok karşılaştırması, **iki modelde de aynı test kalkanı açıkken** yapıldığında fark "
  "gösterilememiştir (+616,5 s, Holm p = 0,86). Ön ölçümdeki anlamlı fark (Bölüm 7.4), eğitim ve test kalkanının "
  "birlikte değişmesinden etkilenmiştir. Final testte Holm düzeltmesinden sonra anlamlı kalan tek ablasyon **yalnız "
  "bekleme ödülüdür**: birleşik ödül (basınç + açlık) orta trafikte belirgin katkı sağlamaktadır. Max-Pressure’ın "
  "basınç hesabı ve faz seçimi birim testleriyle doğrulanmıştır.")
H("8.7. Işınlanmanın Sonuçlara Etkisi", 2)
P("SUMO, 300 s’den uzun hareketsiz kalan aracı ileri ışınlar; ışınlanan aracın süresi olduğundan kısa ölçülür. "
  "Bu nedenle ışınlanmalar koridor test araçları ve diğer araçlar olarak ayrılmıştır (Tablo 21).")
T("Işınlanmalar ve koridor süresine etkisi", [
    ["Yöntem", "Işınlanma / koşu (D / O / Y)", "Işınlanan test aracı / 100 (Y)", "Yüksek: koridor süresi, tüm test araçları → ışınlanmayanlar"],
    ["Sabit süreli", "0 / 0,1 / 53", "0", "3091,2 → 3091,2 s"],
    ["Kalkanlı Koridor DQN (t1)", "1,4 / 624 / 992", "0,4", "2758,7 → 2744,1 s"],
    ["Düzeltilmiş eğitim (t11)", "0 / 127 / 163", "0", "2237,4 → 2237,4 s"],
    ["DQL", "220 / 398 / 1302", "4,7", "2660,3 → 2556,6 s"],
    ["Max-Pressure + kalkan", "1420 / 1606 / 1858", "0,8", "3554,0 → 3530,0 s"]], [4.2, 3.6, 3.2, 4.5])
P("**Koridor süresi ışınlanmadan kaynaklanmamaktadır:** Kalkanlı Koridor DQN’de ışınlanan test aracı 100’de en çok "
  "0,4’tür; bunlar çıkarılınca koridor süresi en çok ~15 s değişmektedir. **Ağ geneli metrikler ise "
  "etkilenebilir:** orta ve yüksek profilde uyarlamalı yöntemlerde koşu başına yüzlerce ışınlanma vardır (çoğu yan "
  "yol araçları). Işınlanan araçların gecikmesi kısaldığından bu yöntemlerin ağ geneli gecikmesi **iyimser** "
  "ölçülmüş olabilir. Sabit programda ışınlanma neredeyse yoktur.")
H("8.8. Eğitim Tohumu Değişkenliği", 2)
P("Ortak 7 test tohumunda ağda geçen süre (orta profil) eski talepte eğitilen üç model için 2192,1 / 2925,3 / "
  "2442,7 s’dir (eğitimler arası 2520,1 ± 372,7 s); düzeltilmiş talepte eğitilen üç model için 1827,3 / 1592,0 / "
  "1814,9 s’dir (1744,7 ± 132,4 s). Düşük profilde eski talepteki üç eğitim birbirine yakındır (941,4 / 1043,0 / "
  "961,1 s). Sonuçlar tek bir eğitime değil üç bağımsız eğitime dayanmaktadır; eğitimler arasındaki fark "
  "küçümsenmemelidir.")
H("8.9. Otomatik Güvenlik Senaryo Testleri", 2)
P("Projedeki 36 otomatik testin tamamı geçmektedir (birim testleri, gerçek ağda senaryo testleri ve hata "
  "durumları). Kalkan ve faz mantığı, hep ana yolu isteyen ve rastgele davranan ajanlarla birim testlerinde "
  "sınanmıştır. Gerçek ağda, yüksek talepte, 10 kavşakta da hep ana yolu isteyen “inatçı” bir ajanla 1800 s’lik "
  "senaryoda **524 kalkan tetiklenmesi** gözlenmiş; geçersiz ışık durumu (geçiş çatışması), sarısız geçiş, "
  "fiziksel çarpışma ve acil duruş sayıları 0 bulunmuştur. Testin sınırı, kalkan tetiklendikten sonra aç "
  "yaklaşımın 2 eylemli kavşakta en geç 15 s, 3 eylemli kavşakta en geç 35 s içinde yeşil almasıdır; ölçülen en "
  "uzun süre 35 s’dir (3 eylemli kavşak).")
P("SUMO varsayılan olarak 2,5 m’lik güvenlik mesafesi (minGap) ihlalini de “çarpışma” sayar. Bu senaryoda bir "
  "kez, Yeşilyurt AVM göbeğinin içindeki 18 m’lik halka parçasında bir aracın kavşak içinde acil şerit "
  "değiştirmesi sonucu iki araç arasında 1,7 m boşluk kalmıştır (araçlar temas etmemiştir; sabit programda aynı "
  "talepte görülmemektedir). Bu, SUMO şerit değiştirme modelinin aşırı sıkışıklıktaki davranışıdır; ışık "
  "kontrolünde sarısız geçiş veya geçersiz faz yoktur. Test bu nedenle yalnız fiziksel teması sayar. Testler "
  "kuralların simülasyondaki davranışını doğrular; **gerçek bir trafik güvenliği garantisi değildir.**")

# --- 9
H("9. Tartışma ve Sınırlamalar")
M(["**Simülasyon ve sentetik talep:** Tüm sonuçlar SUMO simülasyonudur; gerçek sahada test edilmemiştir. Talep "
   "gerçek trafik sayımına dayanmaz, sentetiktir. Gerçek sayım temin edilirse talep kalibre edilmelidir.",
   "**Giriş kuyruğu ve eğitim talebi:** Eğitim talebindeki araç ekleme ayarları ve hatalı bitiş süreli beş akış "
   "~37 dk yapay giriş gecikmesi üretiyordu. Final test düzeltilmiş profillerle yapılmıştır. Ana model eski "
   "talepte eğitildiği için final test onun için bir genelleme testidir. Düzeltilmiş talepte yeniden eğitilen "
   "modeller orta profilde eğitildiği için oradaki sonuçları “eğitim koşuluna yakın” bir testtir; test tohumları "
   "eğitimden ayrıdır.",
   "**Trafik düzeyine bağımlılık:** Kalkanlı Koridor DQN’in sabit programa üstünlüğü düşük trafikte açık, orta "
   "ve yüksek trafikte eğitime bağlıdır. Yüksek profil bilerek aşırı doygundur; orada hiçbir yöntem için güçlü "
   "bir sonuç iddia edilmemektedir.",
   "**Eğitim değişkenliği:** Aynı yöntemin üç bağımsız eğitimi orta profilde 2192–2925 s arasında sonuç vermiştir. "
   "Tek bir eğitimin sonucu genellenmemelidir.",
   "**Ağ geneli ve ışınlanma:** Koridordaki iyileşme her profilde ağın geneline yayılmamaktadır. Uyarlamalı "
   "yöntemlerde sık görülen ışınlanma ağ geneli gecikmeyi iyimser gösterebilir; koridor sonuçları ise "
   "ışınlanmadan etkilenmemektedir (Bölüm 8.7).",
   "**Max-Pressure:** Öğrenmesiz basınç yöntemi bu koridorda, aynı kurallar uygulandığında da sabit programdan "
   "iyi sonuç vermemiş, yan yolları aç bırakıp ışınlanmaya yol açmıştır. Basıncın ödülün bir parçası olarak daha "
   "faydalı olduğu final ablasyonda da (yalnız bekleme ödülü +2370 s) görülmektedir.",
   "**DQL:** Eğitildiği hâliyle DQL bazı profillerde en kısa koridor süresini vermekte, ancak bunu sarısız geçiş "
   "(koşu başına 2000–3800) ve acil duruşla (35–65) elde etmektedir; kabul edilebilir değildir. Güvenlik katmanı "
   "eklenince süre belirgin uzamaktadır.",
   "**İstatistik:** p = 0,15 veya 0,18 gibi değerler eşitlik kanıtı değildir; anlamlı olmayan farklar için güven "
   "aralığı verilmiştir. Çoklu karşılaştırmalarda Holm düzeltmesi uygulanmıştır. Ek eğitimler ve ablasyonlar 7 "
   "test tohumuyla ölçülmüştür (ana plan 10).",
   "**Güvenlik:** Kalkan bir kural katmanıdır; gerçek bir trafik güvenliği garantisi değildir. 90 s bir tetik "
   "eşiğidir; bir yaklaşım en çok 105 s (2 eylemli) / 125 s (3 eylemli kavşak) kırmızı kalabilir. Gerçek bir saha "
   "uygulaması ancak yetkili kurumlarla ve gerekli güvenlik süreçleriyle değerlendirilebilir.",
   "**Ağ geometrisi:** Ağ OpenStreetMap’ten türetilmiş ve elle düzenlenmiştir; gerçek konumdan ~1 km kaymış ve yer "
   "yer biçimi bozulmuştur. Kavşak sırası ve şerit yapıları korunmuştur.",
   "**Önceki rapor:** İlk ara rapordaki tablo (tek tohum, eski dosyalar) ve ön ölçüm (Bölüm 7) yerine ana sonuç "
   "olarak Bölüm 8 geçerlidir."])

# --- Sonuc
H("Sonuç ve Öneriler")
P("Bu çalışmada Batıpark–Engiz koridorundaki 10 sinyalize kavşak için kalkanlı, çok metrikli ve koridor "
  "farkındalıklı bir Double DQN yöntemi geliştirilmiş ve sentetik talep altında SUMO simülasyonunda "
  "değerlendirilmiştir. Araştırma sorularına verilen yanıtlar şöyledir:")
M(["**RL tabanlı kontrol koridor süresini ne kadar kısaltır?** Düşük trafikte Kalkanlı Koridor DQN koridor süresini "
   "sabit programa göre %22 kısaltmıştır (1230 s → 957 s; fark −272,8 s, %95 GA −372,7 … −173,0 s, Holm p = 0,001); "
   "üç bağımsız eğitimin üçü de sabitten anlamlı biçimde hızlıdır. Yeşil dalga bu profilde sabitten yavaştır. "
   "Düzeltilmiş talepte yeniden eğitilen modeller orta trafikte koridor süresini ortalama 837 s (~%32) "
   "kısaltmıştır (Holm p = 0,002). Eski talepte eğitilen modelde orta trafikte fark gösterilememiştir.",
   "**DQL’in sorunları nasıl giderilir?** Kilitlenme, güvensiz geçiş ve açlık; uzun (boşalma dönemini içeren) "
   "eğitim bölümleri, her geçişte doğru 5 s sarı, eğitimde de açık olan azami kırmızı kalkanı ve birleşik ödülle "
   "giderilmiştir. Kalkanlı Koridor DQN’de sarısız geçiş ve acil duruş sıfırdır; kalkan kararların yalnız "
   "%1,2–4,8’ine müdahale etmektedir.",
   "**Hangi bileşen ne katıyor?** Final testte anlamlı kalan tek ablasyon yalnız bekleme ödülüdür (+2369,5 s, "
   "Holm p = 0,029); birleşik ödül orta trafikte belirgin katkı sağlamaktadır. Ortak test kalkanıyla kalkanlı ve "
   "kalkansız eğitim arasında fark gösterilememiştir. Öğrenmesiz “yalnız kural” en kötü sonucu verdiği için "
   "başarı kuraldan değil öğrenmeden gelmektedir.",
   "**Sonuç farklı yoğunluklarda ve ağ genelinde geçerli mi?** Düşük trafikte ağ geneli de iyileşmektedir (tüm "
   "araçların ortalama gecikmesi 133 s → 48 s). Orta ve yüksek trafikte sonuçlar eğitime bağlı ve değişkendir; "
   "eski talepte eğitilen model yan yolları sabitten uzun bekletmekte, yüksek trafikte yan yollarda sıkışma "
   "görülmektedir. Düzeltilmiş talepte eğitilen modeller orta trafikte ağ geneli gecikmeyi 96 s azaltmıştır."],
  numarali=True)
P("Tüm sonuçlar sentetik talep altında SUMO simülasyonudur. Gelecek çalışma olarak sergi görünümüne her kavşakta "
  "o anda bekleyen araç sayısının canlı olarak gösterilmesi planlanmaktadır; böylece izleyici, yapay zekânın hangi "
  "yönde kuyruğu erittiğini doğrudan görebilecektir.")

# --- Kaynakca
icindekiler_basligi("Kaynakça")
kaynaklar = [
    "Alshiekh, M., Bloem, R., Ehlers, R., Könighofer, B., Niekum, S. ve Topcu, U. (2018). Safe reinforcement learning "
    "via shielding. *Proceedings of the AAAI Conference on Artificial Intelligence*, 32(1), 2669–2678. "
    "https://doi.org/10.1609/aaai.v32i1.11797",
    "Eclipse SUMO. (2025). *SUMO 1.26.0 kullanıcı belgeleri*. Erişim adresi: https://sumo.dlr.de/docs/ "
    "(TraCI: https://sumo.dlr.de/docs/TraCI.html; çıktılar: https://sumo.dlr.de/docs/Simulation/Output/index.html)",
    "Eclipse SUMO. (2025). *Vehicle insertion*. Erişim adresi: https://sumo.dlr.de/userdoc/Simulation/VehicleInsertion.html",
    "Lopez, P. A., Behrisch, M., Bieker-Walz, L., Erdmann, J., Flötteröd, Y.-P., Hilbrich, R., Lücken, L., Rummel, J., "
    "Wagner, P. ve Wießner, E. (2018). Microscopic traffic simulation using SUMO. *2018 21st International Conference "
    "on Intelligent Transportation Systems (ITSC)*, 2575–2582. https://doi.org/10.1109/ITSC.2018.8569938",
    "Mnih, V., Kavukcuoglu, K., Silver, D., Rusu, A. A., Veness, J., Bellemare, M. G., Graves, A., Riedmiller, M., "
    "Fidjeland, A. K., Ostrovski, G., Petersen, S., Beattie, C., Sadik, A., Antonoglou, I., King, H., Kumaran, D., "
    "Wierstra, D., Legg, S. ve Hassabis, D. (2015). Human-level control through deep reinforcement learning. "
    "*Nature*, 518(7540), 529–533. https://doi.org/10.1038/nature14236",
    "OpenStreetMap katkıcıları. (t.y.). *OpenStreetMap harita verisi* (Open Database License, ODbL). Erişim adresi: "
    "https://www.openstreetmap.org/copyright",
    "PyTorch. (t.y.). *PyTorch 2.11*. Erişim adresi: https://pytorch.org",
    "van Hasselt, H., Guez, A. ve Silver, D. (2016). Deep reinforcement learning with double Q-learning. "
    "*Proceedings of the AAAI Conference on Artificial Intelligence*, 30(1). https://doi.org/10.1609/aaai.v30i1.10295",
    "Varaiya, P. (2013). Max pressure control of a network of signalized intersections. *Transportation Research "
    "Part C: Emerging Technologies*, 36, 177–195. https://doi.org/10.1016/j.trc.2013.08.014",
    "Wei, H., Chen, C., Zheng, G., Wu, K., Gayah, V., Xu, K. ve Li, Z. (2019a). PressLight: Learning max pressure "
    "control to coordinate traffic signals in arterial network. *Proceedings of the 25th ACM SIGKDD International "
    "Conference on Knowledge Discovery & Data Mining (KDD ’19)*, 1290–1298. https://doi.org/10.1145/3292500.3330949",
    "Wei, H., Xu, N., Zhang, H., Zheng, G., Zang, X., Chen, C., Zhang, W., Zhu, Y., Xu, K. ve Li, Z. (2019b). CoLight: "
    "Learning network-level cooperation for traffic signal control. *Proceedings of the 28th ACM International "
    "Conference on Information and Knowledge Management (CIKM ’19)*, 1913–1922. https://doi.org/10.1145/3357384.3357902",
    "Zhang, L., Wu, Q., Shen, J., Lü, L., Du, B. ve Wu, J. (2022). Expression might be enough: Representing pressure "
    "and demand for reinforcement learning based traffic signal control. *Proceedings of the 39th International "
    "Conference on Machine Learning (ICML 2022)*, PMLR 162. https://proceedings.mlr.press/v162/zhang22ah.html",
]
for k in kaynaklar:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.line_spacing = 1.0
    pf.left_indent = Cm(1); pf.first_line_indent = Cm(-1)
    yaz(p, k)
P("Ağ geometrisi ve talep: Ağ dosyası OpenStreetMap verisinden türetilmiş ve SUMO netedit 1.26 ile "
  "düzenlenmiştir. Talep gerçek trafik sayımına dayanmaz, sentetiktir: eğitim talebi netedit ile elle "
  "tanımlanmış olasılıklı akışlardır (0–3000 s düşük, 3000–7000 s zirve, 7000–12000 s normal); final test "
  "profilleri bu talepten ana yol ve yan yol çarpanları uygulanarak üretilmiştir (Bölüm 8.1).", tek=True)

# --- Ekler
icindekiler_basligi("Ekler")
H("Ek A. Hiperparametreler (Kalkanlı Koridor DQN)", 2)
T("Kalkanlı Koridor DQN hiperparametreleri", [
    ["Parametre", "Değer"], ["Algoritma", "Double DQN, Huber kaybı, Adam"], ["Öğrenme oranı", "5·10⁻⁴"],
    ["İndirim faktörü (γ)", "0,95"], ["Deneyim belleği", "50.000"], ["Mini-batch", "64"],
    ["Hedef ağ güncellemesi", "her 1000 adımda"], ["Epsilon", "1,0 → 0,05, bölüm başına ×0,85"],
    ["Ağ", "2 gizli katman × 128 nöron"], ["Bölüm sayısı / uzunluğu", "30 bölüm × 19.000 s"],
    ["Karar aralığı / asgari yeşil", "10 s / 20 s"], ["Sarı süresi", "5 s"], ["Azami kırmızı (kalkan)", "90 s"],
    ["Açlık eşiği", "60 s"], ["Ödül ağırlıkları", "bekleme 1,0 · basınç 1,0 · açlık 1,0 · faz değiştirme 0,5"],
    ["Ödül ölçeği / kırpma", "0,1 / −10"]], [6, 9.5])

H("Ek B. Ana Eğitim Koşusunun Bölüm Değerleri", 2, yeni_sayfa=True)
egitim = [
    (1, "1,000", "106.604", "295,77", 14, "−0,4075", 984), (2, "0,850", "108.391", "230,06", 0, "−0,3295", 942),
    (3, "0,722", "108.938", "182,39", 33, "−0,2661", 760), (4, "0,614", "108.838", "167,06", 95, "−0,2484", 593),
    (5, "0,522", "109.930", "161,29", 91, "−0,2342", 437), (6, "0,444", "111.696", "147,35", 57, "−0,2048", 319),
    (7, "0,377", "111.834", "147,17", 69, "−0,2020", 277), (8, "0,321", "112.441", "142,95", 71, "−0,1961", 274),
    (9, "0,272", "113.652", "132,40", 59, "−0,1810", 256), (10, "0,232", "113.296", "141,48", 70, "−0,1884", 202),
    (11, "0,197", "114.706", "127,95", 34, "−0,1609", 152), (12, "0,167", "114.035", "135,02", 45, "−0,1660", 163),
    (13, "0,142", "114.733", "126,04", 30, "−0,1568", 97), (14, "0,121", "115.402", "111,91", 7, "−0,1351", 116),
    (15, "0,103", "115.394", "114,48", 13, "−0,1350", 107), (16, "0,087", "115.472", "117,74", 20, "−0,1373", 131),
    (17, "0,074", "116.101", "100,50", 2, "−0,1174", 89), (18, "0,063", "116.583", "106,60", 3, "−0,1254", 85),
    (19, "0,054", "115.934", "107,67", 16, "−0,1268", 121), (20, "0,050", "116.086", "104,46", 2, "−0,1207", 98),
    (21, "0,050", "116.221", "104,17", 3, "−0,1197", 100), (22, "0,050", "116.165", "103,74", 0, "−0,1187", 86),
    (23, "0,050", "115.900", "104,32", 0, "−0,1175", 52), (24, "0,050", "116.262", "102,16", 0, "−0,1175", 77),
    (25, "0,050", "115.841", "104,12", 0, "−0,1160", 86), (26, "0,050", "115.575", "107,46", 6, "−0,1207", 95),
    (27, "0,050", "116.315", "100,78", 0, "−0,1164", 101), (28, "0,050", "116.220", "101,21", 0, "−0,1163", 82),
    (29, "0,050", "116.088", "105,33", 0, "−0,1187", 58), (30, "0,050", "116.274", "98,55", 0, "−0,1117", 59)]
T("Ana eğitim koşusunun bölüm bölüm değerleri", [["Bölüm", "Epsilon", "Varan araç", "Ort. seyahat süresi (s)",
                                                 "Işınlanma", "Ort. ödül", "Kalkan müdahalesi"]] +
  [[str(x) for x in s] for s in egitim], [1.5, 1.8, 2.4, 3, 2, 2.3, 2.5],
  not_="Not: Seyahat süresi ağdaki tüm araçların ortalamasıdır. Eğitimde kalkan müdahalesi bölüm başına, ön ölçümdeki 23 "
       "ise ölçüm senaryosu başına sayılmıştır.")

H("Ek C. Terimler Sözlüğü", 2, yeni_sayfa=True)
T("Terimler sözlüğü", [["Terim", "Anlamı"],
    ["Pekiştirmeli öğrenme (RL)", "Ajanın deneme-yanılma ile ödülü en çoklayan davranışı öğrenmesi"],
    ["DQN / Double DQN", "Q değerlerini sinir ağıyla tahmin eden RL algoritması / aşırı iyimserliği azaltan sürümü"],
    ["Faz", "Trafik ışığında aynı anda yeşil yanan bağlantılar kümesi"],
    ["Basınç", "Kavşağa giren ve kavşaktan çıkan şeritlerdeki araç sayısı farkı"],
    ["Açlık", "Bir yönün bekleyen aracı olduğu hâlde uzun süre yeşil alamaması"],
    ["Kalkan", "Ajanın güvensiz kararını engelleyen kural katmanı"],
    ["Ablasyon", "Yöntemden tek bir parçayı çıkarıp etkisini ölçme deneyi"],
    ["Tohum (seed)", "Simülasyondaki rastgeleliği belirleyen sayı; farklı tohum = farklı trafik senaryosu"],
    ["Işınlanma", "SUMO’nun uzun süre takılan aracı zorla ileri taşıması"],
    ["Ofset", "Yeşil dalgada ardışık kavşakların yeşil başlangıçları arasındaki zaman kayması"],
    ["Giriş gecikmesi", "Aracın planlanan kalkışı ile ağa girebildiği an arasındaki süre (departDelay)"],
    ["Müdahale oranı", "Kalkanın ajanın kararını değiştirdiği sayı / toplam karar sayısı"],
    ["Holm düzeltmesi", "Aynı tabloda birden çok karşılaştırma yapıldığında p değerlerini şansa karşı düzelten yöntem"]],
  [4.5, 11])

H("Ek D. İzleme Paneli ve Sergi Görünümü", 2, yeni_sayfa=True)
P("Ara rapor değerlendirmesindeki isteğe bağlı öneri doğrultusunda iki görsel araç eklenmiştir. Bu araçlar ölçüm "
  "sonuçlarını değiştirmez.")
P("**İzleme paneli:** Talep profili (düşük / orta / yüksek) ve kontrol yöntemi (Kalkanlı Koridor DQN, DQL + güvenlik "
  "katmanı, yalnız kural, Max-Pressure, sabit, yeşil dalga vb.) seçilip simülasyon canlı başlatılır. Her kavşak için "
  "mevcut faz, kuyruklar, ajanın önerdiği eylem ve kalkanın uyguladığı eylem tabloda; ana ve yan yol gecikmeleri "
  "grafikte canlı gösterilir. İstenirse sumo-gui penceresi de açılır.")
P("**Sergi görünümü:** sumo-gui’de koridora gerçek yerler eklenmiştir. Her kavşağın üstünde adı yazılı bir tabela "
  "vardır; yakındaki bilinen yerler (Yeşilyurt AVM, CityMall AVM, Atakum Kentpark, Medical Park Hastanesi, Turgut "
  "Özal Öğrenci Yurdu, okullar, camiler, parklar, OMÜ kampüs yön tabelası) OpenStreetMap’teki gerçek bina "
  "şekilleriyle ve türlerine göre simgelerle çizilmiştir (Şekil 8 ve Şekil 9). SUMO ağı gerçek haritadan ~1 km kaymış olduğu "
  "için yerler haritaya doğrudan konmamıştır. Her SUMO kavşağı, Atatürk Bulvarı’nı kesen gerçek caddeyle "
  "eşleştirilmiş; her yer, gerçek yola göre konumu (yol boyunca uzaklık ve yola dik uzaklık) korunarak SUMO yoluna "
  "taşınmıştır. Hiçbir binanın SUMO yollarının üstüne binmediği ekran görüntüleriyle kontrol edilmiştir.")
S(GORSEL / "yesilyurt_avm_kavsak.png", "Sergi görünümü: Yeşilyurt AVM göbeği, Yeşilyurt AVM ve Atakum Kentpark (bina şekilleri © OpenStreetMap katkıcıları, ODbL)", 14)
S(GORSEL / "turgut_ozal_kavsak.png", "Sergi görünümü: Turgut Özal kavşağı ve Turgut Özal Öğrenci Yurdu (bina şekilleri © OpenStreetMap katkıcıları, ODbL)", 14)

H("Ek E. Yazılım ve Tekrarlanabilirlik", 2, yeni_sayfa=True)
P("Kaynak kod, SUMO ağ ve talep dosyaları, eğitilmiş ağırlıklar, ham sonuç CSV dosyaları, deney yapılandırması "
  "(koridor_olcumleri/deney_ayarlari.json) ve README proje deposunda yer almaktadır. Geliştirme ortamı Windows 10, "
  "Python 3.13 ve Eclipse SUMO 1.26.0’dır; bağımlılık sürümleri requirements.txt dosyasında sabitlenmiştir "
  "(numpy 2.3.5, torch 2.11.0, matplotlib 3.10.6, scipy 1.16.3, pytest 8.4.2, Pillow 12.0.0). Sonuçları üreten "
  "başlıca komutlar Tablo 25’te verilmiştir.")
T("Sonuçları yeniden üreten komutlar", [["Adım", "Komut"],
    ["Talep profilleri", "python arac_talepleri\\talep_profilleri.py"],
    ["Otomatik testler (36 test)", "python -m pytest testler -q"],
    ["Ek eğitim (örnek)", "python DQL_koridor\\train_koridor.py --run duz_t1 --train-seed 11 --route arac_talepleri/profil_orta.rou.xml --episodes 30"],
    ["Final test ölçümleri", "python koridor_olcumleri\\final_test.py --plan ana ablasyon egitim_tohumlari duzeltilmis_egitim --jobs 5"],
    ["İstatistik tabloları", "python analiz\\istatistik.py"],
    ["Işınlanma analizi", "python analiz\\isinlanma_analizi.py"],
    ["İzleme paneli", "python panel\\izleme_paneli.py"],
    ["Sergi görünümü", "python gorsel\\sergi_goster.py"],
    ["Rapor şekilleri ve bu belge", "python rapor_kaynaklari\\final_gorseller_olustur.py; python rapor_kaynaklari\\final_rapor_olustur.py"]],
  [4.5, 11])

# --- Ozgecmis
icindekiler_basligi("Özgeçmiş")
for satir in (f"Adı Soyadı\t: {OGRENCI}", "Yabancı Dil\t: ....................................", "Doğum Yeri ve Yılı\t: ............................../.................",
              "E-Posta\t: ................................................................"):
    p = doc.add_paragraph(); p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.tab_stops.add_tab_stop(Cm(4.5))
    p.add_run(satir)
p = doc.add_paragraph(); p.paragraph_format.line_spacing = 1.0
p.add_run("Eğitim ve Mesleki Geçmişi:").bold = True
for satir in ("2023–2027, Samsun Üniversitesi, " + FAKULTE + ", " + BOLUM + " Bölümü (lisans)",
              "......, .............................."):
    p = doc.add_paragraph(style="List Bullet"); p.paragraph_format.line_spacing = 1.0
    p.add_run(satir)

doc.core_properties.title = BASLIK
doc.core_properties.author = "Yılmaz Berat Ürün"
doc.save(CIKTI)
print("yazildi:", CIKTI)
