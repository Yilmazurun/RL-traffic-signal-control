"""Turgut Ozal gorsel ekini sumo-gui'de dener: acar, biraz isletir, ekran goruntusu alir.

Mevcut ayar/ag dosyalarina dokunmaz; sadece komut satirindan ek dosya ve gorunum ayari verir.
Kullanim:  python gorsel/turgut_dene.py            (goruntu alip kapanir)
           python gorsel/turgut_dene.py --acik-kal (pencere acik kalir, simulasyon devam eder)
"""
import sys
from pathlib import Path

sys.path.append("D:/Sumo/tools")
import traci  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ACIK_KAL = "--acik-kal" in sys.argv

traci.start([
    "sumo-gui", "-c", str(ROOT / "yeni_normal_sure.sumocfg"),
    "--additional-files", f"{ROOT / 'Detectors' / 'detector_deneme.add.xml'},{HERE / 'turgut_ozal.add.xml'}",
    "--gui-settings-file", str(HERE / "gui_ayarlari.xml"),
    "--step-length", "1", "--no-step-log", "true", "--no-warnings", "true", "--start", "true",
    "--window-size", "1400,900",
])
for _ in range(3600 if not ACIK_KAL else 10**9):
    traci.simulationStep()
    if not ACIK_KAL and traci.simulation.getTime() == 3500:
        traci.gui.screenshot("View #0", str(HERE / "turgut_ekran.png"))
    if not ACIK_KAL and traci.simulation.getTime() >= 3502:
        break
traci.close()
