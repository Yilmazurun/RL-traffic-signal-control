"""Final test protokolu: talep profilleri x kontrol yontemleri x test tohumlari.

Rapordaki 5 tohumlu olcumden (koridor_seyahat_suresi_olcumu.py) farklari:

- Talep: arac_talepleri/profil_{dusuk,orta,yuksek}.rou.xml (giris kuyrugu
  duzeltilmis sentetik talep; bkz. arac_talepleri/talep_profilleri.py).
- Test tohumlari 101-110. Model secimi/raporlama icin kullanilan tohumlar
  (1-5) ve egitim tohumlari (1001+, 2001+, 3001+) ile cakismaz.
- Test araclari ayri bir kalkis planiyla uretilir (test_araclari_final.rou.xml,
  RNG tohumu 2026); rapordaki 100 test araciyla ayni rota, farkli zamanlar.
- Her test araci icin uc sure ayri verilir: giris gecikmesi (departDelay),
  agda gecen sure ve toplam sure (= varis - planlanan kalkis).
- Ag geneli metrikler: tamamlanan arac orani, tum araclarin gecikmesi
  (timeLoss) ve 95. yuzdeligi, ana/yan yol ayrimi, yan yol beklemesi,
  agdaki duran arac sayisi (kuyruk), giris bekleyen arac sayisi.
- Karar sayisi ve kalkan mudahale orani (mudahale / karar).

Yontemler ayni faz kurallarini kullanir (bkz. YONTEMLER): karar araligi 10 s,
asgari yesil 20 s, net dosyasindaki yesil fazlardan turetilen 5 s sari ve
(kalkanli olanlarda) 90 s azami kirmizi. Istisna: "dql" egitildigi haliyle
(net dosyasindaki sari fazlar, 3 s) referans olarak olculur.

Ornekler (PowerShell, proje kokunden):
    python koridor_olcumleri\\final_test.py --profil orta --yontem sabit kural dqlk_ana --tohumlar 101 102 --jobs 2
    python koridor_olcumleri\\final_test.py --plan ana --jobs 4          # tum ana plan, kaldigi yerden
    python koridor_olcumleri\\final_test.py --ozet                       # sadece ozet tablolari
"""
import argparse
import csv
import gzip
import json
import os
import random
import statistics
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import koridor_seyahat_suresi_olcumu as kso  # noqa: E402

traci = kso.traci
PROJECT_ROOT = kso.PROJECT_ROOT
# Ortam degiskenleri yalnizca hizli deneme/test icindir (sonuclar varsayilanlarla uretildi).
FINAL_DIR = Path(os.environ.get("FINAL_TEST_CIKTI", SCRIPT_DIR / "final_sonuclar"))
CONFIG_DIR = FINAL_DIR / "ayarlar"
EXPERIMENT_FILE = SCRIPT_DIR / "deney_ayarlari.json"

# Deney yapilandirmasi tek dosyada sabittir; sonuclar bu dosyadaki degerlerle uretilir.
EXPERIMENT = json.loads(EXPERIMENT_FILE.read_text(encoding="utf-8"))

TEST_ROUTE_FILE = SCRIPT_DIR / EXPERIMENT["test_araclari"]["dosya"]
TEST_SEEDS = EXPERIMENT["test_tohumlari"]
MAX_STEPS = int(os.environ.get("FINAL_TEST_AZAMI_SURE", EXPERIMENT["azami_sure_s"]))
MAX_RED = EXPERIMENT["kalkan"]["azami_kirmizi_s"]
YELLOW = EXPERIMENT["kalkan"]["sari_s"]
PROFILES = {
    name: PROJECT_ROOT / "arac_talepleri" / f"profil_{name}.rou.xml" for name in EXPERIMENT["profiller"]
}

MAIN_FLOW_PREFIXES = ("b_e_", "e_b_")

# yontem -> (ag, aciklama)
YONTEMLER = {
    "sabit": ("default", "Sabit sureli (mevcut program)"),
    "yesil_dalga": ("green_wave_fixed", "Yesil dalga (ofset duzeltilmis)"),
    "max_pressure": ("default", "Max-Pressure (kalkansiz)"),
    "max_pressure_kalkan": ("default", "Max-Pressure + kalkan"),
    "kural": ("default", "Yalniz kural (model yok, kalkan + mevcut fazda kal)"),
    "dql": ("default", "DQL (egitildigi haliyle, 3 s sari)"),
    "dql_kalkan": ("default", "DQL + guvenlik katmani (dql_safe)"),
}
# Koridor DQN kosulari: "dqlk_<kosu>" egitimdeki kalkan ayariyla,
# "dqlk_<kosu>-tk" ortak test kalkani ACIK, "dqlk_<kosu>-tz" test kalkani KAPALI.
KORIDOR_PREFIX = "dqlk_"
SHIELD_SUFFIXES = {"-tk": True, "-tz": False}

