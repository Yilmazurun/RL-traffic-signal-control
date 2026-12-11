"""Sergi gorunumu: koridoru binalar, simgeler ve kavsak tabelalariyla sumo-gui'de acar.

Mevcut ayar/ag dosyalarina dokunmaz. Dedektorleri YUKLEMEZ (gorsel icin gereksiz; yuklenirse
Detectors/ altindaki cikti dosyalarinin ustune yazar).

Kullanim:
  python gorsel/sergi_goster.py                 pencere acik kalir, simulasyon akar (kapatinca biter)
  python gorsel/sergi_goster.py --kontrol       her kavsagin ekran goruntusunu gorsel/kontrol/ altina alip kapanir
"""
import json
import sys
from pathlib import Path

sys.path.append("D:/Sumo/tools")
import traci  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
EKLER = [HERE / "turgut_ozal.add.xml", HERE / "koridor_yerleri.add.xml"]
KONTROL = "--kontrol" in sys.argv


def baslat():
    traci.start([
        "sumo-gui", "-c", str(ROOT / "yeni_normal_sure.sumocfg"),
        "--additional-files", ",".join(str(p) for p in EKLER if p.exists()),
        "--gui-settings-file", str(HERE / "gui_ayarlari.xml"),
        "--step-length", "1", "--no-step-log", "true", "--no-warnings", "true", "--start", "true",
        "--window-size", "1400,900",
        # kontrol modunda TraCI kapaninca pencere de kapansin (yoksa sumo-gui acik kalir)
        "--quit-on-end", "true" if KONTROL else "false",
    ])


def kontrol():
    cikti = HERE / "kontrol"
    cikti.mkdir(exist_ok=True)
    kavsaklar = json.load(open(HERE / "sumo_kavsaklar.json"))
    for _ in range(2400):  # yollarda arac olsun
        traci.simulationStep()
    for ad, (x, y) in kavsaklar.items():
        traci.gui.setOffset("View #0", x, y - 60)
        traci.gui.setZoom("View #0", 3500)
        traci.gui.screenshot("View #0", str(cikti / f"{ad}.png"))
        traci.simulationStep()
    traci.simulationStep()


if __name__ == "__main__":
    baslat()
    try:
        if KONTROL:
            kontrol()
        else:
            while traci.simulation.getMinExpectedNumber() > 0:
                traci.simulationStep()
    except traci.exceptions.FatalTraCIError:
        pass  # pencere kullanici tarafindan kapatildi
    finally:
        try:
            traci.close()
        except Exception:
            pass
