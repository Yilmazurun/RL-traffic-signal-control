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
    return _m2(m_poster(NumaraliPoster, cizgi=False), "poster_M2_numarali_basliklar.pptx", izgara=True)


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


# ================================================================== M2t) M2 + 3 satirlik baslik, hizali Yazarlar bandi
BASLIK_3 = ["BATIPARK–TURGUT ÖZAL HATTINDA", "PEKİŞTİRMELİ ÖĞRENME İLE", "TRAFİK IŞIĞI KONTROLÜ"]


class UcSatirBaslikPoster(NumaraliPoster):
    """Baslik 3 satir (48 pt); baslik ve universite satirlari logonun sagindaki alana ortalanir,
    Yazarlar bandi asagi kayar; bant icindeki yazilar dikeyde ortalanir ve govde sol kenariyla hizalanir."""
    BAS_X, BAS_W = 7.7, sp.X1 - 7.7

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
        sd.yaz(tb, [f"**{b}**" for b in BASLIK_3], boyut=48, lnspc=52)
        bh = 3 * 52 / 72 * 2.54
        sd.konum(tb, x=self.BAS_X, y=4.75, w=self.BAS_W, h=bh)
        # Yazarlar bandi
        bant = sd.sekil(s, "Group 8")
        eski = bant.top / sp.CM
        yeni = 4.75 + bh + 0.1
        bant.top = int(yeni * sp.CM)
        bh_ = bant.height / sp.CM
        self.ust = yeni + bh_ + 0.75
        for ad, x, w in (("TextBox 78", sp.X0, 4.0), ("TextBox 79", sp.X0 + 3.25 + 1.2, sp.X1 - sp.X0 - 4.45)):
            k = sd.sekil(s, ad)
            bp = k._element.txBody.find(sp.A + "bodyPr")
            for ch in list(bp):
                bp.remove(ch)
            bp.set("anchor", "ctr")
            for ln in k._element.txBody.iter(sp.A + "lnSpc"):
                ln.getparent().remove(ln)
            sd.konum(k, x=x, y=yeni, w=w, h=bh_)
        for r in sd.sekil(s, "TextBox 79")._element.txBody.iter(sp.A + "rPr"):
            r.set("sz", "2400")


def poster_m2t():
    """M2 (2x2, numarali basliklar) + 3 satirlik baslik ve hizali Yazarlar bandi."""
    p = m_poster(UcSatirBaslikPoster, cizgi=False)
    return _m2(p, "poster_M2t_uc_satir_baslik.pptx", izgara=True, ust=p.ust, eh=5.4, gh=7.6, oran=0.42)


if __name__ == "__main__":
    fonk = {"k": poster_k, "l": poster_l, "m": poster_m, "m2": poster_m2, "m2b": poster_m2b, "m2s": poster_m2s, "m2t": poster_m2t, "n": poster_n, "o": poster_o}
    secim = [a.lower() for a in sys.argv[1:] if not a.startswith("-")] or list(fonk)
    yollar = [fonk[k]() for k in secim]
    if "--pdf-yok" not in sys.argv:
        sp.disa_aktar(yollar)
