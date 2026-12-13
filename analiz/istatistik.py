"""Sonuc tablolari ve istatistik (eslestirilmis farklar, %95 guven araligi, Holm).

Istatistik birimi senaryodur (tohum). Ayni tohumdaki yontemler eslestirilir:
fark_i = yontem_i - referans_i. Rapor edilenler:
  - ortalama fark, %95 guven araligi (t dagilimi, sd = n-1),
  - eslestirilmis t-testi p degeri ve Wilcoxon isaretli sira p degeri,
  - ayni tablodaki karsilastirmalar icin Holm duzeltmeli p (aile bazinda).
p >= 0.05 "fark gosterilemedi" demektir; esitlik kaniti degildir. Esitlik
yorumu icin guven araligina bakilir.

Bir tohumdaki 100 test araci bagimsiz 100 senaryo degildir (ayni trafik
ortamini paylasirlar); bu yuzden arac degil tohum ortalamalari kullanilir.

Kullanim (proje kokunden):
    python analiz\\istatistik.py              # eski 5 tohum + final (varsa)
    python analiz\\istatistik.py --sadece-eski
"""
import argparse
import csv
import math
import statistics
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
OLD_DIR = ROOT / "koridor_olcumleri" / "sonuclar"
FINAL_DIR = ROOT / "koridor_olcumleri" / "final_sonuclar"
OUT_DIR = Path(__file__).resolve().parent / "sonuclar"

OLD_METHODS = {
    "default": "Sabit sureli",
    "green_wave_fixed": "Yesil dalga (ofset duzeltilmis)",
    "dql": "DQL",
    "dql_safe": "DQL + guvenlik katmani",
    "dqlk_ana": "Kalkanli Koridor DQN",
    "max_pressure": "Max-Pressure",
    "max_pressure_safe": "Max-Pressure + kalkan",
}
OLD_ABLATIONS = {
    "dqlk_abl_durum_sade": "Sade durum",
    "dqlk_abl_kalkansiz": "Kalkansiz",
    "dqlk_abl_odul_bekleme": "Yalniz bekleme odulu",
    "dqlk_abl_komsusuz": "Komsusuz",
}

FINAL_METHODS = {
    "sabit": "Sabit sureli",
    "yesil_dalga": "Yesil dalga (ofset duzeltilmis)",
    "max_pressure": "Max-Pressure",
    "max_pressure_kalkan": "Max-Pressure + kalkan",
    "kural": "Yalniz kural",
    "dql": "DQL (egitildigi haliyle)",
    "dql_kalkan": "DQL + guvenlik katmani",
    "dqlk_ana": "Kalkanli Koridor DQN (egitim tohumu 1)",
    "dqlk_ana_t2": "Kalkanli Koridor DQN (egitim tohumu 2)",
    "dqlk_ana_t3": "Kalkanli Koridor DQN (egitim tohumu 3)",
    "dqlk_duz_t1": "Duzeltilmis talepte egitim (tohum 11)",
    "dqlk_duz_t2": "Duzeltilmis talepte egitim (tohum 12)",
    "dqlk_duz_t3": "Duzeltilmis talepte egitim (tohum 13)",
    "dqlk_abl_durum_sade": "Ablasyon: sade durum",
    "dqlk_abl_odul_bekleme": "Ablasyon: yalniz bekleme odulu",
    "dqlk_abl_komsusuz": "Ablasyon: komsusuz",
    "dqlk_abl_kalkansiz": "Ablasyon: kalkansiz egitim, test kalkani kapali",
    "dqlk_abl_kalkansiz-tk": "Kalkansiz egitim + ortak test kalkani",
    "dqlk_ana-tz": "Kalkanli egitim, test kalkani kapali",
}
TRAIN_SEED_RUNS = ["dqlk_ana", "dqlk_ana_t2", "dqlk_ana_t3"]
DUZ_SEED_RUNS = ["dqlk_duz_t1", "dqlk_duz_t2", "dqlk_duz_t3"]


# ---------------------------------------------------------------- yardimcilar


def mean(values):
    return statistics.mean(values) if values else float("nan")


def sd(values):
    return statistics.stdev(values) if len(values) > 1 else float("nan")


