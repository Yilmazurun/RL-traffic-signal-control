"""Sergi posterleri, ucuncu seri (K-O): kilavuzun en kucuk puntolari (metin 18, baslik 25 pt),
sablon ogeleri korunarak farkli yerlesimler. Ortak yardimcilar sergi_posterleri2'den gelir.

Kullanim: py -3.12 poster/sergi_posterleri3.py [k l m n o] [--pdf-yok]
"""
import sys

import sergi_posterleri as sp
import sablon_doldur as sd
import sergi_posterleri2 as s2
from sergi_posterleri2 import (KucukPoster, X0, X1, TW, UST, DIK_ORAN, OZET, GIRIS, YONTEM, BULGU, GUVENLIK,
                               SONUC, TABLO2, TABLO2_YAZI, AKIS_YAZI, bolum, koridor, kavsak_bandi, kavsak_dikey,
                               egitim_cifti, tablo1, son)

AKIS_W, AKIS_H = 21.42, 4.06

# M'li posterler: OSM atfi (ODbL) ve uzun tesekkur
OSM = " ©\u00a0OpenStreetMap katkıcıları."
KORIDOR_OSM = s2.KORIDOR_YAZI + OSM
KAVSAK_OSM = s2.KAVSAK_YAZI + OSM
TESEKKUR_M = ("Projenin her aşamasında yol gösteren danışmanım Dr. Öğr. Üyesi Alper Talha KARADENİZ’e "
              "teşekkür ederim.")


def m_poster(sinif=KucukPoster, **k):
    p = sinif(**k)
    p.tesekkur = TESEKKUR_M
    return p


def akis_blok(p, x, y, w, olcek=1.0):
    """Sablon akisi + altinda sekil yazisi."""
    p.akis(x + 0.2, y + 0.05, olcek=olcek)
    y += AKIS_H * olcek + 0.35
    return p.sekil_yazi(x + 0.2, y, w - 0.2, AKIS_YAZI)


def tablo2(p, x, y, w, genislik=(2.1, 1.4, 1.1, 1.6)):
    y = p.sekil_yazi(x + 0.3, y, w - 0.3, TABLO2_YAZI, tablo=True)
    return p.tablo(x + 0.3, y, w - 0.5, TABLO2, genislik=list(genislik))


# ================================================================== K) sablon sirasi, koridor ortada
def poster_k():
    """Ust satir Ozet | Giris, tam genislik Yontem, tam genislik koridor, Bulgular (metin+tablo | iki kavsak),
    Sonuc | Tesekkur/Kaynakca."""
    p = KucukPoster()
    xs, cw = s2.sutunlar(2, ara=1.0)
    a = bolum(p, xs[0], UST, cw, "Özet", OZET)
    b = bolum(p, xs[1], UST, cw, "Giriş", GIRIS)
    y = bolum(p, X0, max(a, b), TW, "Materyal ve Yöntem", YONTEM)
    y = koridor(p, X0, y, TW)
    y = p.baslik(X0, y, TW, "Bulgular ve Tartışma")
    lw2 = 19.0
    rx2, rw2 = X0 + lw2 + 1.0, TW - lw2 - 1.0
    a = p.metin(X0 + 0.3, y, lw2 - 0.3, BULGU)
    a = tablo1(p, X0, a, lw2)
    b = kavsak_bandi(p, rx2, y, rw2, oran=0.62)
    y = max(a, b)
    lw3 = 18.8
    a = bolum(p, X0, y, lw3, "Sonuç ve Öneriler", SONUC)
    b = p.tesekkur_kaynakca(X0 + lw3 + 0.8, y + 0.1, TW - lw3 - 0.8, kaynak_pt=14)
    p.kontrol("alt", max(a, b))
    return son(p, "poster_K_koridor_ortada.pptx")


# ================================================================== L) iki esit sutun
def poster_l():
    """Iki esit sutun. Sol: Ozet, Giris, Yontem, akis, koridor, Sonuc. Sag: Bulgular, grafik, tablo,
    guvenlik, iki kavsak, Tesekkur/Kaynakca."""
    p = KucukPoster()
    xs, cw = s2.sutunlar(2, ara=1.0)
    a = bolum(p, xs[0], UST, cw, "Özet", OZET)
    a = bolum(p, xs[0], a, cw, "Giriş", GIRIS)
    a = bolum(p, xs[0], a, cw, "Materyal ve Yöntem", YONTEM)
    a = akis_blok(p, xs[0], a, cw, olcek=(cw - 0.4) / AKIS_W)
    a = koridor(p, xs[0], a, cw, cerceve=False)
    a = bolum(p, xs[0], a, cw, "Sonuç ve Öneriler", SONUC)
    b = bolum(p, xs[1], UST, cw, "Bulgular ve Tartışma", BULGU)
    b = p.grafik(xs[1], b - 0.2, cw, 11.5) + 0.2
    b = tablo1(p, xs[1], b, cw)
    b = p.metin(xs[1] + 0.3, b, cw - 0.3, GUVENLIK)
    b = kavsak_bandi(p, xs[1], b, cw, oran=0.66)
    b = p.tesekkur_kaynakca(xs[1], b + 0.1, cw, kaynak_pt=14)
    p.kontrol("alt", max(a, b))
    return son(p, "poster_L_iki_esit_sutun.pptx")


