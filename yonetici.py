"""Uzun isleri (egitimler ve final olcumleri) tek yerden baslatir, durdurur, izler.

Kullanim (PowerShell, proje kokunden):
    python yonetici.py baslat   # arka planda baslatir; terminal/VS Code kapansa da calisir
    python yonetici.py durdur   # hemen durdurur
    python yonetici.py durum    # ilerleme

Durdurunca yarim kalan egitim bolumu ve yarim kalan olcum kosusu kaybolur (en fazla
~25 dk is). Tekrar "baslat" denince egitimler son tamamlanan bolumden, olcumler son
tamamlanan kosudan devam eder. Isler yonetici_isleri.json dosyasinda tanimlidir.
Gunluk: yonetici_kayit.txt
"""
import csv
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
JOBS_FILE = ROOT / "yonetici_isleri.json"
PID_FILE = ROOT / "yonetici.pid"
LOG_FILE = ROOT / "yonetici_kayit.txt"
RUNS_DIR = ROOT / "DQL_koridor" / "egitimler"
FINAL_DIR = ROOT / "koridor_olcumleri" / "final_sonuclar"
EXPERIMENT_FILE = ROOT / "koridor_olcumleri" / "deney_ayarlari.json"

CREATE_NEW_PROCESS_GROUP = 0x00000200
DETACHED_PROCESS = 0x00000008
CREATE_NO_WINDOW = 0x08000000


def log(message):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {message}"
    print(line, flush=True)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def load_jobs():
    return json.loads(JOBS_FILE.read_text(encoding="utf-8"))


def episodes_done(run):
    path = RUNS_DIR / run / "egitim_log.csv"
    if not path.exists():
        return 0
    with path.open(newline="", encoding="utf-8") as f:
        return sum(1 for _ in csv.DictReader(f))


def plan_progress(plan_name):
    plans = json.loads(EXPERIMENT_FILE.read_text(encoding="utf-8"))["planlar"]
    seeds_default = json.loads(EXPERIMENT_FILE.read_text(encoding="utf-8"))["test_tohumlari"]
    plan = plans[plan_name]
    total = done = 0
    for profile in plan["profiller"]:
        for seed in plan.get("tohumlar", seeds_default):
            for method in plan["yontemler"]:
                total += 1
                if (FINAL_DIR / profile / "ozetler" / f"{method}_s{seed}.csv").exists():
                    done += 1
    return done, total


def pid_alive(pid):
    out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True)
    return str(pid) in out.stdout


def running_pid():
    if not PID_FILE.exists():
        return None
    try:
        pid = int(PID_FILE.read_text().strip())
    except ValueError:
        return None
    return pid if pid_alive(pid) else None


# ---------------------------------------------------------------- calisma dongusu


