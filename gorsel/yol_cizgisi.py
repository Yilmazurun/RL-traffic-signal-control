"""Yol orta cizgisi ve (s, d) yol koordinati yardimcilari (OSM ve SUMO icin ortak)."""
import math
import numpy as np


def yogunlastir(cizgi, adim=5.0):
    out = []
    for a, b in zip(cizgi, cizgi[1:]):
        n = max(1, int(math.dist(a, b) / adim))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    out.append(tuple(cizgi[-1]))
    return out


def orta_cizgi(parcalar, eksen, bin_m=15.0):
    """Tum serit noktalarini eksen yonunde kutulara bolup ortalar (iki yonlu yolu tek cizgiye indirir).
    eksen: birim vektor; s bu eksende artan yonde olcULUR (OSM ve SUMO'da ayni eksen verilmeli)."""
    pts = np.array([p for c in parcalar for p in yogunlastir(c)])
    u = np.asarray(eksen, float); u /= np.linalg.norm(u)
    proj = pts @ u
    kutular = np.floor((proj - proj.min()) / bin_m).astype(int)
    orta = [pts[kutular == k].mean(0) for k in np.unique(kutular)]
    return np.array(orta)


def yay_uzunluklari(cizgi):
    return np.concatenate([[0], np.cumsum(np.hypot(*np.diff(cizgi, axis=0).T))])


def yol_koordinati(cizgi, p):
    p = np.asarray(p, float)
    S = yay_uzunluklari(cizgi)
    best = None
    for i, (a, b) in enumerate(zip(cizgi, cizgi[1:])):
        ab = b - a
        L2 = float(ab @ ab)
        if L2 == 0:
            continue
        t = float(np.clip((p - a) @ ab / L2, 0, 1))
        q = a + t * ab
        dist = float(np.hypot(*(p - q)))
        if best is None or dist < best[0]:
            cross = ab[0] * (p - a)[1] - ab[1] * (p - a)[0]
            best = (dist, S[i] + t * math.sqrt(L2), math.copysign(dist, cross))
    return best[1], best[2]


def noktaya_cevir(cizgi, s, d):
    S = yay_uzunluklari(cizgi)
    i = int(np.clip(np.searchsorted(S, s) - 1, 0, len(cizgi) - 2))
    a, b = cizgi[i], cizgi[i + 1]
    u = (b - a) / np.linalg.norm(b - a)
    n = np.array([-u[1], u[0]])
    return a + (s - S[i]) * u + d * n