def paired(diffs):
    """Eslestirilmis farklar: ortalama, %95 GA, t-testi p, Wilcoxon p."""
    n = len(diffs)
    if n < 2:
        return {"n": n, "mean": float("nan"), "lo": float("nan"), "hi": float("nan"), "p_t": float("nan"), "p_w": float("nan")}
    m = statistics.mean(diffs)
    s = statistics.stdev(diffs)
    half = stats.t.ppf(0.975, n - 1) * s / math.sqrt(n) if s > 0 else 0.0
    p_t = stats.ttest_1samp(diffs, 0.0).pvalue if s > 0 else (1.0 if m == 0 else 0.0)
    try:
        p_w = stats.wilcoxon(diffs).pvalue if any(d != 0 for d in diffs) else 1.0
    except ValueError:
        p_w = float("nan")
    return {"n": n, "mean": m, "lo": m - half, "hi": m + half, "p_t": float(p_t), "p_w": float(p_w)}


def holm(pvalues):
    """Holm-Bonferroni duzeltmesi; girdi sirasinda duzeltilmis p dondurur."""
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    adjusted = [float("nan")] * len(pvalues)
    running = 0.0
    m = len(pvalues)
    for rank, i in enumerate(order):
        p = pvalues[i]
        if p != p:
            continue
        running = max(running, min(1.0, (m - rank) * p))
        adjusted[i] = running
    return adjusted


def f0(x):
    return "" if x != x else f"{x:.0f}"


def f1(x):
    return "" if x != x else f"{x:.1f}"


def f2(x):
    return "" if x != x else f"{x:.2f}"