# ================================================================== M) satir satir, egitim egrileri
def poster_m():
    """Satirlar: Ozet | Giris; Yontem | koridor; Bulgular (metin + egitim egrileri | grafik + tablo);
    kavsak bandi (yazi sagda); Sonuc | Tesekkur/Kaynakca."""
    p = m_poster()
    xs, cw = s2.sutunlar(2, ara=1.0)
    a = bolum(p, xs[0], UST, cw, "Özet", OZET)
    b = bolum(p, xs[1], UST, cw, "Giriş", GIRIS)
    y = max(a, b)
    lw = 16.0
    rx, rw = X0 + lw + 1.0, TW - lw - 1.0
    a = bolum(p, X0, y, lw, "Materyal ve Yöntem", YONTEM)
    b = koridor(p, rx, y + 0.1, rw, cerceve=False, yazi=KORIDOR_OSM)
    y = p.baslik(X0, max(a, b), TW, "Bulgular ve Tartışma")
    a = p.metin(xs[0] + 0.3, y, cw - 0.3, BULGU)
    a = egitim_cifti(p, xs[0], a, cw, h=5.8)
    b = p.grafik(xs[1], y - 0.2, cw, 8.0) + 0.2
    b = tablo1(p, xs[1], b, cw)
    y = max(a, b)
    y = kavsak_bandi(p, X0, y, TW, oran=0.44, yazi_sag=11.0, yazi=KAVSAK_OSM)
    lw3 = 17.6
    a = bolum(p, X0, y, lw3, "Sonuç ve Öneriler", SONUC)
    b = p.tesekkur_kaynakca(X0 + lw3 + 0.8, y + 0.1, TW - lw3 - 0.8, kaynak_pt=14)
    p.kontrol("alt", max(a, b))
    return son(p, "poster_M_satir_duzeni.pptx")


# ================================================================== N) sagda dikey koridor seridi
def poster_n():
    """H'nin aynasi: sagda dikey koridor + Tesekkur/Kaynakca; solda Ozet|Giris, Yontem, Bulgular,
    grafik + tablo yan yana, iki kavsak, Sonuc."""
    p = KucukPoster()
    sw = 9.4
    sx = X1 - sw
    lw = sx - 0.9 - X0
    cw = (lw - 0.9) / 2
    s = p.baslik(sx, UST, sw, "Koridor")
    ih = (sw - 0.6) / DIK_ORAN
    p.kutu(sx, s - 0.1, sw, ih + 0.6)
    p.resim("koridor_dikey.png", sx + 0.3, s + 0.2, sw - 0.6, ih)
    s = p.sekil_yazi(sx + 0.1, s + ih + 0.7, sw - 0.1, "Turgut Özal → Batıpark, 10 ışıklı kavşak (SUMO, 40. dk).")
    a = bolum(p, X0, UST, cw, "Özet", OZET)
    b = bolum(p, X0 + cw + 0.9, UST, cw, "Giriş", GIRIS)
    y = bolum(p, X0, max(a, b), lw, "Materyal ve Yöntem", YONTEM)
    y = bolum(p, X0, y, lw, "Bulgular ve Tartışma", BULGU)
    a = p.grafik(X0, y - 0.2, cw, 10.2) + 0.2
    b = tablo1(p, X0 + cw + 0.6, y, cw - 0.3)
    b = p.metin(X0 + cw + 0.9, b, cw - 0.3, GUVENLIK)
    y = max(a, b)
    y = kavsak_bandi(p, X0, y, lw, oran=0.76, yazi_sag=8.0)
    y = bolum(p, X0, y, lw, "Sonuç ve Öneriler", SONUC)
    s = p.tesekkur_kaynakca(sx, s + 0.1, sw, kaynak_pt=14)
    p.kontrol("alt", max(y, s))
    return son(p, "poster_N_sag_dikey_koridor.pptx")


# ================================================================== O) sag gorsel sutunu, egitim egrileri
def poster_o():
    """Sol genis sutun: Ozet, Giris, Yontem + akis, Bulgular + tablo, Sonuc. Sag: iki kavsak alt alta,
    iki egitim egrisi, Tesekkur/Kaynakca."""
    p = KucukPoster()
    lw = 23.4
    rx, rw = X0 + lw + 1.0, TW - lw - 1.0
    a = bolum(p, X0, UST, lw, "Özet", OZET)
    a = bolum(p, X0, a, lw, "Giriş", GIRIS)
    a = bolum(p, X0, a, lw, "Materyal ve Yöntem", YONTEM)
    a = akis_blok(p, X0, a, lw, olcek=1.0)
    a = bolum(p, X0, a, lw, "Bulgular ve Tartışma", BULGU)
    a = tablo1(p, X0, a, lw)
    a = p.metin(X0 + 0.3, a, lw - 0.3, GUVENLIK)
    a = bolum(p, X0, a, lw, "Sonuç ve Öneriler", SONUC)
    b = kavsak_dikey(p, rx, UST, rw, oran=0.62)
    p.egitim_grafik(rx, b, rw, 5.6, "seyahat")
    p.egitim_grafik(rx, b + 5.8, rw, 5.6, "kalkan")
    b = p.sekil_yazi(rx + 0.2, b + 11.6, rw - 0.2, s2.EGITIM_YAZI)
    b = p.tesekkur_kaynakca(rx, b + 0.1, rw, kaynak_pt=14)
    p.kontrol("alt", max(a, b))
    return son(p, "poster_O_egitim_sutunu.pptx")


