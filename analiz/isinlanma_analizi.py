"""Isinlanma (teleport) analizi: yuksek talepte sure avantaji isinlanmadan mi geliyor?

SUMO, 300 s'den uzun hareketsiz kalan araci ileri isinlar. Isinlanan arac yolun bir kismini
atladigi icin olculen suresi kisalir. Bu betik her kosunun konsol kaydindaki isinlanma
uyarilarini okuyup ayirir:
  * koridor test araclari (test_*) mi, diger (ana/yan yol talebi) araclar mi isinlandi,
  * isinlanan test araclari cikarilinca koridor agda gecen sure nasil degisiyor.

Cikti: analiz/sonuclar/ISINLANMA.md ve isinlanma.csv
"""
import csv
import re
from collections import defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "koridor_olcumleri" / "final_sonuclar"
OUT = ROOT / "analiz" / "sonuclar"
PATTERN = re.compile(r"Teleporting vehicle '([^']+)'; waited too long \(([^)]+)\)")
YONTEMLER = ["sabit", "yesil_dalga", "max_pressure", "max_pressure_kalkan", "kural", "dql", "dql_kalkan",
             "dqlk_ana", "dqlk_ana_t2", "dqlk_ana_t3", "dqlk_duz_t1", "dqlk_duz_t2", "dqlk_duz_t3"]
ADLAR = {"sabit": "Sabit sureli", "yesil_dalga": "Yesil dalga", "max_pressure": "Max-Pressure",
         "max_pressure_kalkan": "Max-Pressure + kalkan", "kural": "Yalniz kural", "dql": "DQL",
         "dql_kalkan": "DQL + guvenlik katmani", "dqlk_ana": "Kalkanli Koridor DQN (t1)",
         "dqlk_ana_t2": "Kalkanli Koridor DQN (t2)", "dqlk_ana_t3": "Kalkanli Koridor DQN (t3)",
         "dqlk_duz_t1": "Duzeltilmis egitim (t11)", "dqlk_duz_t2": "Duzeltilmis egitim (t12)",
         "dqlk_duz_t3": "Duzeltilmis egitim (t13)"}


def kosu_analizi(profil, yontem, tohum):
    konsol = FINAL / profil / "konsol" / f"{yontem}_s{tohum}.txt"
    araclar = FINAL / profil / "araclar" / f"{yontem}_s{tohum}.csv"
    if not konsol.exists() or not araclar.exists():
        return None
    isinlanan = defaultdict(int)
    neden = defaultdict(int)
    for satir in konsol.read_text(encoding="utf-8", errors="replace").splitlines():
        m = PATTERN.search(satir)
        if m:
            isinlanan[m.group(1)] += 1
            neden[m.group(2)] += 1
    with araclar.open(newline="", encoding="utf-8") as f:
        test = [r for r in csv.DictReader(f) if r["status"] == "vardi"]
    sure_hepsi = [float(r["network_time"]) for r in test]
    sure_temiz = [float(r["network_time"]) for r in test if r["vehicle_id"] not in isinlanan]
    return {
        "profil": profil, "yontem": yontem, "tohum": tohum,
        "isinlanma": sum(isinlanan.values()),
        "test_isinlanma": sum(v for k, v in isinlanan.items() if k.startswith("test_")),
        "isinlanan_test_arac": sum(1 for k in isinlanan if k.startswith("test_")),
        "jam": neden.get("jam", 0), "yield": neden.get("yield", 0), "wrong_lane": neden.get("wrong lane", 0),
        "agda_sure_hepsi": mean(sure_hepsi) if sure_hepsi else float("nan"),
        "agda_sure_isinlanmasiz": mean(sure_temiz) if sure_temiz else float("nan"),
        "varan_test": len(sure_hepsi), "isinlanmasiz_test": len(sure_temiz),
    }


def main():
    rows = []
    for profil in ("dusuk", "orta", "yuksek"):
        for yontem in YONTEMLER:
            for tohum in range(101, 111):
                r = kosu_analizi(profil, yontem, tohum)
                if r:
                    rows.append(r)
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "isinlanma.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    lines = ["# Isinlanma analizi", "",
             "Bu dosya `analiz/isinlanma_analizi.py` ile uretilir. SUMO 300 s hareketsiz kalan araci ileri",
             "isinlar; isinlanan aracin olculen suresi kisalir. Asagida isinlanmalar koridor test araclari ve",
             "diger araclar olarak ayrilmis, isinlanan test araclari cikarilarak koridor suresi yeniden hesaplanmistir.",
             ""]
    for profil in ("dusuk", "orta", "yuksek"):
        prow = [r for r in rows if r["profil"] == profil]
        if not prow:
            continue
        lines += [f"## Profil: {profil}", "",
                  "| Yontem | Tohum | Isinlanma / kosu | Bunun test araci olan | Isinlanan test araci / kosu (100'de) "
                  "| Neden: jam / yield / yanlis serit | Agda sure, tum test araclari (s) | Agda sure, isinlanmayanlar (s) |",
                  "|---|---|---|---|---|---|---|---|"]
        for yontem in YONTEMLER:
            rr = [r for r in prow if r["yontem"] == yontem]
            if not rr:
                continue
            ort = lambda k: mean(r[k] for r in rr)  # noqa: E731
            lines.append(
                f"| {ADLAR[yontem]} | {len(rr)} | {ort('isinlanma'):.1f} | {ort('test_isinlanma'):.1f} | "
                f"{ort('isinlanan_test_arac'):.1f} | {ort('jam'):.0f} / {ort('yield'):.0f} / {ort('wrong_lane'):.0f} | "
                f"{ort('agda_sure_hepsi'):.1f} | {ort('agda_sure_isinlanmasiz'):.1f} |")
        lines.append("")
    (OUT / "ISINLANMA.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Yazildi:", OUT / "ISINLANMA.md")


if __name__ == "__main__":
    main()
