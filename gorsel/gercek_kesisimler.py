"""Ataturk Bulvari'ni kesen gercek yan yollar: (s, taraf, tur, ad)."""
import json, numpy as np, utm
from yol_cizgisi import yol_koordinati


def kesisimler():
    orta = np.load("osm_orta.npy")
    d = json.load(open("osm/d010.json", encoding="utf-8"))
    anahtar = lambda q: (round(q["lat"], 7), round(q["lon"], 7))  # noqa: E731
    bulvar = {anahtar(q) for e in d["elements"] for q in e["geometry"]}
    k = json.load(open("osm/kesisen_yollar.json", encoding="utf-8"))
    rows = []
    for e in k["elements"]:
        g = e["geometry"]
        ortak = [i for i, q in enumerate(g) if anahtar(q) in bulvar]
        if not ortak or e["tags"].get("name", "").startswith("Atatürk Bulvarı"):
            continue
        p = np.array(utm.lonlat_to_xy(g[ortak[0]]["lon"], g[ortak[0]]["lat"]))
        pts = [np.array(utm.lonlat_to_xy(q["lon"], q["lat"])) for q in g]
        uzak = max(pts, key=lambda q: np.hypot(*(q - p)))
        s, _ = yol_koordinati(orta, p)
        _, du = yol_koordinati(orta, uzak)
        if abs(du) < 25:  # bulvara paralel servis yolu vb.
            continue
        rows.append(dict(s=s, taraf=1 if du > 0 else -1, tur=e["tags"]["highway"], ad=e["tags"].get("name"),
                         junction=e["tags"].get("junction"), xy=p.tolist()))
    return sorted(rows, key=lambda r: r["s"])


if __name__ == "__main__":
    for r in kesisimler():
        print(round(r["s"]), "sol" if r["taraf"] > 0 else "sag", r["tur"], r["ad"], r["junction"] or "")