# ================================================================== M2) M, numarali kucuk basliklarla
class NumaraliPoster(KucukPoster):
    """Bolum basligi: lacivert dolu daire icinde numara + yaninda lacivert kalin baslik (25 pt), hap yok.
    cizgi=True ise numaradan sutun sonuna ince alt cizgi."""

    def __init__(self, cizgi=False):
        super().__init__()
        self.bolum_no = 0
        self.cizgi = cizgi

    def ayrac(self, x, y, w, renk=None, kalinlik=1.5):
        from pptx.dml.color import RGBColor
        from pptx.enum.shapes import MSO_CONNECTOR
        from pptx.util import Emu, Pt
        CM = sp.CM
        c = self.s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Emu(int(x * CM)), Emu(int(y * CM)),
                                        Emu(int((x + w) * CM)), Emu(int(y * CM)))
        c.line.color.rgb = RGBColor.from_string(renk or s2.LACI)
        c.line.width = Pt(kalinlik)

    def baslik(self, x, y, w, metin):
        from pptx.dml.color import RGBColor
        from pptx.enum.shapes import MSO_SHAPE
        from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
        from pptx.util import Emu, Pt
        CM = sp.CM
        self.bolum_no += 1
        d = 1.45
        if self.cizgi:
            self.ayrac(x + d / 2, y + d - 0.08, w - d / 2, renk=s2.BANT, kalinlik=2.25)
        k = self.s.shapes.add_shape(MSO_SHAPE.OVAL, Emu(int(x * CM)), Emu(int(y * CM)), Emu(int(d * CM)),
                                    Emu(int(d * CM)))
        k.fill.solid()
        k.fill.fore_color.rgb = RGBColor.from_string(s2.LACI)
        k.line.fill.background()
        k.shadow.inherit = False
        tf = k.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        pa = tf.paragraphs[0]
        pa.alignment = PP_ALIGN.CENTER
        r = pa.add_run()
        r.text = str(self.bolum_no)
        r.font.size, r.font.bold, r.font.name = Pt(s2.BPT - 3), True, "Arial"
        r.font.color.rgb = RGBColor(255, 255, 255)
        tb = self._kopya("TextBox 99")
        sd.yaz(tb, [f"**{metin}**"], boyut=s2.BPT, lnspc=s2.BPT * 1.2, renk=s2.LACI, hiza="l")
        th = s2.BPT * 1.2 / 72 * 2.54
        sd.konum(tb, x=x + d + 0.35, y=y + (d - th) / 2, w=w - d - 0.35, h=th)
        return y + d + 0.3


def _m2(p, ad, satir_ayrac=False, izgara=False, ust=UST, eh=None, gh=None, oran=None):
    """M duzeni; Yontem basligi tam genislik, koridor bu basligin altinda (cerceveli)."""
    xs, cw = s2.sutunlar(2, ara=1.0)

    def ayir(y):
        if satir_ayrac:
            p.ayrac(X0, y - 0.05, TW, renk=s2.BANT, kalinlik=1.5)
            return y + 0.15
        return y

    a = bolum(p, xs[0], ust, cw, "Özet", OZET)
    b = bolum(p, xs[1], ust, cw, "Giriş", GIRIS)
    y = ayir(max(a, b))
    lw = 16.0
    rx, rw = X0 + lw + 1.0, TW - lw - 1.0
    if izgara:
        # 2x2: Yontem Ozet sutununda, Sekil 1 Giris sutununda (ustu baslikla hizali)
        a = bolum(p, xs[0], y, cw, "Materyal ve Yöntem", YONTEM)
        b = koridor(p, xs[1], y + 0.15, cw, cerceve=False, yazi=KORIDOR_OSM)
    else:
        y = p.baslik(X0, y, TW, "Materyal ve Yöntem")
        a = p.metin(X0 + 0.3, y, lw - 0.3, YONTEM)
        b = koridor(p, rx, y + 0.15, rw, cerceve=False, yazi=KORIDOR_OSM)
    y = ayir(max(a, b))
    y = p.baslik(X0, y, TW, "Bulgular ve Tartışma")
    a = p.metin(xs[0] + 0.3, y, cw - 0.3, BULGU)
    a = egitim_cifti(p, xs[0], a, cw, h=eh or (5.8 if izgara else 4.8))
    b = p.grafik(xs[1], y - 0.2, cw, gh or (8.0 if izgara else 7.2)) + 0.2
    b = tablo1(p, xs[1], b, cw)
    y = max(a, b)
    y = kavsak_bandi(p, X0, y, TW, oran=oran or (0.44 if izgara else 0.40), yazi_sag=11.0, yazi=KAVSAK_OSM)
    lw3 = 17.0
    a = bolum(p, X0, y, lw3, "Sonuç ve Öneriler", SONUC)
    b = p.tesekkur_kaynakca(X0 + lw3 + 0.8, y + 0.1, TW - lw3 - 0.8, kaynak_pt=14)
    p.kontrol("alt", max(a, b))
    return son(p, ad)


def poster_m2():
    """2x2 izgara (Ozet | Giris, Yontem | Sekil 1), basliklar cizgisiz."""
    p = m_poster(NumaraliPoster, cizgi=False)
    yazarlar_hizala(p)
    return _m2(p, "poster_M2_numarali_basliklar.pptx", izgara=True)