def p_text(p):
    if p != p:
        return ""
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def write_csv(path, rows, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def md_table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


# ---------------------------------------------------------------- eski 5 tohum


def old_vehicle_rows(mode):
    per_seed = {}
    for seed in range(1, 6):
        path = OLD_DIR / f"{mode}_s{seed}_travel_times.csv"
        if path.exists():
            with path.open(newline="", encoding="utf-8") as f:
                per_seed[seed] = list(csv.DictReader(f))
    return per_seed


def old_summary_rows(mode):
    out = {}
    for seed in range(1, 6):
        path = OLD_DIR / "ozetler" / f"ozet_{mode}_s{seed}.csv"
        if path.exists():
            with path.open(newline="", encoding="utf-8") as f:
                out[seed] = next(csv.DictReader(f))
    return out


def analyse_old():
    lines = ["## A. Rapordaki 5 tohumlu olcum (egitim talebi, tohum 1-5) – yeniden hesap", ""]
    lines.append(
        "Kaynak: `koridor_olcumleri/sonuclar/*_s1..5_travel_times.csv`. Medyan: 500 aracin "
        "birlesik medyani (rapordaki ana tablolar). `Tohum medyanlari ort.`: her tohumun "
        "medyaninin ortalamasi (rapordaki ablasyon tablosu bu tanimi kullanmisti)."
    )
    lines.append("")
    seed_means = {}
    table = []
    csv_rows = []

    for mode, label in {**OLD_METHODS, **OLD_ABLATIONS}.items():
        per_seed = old_vehicle_rows(mode)
        if len(per_seed) < 5:
            continue
        summaries = old_summary_rows(mode)
        all_tt = [float(r["travel_time"]) for rows in per_seed.values() for r in rows]
        all_ins = [float(r["insertion_delay"]) for rows in per_seed.values() for r in rows]
        all_tot = [float(r["total_time"]) for rows in per_seed.values() for r in rows]
        means = {s: mean([float(r["travel_time"]) for r in rows]) for s, rows in per_seed.items()}
        medians = [statistics.median([float(r["travel_time"]) for r in rows]) for rows in per_seed.values()]
        seed_means[mode] = means
        completed = sum(len(rows) for rows in per_seed.values())
        overrides = [float(s["override_count"]) for s in summaries.values() if s.get("override_count")]
        row = {
            "yontem": mode,
            "etiket": label,
            "arac": completed,
            "ort_koridor_s": all_tt and mean(all_tt),
            "tohumlar_arasi_sd": sd(list(means.values())),
            "medyan_birlesik": statistics.median(all_tt),
            "tohum_medyanlari_ort": mean(medians),
            "en_kisa": min(all_tt),
            "en_uzun": max(all_tt),
            "ort_giris_gecikmesi": mean(all_ins),
            "ort_toplam": mean(all_tot),
            "giris_arti_koridor": mean(all_ins) + mean(all_tt),
            "kalkan_mudahalesi_ort": mean(overrides) if overrides else float("nan"),
        }
        csv_rows.append(row)
        table.append(
            [
                label,
                completed,
                f1(row["ort_koridor_s"]),
                f1(row["tohumlar_arasi_sd"]),
                f1(row["medyan_birlesik"]),
                f1(row["tohum_medyanlari_ort"]),
                f1(row["ort_giris_gecikmesi"]),
                f1(row["ort_toplam"]),
                f0(row["kalkan_mudahalesi_ort"]),
            ]
        )

    write_csv(OUT_DIR / "eski_5tohum_ozet.csv", csv_rows, list(csv_rows[0].keys()))
    lines.append(
        md_table(
            ["Yontem", "Arac", "Ort. koridor (s)", "Tohumlar arasi sd", "Medyan (birlesik)", "Tohum medyanlari ort.",
             "Giris gecikmesi (s)", "Toplam (s)", "Kalkan mudahalesi / kosu"],
            table,
        )
    )
    lines.append("")
    lines.append(
        "Toplam sure, arac bazinda (varis - planlanan kalkis) ortalamasidir; giris gecikmesi ve "
        "koridor suresinin ortalamalari tam sayiya yuvarlanmadan toplanirsa ayni degeri verir "
        "(ornek: Kalkanli Koridor DQN 2200,45 + 665,34 = 2865,8 ≈ 2866 s)."
    )
    lines.append("")

    # Eslestirilmis farklar: tam yonteme gore (ablasyonlar ve dql_safe)
    ref = seed_means.get("dqlk_ana")
    comparisons = [m for m in list(OLD_ABLATIONS) + ["dql_safe"] if m in seed_means]
    results = []
    for mode in comparisons:
        diffs = [seed_means[mode][s] - ref[s] for s in sorted(ref)]
        results.append((mode, paired(diffs)))
    adjusted = holm([r["p_t"] for _, r in results[: len(OLD_ABLATIONS)]]) + [float("nan")]

    lines.append("### A.1 Eslestirilmis farklar (yontem - Kalkanli Koridor DQN, n = 5 tohum)")
    lines.append("")
    rows = []
    csv_rows = []
    for (mode, r), p_holm in zip(results, adjusted):
        rows.append(
            [
                {**OLD_ABLATIONS, **OLD_METHODS}[mode],
                f"{r['mean']:+.1f}",
                f"[{r['lo']:+.1f}, {r['hi']:+.1f}]",
                p_text(r["p_t"]),
                p_text(p_holm) if mode in OLD_ABLATIONS else "–",
                p_text(r["p_w"]),
            ]
        )
        csv_rows.append({"yontem": mode, **r, "p_holm": p_holm})
    write_csv(OUT_DIR / "eski_5tohum_eslestirilmis.csv", csv_rows, list(csv_rows[0].keys()))
    lines.append(
        md_table(["Karsilastirma", "Ort. fark (s)", "%95 GA (s)", "p (t)", "p (Holm, 4 ablasyon)", "p (Wilcoxon)"], rows)
    )
    lines.append("")
    lines.append(
        "n = 5 ile Wilcoxon testinin ulasabilecegi en kucuk iki yonlu p degeri 0,0625'tir; "
        "bu nedenle 5 tohumla Wilcoxon hicbir farki anlamli bulamaz."
    )
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------- final


def read_final():
    rows = []
    for path in sorted(FINAL_DIR.glob("*/ozetler/*.csv")):
        with path.open(newline="", encoding="utf-8") as f:
            rows.extend(csv.DictReader(f))
    return rows


def num(row, key):
    value = row.get(key, "")
    try:
        return float(value)
    except (TypeError, ValueError):
        return float("nan")


def analyse_final():
    rows = read_final()
    if not rows:
        return ""

    by = defaultdict(dict)  # (profil, yontem) -> {tohum: satir}
    for row in rows:
        by[(row["profil"], row["yontem"])][int(row["tohum"])] = row

    profiles = [p for p in ("dusuk", "orta", "yuksek") if any(k[0] == p for k in by)]
    lines = ["## B. Final test protokolu (duzeltilmis talep, test tohumlari 101-110)", ""]

    metric_defs = [
        ("test_mean_depart_delay", "Giris gecikmesi (s)"),
        ("test_mean_network_time", "Agda gecen sure (s)"),
        ("test_mean_total_time", "Toplam sure (s)"),
        ("test_p95_network_time", "Agda sure p95 (s)"),
    ]
    network_defs = [
        ("completion_ratio", "Tamamlanan arac orani"),
        ("mean_time_loss_all", "Ort. gecikme, tum araclar (s)"),
        ("p95_time_loss_all", "p95 gecikme, tum araclar (s)"),
        ("mean_time_loss_main", "Ort. gecikme, ana yol (s)"),
        ("mean_time_loss_side", "Ort. gecikme, yan yol (s)"),
        ("mean_waiting_side", "Ort. bekleme, yan yol (s)"),
        ("p95_waiting_side", "p95 bekleme, yan yol (s)"),
        ("mean_halting", "Ort. duran arac (kuyruk)"),
        ("max_halting", "En cok duran arac"),
    ]
    safety_defs = [
        ("teleports", "Isinlanma"),
        ("emergency_stops", "Acil durus"),
        ("collisions", "Carpisma"),
        ("yellowless_switches", "Sarisiz gecis"),
        ("decisions", "Karar"),
        ("overrides", "Kalkan mudahalesi"),
        ("override_rate", "Mudahale orani"),
    ]

    all_csv = []
    for profile in profiles:
        methods = [m for m in FINAL_METHODS if (profile, m) in by]
        lines.append(f"### Profil: {profile}")
        lines.append("")

        # Koridor (test araclari)
        table = []
        for m in methods:
            seeds = by[(profile, m)]
            completed = sum(int(r["test_completed"]) for r in seeds.values())
            total = sum(int(r["test_count"]) for r in seeds.values())
            cells = [FINAL_METHODS[m], len(seeds), f"{completed}/{total}"]
            out = {"profil": profile, "yontem": m, "tohum_sayisi": len(seeds), "test_tamamlanan": completed, "test_toplam": total}
            for key, _ in metric_defs:
                values = [num(r, key) for r in seeds.values() if num(r, key) == num(r, key)]
                cells.append(f"{f1(mean(values))} ± {f1(sd(values))}")
                out[f"{key}_ort"] = mean(values)
                out[f"{key}_sd"] = sd(values)
            for key, _ in network_defs + safety_defs:
                values = [num(r, key) for r in seeds.values() if num(r, key) == num(r, key)]
                out[f"{key}_ort"] = mean(values)
                out[f"{key}_sd"] = sd(values)
            all_csv.append(out)
            table.append(cells)
        lines.append("**Koridor test araclari** (ort. ± tohumlar arasi sd; sureler yalniz varan araclar)")
        lines.append("")
        lines.append(md_table(["Yontem", "Tohum", "Varan"] + [d for _, d in metric_defs], table))
        lines.append("")

        # Ag geneli
        table = []
        for m in methods:
            seeds = by[(profile, m)]
            cells = [FINAL_METHODS[m]]
            for key, _ in network_defs:
                values = [num(r, key) for r in seeds.values() if num(r, key) == num(r, key)]
                cells.append(f"{mean(values):.3f}" if key == "completion_ratio" else f1(mean(values)))
            table.append(cells)
        lines.append("**Ag geneli** (tohum ortalamasi)")
        lines.append("")
        lines.append(md_table(["Yontem"] + [d for _, d in network_defs], table))
        lines.append("")

        # Guvenlik
        table = []
        for m in methods:
            seeds = by[(profile, m)]
            cells = [FINAL_METHODS[m]]
            for key, _ in safety_defs:
                values = [num(r, key) for r in seeds.values() if num(r, key) == num(r, key)]
                if key == "override_rate":
                    cells.append("" if not values else f"%{100 * mean(values):.1f}")
                else:
                    cells.append(f1(mean(values)) if values else "–")
            table.append(cells)
        lines.append("**Guvenlik ve kalkan** (kosu basina ortalama; mudahale orani = mudahale / karar)")
        lines.append("")
        lines.append(md_table(["Yontem"] + [d for _, d in safety_defs], table))
        lines.append("")

        # Eslestirilmis farklar: ana modele gore
        ref_key = (profile, "dqlk_ana")
        if ref_key in by:
            ref = by[ref_key]
            for key, label in (("test_mean_network_time", "agda gecen sure"), ("test_mean_total_time", "toplam sure"),
                               ("mean_time_loss_all", "tum araclarin ort. gecikmesi")):
                results = []
                for m in methods:
                    if m == "dqlk_ana":
                        continue
                    common = sorted(set(ref) & set(by[(profile, m)]))
                    diffs = [num(by[(profile, m)][s], key) - num(ref[s], key) for s in common]
                    diffs = [d for d in diffs if d == d]
                    if len(diffs) < 2:
                        continue
                    results.append((m, paired(diffs)))
                if not results:
                    continue
                adjusted = holm([r["p_t"] for _, r in results])
                table = []
                for (m, r), p_h in zip(results, adjusted):
                    table.append([FINAL_METHODS[m], r["n"], f"{r['mean']:+.1f}", f"[{r['lo']:+.1f}, {r['hi']:+.1f}]",
                                  p_text(r["p_t"]), p_text(p_h), p_text(r["p_w"])])
                    all_csv.append({"profil": profile, "yontem": m, "karsilastirma": f"{key} - dqlk_ana", **r, "p_holm": p_h})
                lines.append(f"**Eslestirilmis fark: yontem − Kalkanli Koridor DQN ({label})**, Holm ailesi = bu tablo")
                lines.append("")
                lines.append(md_table(["Yontem", "n", "Ort. fark", "%95 GA", "p (t)", "p (Holm)", "p (Wilcoxon)"], table))
                lines.append("")

        # Eslestirilmis farklar: sabit programa gore (her egitim ayri + 3 egitimin ortalamasi)
        if (profile, "sabit") in by:
            sabit = by[(profile, "sabit")]
            for key, label in (("test_mean_network_time", "agda gecen sure"),
                               ("mean_time_loss_all", "tum araclarin ort. gecikmesi")):
                results = []
                for m in methods:
                    if m == "sabit":
                        continue
                    common = sorted(set(sabit) & set(by[(profile, m)]))
                    diffs = [num(by[(profile, m)][x], key) - num(sabit[x], key) for x in common]
                    diffs = [d for d in diffs if d == d]
                    if len(diffs) >= 2:
                        results.append((FINAL_METHODS[m], m, paired(diffs)))
                for group, name in ((TRAIN_SEED_RUNS, "Kalkanli Koridor DQN, 3 egitimin ortalamasi"),
                                    (DUZ_SEED_RUNS, "Duzeltilmis talepte egitim, 3 egitimin ortalamasi")):
                    runs = [m for m in group if (profile, m) in by]
                    if len(runs) != len(group):
                        continue
                    common = sorted(set(sabit).intersection(*(set(by[(profile, m)]) for m in runs)))
                    diffs = [mean([num(by[(profile, m)][x], key) for m in runs]) - num(sabit[x], key) for x in common]
                    if len(diffs) >= 2:
                        results.append((name, name, paired(diffs)))
                if not results:
                    continue
                adjusted = holm([r["p_t"] for _, _, r in results])
                table = []
                for (label_m, m, r), p_h in zip(results, adjusted):
                    table.append([label_m, r["n"], f"{r['mean']:+.1f}", f"[{r['lo']:+.1f}, {r['hi']:+.1f}]",
                                  p_text(r["p_t"]), p_text(p_h), p_text(r["p_w"])])
                    all_csv.append({"profil": profile, "yontem": m, "karsilastirma": f"{key} - sabit", **r, "p_holm": p_h})
                lines.append(f"**Eslestirilmis fark: yontem − Sabit sureli ({label})**, Holm ailesi = bu tablo")
                lines.append("")
                lines.append(md_table(["Yontem", "n", "Ort. fark", "%95 GA", "p (t)", "p (Holm)", "p (Wilcoxon)"], table))
                lines.append("")

        # Egitim tohumlari (eski talepte egitilen ana model ve duzeltilmis talepte egitilen modeller)
        for group, title in ((TRAIN_SEED_RUNS, "Egitim tohumlari (eski egitim talebi)"),
                             (DUZ_SEED_RUNS, "Duzeltilmis talepte egitim tohumlari")):
            runs = [m for m in group if (profile, m) in by]
            if len(runs) > 1:
                # karsilastirilabilir olsun diye yalniz tum kosularin ortak test tohumlari
                common = sorted(set.intersection(*(set(by[(profile, m)]) for m in runs)))
                run_means = {m: mean([num(by[(profile, m)][s], "test_mean_network_time") for s in common]) for m in runs}
                values = list(run_means.values())
                lines.append(
                    f"**{title}** ({len(runs)} bagimsiz egitim, ortak {len(common)} test tohumu): agda gecen sure "
                    + ", ".join(f"{m}: {f1(v)} s" for m, v in run_means.items())
                    + f"; egitimler arasi ort. {f1(mean(values))} ± {f1(sd(values))} s."
                )
                lines.append("")

    fields = []
    for row in all_csv:
        for key in row:
            if key not in fields:
                fields.append(key)
    write_csv(OUT_DIR / "final_ozet_ve_farklar.csv", all_csv, fields)
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sadece-eski", action="store_true")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    parts = [
        "# Istatistik ciktisi",
        "",
        "Bu dosya `analiz/istatistik.py` ile uretilir; elle duzenlemeyin.",
        "",
        analyse_old(),
    ]
    if not args.sadece_eski:
        parts.append(analyse_final())
    out = OUT_DIR / "ISTATISTIK.md"
    out.write_text("\n".join(parts) + "\n", encoding="utf-8")
    print(f"Yazildi: {out}")


if __name__ == "__main__":
    main()
