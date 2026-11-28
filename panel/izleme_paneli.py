"""Trafik izleme paneli (canli, istege bagli).

Bir talep profili ve kontrol yontemi secilir; SUMO calisirken her kavsak icin
aktif faz, fazin suresi, ana yol ve diger yaklasim kuyruklari, ajanin onerdigi
eylem ve kalkanin uyguladigi eylem canli gosterilir. Ana/yan yol araclarinin
anlik ortalama beklemesi ve kuyruk grafigi de izlenir.

Yalnizca simulasyon icindir; gercek bir trafik isigina baglanmaz.

Calistirma (proje kokunden):
    python panel\\izleme_paneli.py
"""
import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "koridor_olcumleri"))

import numpy as np  # noqa: E402,F401  (torch'tan once)
import final_test as ft  # noqa: E402

import matplotlib  # noqa: E402

matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

traci = ft.traci
kso = ft.kso

MAIN_GROUPS = ("BATIPARK_ENGIZ", "ENGIZ_BATIPARK", "MAIN")
METHODS = [
    "dqlk_ana",
    "dql_kalkan",
    "kural",
    "max_pressure_kalkan",
    "sabit",
    "yesil_dalga",
    "dql",
    "max_pressure",
    "dqlk_ana-tz",
]
SHORT_NAMES = {name: name.replace("_kavsak", "").replace("_gobek", "") for name in kso.DQL_CONFIG_NAMES}


class Tracker:
    """Bir kontrolcunun son kararini (oneri / uygulanan / kalkan) yakalar."""

    def __init__(self, controller):
        self.c = controller
        self.proposed = None
        self.applied = None
        self.shielded = False
        if hasattr(controller, "greedy_action"):  # Koridor DQN ajani
            controller.step = self.step_koridor
        else:
            original = controller.choose_action

            def capture():
                self.proposed = original()
                return self.proposed

            controller.choose_action = capture
            self.original_step = controller.step
            controller.step = self.step_safe

    def step_koridor(self):
        c = self.c
        now = traci.simulation.getTime()
        c.update(now)
        if not c.at_decision_point(now):
            return
        state = c.get_state(now)
        self.proposed = c.greedy_action(state)
        self.applied = c.shield(self.proposed, now)
        self.shielded = self.applied != self.proposed
        c.decision_count += 1
        c.apply(self.applied, now)

    def step_safe(self):
        before = getattr(self.c, "override_count", 0)
        decisions = getattr(self.c, "decision_count", 0)
        self.original_step()
        if getattr(self.c, "decision_count", 0) != decisions:
            self.shielded = getattr(self.c, "override_count", 0) != before
            pending = getattr(self.c, "pending_action", None)
            self.applied = pending if pending is not None else getattr(self.c, "current_action", self.proposed)

    def phase_text(self):
        c = self.c
        pending = getattr(c, "pending_action", None)
        if pending is None and getattr(c, "pending_green", None) is not None:
            return "sari"
        if pending is not None:
            return f"sari -> E{pending}"
        return f"E{getattr(c, 'current_action', '?')} yesil"

    def phase_age(self, now):
        return now - getattr(self.c, "last_switch_time", now)


