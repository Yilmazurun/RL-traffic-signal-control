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
def poster_m(sinif=KucukPoster, ad="poster_M_satir_duzeni.pptx", cerceve=False):
    """Satirlar: Ozet | Giris; Yontem | koridor; Bulgular (metin + egitim egrileri | grafik + tablo);
    kavsak bandi (yazi sagda); Sonuc | Tesekkur/Kaynakca."""
    p = sinif()
    xs, cw = s2.sutunlar(2, ara=1.0)
    a = bolum(p, xs[0], UST, cw, "Özet", OZET)
    b = bolum(p, xs[1], UST, cw, "Giriş", GIRIS)
    y = max(a, b)
    lw = 16.0
    rx, rw = X0 + lw + 1.0, TW - lw - 1.0
    a = bolum(p, X0, y, lw, "Materyal ve Yöntem", YONTEM)
    b = koridor(p, rx, y if cerceve else y + 0.1, rw, cerceve=cerceve)
    y = p.baslik(X0, max(a, b), TW, "Bulgular ve Tartışma")
    a = p.metin(xs[0] + 0.3, y, cw - 0.3, BULGU)
    a = egitim_cifti(p, xs[0], a, cw, h=5.8)
    b = p.grafik(xs[1], y - 0.2, cw, 8.0) + 0.2
    b = tablo1(p, xs[1], b, cw)
    y = max(a, b)
    y = kavsak_bandi(p, X0, y, TW, oran=0.44, yazi_sag=11.0)
    lw3 = 17.6
    a = bolum(p, X0, y, lw3, "Sonuç ve Öneriler", SONUC)
    b = p.tesekkur_kaynakca(X0 + lw3 + 0.8, y + 0.1, TW - lw3 - 0.8, kaynak_pt=14)
    p.kontrol("alt", max(a, b))
    return son(p, ad)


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
    """Bolum basligi: lacivert dolu daire icinde numara + yaninda lacivert kalin baslik (25 pt), hap yok."""

    def __init__(self):
        super().__init__()
        self.bolum_no = 0

    def baslik(self, x, y, w, metin):
        from pptx.dml.color import RGBColor
        from pptx.enum.shapes import MSO_SHAPE
        from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
        from pptx.util import Emu, Pt
        CM = sp.CM
        self.bolum_no += 1
        d = 1.45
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


def poster_m2():
    return poster_m(NumaraliPoster, "poster_M2_numarali_basliklar.pptx", cerceve=True)


if __name__ == "__main__":
    fonk = {"k": poster_k, "l": poster_l, "m": poster_m, "m2": poster_m2, "n": poster_n, "o": poster_o}
    secim = [a.lower() for a in sys.argv[1:] if not a.startswith("-")] or list(fonk)
    yollar = [fonk[k]() for k in secim]
    if "--pdf-yok" not in sys.argv:
        sp.disa_aktar(yollar)