PLANS = EXPERIMENT["planlar"]

VEHICLE_FIELDS = [
    "vehicle_id",
    "planned_depart",
    "depart",
    "arrival",
    "depart_delay",
    "network_time",
    "total_time",
    "waiting_time",
    "time_loss",
    "status",
]

SUMMARY_FIELDS = [
    "profil",
    "yontem",
    "tohum",
    "end_time",
    "wall_clock_s",
    # test araclari (koridor)
    "test_count",
    "test_completed",
    "test_mean_depart_delay",
    "test_mean_network_time",
    "test_median_network_time",
    "test_p95_network_time",
    "test_max_network_time",
    "test_mean_total_time",
    # ag geneli
    "loaded",
    "inserted",
    "arrived",
    "completion_ratio",
    "never_inserted",
    "mean_depart_delay_all",
    "max_insertion_backlog",
    "mean_time_loss_all",
    "p95_time_loss_all",
    "mean_time_loss_main",
    "mean_time_loss_side",
    "p95_time_loss_side",
    "mean_waiting_side",
    "p95_waiting_side",
    "mean_halting",
    "max_halting",
    # guvenlik
    "teleports",
    "emergency_stops",
    "emergency_braking",
    "collisions",
    "yellowless_switches",
    "decisions",
    "overrides",
    "override_rate",
]


# ---------------------------------------------------------------- hazirlik


def write_test_routes():
    """Final test araclari: rapordaki rota, farkli (tohumlu) kalkis zamanlari."""
    cfg = EXPERIMENT["test_araclari"]
    route_edges, _ = kso.get_corridor_edges()
    rng = random.Random(cfg["rng_tohumu"])
    departs = sorted(rng.uniform(cfg["kalkis_baslangic_s"], cfg["kalkis_bitis_s"]) for _ in range(cfg["sayi"]))

    root = ET.Element(
        "routes",
        {
            "xmlns:xsi": "http://www.w3.org/2001/XMLSchema-instance",
            "xsi:noNamespaceSchemaLocation": "http://sumo.dlr.de/xsd/routes_file.xsd",
        },
    )
    ET.SubElement(root, "vType", {"id": "test_passenger", "vClass": "passenger", "color": "255,0,255"})
    ET.SubElement(root, "route", {"id": "test_be_route", "edges": " ".join(route_edges)})
    for index, depart in enumerate(departs):
        ET.SubElement(
            root,
            "vehicle",
            {
                "id": f"{kso.TEST_VEHICLE_PREFIX}{index:03d}",
                "type": "test_passenger",
                "route": "test_be_route",
                "depart": f"{depart:.2f}",
                "departLane": "best",
                "departSpeed": "max",
            },
        )
    kso.write_tree_if_changed(ET.ElementTree(root), TEST_ROUTE_FILE)


def write_null_detector_file():
    """Ajanlarin okudugu E2 detector'leri; dosya ciktisi yazilmaz."""
    tree = ET.parse(kso.BASE_DETECTOR_FILE)
    for element in tree.getroot().iter():
        if element.get("id") and element.get("file") is not None:
            element.set("file", "/dev/null")
    path = CONFIG_DIR / "detector_final.add.xml"
    kso.write_tree_if_changed(tree, path)
    return path


def config_path(profile, net_key):
    return CONFIG_DIR / f"{profile}_{net_key}.sumocfg"


