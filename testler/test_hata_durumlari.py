"""Hata durumlari ve deney yapilandirmasi tutarliligi (SUMO calistirilmaz)."""
import json
import subprocess
import sys
import unittest
from argparse import Namespace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "koridor_olcumleri"))
sys.path.insert(0, str(ROOT / "DQL_koridor"))
sys.path.insert(0, str(ROOT / "arac_talepleri"))

import numpy as np  # noqa: E402,F401
import final_test as ft  # noqa: E402
import koridor_ajan as ka  # noqa: E402
import talep_profilleri as tp  # noqa: E402


def plan_args(**kwargs):
    base = {"plan": None, "profil": ["orta"], "yontem": ["sabit"], "tohumlar": [101]}
    base.update(kwargs)
    return Namespace(**base)


class FinalTestHatalari(unittest.TestCase):
    def test_bilinmeyen_profil(self):
        with self.assertRaises(SystemExit) as ctx:
            ft.plan_runs(plan_args(profil=["cok_yogun"]))
        self.assertIn("Bilinmeyen profil", str(ctx.exception))

    def test_bilinmeyen_yontem(self):
        with self.assertRaises(SystemExit) as ctx:
            ft.plan_runs(plan_args(yontem=["sihirli"]))
        self.assertIn("Bilinmeyen yontem", str(ctx.exception))

    def test_egitilmemis_model(self):
        with self.assertRaises(SystemExit) as ctx:
            ft.plan_runs(plan_args(yontem=["dqlk_olmayan_kosu"]))
        self.assertIn("Egitilmis model yok", str(ctx.exception))

    def test_bilinmeyen_plan(self):
        with self.assertRaises(SystemExit):
            ft.plan_runs(plan_args(plan=["yok"]))

    def test_test_kalkani_soneki(self):
        self.assertEqual(ft.split_method("dqlk_ana-tk"), ("dqlk_ana", True))
        self.assertEqual(ft.split_method("dqlk_ana-tz"), ("dqlk_ana", False))
        self.assertEqual(ft.split_method("dqlk_ana"), ("dqlk_ana", None))

    def test_planlar_gecerli(self):
        for name, plan in ft.PLANS.items():
            trained = all(
                (ROOT / "DQL_koridor" / "egitimler" / ft.split_method(m)[0][len("dqlk_"):] / "modeller.pt").exists()
                for m in plan["yontemler"] if m.startswith("dqlk_")
            )
            if trained:  # egitimi henuz bitmemis planlar atlanir
                self.assertTrue(ft.plan_runs(plan_args(plan=[name])))

    def test_ayni_kosu_iki_kez_planlanmaz(self):
        runs = ft.plan_runs(plan_args(yontem=["sabit", "sabit"], tohumlar=[101, 101]))
        self.assertEqual(len(runs), 1)


class ModelYukleme(unittest.TestCase):
    def test_olmayan_kosu(self):
        with self.assertRaises(RuntimeError):
            ka.load_trained_agents("olmayan_kosu_adi")


class TalepProfilleri(unittest.TestCase):
    def test_olasilik_tasmasi(self):
        with self.assertRaises(ValueError):
            tp.build_profile("test_hata", {"main": 5.0, "side": 1.0})
        self.assertFalse(tp.profile_path("test_hata").exists())

    def test_ana_yol_sinifi(self):
        self.assertTrue(tp.is_main_flow("b_e_1_peak"))
        self.assertTrue(tp.is_main_flow("e_b_10"))
        self.assertFalse(tp.is_main_flow("b_yesilyurt_1"))
        self.assertFalse(tp.is_main_flow("yesilyurt_e_1"))

    def test_yapilandirma_ile_ayni_carpanlar(self):
        config = json.loads((ROOT / "koridor_olcumleri" / "deney_ayarlari.json").read_text(encoding="utf-8"))
        for name, factors in config["profil_carpanlari"].items():
            self.assertEqual(tp.PROFILES[name], {"main": factors["ana_yol"], "side": factors["yan_yol"]})

    def test_profillerde_giris_ayari_ve_bitis(self):
        import xml.etree.ElementTree as ET

        for name in tp.PROFILES:
            path = tp.profile_path(name)
            if not path.exists():
                self.skipTest("profiller uretilmemis")
            for flow in ET.parse(path).getroot().findall("flow"):
                self.assertEqual(flow.get("departLane"), "best")
                self.assertEqual(flow.get("departSpeed"), "max")
                self.assertIsNone(flow.get("number"))
                self.assertLessEqual(float(flow.get("end")), tp.DEMAND_END)


class EgitimTohumuSecenegi(unittest.TestCase):
    def test_yardim_metni(self):
        out = subprocess.run(
            [sys.executable, str(ROOT / "DQL_koridor" / "train_koridor.py"), "--help"],
            capture_output=True, text=True, cwd=str(ROOT), timeout=120,
        )
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("--train-seed", out.stdout)


if __name__ == "__main__":
    unittest.main()