def poster_m2s(eh=5.8, gh=9.0, oran=0.50, lw=17.0):
    """M2'nin 2x2 ust kismi aynen; Bulgular basligi yalniz sol sutunda Yontem metninin hemen altindan baslar,
    sagda grafik ve tablo dogrudan Sekil 1 yazisinin altina gelir (sutunlar arasinda bosluk kalmaz)."""
    p = m_poster(NumaraliPoster, cizgi=False)
    xs, cw = s2.sutunlar(2, ara=1.0)
    a = bolum(p, xs[0], UST, cw, "Özet", OZET)
    b = bolum(p, xs[1], UST, cw, "Giriş", GIRIS)
    y = max(a, b)
    # Yontem metni daralir, Sekil 1 sola dogru genisler (ustu 3. baslikla hizali)
    fx = X0 + lw + 0.8
    a = bolum(p, xs[0], y, lw, "Materyal ve Yöntem", YONTEM)
    b = koridor(p, fx, y + 0.15, X1 - fx, cerceve=False, yazi=KORIDOR_OSM)
    a = bolum(p, xs[0], a, cw, "Bulgular ve Tartışma", BULGU)
    a = egitim_cifti(p, xs[0], a, cw, h=eh)
    b = p.grafik(xs[1], b + 0.4, cw, gh) + 0.2
    b = tablo1(p, xs[1], b, cw)
    y = max(a, b)
    y = kavsak_bandi(p, X0, y, TW, oran=oran, yazi_sag=11.0, yazi=KAVSAK_OSM)
    lw3 = 17.0
    a = bolum(p, X0, y, lw3, "Sonuç ve Öneriler", SONUC)
    b = p.tesekkur_kaynakca(X0 + lw3 + 0.8, y + 0.1, TW - lw3 - 0.8, kaynak_pt=14)
    p.kontrol("alt", max(a, b))
    print(f"  sol={a:.2f} sag={b:.2f}")
    return son(p, "poster_M2s_bosluksuz.pptx")


def poster_m2b():
    """Basliklar cizgisiz, satirlar arasinda ince ayrac."""
    return _m2(m_poster(NumaraliPoster, cizgi=False), "poster_M2b_satir_ayracli.pptx", satir_ayrac=True)


def yazarlar_hizala(p, bant_y=None):
    """Yazarlar bandi: 'Yazarlar' ve isimler bandin icinde dikeyde ortali, 'Yazarlar' govde sol kenarinda,
    isimler 24 pt. bant_y verilirse bant oraya tasinir. Govdenin baslayacagi y'yi dondurur."""
    s = p.s
    bant = sd.sekil(s, "Group 8")
    if bant_y is not None:
        bant.top = int(bant_y * sp.CM)
    by, bh = bant.top / sp.CM, bant.height / sp.CM
    for ad, x, w in (("TextBox 78", sp.X0, 4.0), ("TextBox 79", sp.X0 + 3.25 + 1.2, sp.X1 - sp.X0 - 4.45)):
        k = sd.sekil(s, ad)
        bp = k._element.txBody.find(sp.A + "bodyPr")
        for ch in list(bp):
            bp.remove(ch)
        bp.set("anchor", "ctr")
        for ln in list(k._element.txBody.iter(sp.A + "lnSpc")):
            ln.getparent().remove(ln)
        sd.konum(k, x=x, y=by, w=w, h=bh)
    for r in sd.sekil(s, "TextBox 79")._element.txBody.iter(sp.A + "rPr"):
        r.set("sz", "2400")
    return by + bh + 0.75


# ================================================================== M2t) M2 + 3 satirlik baslik, hizali Yazarlar bandi
BASLIK_3 = ["BATIPARK–TURGUT ÖZAL HATTINDA", "PEKİŞTİRMELİ ÖĞRENME İLE", "TRAFİK IŞIĞI KONTROLÜ"]


class UcSatirBaslikPoster(NumaraliPoster):
    """Baslik 3 satir (48 pt); baslik ve universite satirlari logonun sagindaki alana ortalanir,
    Yazarlar bandi asagi kayar; bant icindeki yazilar dikeyde ortalanir ve govde sol kenariyla hizalanir."""
    BAS_X, BAS_W = 7.7, sp.X1 - 7.7
    SATIRLAR = BASLIK_3
    BAS_Y = 4.75

    def __init__(self, **k):
        super().__init__(**k)
        from pptx.util import Pt
        s = self.s
        orta = self.BAS_X + self.BAS_W / 2
        # universite / fakulte satirlari
        u = sd.sekil(s, "TextBox 101")
        sd.konum(u, x=orta - u.width / sp.CM / 2)
        # baslik
        tb = sd.sekil(s, "TextBox 73")
        sd.yaz(tb, [f"**{b}**" for b in self.SATIRLAR], boyut=48, lnspc=52)
        bh = len(self.SATIRLAR) * 52 / 72 * 2.54
        sd.konum(tb, x=self.BAS_X, y=self.BAS_Y, w=self.BAS_W, h=bh)
        # Yazarlar bandi
        self.ust = yazarlar_hizala(self, self.BAS_Y + bh + 0.1)

def poster_m2t():
    """M2 (2x2, numarali basliklar) + 3 satirlik baslik ve hizali Yazarlar bandi."""
    p = m_poster(UcSatirBaslikPoster, cizgi=False)
    return _m2(p, "poster_M2t_uc_satir_baslik.pptx", izgara=True, ust=p.ust, eh=5.4, gh=7.6, oran=0.42)