def prepare():
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    kso.prepare_files()  # yesil dalga aglari vb. (degismediyse yeniden yazilmaz)
    write_test_routes()
    detector_file = write_null_detector_file()
    nets = {"default": kso.BASE_NET_FILE, "green_wave_fixed": kso.GREEN_WAVE_FIXED_NET_FILE}

    for profile, route_file in PROFILES.items():
        if not route_file.exists():
            raise SystemExit(
                f"Talep profili yok: {route_file}. Once: python arac_talepleri\\talep_profilleri.py"
            )
        for net_key, net_file in nets.items():
            def rel(path):
                try:
                    return os.path.relpath(path, CONFIG_DIR).replace("\\", "/")
                except ValueError:  # farkli surucu (yalnizca deneme ciktisinda)
                    return Path(path).resolve().as_posix()

            config = f"""<?xml version="1.0" encoding="UTF-8"?>
<sumoConfiguration xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://sumo.dlr.de/xsd/sumoConfiguration.xsd">
    <input>
        <net-file value="{rel(net_file)}"/>
        <route-files value="{rel(route_file)},{rel(TEST_ROUTE_FILE)}"/>
        <additional-files value="{rel(detector_file)}"/>
    </input>
</sumoConfiguration>
"""
            kso.write_bytes_if_changed(config_path(profile, net_key), config.encode("utf-8"))


# ---------------------------------------------------------------- kontrolculer


class RuleOnlyController(kso.SafeDQNController):
    """Yalniz kural: model yok. Mevcut fazda kalir; yalnizca kalkan (azami kirmizi)
    bir yonu zorladiginda gecer. Ogrenen yontemlerin kurala ne kattigini ayirmak icin."""

    def __init__(self, config, max_red=MAX_RED, yellow_steps=YELLOW):
        super().__init__(config, model=None, device=None, max_red=max_red, yellow_steps=yellow_steps)

    def choose_action(self):
        return self.current_action


def count_decisions(controller):
    """choose_action cagrilarini sayar (SafeDQNController/DQNController icin)."""
    controller.decision_count = 0
    original = controller.choose_action

    def counted():
        controller.decision_count += 1
        return original()

    controller.choose_action = counted
    return controller


def split_method(method):
    for suffix, shield in SHIELD_SUFFIXES.items():
        if method.endswith(suffix):
            return method[: -len(suffix)], shield
    return method, None


def net_key_of(method):
    if method.startswith(KORIDOR_PREFIX):
        return "default"
    if method not in YONTEMLER:
        raise SystemExit(f"Bilinmeyen yontem: {method}. Gecerli: {list(YONTEMLER)} veya dqlk_<kosu>[-tk|-tz]")
    return YONTEMLER[method][0]


def build_controllers(method):
    import torch

    # Olcum CPU'da yapilir (egitimle GPU'yu paylasmasin); CUDA'da kaydedilmis
    # eski DQL modelleri de boylece CPU'ya yuklenir.
    torch.cuda.is_available = lambda: False
    cpu = torch.device("cpu")

    if method.startswith(KORIDOR_PREFIX):
        base, shield = split_method(method)
        koridor_dir = PROJECT_ROOT / "DQL_koridor"
        if str(koridor_dir) not in sys.path:
            sys.path.insert(0, str(koridor_dir))
        import koridor_ajan

        agents = koridor_ajan.load_trained_agents(base[len(KORIDOR_PREFIX):], device=cpu)
        if shield is not None:
            settings = dict(agents[0].settings, shield=shield)
            for agent in agents:
                agent.settings = settings
            print(f"Test kalkani: {'acik' if shield else 'kapali'} (egitimdeki ayardan bagimsiz)")
        return agents

    if method == "sabit" or method == "yesil_dalga":
        return []
    if method == "max_pressure":
        controllers = kso.load_max_pressure_controllers(yellow_steps=YELLOW)
    elif method == "max_pressure_kalkan":
        controllers = kso.load_max_pressure_controllers(yellow_steps=YELLOW, max_red=MAX_RED)
    elif method == "kural":
        kso.ensure_dql_path()
        from kavsak_configleri import get_config

        controllers = [RuleOnlyController(get_config(name)) for name in kso.DQL_CONFIG_NAMES]
    elif method == "dql":
        controllers = kso.load_dql_controllers(False, safe=False)
    elif method == "dql_kalkan":
        controllers = kso.load_dql_controllers(False, safe=True, max_red=MAX_RED, yellow_steps=YELLOW)
    else:
        raise SystemExit(f"Bilinmeyen yontem: {method}")

    return [count_decisions(c) for c in controllers]


# ---------------------------------------------------------------- olcum


def run_dir(profile):
    return FINAL_DIR / profile


def run_paths(profile, method, seed):
    base = run_dir(profile)
    tag = f"{method}_s{seed}"
    return {
        "summary": base / "ozetler" / f"{tag}.csv",
        "vehicles": base / "araclar" / f"{tag}.csv",
        "tripinfo": base / "ham" / f"tripinfo_{tag}.xml.gz",
        "summary_xml": base / "ham" / f"summary_{tag}.xml.gz",
        "stats": base / "ham" / f"stats_{tag}.xml",
        "log": base / "ham" / f"log_{tag}.txt",
    }