def run_loop():
    jobs = load_jobs()
    env = dict(os.environ, PYTHONUNBUFFERED="1", OMP_NUM_THREADS="2", MKL_NUM_THREADS="2")
    trainings = {}  # kosu -> Popen
    measurement = None  # (plan, Popen)
    failures = {}  # kosu/plan -> art arda hatali cikis sayisi
    log("yonetici basladi")

    while True:
        # Egitimler
        for item in list(trainings):
            process = trainings[item]
            if process.poll() is not None:
                log(f"egitim sureci bitti: {item} (cikis {process.returncode}, bolum {episodes_done(item)})")
                failures[item] = failures.get(item, 0) + 1 if process.returncode != 0 else 0
                del trainings[item]

        for job in jobs["egitimler"]:
            run = job["kosu"]
            remaining = job["bolum"] - episodes_done(run)
            if remaining <= 0 or run in trainings or len(trainings) >= jobs["en_fazla_egitim"]:
                continue
            if failures.get(run, 0) >= 3:
                continue  # 3 kez hatali bitti; kayda bakin (DQL_koridor/egitim_<kosu>_yonetici.txt)
            out = (ROOT / "DQL_koridor" / f"egitim_{run}_yonetici.txt").open("a", encoding="utf-8")
            command = [sys.executable, str(ROOT / "DQL_koridor" / "train_koridor.py"), "--run", run,
                       "--episodes", str(remaining), *job.get("arguman", [])]
            trainings[run] = subprocess.Popen(command, cwd=str(ROOT / "DQL_koridor"), stdout=out,
                                              stderr=subprocess.STDOUT, env=env,
                                              creationflags=CREATE_NO_WINDOW)
            log(f"egitim basladi: {run} (kalan {remaining} bolum)")

        # Olcumler: sirayla, onkosulu tamamlanmis ilk eksik plan
        if measurement and measurement[1].poll() is not None:
            plan, process = measurement
            done, total = plan_progress(plan)
            log(f"olcum plani bitti: {plan} ({done}/{total}, cikis {process.returncode})")
            failures[plan] = failures.get(plan, 0) + 1 if process.returncode != 0 else 0
            measurement = None

        if measurement is None:
            for item in jobs["olcumler"]:
                done, total = plan_progress(item["plan"])
                if done >= total or failures.get(item["plan"], 0) >= 3:
                    continue
                ready = all(
                    episodes_done(run) >= next(j["bolum"] for j in jobs["egitimler"] if j["kosu"] == run)
                    for run in item["gerekli_egitimler"]
                )
                if not ready:
                    continue
                out = (FINAL_DIR / f"kosu_{item['plan']}.txt").open("a", encoding="utf-8")
                command = [sys.executable, str(ROOT / "koridor_olcumleri" / "final_test.py"), "--plan", item["plan"],
                           "--jobs", str(jobs["olcum_paralel"])]
                measurement = (item["plan"], subprocess.Popen(command, cwd=str(ROOT), stdout=out,
                                                              stderr=subprocess.STDOUT, env=env,
                                                              creationflags=CREATE_NO_WINDOW))
                log(f"olcum plani basladi: {item['plan']} ({done}/{total} bitmis)")
                break

        all_trained = all(episodes_done(j["kosu"]) >= j["bolum"] for j in jobs["egitimler"])
        all_measured = all(plan_progress(i["plan"])[0] >= plan_progress(i["plan"])[1] for i in jobs["olcumler"])
        stuck = not trainings and measurement is None and any(v >= 3 for v in failures.values())
        if stuck:
            log("bazi isler 3 kez hatali bitti; yonetici duruyor (kayitlara bakin)")
            break
        if not trainings and measurement is None and all_trained and all_measured:
            subprocess.run([sys.executable, str(ROOT / "analiz" / "istatistik.py")], cwd=str(ROOT))
            log("tum isler bitti; analiz/sonuclar/ISTATISTIK.md guncellendi")
            break

        time.sleep(30)

    PID_FILE.unlink(missing_ok=True)


# ---------------------------------------------------------------- komutlar


def start():
    pid = running_pid()
    if pid:
        print(f"Zaten calisiyor (PID {pid}). Durum: python yonetici.py durum")
        return
    out = (ROOT / "yonetici_hata.txt").open("a", encoding="utf-8")
    process = subprocess.Popen(
        [sys.executable, str(Path(__file__).resolve()), "_calis"],
        cwd=str(ROOT), stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
        creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP | CREATE_NO_WINDOW,
    )
    PID_FILE.write_text(str(process.pid))
    print(f"Baslatildi (PID {process.pid}). Durdurmak icin: python yonetici.py durdur")


def kill_orphans():
    """Yonetici disinda baslatilmis (ya da yetim kalmis) egitim/olcum sureclerini de kapatir."""
    script = (
        "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
        "Where-Object { $_.CommandLine -match 'train_koridor.py|final_test.py' } | "
        "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True)
    subprocess.run(["taskkill", "/IM", "sumo.exe", "/F"], capture_output=True)


def stop():
    pid = running_pid()
    if pid:
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
    kill_orphans()
    PID_FILE.unlink(missing_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} durduruldu (kullanici)\n")
    print("Durduruldu. Devam etmek icin: python yonetici.py baslat")


def status():
    jobs = load_jobs()
    pid = running_pid()
    print(f"Yonetici: {'calisiyor (PID %d)' % pid if pid else 'calismiyor'}")
    print("\nEgitimler (tamamlanan bolum):")
    for job in jobs["egitimler"]:
        print(f"  {job['kosu']:<8} {episodes_done(job['kosu']):>3}/{job['bolum']}  {job.get('not', '')}")
    print("\nOlcum planlari (tamamlanan kosu):")
    for item in jobs["olcumler"]:
        done, total = plan_progress(item["plan"])
        print(f"  {item['plan']:<20} {done:>4}/{total}")
    if LOG_FILE.exists():
        print("\nSon kayitlar:")
        for line in LOG_FILE.read_text(encoding="utf-8").splitlines()[-5:]:
            print("  " + line)


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else "durum"
    if command == "baslat":
        start()
    elif command == "durdur":
        stop()
    elif command == "durum":
        status()
    elif command == "_calis":
        run_loop()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