# ================================================================== M2u) M2 + raporun tam adi (sablon duzeni)
TAM_AD = "SAMSUN BATIPARK–ENGİZ KORİDORUNDA PEKİŞTİRMELİ ÖĞRENME İLE TRAFİK IŞIĞI KONTROLÜ"


class TamAdPoster(UcSatirBaslikPoster):
    """Sablon duzeni korunur; tam ad 3 satir, sayfaya ortali. Ilk satir kisa (logonun yaninda),
    uzun satir logonun altina denk gelir."""
    SATIRLAR = ["SAMSUN BATIPARK–ENGİZ", "KORİDORUNDA PEKİŞTİRMELİ ÖĞRENME", "İLE TRAFİK IŞIĞI KONTROLÜ"]
    BAS_X, BAS_W = sp.X0, sp.X1 - sp.X0
    BAS_Y = 4.85


def poster_m2u():
    p = m_poster(TamAdPoster, cizgi=False)
    return _m2(p, "poster_M2u_tam_ad.pptx", izgara=True, ust=p.ust, eh=5.4, gh=7.6, oran=0.42)


# ================================================================== M2e) ornek postere benzer esnek tasarim
KPI = [("%22", "düşük trafikte daha kısa koridor süresi"),
       ("%32", "orta trafikte kazanç (düzeltilmiş eğitimle)"),
       ("0", "sarısız geçiş ve acil duruş"),
       ("10", "ışıklı kavşakta 10 öğrenen ajan")]


class EsnekPoster(NumaraliPoster):
    """Logo + universite satirlari sablondaki gibi; altinda tam genislik baslik, isim satiri (bant yok),
    lacivert one cikan sayilar bandi."""
    SATIRLAR = ["SAMSUN BATIPARK–ENGİZ KORİDORUNDA", "PEKİŞTİRMELİ ÖĞRENME İLE", "TRAFİK IŞIĞI KONTROLÜ"]

    def __init__(self, kpi="bant", **k):
        """kpi: 'bant' (tek lacivert bant), 'kart' (ayri acik mavi kartlar) veya None."""
        super().__init__(**k)
        from pptx.dml.color import RGBColor
        from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
        from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
        from pptx.util import Emu, Pt
        CM = sp.CM
        s = self.s
        for ad in ("Group 8", "TextBox 78"):
            sh = sd.sekil(s, ad)
            sh._element.getparent().remove(sh._element)
        # bolum satiri
        tb = self._kopya("TextBox 100")
        sd.yaz(tb, ["Yazılım Mühendisliği Bölümü"], boyut=18, lnspc=22, renk="555555", hiza="ctr")
        u = sd.sekil(s, "TextBox 101")
        sd.konum(tb, x=u.left / CM, y=4.85, w=u.width / CM, h=0.8)
        # baslik: logonun altinda tam genislik
        y = 7.1
        tb = sd.sekil(s, "TextBox 73")
        sd.yaz(tb, [f"**{b}**" for b in self.SATIRLAR], boyut=48, lnspc=52)
        bh = len(self.SATIRLAR) * 52 / 72 * 2.54
        sd.konum(tb, x=sp.X0, y=y, w=sp.X1 - sp.X0, h=bh)
        y += bh + 0.25
        # isimler (bant yerine koyu yazi)
        tb = sd.sekil(s, "TextBox 79")
        sd.yaz(tb, [f"**{sp.YAZARLAR}**"], boyut=24, renk="1F2A37", hiza="ctr")
        bp = tb._element.txBody.find(sp.A + "bodyPr")
        for ch in list(bp):
            bp.remove(ch)
        sd.konum(tb, x=sp.X0, y=y, w=sp.X1 - sp.X0, h=1.1)
        y += 1.1 + 0.45
        # one cikan sayilar
        if kpi is None:
            self.ust = y + 0.2
            return
        h = 3.8
        ara = 0.6 if kpi == "kart" else 0.0
        hw = ((sp.X1 - sp.X0) - ara * (len(KPI) - 1)) / len(KPI)
        if kpi == "bant":
            bant = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(int(sp.X0 * CM)), Emu(int(y * CM)),
                                      Emu(int((sp.X1 - sp.X0) * CM)), Emu(int(h * CM)))
            bant.adjustments[0] = 0.12
            bant.fill.solid()
            bant.fill.fore_color.rgb = RGBColor.from_string(s2.LACI)
            bant.line.fill.background()
            bant.shadow.inherit = False
        for i, (sayi, ac) in enumerate(KPI):
            x = sp.X0 + i * (hw + ara)
            if kpi == "kart":
                kk = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Emu(int(x * CM)), Emu(int(y * CM)),
                                        Emu(int(hw * CM)), Emu(int(h * CM)))
                kk.adjustments[0] = 0.10
                kk.fill.solid()
                kk.fill.fore_color.rgb = RGBColor.from_string("EAF2FA")
                kk.line.color.rgb = RGBColor.from_string(s2.BANT)
                kk.line.width = Pt(1.5)
                kk.shadow.inherit = False
                renk_s, renk_a = ("E07B1F" if i == 2 else s2.LACI), "333333"
            else:
                if i:
                    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Emu(int(x * CM)), Emu(int((y + 0.5) * CM)),
                                               Emu(int(x * CM)), Emu(int((y + h - 0.5) * CM)))
                    c.line.color.rgb = RGBColor(0x5F, 0x8F, 0xBF)
                    c.line.width = Pt(1)
                renk_s, renk_a = ("F28C28" if i == 2 else "FFFFFF"), "DCE8F4"
            for yy, hh, metin, pt, kalin, renk in ((y + 0.15, 1.75, sayi, 44, True, renk_s),
                                                    (y + 1.9, 1.65, ac, 18, False, renk_a)):
                kt = s.shapes.add_textbox(Emu(int((x + 0.2) * CM)), Emu(int(yy * CM)), Emu(int((hw - 0.4) * CM)),
                                          Emu(int(hh * CM)))
                tf = kt.text_frame
                tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
                tf.vertical_anchor = MSO_ANCHOR.MIDDLE
                tf.word_wrap = True
                pa = tf.paragraphs[0]
                pa.alignment = PP_ALIGN.CENTER
                r = pa.add_run()
                r.text = metin
                r.font.size, r.font.bold, r.font.name = Pt(pt), kalin, "Arial"
                r.font.color.rgb = RGBColor.from_string(renk)
        self.ust = y + h + 0.7