def percentile(values, q):
    return float(np.percentile(values, q)) if values else float("nan")


def mean(values):
    return float(statistics.mean(values)) if values else float("nan")


def fmt(value):
    if isinstance(value, float):
        return "" if value != value else f"{value:.2f}"
    return str(value)


def is_main_vehicle(vehicle_id):
    return vehicle_id.startswith(MAIN_FLOW_PREFIXES)


def parse_tripinfo(path):
    """Tum araclar: ag geneli metrikler. Test araclari ayrica dondurulur."""
    all_trips = []
    with gzip.open(path, "rb") as f:
        for _, element in ET.iterparse(f, events=("end",)):
            if element.tag != "tripinfo":
                continue
            all_trips.append(
                {
                    "id": element.get("id"),
                    "depart": float(element.get("depart", -1)),
                    "arrival": float(element.get("arrival", -1)),
                    "departDelay": float(element.get("departDelay", 0) or 0),
                    "waitingTime": float(element.get("waitingTime", 0) or 0),
                    "timeLoss": float(element.get("timeLoss", 0) or 0),
                }
            )
            element.clear()
    return all_trips


def parse_summary(path):
    halting, backlog = [], []
    with gzip.open(path, "rb") as f:
        for _, element in ET.iterparse(f, events=("end",)):
            if element.tag == "step":
                halting.append(int(float(element.get("halting", 0))))
                backlog.append(int(float(element.get("waiting", 0))))
                element.clear()
    return halting, backlog


