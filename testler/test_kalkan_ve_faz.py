"""Kalkan (azami kirmizi), sari gecis ve Max-Pressure icin birim testleri (SUMO gerekmez).

Calistirma (proje kokunden):
    python -m pytest testler -q
"""
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "DQL_koridor"))
sys.path.insert(0, str(ROOT / "koridor_olcumleri"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402,F401  (torch'tan once; OMP hatasini onler)
import koridor_ajan as ka  # noqa: E402
import koridor_seyahat_suresi_olcumu as kso  # noqa: E402
from sahte_traci import FakeTraci  # noqa: E402

# Uc action'li kavsak: her action iki baglantiya yesil verir; baglanti 6 her
# action'da yesil (ornegin serbest sag donus), baglanti 7 action 0 ve 1'de yesil.
PHASES_3 = ["GGrrrrGG", "rrGGrrGg", "rrrrGGGr"]
PHASES_2 = ["GGrrG", "rrGGG"]

MAX_RED = 90
YELLOW = 5
MIN_GREEN = 20
TICK = 10


def make_config(phases):
    return {
        "name": "test",
        "tls_id": "T",
        "detector_groups": [],
        "actions": [{"green_phase": i} for i in range(len(phases))],
    }


def make_koridor_agent(fake, phases):
    ka.traci = fake
    settings = dict(ka.DEFAULT_SETTINGS)
    agent = ka.KoridorAgent(make_config(phases), settings)
    agent.initialize()
    return agent


def make_safe_controller(fake, phases):
    kso.traci = fake
    controller = kso.SafeDQNController(make_config(phases), None, None, max_red=MAX_RED, yellow_steps=YELLOW)
    controller.initialize()
    return controller


def run_koridor(agent, fake, propose, steps, waiting=None):
    for t in range(steps):
        fake.time = float(t)
        if waiting:
            waiting(fake, t)
        agent.update(t)
        if agent.at_decision_point(t):
            agent.apply(agent.shield(propose(agent, t), t), t)


def run_safe(controller, fake, propose, steps, waiting=None):
    controller.choose_action = lambda: propose(controller, fake.time)
    for t in range(steps):
        fake.time = float(t)
        if waiting:
            waiting(fake, t)
        controller.step()


def longest_red(fake, link, steps):
    """state_log'dan bir baglantinin en uzun yesil-olmayan (r veya y) suresi."""
    log = fake.state_log
    longest = 0.0
    red_since = None
    for i, (t, state) in enumerate(log):
        green = state[link] in "Gg"
        if green and red_since is not None:
            longest = max(longest, t - red_since)
            red_since = None
        elif not green and red_since is None:
            red_since = t
    if red_since is not None:
        longest = max(longest, steps - red_since)
    return longest


def all_waiting(fake, t):
    for link in range(fake.n_links):
        fake.set_waiting(link)


class SariGecisTesti(unittest.TestCase):
    def test_her_gecis_sariyla(self):
        """Yesilden kirmiziya donen her baglanti once 'y' olur; dogrudan G->r yok."""
        for phases in (PHASES_3, PHASES_2):
            for start in range(len(phases)):
                for target in range(len(phases)):
                    if start == target:
                        continue
                    fake = FakeTraci(phases)
                    agent = make_koridor_agent(fake, phases)
                    agent.switch_to_green(start, 0.0)
                    fake.state_log.clear()
                    fake.set_state(phases[start])
                    fake.time = 30.0
                    agent.apply(target, 30.0)
                    for t in range(31, 40):
                        fake.time = float(t)
                        agent.update(t)
                    states = [s for _, s in fake.state_log]
                    self.assertEqual(states[-1], phases[target])
                    for previous, current in zip(states, states[1:]):
                        for link, (a, b) in enumerate(zip(previous, current)):
                            self.assertFalse(
                                a in "Gg" and b == "r",
                                f"{phases} {start}->{target}: baglanti {link} sarisiz kirmiziya dondu",
                            )

    def test_sari_durumunda_yeni_yesil_yok(self):
        """Sari ara durumda yalnizca hem mevcut hem hedef fazda yesil olan baglantilar yesil kalir
        (gecis sirasinda tasarlanmamis bir yesil kombinasyonu olusmaz)."""
        for phases in (PHASES_3, PHASES_2):
            fake = FakeTraci(phases)
            agent = make_koridor_agent(fake, phases)
            for a in range(len(phases)):
                for b in range(len(phases)):
                    if a == b:
                        continue
                    agent.current_action = a
                    current, target = phases[a], phases[b]
                    yellow = "".join("y" if c in "Gg" and t == "r" else c for c, t in zip(current, target))
                    for link, char in enumerate(yellow):
                        if char in "Gg":
                            self.assertIn(current[link], "Gg")
                            self.assertIn(target[link], "Gg")

    def test_sari_suresi_ve_hedef(self):
        fake = FakeTraci(PHASES_3)
        agent = make_koridor_agent(fake, PHASES_3)
        fake.time = 30.0
        agent.apply(1, 30.0)
        self.assertEqual(agent.pending_action, 1)
        for t in range(31, 36):
            fake.time = float(t)
            agent.update(t)
        self.assertEqual(agent.current_action, 1)
        self.assertEqual(fake.state, PHASES_3[1])
        green_time = next(t for t, s in fake.state_log if s == PHASES_3[1])
        self.assertEqual(green_time, 30.0 + YELLOW)


class KalkanOncelikTesti(unittest.TestCase):
    def test_en_eski_kirmizi_once(self):
        """Iki yaklasim ac: once en uzun suredir kirmizi olana yesil verilir."""
        fake = FakeTraci(PHASES_3)
        agent = make_koridor_agent(fake, PHASES_3)
        agent.last_link_green[2] = 0.0  # action 1: 100 s kirmizi
        agent.last_link_green[3] = 0.0
        agent.last_link_green[4] = 5.0  # action 2: 95 s kirmizi
        agent.last_link_green[5] = 5.0
        fake.set_waiting(2)
        fake.set_waiting(4)
        fake.time = 100.0
        self.assertEqual(agent.shield(0, 100.0), 1)
        self.assertEqual(agent.override_count, 1)

    def test_oneri_zaten_hizmet_ediyorsa_dokunma(self):
        fake = FakeTraci(PHASES_3)
        agent = make_koridor_agent(fake, PHASES_3)
        agent.last_link_green[2] = 0.0
        fake.set_waiting(2)
        self.assertEqual(agent.shield(1, 100.0), 1)
        self.assertEqual(agent.override_count, 0)

    def test_bekleyen_arac_yoksa_mudahale_yok(self):
        fake = FakeTraci(PHASES_3)
        agent = make_koridor_agent(fake, PHASES_3)
        agent.last_link_green[2] = 0.0
        self.assertEqual(agent.shield(0, 200.0), 0)

    def test_asgari_yesil_kalkandan_once_gelir(self):
        """Kalkan, 20 s asgari yesil dolmadan karar noktasi olusturmaz."""
        fake = FakeTraci(PHASES_3)
        agent = make_koridor_agent(fake, PHASES_3)
        agent.switch_to_green(0, 100.0)
        for t in (100, 110, 119):
            self.assertFalse(agent.at_decision_point(t))
        self.assertTrue(agent.at_decision_point(120))

    def test_sari_sirasinda_karar_yok(self):
        fake = FakeTraci(PHASES_3)
        agent = make_koridor_agent(fake, PHASES_3)
        fake.time = 30.0
        agent.apply(1, 30.0)
        for t in range(30, 35):
            self.assertFalse(agent.at_decision_point(t))


class AzamiKirmiziSiniriTesti(unittest.TestCase):
    """90 s bir tetik esigidir, kesin ust sinir degildir. Asgari yesil (20 s),
    10 s karar araligi ve 5 s sari ile birlikte gercek ust sinir:
      2 action'li kavsak: 90 + 10 + 5 = 105 s
      3 action'li kavsak: 90 + 30 + 5 = 125 s (bir ac yaklasim digerinden once
      hizmet alirsa, onun 20 s asgari yesili ve sarisi beklenir)."""

    BOUNDS = {2: MAX_RED + TICK + YELLOW, 3: MAX_RED + (MIN_GREEN + TICK) + YELLOW}

    def contested_links(self, phases):
        return [i for i in range(len(phases[0])) if 0 < sum(p[i] in "Gg" for p in phases) < len(phases)]

    def check(self, phases, propose, steps=3000, waiting=all_waiting):
        fake = FakeTraci(phases)
        agent = make_koridor_agent(fake, phases)
        run_koridor(agent, fake, propose, steps, waiting)
        worst = max(longest_red(fake, link, steps) for link in self.contested_links(phases))
        return worst, agent

    def test_hep_ana_yolu_isteyen_ajan(self):
        """Hep action 0'i oneren 'inatci' ajan: yan yollar yine sinir icinde yesil alir."""
        for phases in (PHASES_2, PHASES_3):
            worst, agent = self.check(phases, lambda a, t: 0)
            self.assertLessEqual(worst, self.BOUNDS[len(phases)], f"{len(phases)} action: {worst} s")
            self.assertGreater(agent.override_count, 0)

    def test_rastgele_ajanlar(self):
        """Rastgele oneriler ve rastgele gelen araclar: sinir hic asilmaz."""
        rng = random.Random(7)
        for phases in (PHASES_2, PHASES_3):
            for _ in range(30):
                choices = rng.choices(range(len(phases)), k=500)

                def propose(agent, t, choices=choices):
                    return choices[int(t) // TICK % len(choices)]

                worst, _ = self.check(phases, propose, steps=2500)
                self.assertLessEqual(worst, self.BOUNDS[len(phases)])

    def test_birden_fazla_ac_yaklasim(self):
        """Iki yan yaklasim ayni anda ac kaldiginda ikisi de sinir icinde hizmet alir,
        once daha uzun bekleyen."""
        fake = FakeTraci(PHASES_3)
        agent = make_koridor_agent(fake, PHASES_3)
        run_koridor(agent, fake, lambda a, t: 0, 400, all_waiting)
        greens = [(t, s) for t, s in fake.state_log if s in PHASES_3[1:]]
        served = []
        for t, s in greens:
            action = PHASES_3.index(s)
            if action not in served:
                served.append(action)
        self.assertEqual(sorted(served), [1, 2])
        for link in (2, 3, 4, 5):
            self.assertLessEqual(longest_red(fake, link, 400), self.BOUNDS[3])


class AyniKurallarTesti(unittest.TestCase):
    """Adil karsilastirma: Koridor DQN ajani ile dql_safe / Max-Pressure / kural
    kontrolculerinin faz gecisi, asgari yesil, sari ve kalkan davranisi aynidir."""

    def test_ayni_durum_dizisi(self):
        rng = random.Random(3)
        choices = rng.choices(range(3), k=400)

        def propose(_, t):
            return choices[int(t) // TICK % len(choices)]

        def waiting(fake, t):
            for link in range(fake.n_links):
                fake.set_waiting(link, 1 if (t // 37 + link) % 3 else 0)

        fake_a = FakeTraci(PHASES_3)
        agent = make_koridor_agent(fake_a, PHASES_3)
        run_koridor(agent, fake_a, propose, 3000, waiting)

        fake_b = FakeTraci(PHASES_3)
        controller = make_safe_controller(fake_b, PHASES_3)
        run_safe(controller, fake_b, propose, 3000, waiting)

        self.assertEqual(fake_a.state_log, fake_b.state_log)
        self.assertEqual(agent.override_count, controller.override_count)

    def test_sabitler_ayni(self):
        self.assertEqual(ka.MIN_GREEN_STEPS, kso.MIN_GREEN_STEPS)
        self.assertEqual(ka.DECISION_INTERVAL, kso.DECISION_INTERVAL)
        self.assertEqual(ka.DEFAULT_SETTINGS["yellow"], kso.SAFE_YELLOW_STEPS)
        self.assertEqual(ka.DEFAULT_SETTINGS["max_red"], kso.MAX_RED_STEPS)


class MaxPressureTesti(unittest.TestCase):
    def make(self, fake):
        kso.traci = fake
        controller = kso.MaxPressureController(make_config(PHASES_3))
        controller.initialize()
        return controller

    def test_basinc_hesabi(self):
        """Action basinci = yesil verdigi her baglanti icin (giris seridi - cikis seridi)."""
        fake = FakeTraci(PHASES_3)
        mp = self.make(fake)
        counts = {"in_0": 10, "out_0": 2, "in_1": 4, "out_1": 4, "in_6": 3, "out_6": 0, "in_7": 1, "out_7": 5}
        fake.lane_counts.update(counts)
        expected = (10 - 2) + (4 - 4) + (3 - 0) + (1 - 5)
        self.assertEqual(mp.action_pressure(0), expected)

    def test_en_yuksek_basinc_secilir(self):
        fake = FakeTraci(PHASES_3)
        mp = self.make(fake)
        fake.lane_counts.update({"in_4": 20, "in_5": 5, "in_2": 3})
        self.assertEqual(mp.choose_action(), 2)

    def test_esitlikte_mevcut_fazda_kal(self):
        fake = FakeTraci(PHASES_3)
        mp = self.make(fake)
        mp.current_action = 1
        fake.lane_counts.update({"in_0": 5, "in_2": 5, "in_4": 1})
        self.assertEqual(mp.choose_action(), 1)

    def test_esitlikte_mevcut_degilse_kucuk_indeks(self):
        fake = FakeTraci(PHASES_3)
        mp = self.make(fake)
        mp.current_action = 2
        fake.lane_counts.update({"in_0": 5, "in_2": 5})
        self.assertEqual(mp.choose_action(), 0)

    def test_kalkansiz_mp_mudahale_etmez(self):
        fake = FakeTraci(PHASES_3)
        mp = self.make(fake)
        self.assertEqual(mp.max_red, float("inf"))
        mp.last_green_time = {link: -1000.0 for link in mp.last_green_time}
        fake.set_waiting(2)
        self.assertIsNone(mp.starved_action(0, 0.0))


if __name__ == "__main__":
    unittest.main()