class Panel:
    def __init__(self, root):
        self.root = root
        root.title("Koridor trafik izleme paneli (SUMO simulasyonu)")
        self.running = False
        self.trackers = []
        self.configs = {}
        self.history = {"t": [], "main": [], "side": []}

        top = ttk.Frame(root, padding=6)
        top.pack(fill="x")
        ttk.Label(top, text="Talep profili").pack(side="left")
        self.profile = ttk.Combobox(top, values=list(ft.PROFILES), width=8, state="readonly")
        self.profile.set("orta")
        self.profile.pack(side="left", padx=4)
        ttk.Label(top, text="Yontem").pack(side="left")
        self.method = ttk.Combobox(top, values=METHODS, width=20, state="readonly")
        self.method.set("dqlk_ana")
        self.method.pack(side="left", padx=4)
        ttk.Label(top, text="Tohum").pack(side="left")
        self.seed = ttk.Spinbox(top, from_=1, to=999, width=5)
        self.seed.set("101")
        self.seed.pack(side="left", padx=4)
        ttk.Label(top, text="Adim/yenileme").pack(side="left")
        self.speed = ttk.Spinbox(top, from_=1, to=200, width=5)
        self.speed.set("10")
        self.speed.pack(side="left", padx=4)
        self.gui = tk.BooleanVar(value=False)
        ttk.Checkbutton(top, text="sumo-gui", variable=self.gui).pack(side="left", padx=4)
        ttk.Button(top, text="Baslat", command=self.start).pack(side="left", padx=4)
        ttk.Button(top, text="Durdur", command=self.stop).pack(side="left")

        self.status = ttk.Label(root, text="Hazir. Profil ve yontem secip Baslat'a basin.", padding=6)
        self.status.pack(fill="x")

        columns = ("faz", "sure", "ana", "diger", "oneri", "uygulanan", "kalkan")
        headings = ("Faz", "Faz suresi (s)", "Ana yol kuyrugu", "Diger kuyruk", "Ajan onerisi", "Uygulanan", "Kalkan")
        self.table = ttk.Treeview(root, columns=columns, height=10)
        self.table.heading("#0", text="Kavsak")
        self.table.column("#0", width=150)
        for column, heading in zip(columns, headings):
            self.table.heading(column, text=heading)
            self.table.column(column, width=105, anchor="center")
        self.table.tag_configure("kalkan", background="#ffe2c4")
        self.table.pack(fill="x", padx=6)

        self.figure = Figure(figsize=(8, 2.6), dpi=90)
        self.axes = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=root)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=6, pady=6)

    # ---------------------------------------------------------------- calistirma

    def start(self):
        if self.running:
            return
        ft.prepare()
        profile, method, seed = self.profile.get(), self.method.get(), int(self.seed.get())
        self.status.config(text=f"Yukleniyor: {profile} / {method} / tohum {seed} ...")
        self.root.update()
        controllers = ft.build_controllers(method)
        binary = "sumo-gui" if self.gui.get() else "sumo"
        traci.start(
            [binary, "-c", str(ft.config_path(profile, ft.net_key_of(method))), "--step-length", "1",
             "--lateral-resolution", "0", "--seed", str(seed), "--no-step-log", "true", "--no-warnings", "true",
             "--duration-log.disable", "true", "--start", "true", "--quit-on-end", "true"]
        )
        if controllers:
            kso.validate_dql_detectors(controllers)
            for controller in controllers:
                controller.initialize()
        self.trackers = [Tracker(c) for c in controllers]
        self.configs = {c.config["tls_id"]: c.config for c in controllers}
        if not self.configs:
            kso.ensure_dql_path()
            from kavsak_configleri import get_config

            self.configs = {get_config(n)["tls_id"]: get_config(n) for n in kso.DQL_CONFIG_NAMES}
        self.table.delete(*self.table.get_children())
        for tls_id, config in self.configs.items():
            self.table.insert("", "end", iid=tls_id, text=SHORT_NAMES.get(config["name"], tls_id))
        self.history = {"t": [], "main": [], "side": []}
        self.arrived_test = 0
        self.running = True
        self.root.after(1, self.tick)

    def stop(self):
        if self.running:
            self.running = False
            try:
                traci.close()
            except Exception:
                pass
            self.status.config(text="Durduruldu.")

    def tick(self):
        if not self.running:
            return
        try:
            for _ in range(max(1, int(self.speed.get()))):
                for tracker in self.trackers:
                    tracker.c.step()
                traci.simulationStep()
                self.arrived_test += sum(
                    1 for v in traci.simulation.getArrivedIDList() if v.startswith(kso.TEST_VEHICLE_PREFIX)
                )
                if traci.simulation.getMinExpectedNumber() == 0 or traci.simulation.getTime() >= ft.MAX_STEPS:
                    self.refresh()
                    self.stop()
                    self.status.config(text="Simulasyon bitti.")
                    return
            self.refresh()
        except traci.TraCIException as exc:
            self.running = False
            self.status.config(text=f"SUMO baglantisi kapandi: {exc}")
            return
        self.root.after(1, self.tick)

    # ---------------------------------------------------------------- gosterim

    def queues(self, config):
        main = side = 0
        for group in config["detector_groups"]:
            count = sum(traci.lanearea.getLastStepHaltingNumber(d) for d in group["detectors"])
            if group["name"] in MAIN_GROUPS:
                main += count
            else:
                side += count
        return main, side

    def refresh(self):
        now = traci.simulation.getTime()
        trackers = {t.c.config["tls_id"]: t for t in self.trackers}
        total_main = total_side = 0

        for tls_id, config in self.configs.items():
            main, side = self.queues(config)
            total_main += main
            total_side += side
            tracker = trackers.get(tls_id)
            if tracker:
                phase, age = tracker.phase_text(), f"{tracker.phase_age(now):.0f}"
                proposed = "" if tracker.proposed is None else f"E{tracker.proposed}"
                applied = "" if tracker.applied is None else f"E{tracker.applied}"
                shield = "MUDAHALE" if tracker.shielded else ""
            else:
                phase = f"faz {traci.trafficlight.getPhase(tls_id)}"
                age = f"{now - (traci.trafficlight.getNextSwitch(tls_id) - traci.trafficlight.getPhaseDuration(tls_id)):.0f}"
                proposed = applied = shield = "-"
            self.table.item(tls_id, values=(phase, age, main, side, proposed, applied, shield),
                            tags=("kalkan",) if shield == "MUDAHALE" else ())

        waits = {"ana": [], "yan": []}
        for vehicle_id in traci.vehicle.getIDList():
            key = "ana" if vehicle_id.startswith(ft.MAIN_FLOW_PREFIXES + (kso.TEST_VEHICLE_PREFIX,)) else "yan"
            waits[key].append(traci.vehicle.getAccumulatedWaitingTime(vehicle_id))
        mean_wait = {k: (sum(v) / len(v) if v else 0.0) for k, v in waits.items()}
        decisions = sum(getattr(t.c, "decision_count", 0) for t in self.trackers)
        overrides = sum(getattr(t.c, "override_count", 0) for t in self.trackers)
        rate = f"%{100 * overrides / decisions:.1f}" if decisions else "-"
        self.status.config(
            text=(
                f"t = {now:.0f} s | agdaki arac {traci.vehicle.getIDCount()} | "
                f"anlik ort. bekleme: ana yol {mean_wait['ana']:.1f} s, yan yol {mean_wait['yan']:.1f} s | "
                f"varan test araci {self.arrived_test}/100 | kalkan mudahalesi {overrides}/{decisions} karar ({rate})"
            )
        )

        self.history["t"].append(now)
        self.history["main"].append(total_main)
        self.history["side"].append(total_side)
        self.axes.clear()
        self.axes.plot(self.history["t"], self.history["main"], label="Ana yol kuyrugu (detector)")
        self.axes.plot(self.history["t"], self.history["side"], label="Diger yaklasimlar")
        self.axes.set_xlabel("Simulasyon zamani (s)")
        self.axes.set_ylabel("Duran arac")
        self.axes.legend(loc="upper left", fontsize=8)
        self.figure.tight_layout()
        self.canvas.draw_idle()


def main():
    root = tk.Tk()
    panel = Panel(root)
    root.protocol("WM_DELETE_WINDOW", lambda: (panel.stop(), root.destroy()))
    root.mainloop()


if __name__ == "__main__":
    main()