def kavsak_cifti(p, x, y, w, oran=0.75, yazi=KAVSAK_OSM):
    """(a) gobek ve (b) uc yol yan yana, cercevesiz; altinda sekil yazisi."""
    iw = (w - 0.4) / 2
    ih = iw * oran
    p.resim("gobek.png", x, y, iw, ih)
    p.harf(x + 0.25, y + 0.25, "a")
    p.resim("uc_yol.png", x + iw + 0.4, y, iw, ih)
    p.harf(x + iw + 0.65, y + 0.25, "b")
    return p.sekil_yazi(x + 0.1, y + ih + 0.3, w - 0.1, yazi)


def kaynakca_bolum(p, x, y, w, kaynak_pt=15):
    """Numarali 'Kaynakca' bolumu; altinda tesekkur cumlesi (ornek posterdeki gibi)."""
    y = p.baslik(x, y, w, "Kaynakça")
    satirlar = [f"{i}. {k}" for i, k in enumerate(s2.KAYNAKCA, 1)]
    n = sum(sd.satir_say(k, kaynak_pt, w - 0.3) for k in satirlar)
    tb = p._kopya("TextBox 98")
    sd.yaz(tb, satirlar, boyut=kaynak_pt, lnspc=kaynak_pt * 1.2, hiza="l")
    hh = n * kaynak_pt * 1.2 / 72 * 2.54
    sd.konum(tb, x=x + 0.3, y=y, w=w - 0.3, h=hh)
    y += hh + 0.5
    return p.metin(x + 0.3, y, w - 0.3, p.tesekkur, hiza="l")


def poster_m2e(gh=8.4, oran=0.70):
    """Ornek postere benzer: tam genislik baslik, isim satiri, sayilar bandi; 2x2 ust duzen (M2);
    Bulgular basligi sol sutunda, sagda iki kavsak + tablo; Sonuc | 6 Kaynakca."""
    p = m_poster(EsnekPoster, cizgi=False)
    xs, cw = s2.sutunlar(2, ara=1.0)
    ust = p.ust
    a = bolum(p, xs[0], ust, cw, "Özet", OZET)
    b = bolum(p, xs[1], ust, cw, "Giriş", GIRIS)
    y = max(a, b)
    a = bolum(p, xs[0], y, cw, "Materyal ve Yöntem", YONTEM)
    b = koridor(p, xs[1], y + 0.15, cw, cerceve=False, yazi=KORIDOR_OSM)
    y = max(a, b)
    a = bolum(p, xs[0], y, cw, "Bulgular ve Tartışma", BULGU)
    a = p.grafik(xs[0], a - 0.2, cw, gh) + 0.2
    b = kavsak_cifti(p, xs[1], y + 0.15, cw, oran=oran)
    b = tablo1(p, xs[1], b, cw)
    y = max(a, b)
    a = bolum(p, xs[0], y, cw, "Sonuç ve Öneriler", SONUC)
    b = kaynakca_bolum(p, xs[1], y, cw, kaynak_pt=14)
    p.kontrol("alt", max(a, b))
    print(f"  sol={a:.2f} sag={b:.2f}")
    return son(p, "poster_M2e_esnek.pptx")


# ================================================================== esnek tasarim yardimcilari
YONTEM_KISA = ("Koridor OpenStreetMap’ten SUMO’ya aktarıldı; her kavşakta bir **Double DQN** ajanı "
               "(Python, PyTorch, TraCI) ışığı yönetir.")
ADIMLAR = [("Ağ ve talep", "OSM → SUMO ağı; düşük, orta ve yüksek sentetik talep."),
           ("Durum ve eylem", "Duran/hareketli araç, kırmızı yaşı, komşu kuyruk; 10 s’de bir 3 yeşil fazdan biri."),
           ("Kalkanlı eğitim", "≥90 s kırmızıda bekleyen araç varsa kalkan kararı değiştirir; 10 ajan, 30 bölüm."),
           ("Final test", "3 trafik profili × 10 test senaryosu; %95 GA ve Holm düzeltmesi.")]
AJAN = [("Ağ", "2×128 nöronlu Double DQN"),
        ("Eylem", "3 yeşil fazdan biri; en az 20 s yeşil, 5 s sarı"),
        ("Ödül", "bekleme + basınç + açlık"),
        ("Kalkan", "≥90 s kırmızı + bekleyen araç → yeşil")]