def measure(profile, method, seed):
    paths = run_paths(profile, method, seed)
    for key in ("summary", "vehicles", "tripinfo"):
        paths[key].parent.mkdir(parents=True, exist_ok=True)

    planned = {
        v.get("id"): float(v.get("depart")) for v in ET.parse(TEST_ROUTE_FILE).getroot().findall("vehicle")
    }
    controllers = build_controllers(method)
    sumo_config = config_path(profile, net_key_of(method))

    print(f"=== {profile} / {method} / tohum {seed} ===", flush=True)
    command = [
        "sumo",
        "-c", str(sumo_config),
        "--step-length", "1",
        "--lateral-resolution", "0",
        "--seed", str(seed),
        "--no-step-log", "true",
        "--duration-log.disable", "true",
        "--tripinfo-output", str(paths["tripinfo"]),
        "--tripinfo-output.write-unfinished", "true",
        "--summary-output", str(paths["summary_xml"]),
        "--statistic-output", str(paths["stats"]),
        "--log", str(paths["log"]),
    ]
    wall = time.time()
    traci.start(command)

    try:
        if controllers:
            kso.validate_dql_detectors(controllers)
            for controller in controllers:
                controller.initialize()
        monitor = kso.YellowlessSwitchMonitor(kso.CORRIDOR_TLS_IDS)

        while traci.simulation.getTime() < MAX_STEPS:
            for controller in controllers:
                controller.step()
            traci.simulationStep()
            monitor.step()
            now = int(traci.simulation.getTime())
            if now % 2000 == 0:
                print(f"  t={now} agdaki arac={traci.vehicle.getIDCount()}", flush=True)
            if traci.simulation.getMinExpectedNumber() == 0:
                break
        end_time = traci.simulation.getTime()
    finally:
        traci.close()

    wall = time.time() - wall
    trips = parse_tripinfo(paths["tripinfo"])
    halting, backlog = parse_summary(paths["summary_xml"])
    stats = kso.parse_statistics(paths["stats"])

    # ---- test araclari
    vehicle_rows = []
    test_by_id = {t["id"]: t for t in trips if t["id"].startswith(kso.TEST_VEHICLE_PREFIX)}
    for vehicle_id, planned_depart in sorted(planned.items()):
        trip = test_by_id.get(vehicle_id)
        row = {"vehicle_id": vehicle_id, "planned_depart": f"{planned_depart:.2f}"}
        if trip is None or trip["depart"] < 0:
            row["status"] = "girmedi"
        elif trip["arrival"] < 0:
            row.update(depart=f"{trip['depart']:.2f}", status="varmadi")
        else:
            row.update(
                depart=f"{trip['depart']:.2f}",
                arrival=f"{trip['arrival']:.2f}",
                depart_delay=f"{trip['depart'] - planned_depart:.2f}",
                network_time=f"{trip['arrival'] - trip['depart']:.2f}",
                total_time=f"{trip['arrival'] - planned_depart:.2f}",
                waiting_time=f"{trip['waitingTime']:.2f}",
                time_loss=f"{trip['timeLoss']:.2f}",
                status="vardi",
            )
        vehicle_rows.append(row)

    with paths["vehicles"].open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=VEHICLE_FIELDS)
        writer.writeheader()
        writer.writerows(vehicle_rows)

    done = [r for r in vehicle_rows if r["status"] == "vardi"]
    network_times = [float(r["network_time"]) for r in done]

    # ---- ag geneli (test araclari haric arka plan + test)
    inserted = [t for t in trips if t["depart"] >= 0]
    arrived = [t for t in inserted if t["arrival"] >= 0]
    side = [t for t in inserted if not is_main_vehicle(t["id"]) and not t["id"].startswith(kso.TEST_VEHICLE_PREFIX)]
    main = [t for t in inserted if is_main_vehicle(t["id"])]
    decisions = sum(getattr(c, "decision_count", 0) for c in controllers)
    overrides = sum(getattr(c, "override_count", 0) for c in controllers)

    summary = {
        "profil": profile,
        "yontem": method,
        "tohum": seed,
        "end_time": int(end_time),
        "wall_clock_s": round(wall),
        "test_count": len(planned),
        "test_completed": len(done),
        "test_mean_depart_delay": mean([float(r["depart_delay"]) for r in done]),
        "test_mean_network_time": mean(network_times),
        "test_median_network_time": float(statistics.median(network_times)) if network_times else float("nan"),
        "test_p95_network_time": percentile(network_times, 95),
        "test_max_network_time": max(network_times) if network_times else float("nan"),
        "test_mean_total_time": mean([float(r["total_time"]) for r in done]),
        "loaded": len(trips),
        "inserted": len(inserted),
        "arrived": len(arrived),
        "completion_ratio": len(arrived) / len(trips) if trips else float("nan"),
        "never_inserted": len(trips) - len(inserted),
        "mean_depart_delay_all": mean([t["departDelay"] for t in inserted]),
        "max_insertion_backlog": max(backlog) if backlog else 0,
        "mean_time_loss_all": mean([t["timeLoss"] for t in inserted]),
        "p95_time_loss_all": percentile([t["timeLoss"] for t in inserted], 95),
        "mean_time_loss_main": mean([t["timeLoss"] for t in main]),
        "mean_time_loss_side": mean([t["timeLoss"] for t in side]),
        "p95_time_loss_side": percentile([t["timeLoss"] for t in side], 95),
        "mean_waiting_side": mean([t["waitingTime"] for t in side]),
        "p95_waiting_side": percentile([t["waitingTime"] for t in side], 95),
        "mean_halting": mean(halting),
        "max_halting": max(halting) if halting else 0,
        "teleports": stats.get("teleport_count", ""),
        "emergency_stops": stats.get("emergency_stop_count", ""),
        "emergency_braking": stats.get("emergency_braking_count", ""),
        "collisions": stats.get("collision_count", ""),
        "yellowless_switches": monitor.count,
        "decisions": decisions if controllers else "",
        "overrides": overrides if controllers else "",
        "override_rate": (overrides / decisions) if decisions else "",
    }
    ratio_fields = {"completion_ratio", "override_rate"}
    summary = {
        k: (f"{v:.4f}" if k in ratio_fields else fmt(v)) if isinstance(v, float) else v for k, v in summary.items()
    }

    with paths["summary"].open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        writer.writerow(summary)

    print(
        f"Bitti ({wall / 60:.1f} dk): test {len(done)}/{len(planned)}, "
        f"giris gecikmesi {summary['test_mean_depart_delay']} s, ag ici {summary['test_mean_network_time']} s, "
        f"toplam {summary['test_mean_total_time']} s, tamamlanma {summary['completion_ratio']}, "
        f"isinlanma {summary['teleports']}, acil durus {summary['emergency_stops']}, "
        f"mudahale {summary['overrides']}/{summary['decisions']}",
        flush=True,
    )
    return summary


# ---------------------------------------------------------------- paralel kosu


