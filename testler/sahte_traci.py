"""Birim testleri icin SUMO'suz, kucuk bir TraCI taklidi.

Tek bir trafik isigi (tls "T") ve her baglanti icin ayri giris/cikis seridi.
Testler serit doluluklarini ve zamani elle ayarlar; kontrolculer bu nesneyi
gercek traci modulu yerine kullanir.
"""
from types import SimpleNamespace


class FakeTraci:
    def __init__(self, phases, links_per_lane=None):
        """phases: yesil faz durum dizileri listesi (ornegin ["GGrrrr", "rrGGrr", "rrrrGG"]).
        Faz i, action i'nin yesilidir (sari fazlar test kontrolculeri tarafindan uretilir)."""
        self.time = 0.0
        self.phases = phases
        n = len(phases[0])
        self.n_links = n
        # Varsayilan: her baglantinin kendi giris seridi in_i ve cikis seridi out_i var.
        self.links = [[(f"in_{i}", f"out_{i}", f"via_{i}")] for i in range(n)]
        if links_per_lane:
            self.links = [[(links_per_lane[i], f"out_{i}", f"via_{i}")] for i in range(n)]
        self.lane_counts = {}
        self.halting = {}  # serit -> {baglanti indeksi: duran arac sayisi}
        self.state = phases[0]
        self.state_log = []
        self.phase = 0

        fake = self

        class TrafficLight:
            def getProgram(self, tls_id):
                return "0"

            def getAllProgramLogics(self, tls_id):
                return [
                    SimpleNamespace(
                        programID="0",
                        phases=[SimpleNamespace(state=s, duration=9999) for s in fake.phases],
                    )
                ]

            def getControlledLinks(self, tls_id):
                return fake.links

            def setProgram(self, tls_id, program):
                pass

            def setPhase(self, tls_id, phase):
                fake.phase = phase
                fake.set_state(fake.phases[phase])

            def setPhaseDuration(self, tls_id, duration):
                pass

            def getPhase(self, tls_id):
                return fake.phase

            def setRedYellowGreenState(self, tls_id, state):
                fake.set_state(state)

            def getRedYellowGreenState(self, tls_id):
                return fake.state

        class Simulation:
            def getTime(self):
                return fake.time

        class Lane:
            def getLastStepHaltingNumber(self, lane):
                return sum(fake.halting.get(lane, {}).values())

            def getLastStepVehicleIDs(self, lane):
                ids = []
                for link, count in fake.halting.get(lane, {}).items():
                    ids += [f"{lane}|{link}|{k}" for k in range(count)]
                return ids

            def getLastStepVehicleNumber(self, lane):
                return fake.lane_counts.get(lane, 0)

        class Vehicle:
            def getSpeed(self, vehicle_id):
                return 0.0

            def getNextTLS(self, vehicle_id):
                _, link, _ = vehicle_id.split("|")
                return [("T", int(link), 5.0, fake.state[int(link)])]

        self.trafficlight = TrafficLight()
        self.simulation = Simulation()
        self.lane = Lane()
        self.vehicle = Vehicle()

    def set_state(self, state):
        self.state = state
        self.state_log.append((self.time, state))

    def set_waiting(self, link, count=1):
        lane = self.links[link][0][0]
        self.halting.setdefault(lane, {})[link] = count