SONUC_MADDE = ["Düşük trafikte koridor süresi %22, ağ geneli gecikme %64 azaldı.",
               "Sarısız geçiş ve acil duruş yok; kalkan müdahalesi %1,2–4,8.",
               "Sınır: talep sentetik, sonuçlar simülasyondur.",
               "Öneri: gerçek sayımla talep kalibrasyonu, sergide bekleyen aracın canlı gösterimi."]


def _kutu_yazi(p, x, y, w, h, metin, pt=18, kalin=False, renk="333333", hiza="l", orta=True):
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.util import Emu, Pt
    CM = sp.CM
    kt = p.s.shapes.add_textbox(Emu(int(x * CM)), Emu(int(y * CM)), Emu(int(w * CM)), Emu(int(h * CM)))
    tf = kt.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE if orta else MSO_ANCHOR.TOP
    tf.word_wrap = True
    pa = tf.paragraphs[0]
    pa.alignment = {"l": PP_ALIGN.LEFT, "ctr": PP_ALIGN.CENTER}[hiza]
    r = pa.add_run()
    r.text = metin
    r.font.size, r.font.bold, r.font.name = Pt(pt), kalin, "Arial"
    r.font.color.rgb = RGBColor.from_string(renk)
    return kt


def _daire(p, x, y, d, metin, dolgu=None):
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.util import Emu, Pt
    CM = sp.CM
    k = p.s.shapes.add_shape(MSO_SHAPE.OVAL, Emu(int(x * CM)), Emu(int(y * CM)), Emu(int(d * CM)), Emu(int(d * CM)))
    k.fill.solid()
    k.fill.fore_color.rgb = RGBColor.from_string(dolgu or s2.LACI)
    k.line.fill.background()
    k.shadow.inherit = False
    tf = k.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    pa = tf.paragraphs[0]
    pa.alignment = PP_ALIGN.CENTER
    r = pa.add_run()
    r.text = metin
    r.font.size, r.font.bold, r.font.name = Pt(20), True, "Arial"
    r.font.color.rgb = RGBColor(255, 255, 255)


def _kart(p, x, y, w, h, dolgu="EAF2FA", cizgi=None):
    p.kutu(x, y, w, h, dolgu=dolgu, cizgi=cizgi, yuvarlak=0.08)


def adim_kartlari(p, x, y, w, sutun=2, ara=0.5):
    """Ornekteki gibi numarali adim kartlari (acik mavi zemin, lacivert daire, kalin baslik + 18 pt aciklama)."""
    kw = (w - ara * (sutun - 1)) / sutun
    d = 1.5
    tw = kw - d - 0.9
    satir = [ADIMLAR[i:i + sutun] for i in range(0, len(ADIMLAR), sutun)]
    no = 0
    for sat in satir:
        n = max(sd.satir_say(a, 18, tw) for _, a in sat)
        kh = 0.35 + 0.85 + n * s2.SATIR + 0.35
        for j, (bas, ac) in enumerate(sat):
            no += 1
            kx = x + j * (kw + ara)
            _kart(p, kx, y, kw, kh)
            _daire(p, kx + 0.35, y + (kh - d) / 2, d, str(no))
            _kutu_yazi(p, kx + d + 0.6, y + 0.3, tw, 0.85, bas, pt=20, kalin=True, renk=s2.LACI, orta=False)
            tb = p._kopya("TextBox 100")
            sd.yaz(tb, [ac], boyut=18, lnspc=s2.LN, hiza="l")
            sd.konum(tb, x=kx + d + 0.6, y=y + 1.15, w=tw, h=n * s2.SATIR)
        y += kh + ara
    return y - ara + 0.4


def ajan_paneli(p, x, y, w):
    """Ornekteki 'Puanlama modeli' paneline karsilik: beyaz kart, ince cerceve, kalin etiketli satirlar."""
    ic = w - 0.9
    sat = [f"**{a}:** {b}" for a, b in AJAN]
    n = sum(sd.satir_say(f"{a}: {b}", 18, ic) for a, b in AJAN)
    h = 0.35 + 1.0 + n * s2.SATIR + 0.25 * (len(AJAN) - 1) + 0.4
    _kart(p, x, y, w, h, dolgu="FFFFFF", cizgi=s2.BANT)
    _kutu_yazi(p, x + 0.45, y + 0.3, ic, 0.9, "Ajan tasarımı", pt=22, kalin=True, renk=s2.LACI, orta=False)
    yy = y + 1.35
    for s_ in sat:
        yy = p.metin(x + 0.45, yy, ic, s_, hiza="l") - 0.05
    return y + h + 0.4


def maddeler(p, x, y, w, liste, girinti=0.6):
    """Madde isaretli liste; asili girinti ile alt satirlar metnin altina hizalanir."""
    for m in liste:
        tb = p._kopya("TextBox 100")
        sd.yaz(tb, ["•\t" + m], boyut=18, lnspc=s2.LN, hiza="l")
        ppr = tb._element.txBody.find(sp.A + "p").find(sp.A + "pPr")
        ppr.set("marL", str(int(girinti * sp.CM)))
        ppr.set("indent", str(-int(girinti * sp.CM)))
        n = sd.satir_say(m, 18, w - 0.3 - girinti)
        h = n * s2.SATIR
        sd.konum(tb, x=x + 0.3, y=y, w=w - 0.3, h=h)
        y += h + 0.2
    return y + 0.1


