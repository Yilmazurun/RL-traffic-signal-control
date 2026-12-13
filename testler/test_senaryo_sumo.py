"""Gercek ag uzerinde otomatik guvenlik senaryo testleri (SUMO gerekir, ~2-4 dk).

Senaryo: yuksek talep profili, 10 kavsakta da hep action 0'i (ana yol yesili)
isteyen 'inatci' bir ajan. Boylece tum yan yollar ac kalmaya zorlanir ve
birden fazla yaklasim ayni anda azami kirmizi esigini asar.

Kontroller:
- Sarisiz yesil->kirmizi gecisi yok; isiga uygulanan her durum ya tasarlanmis
  bir faz ya da iki yesil fazdan turetilmis sari gecis durumu (gecis cakismasi yok).
- Fiziksel carpisma (araclarin ust uste binmesi) ve acil durus yok. SUMO varsayilan olarak
  2,5 m'lik guvenlik mesafesi (minGap) ihlalini de "carpisma" sayar; bu senaryoda asiri
  sikisiklikta SUMO serit degistirme modelinin kavsak icindeki acil seritlesmesinden
  1 ihlal olusuyor (araclar arasi 1,7 m bosluk; sabit programda ayni talepte olusmuyor). Test
  bu yuzden --collision.mingap-factor 0 ile yalniz fiziksel temasi sayar.
- Kalkan tetiklendikten sonra (kirmizi >= 90 s ve bekleyen arac) yaklasim en
  gec 2 action'li kavsakta 15 s, 3 action'li kavsakta 35 s icinde yesil alir.

Bu testler kalkanin kurallarini dogrular; gercek bir trafik guvenligi garantisi degildir.
"""
import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "DQL_koridor"))

import numpy as np  # noqa: E402,F401
import traci  # noqa: E402  (gercek TraCI; birim testleri ka.traci'yi sahte surumle degistirebilir)
import koridor_ajan as ka  # noqa: E402
DURATION = int(os.environ.get("SENARYO_SURESI", 1800))
TICK = ka.DECISION_INTERVAL
AFTER_TRIGGER_BOUND = {2: TICK + 5, 3: TICK + ka.MIN_GREEN_STEPS + 5}


class InatciAjan(ka.KoridorAgent):
    def greedy_action(self, state):
        return 0


def null_detector_file(directory):
    tree = ET.parse(ROOT / "Detectors" / "detector_deneme.add.xml")
    for element in tree.getroot().iter():
        if element.get("id") and element.get("file") is not None:
            element.set("file", "/dev/null")
    path = Path(directory) / "det.add.xml"
    tree.write(path)
    return path


@unittest.skipUnless((ROOT / "arac_talepleri" / "profil_yuksek.rou.xml").exists(), "talep profili yok")
class InatciAjanSenaryosu(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Ayni oturumda calisan birim testleri ka.traci'yi FakeTraci ile degistirmis olabilir.
        cls._onceki_traci = ka.traci
        ka.traci = traci
        cls.tmp = tempfile.TemporaryDirectory()
        add_file = null_detector_file(cls.tmp.name)
        traci.start(
            [
                "sumo",
                "-n", str(ROOT / "yeni_normal_sure.net.xml"),
                "-r", str(ROOT / "arac_talepleri" / "profil_yuksek.rou.xml"),
                "-a", str(add_file),
                "--step-length", "1",
                "--lateral-resolution", "0",
                "--seed", "999",
                "--no-step-log", "true",
                "--no-warnings", "true",
                "--duration-log.disable", "true",
                # yalniz fiziksel temas carpisma sayilsin; minGap ihlali ayrica sayilir (asagida)
                "--collision.mingap-factor", "0",
                "--collision.action", "warn",
            ]
        )
        settings = dict(ka.DEFAULT_SETTINGS)
        agents = [InatciAjan(config, settings) for config in ka.load_configs()]
        ka.link_neighbors(agents)
        for agent in agents:
            agent.initialize()

        valid = {}
        for agent in agents:
            logic = traci.trafficlight.getAllProgramLogics(agent.tls_id)[0]
            states = {phase.state for phase in logic.phases}
            for a, current in agent.green_states.items():
                for b, target in agent.green_states.items():
                    states.add("".join("y" if c in "Gg" and t == "r" else c for c, t in zip(current, target)))
            valid[agent.tls_id] = states

        cls.invalid_states = []
        cls.yellowless = 0
        cls.collisions = 0
        cls.emergency = 0
        cls.trigger_waits = []  # (tls, link, bekleme_suresi, action_sayisi)
        previous = {a.tls_id: traci.trafficlight.getRedYellowGreenState(a.tls_id) for a in agents}
        trigger_start = {}

        try:
            for _ in range(DURATION):
                now = traci.simulation.getTime()
                for agent in agents:
                    agent.step()
                    for link in agent.contested_links:
                        key = (agent.tls_id, link)
                        green = link in agent.action_links[agent.current_action] and agent.pending_action is None
                        if green:
                            if key in trigger_start:
                                cls.trigger_waits.append((*key, now - trigger_start.pop(key), agent.action_size))
                        elif (
                            key not in trigger_start
                            and now - agent.last_link_green[link] >= agent.settings["max_red"]
                            and agent.has_halting_vehicle_for_link(link)
                        ):
                            trigger_start[key] = now

                traci.simulationStep()
                cls.collisions += traci.simulation.getCollidingVehiclesNumber()
                cls.emergency += traci.simulation.getEmergencyStoppingVehiclesNumber()
                for agent in agents:
                    state = traci.trafficlight.getRedYellowGreenState(agent.tls_id)
                    if state not in valid[agent.tls_id]:
                        cls.invalid_states.append((agent.tls_id, state))
                    cls.yellowless += sum(
                        1 for a, b in zip(previous[agent.tls_id], state) if a in "Gg" and b == "r"
                    )
                    previous[agent.tls_id] = state
            cls.overrides = sum(agent.override_count for agent in agents)
        finally:
            traci.close()
            cls.tmp.cleanup()

    @classmethod
    def tearDownClass(cls):
        ka.traci = cls._onceki_traci

    def test_kalkan_devreye_girdi(self):
        self.assertGreater(self.overrides, 0, "inatci ajan senaryosunda kalkan hic tetiklenmedi")
        self.assertGreater(len(self.trigger_waits), 0)

    def test_gecis_cakismasi_yok(self):
        self.assertEqual(self.invalid_states, [])

    def test_sarisiz_gecis_yok(self):
        self.assertEqual(self.yellowless, 0)

    def test_carpisma_ve_acil_durus_yok(self):
        self.assertEqual(self.collisions, 0)
        self.assertEqual(self.emergency, 0)

    def test_tetikten_sonra_sinirli_bekleme(self):
        worst = {}
        for tls, link, wait, n_actions in self.trigger_waits:
            self.assertLessEqual(wait, AFTER_TRIGGER_BOUND[n_actions], f"{tls} baglanti {link}: {wait} s")
            worst[n_actions] = max(worst.get(n_actions, 0), wait)
        print(f"\nKalkan tetiklenmesi: {len(self.trigger_waits)}, tetikten yesile en uzun: {worst}")


if __name__ == "__main__":
    unittest.main()