def plan_runs(args):
    runs = []
    if args.plan:
        for plan_name in args.plan:
            if plan_name not in PLANS:
                raise SystemExit(f"Bilinmeyen plan: {plan_name}. Gecerli: {list(PLANS)}")
            plan = PLANS[plan_name]
            for profile in plan["profiller"]:
                for seed in plan.get("tohumlar", TEST_SEEDS):
                    for method in plan["yontemler"]:
                        runs.append((profile, method, seed))
    else:
        for profile in args.profil:
            for seed in args.tohumlar:
                for method in args.yontem:
                    runs.append((profile, method, seed))

    for profile, method, _ in runs:
        if profile not in PROFILES:
            raise SystemExit(f"Bilinmeyen profil: {profile}. Gecerli: {list(PROFILES)}")
        net_key_of(method)
        if method.startswith(KORIDOR_PREFIX):
            run_name = split_method(method)[0][len(KORIDOR_PREFIX):]
            if not (PROJECT_ROOT / "DQL_koridor" / "egitimler" / run_name / "modeller.pt").exists():
                raise SystemExit(f"Egitilmis model yok: DQL_koridor/egitimler/{run_name}/modeller.pt")

    unique = []
    for run in runs:
        if run not in unique:
            unique.append(run)
    return unique


def run_parallel(runs, jobs):
    pending = [r for r in runs if not run_paths(*r)["summary"].exists()]
    print(f"{len(runs)} kosu planlandi, {len(runs) - len(pending)} tanesi zaten bitmis, {len(pending)} kalan.")
    active, failed = [], []
    env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")

    while pending or active:
        while pending and len(active) < jobs:
            profile, method, seed = pending.pop(0)
            console = run_dir(profile) / "konsol" / f"{method}_s{seed}.txt"
            console.parent.mkdir(parents=True, exist_ok=True)
            handle = console.open("w", encoding="utf-8")
            command = [sys.executable, str(Path(__file__).resolve()), "--tek", profile, method, str(seed)]
            process = subprocess.Popen(command, stdout=handle, stderr=subprocess.STDOUT, cwd=str(PROJECT_ROOT), env=env)
            active.append(((profile, method, seed), process, handle, time.time()))
            print(f"Basladi: {profile} {method} s{seed}", flush=True)

        time.sleep(5)
        for item in list(active):
            run, process, handle, started = item
            if process.poll() is None:
                continue
            handle.close()
            active.remove(item)
            minutes = (time.time() - started) / 60
            if process.returncode == 0:
                print(f"Bitti: {' '.join(map(str, run))} ({minutes:.1f} dk); kalan {len(pending)}", flush=True)
            else:
                failed.append(run)
                print(f"HATA: {' '.join(map(str, run))} cikis kodu {process.returncode}", flush=True)

    return failed


# ---------------------------------------------------------------- ozet


def read_summaries():
    rows = []
    for path in sorted(FINAL_DIR.glob("*/ozetler/*.csv")):
        with path.open(newline="", encoding="utf-8") as f:
            rows.extend(csv.DictReader(f))
    return rows


def write_combined():
    rows = read_summaries()
    out = FINAL_DIR / "tum_kosular.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=SUMMARY_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} kosu ozeti: {out}")
    return out


def parse_args():
    parser = argparse.ArgumentParser(description="Final test protokolu (talep profilleri x yontemler x tohumlar)")
    parser.add_argument("--profil", nargs="+", default=["orta"])
    parser.add_argument("--yontem", nargs="+", default=["sabit"])
    parser.add_argument("--tohumlar", nargs="+", type=int, default=TEST_SEEDS)
    parser.add_argument("--plan", nargs="+", help=f"deney_ayarlari.json'daki plan(lar): {list(PLANS)}")
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--ozet", action="store_true", help="Sadece tum_kosular.csv dosyasini uret.")
    parser.add_argument("--hazirla", action="store_true", help="Sadece config ve test araci dosyalarini yaz.")
    parser.add_argument("--tek", nargs=3, metavar=("PROFIL", "YONTEM", "TOHUM"), help=argparse.SUPPRESS)
    return parser.parse_args()


def main():
    args = parse_args()

    if args.tek:
        profile, method, seed = args.tek
        measure(profile, method, int(seed))
        return

    if args.ozet:
        write_combined()
        return

    prepare()
    if args.hazirla:
        print(f"Hazir: {CONFIG_DIR}")
        return

    runs = plan_runs(args)
    failed = run_parallel(runs, args.jobs)
    write_combined()
    if failed:
        print(f"Basarisiz kosular ({len(failed)}): {failed}")
        sys.exit(1)


if __name__ == "__main__":
    main()