# ================================================================== M2f) adim kartlari + ajan paneli
def poster_m2f(gh=7.6):
    p = m_poster(EsnekPoster, kpi="bant", cizgi=False)
    xs, cw = s2.sutunlar(2, ara=1.0)
    a = bolum(p, xs[0], p.ust, cw, "Özet", OZET)
    b = bolum(p, xs[1], p.ust, cw, "Giriş", GIRIS)
    y = p.baslik(X0, max(a, b), TW, "Materyal ve Yöntem")
    y = p.metin(X0 + 0.3, y, TW - 0.3, YONTEM_KISA)
    lw = 25.0
    a = adim_kartlari(p, X0, y, lw)
    b = ajan_paneli(p, X0 + lw + 0.6, y, TW - lw - 0.6)
    y = max(a, b)
    a = bolum(p, xs[0], y, cw, "Bulgular ve Tartışma", BULGU)
    a = tablo1(p, xs[0], a, cw)
    b = koridor(p, xs[1], y + 0.15, cw, cerceve=False, yazi=KORIDOR_OSM)
    y = max(a, b)
    a = p.baslik(xs[0], y, cw, "Sonuç ve Öneriler")
    a = maddeler(p, xs[0], a, cw, SONUC_MADDE)
    b = kaynakca_bolum(p, xs[1], y, cw, kaynak_pt=14)
    p.kontrol("alt", max(a, b))
    print(f"  sol={a:.2f} sag={b:.2f}")
    return son(p, "poster_M2f_adim_kartlari.pptx")


# ================================================================== M2g) sagda dikey koridor seridi
def poster_m2g(gh=9.5):
    p = m_poster(EsnekPoster, kpi=None, cizgi=False)
    sw = 12.0
    sx = X1 - sw
    lw = sx - 1.0 - X0
    # sag serit: dikey koridor
    ih = sw / DIK_ORAN
    p.resim("koridor_dikey.png", sx, p.ust + 0.15, sw, ih, kenar=False)
    s_ = p.sekil_yazi(sx + 0.1, p.ust + 0.15 + ih + 0.3, sw - 0.1,
                      "Turgut Özal → Batıpark, 10 ışıklı kavşak (SUMO, 40. dk)." + OSM)
    a = bolum(p, X0, p.ust, lw, "Özet", OZET)
    a = bolum(p, X0, a, lw, "Giriş", GIRIS)
    a = bolum(p, X0, a, lw, "Materyal ve Yöntem", YONTEM)
    a = bolum(p, X0, a, lw, "Bulgular ve Tartışma", BULGU)
    gw = (lw - 0.8) / 2
    g = p.grafik(X0, a - 0.2, gw, gh) + 0.2
    t_ = tablo1(p, X0 + gw + 0.8, a, gw)
    y = max(g, t_, s_)
    xs, cw = s2.sutunlar(2, ara=1.0)
    a = p.baslik(xs[0], y, cw, "Sonuç ve Öneriler")
    a = maddeler(p, xs[0], a, cw, SONUC_MADDE)
    b = kaynakca_bolum(p, xs[1], y, cw, kaynak_pt=14)
    p.kontrol("alt", max(a, b))
    print(f"  sol={a:.2f} sag={b:.2f} serit={s_:.2f}")
    return son(p, "poster_M2g_dikey_serit.pptx")


# ================================================================== M2h) kart sayilar, kavsaklar solda
def poster_m2h(gh=7.4, oran=0.6):
    p = m_poster(EsnekPoster, kpi="kart", cizgi=False)
    xs, cw = s2.sutunlar(2, ara=1.0)
    a = bolum(p, xs[0], p.ust, cw, "Özet", OZET)
    b = bolum(p, xs[1], p.ust, cw, "Giriş", GIRIS)
    y = max(a, b)
    a = bolum(p, xs[0], y, cw, "Materyal ve Yöntem", YONTEM)
    b = koridor(p, xs[1], y + 0.15, cw, cerceve=False, yazi=KORIDOR_OSM)
    y = max(a, b)
    a = bolum(p, xs[0], y, cw, "Bulgular ve Tartışma", BULGU)
    a = kavsak_cifti(p, xs[0], a, cw, oran=oran)
    b = p.grafik(xs[1], y + 0.1, cw, gh) + 0.2
    b = tablo1(p, xs[1], b, cw)
    y = max(a, b)
    a = p.baslik(xs[0], y, cw, "Sonuç ve Öneriler")
    a = maddeler(p, xs[0], a, cw, SONUC_MADDE)
    b = kaynakca_bolum(p, xs[1], y, cw, kaynak_pt=14)
    p.kontrol("alt", max(a, b))
    print(f"  sol={a:.2f} sag={b:.2f}")
    return son(p, "poster_M2h_kart_sayilar.pptx")


if __name__ == "__main__":
    fonk = {"k": poster_k, "l": poster_l, "m": poster_m, "m2": poster_m2, "m2b": poster_m2b, "m2s": poster_m2s, "m2t": poster_m2t, "m2u": poster_m2u, "m2e": poster_m2e, "m2f": poster_m2f, "m2g": poster_m2g, "m2h": poster_m2h, "n": poster_n, "o": poster_o}
    secim = [a.lower() for a in sys.argv[1:] if not a.startswith("-")] or list(fonk)
    yollar = [fonk[k]() for k in secim]
    if "--pdf-yok" not in sys.argv:
        sp.disa_aktar(yollar)
