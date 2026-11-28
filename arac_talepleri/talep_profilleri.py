"""Final test talep profilleri (sentetik talep).

Egitim talebi (deneme_1.rou.xml) DEGISTIRILMEZ; modeller o dosyayla egitildi.
Bu betik ondan test icin uc profil uretir:

    profil_dusuk.rou.xml   ana yol x0.5, yan yol x0.8
    profil_orta.rou.xml    ana yol x0.7, yan yol x1.0
    profil_yuksek.rou.xml  ana yol x1.0, yan yol x1.3  (egitim talebi duzeyi, asiri doygun)

Egitim talebindeki giris kuyrugu (~2200 s) iki nedenden kaynaklaniyordu ve
profillerde duzeltildi:

1. Akislarda departLane/departSpeed tanimli degildi. SUMO varsayilani
   departLane="first", departSpeed=0: her arac en sagdaki seride duraklamis
   halde sokulur. Batipark girisinde (-4841, 3 serit) zirvede 0.65 arac/s
   talep vardi; tek seritten sifir hizla bu oran sokulamiyor, geride kalan
   araclar giris kuyrugunda bekliyor (bkz. SUMO VehicleInsertion belgesi).
   Profillerde departLane="best", departSpeed="max".
2. Bes akista (b_yesilyurt_1, e_b_2, e_yesilyurt_1, yesilyurt_b_1,
   yesilyurt_e_1) end yerine number="12000" yazilmisti. Bu akislar 12000 s'de
   bitmiyor, olasilik 0.05-0.3 ile yuz binlerce saniye arac uretmeye devam
   ediyordu. Profillerde end="12000".

Bu iki duzeltme yetmez: egitim talebi bazi sinyalli girislerde kapasiteyi asiyor
(ozellikle Turgut Ozal yaklasimlari -4780 ve -4779.656). Kuyruk giris kenarini
doldurunca yeni arac aga giremez ve bu bekleme "giris gecikmesi" olarak gorunur.
Sabit programla kalibrasyon (tohum 1, ana yol carpani -> test araclarinin ort.
giris gecikmesi / tum araclarinki): 0.5 -> 0.5 s / 232 s, 0.6 -> 0.5 s / 358 s,
0.7 -> 58 s / 505 s, 1.0 -> 1369 s / 1213 s. Orta profil 0.7 secildi; yuksek
profil egitim duzeyindedir ve bilincli olarak asiri doygundur.

Ana yol akisi: kimligi "b_e_" veya "e_b_" ile baslayan (koridor boyunca kavsaktan
kavsaga giden) akislar. Diger tum akislar yan yol akisidir.

Talep gercek trafik sayimina dayanmaz; sentetiktir.

Kullanim (proje kokunden):
    python arac_talepleri\\talep_profilleri.py
"""
import xml.etree.ElementTree as ET
from pathlib import Path

DIR = Path(__file__).resolve().parent
SOURCE = DIR / "deneme_1.rou.xml"
DEMAND_END = 12000.0

PROFILES = {
    "dusuk": {"main": 0.5, "side": 0.8},
    "orta": {"main": 0.7, "side": 1.0},
    "yuksek": {"main": 1.0, "side": 1.3},
}

MAIN_PREFIXES = ("b_e_", "e_b_")


def is_main_flow(flow_id):
    return flow_id.startswith(MAIN_PREFIXES)


def profile_path(name):
    return DIR / f"profil_{name}.rou.xml"


def build_profile(name, factors):
    tree = ET.parse(SOURCE)
    root = tree.getroot()

    for flow in root.findall("flow"):
        flow_id = flow.get("id")

        if flow.get("number") is not None and flow.get("end") is None:
            del flow.attrib["number"]
            flow.set("end", f"{DEMAND_END:.2f}")

        factor = factors["main"] if is_main_flow(flow_id) else factors["side"]
        probability = float(flow.get("probability")) * factor
        if probability > 1.0:
            raise ValueError(f"{name}: {flow_id} olasiligi 1'i asiyor ({probability:.3f})")
        flow.set("probability", f"{probability:.4f}")
        flow.set("departLane", "best")
        flow.set("departSpeed", "max")

    root.insert(
        0,
        ET.Comment(
            f" Sentetik test talebi '{name}': ana yol x{factors['main']}, yan yol x{factors['side']}. "
            f"Kaynak: deneme_1.rou.xml (talep_profilleri.py ile uretildi) "
        ),
    )
    ET.indent(tree, space="    ")
    tree.write(profile_path(name), encoding="utf-8", xml_declaration=True)
    return profile_path(name)


def hourly_rates(route_file):
    """Profil basina ana/yan yol saatlik talebi (arac/saat), donem bazinda."""
    root = ET.parse(route_file).getroot()
    periods = {"0-3000": 1500.0, "3000-7000": 5000.0, "7000-12000": 9000.0}
    rates = {}
    for label, t in periods.items():
        main = side = 0.0
        for flow in root.findall("flow"):
            begin = float(flow.get("begin"))
            end = float(flow.get("end")) if flow.get("end") else float("inf")
            if begin <= t < end:
                rate = float(flow.get("probability")) * 3600
                if is_main_flow(flow.get("id")):
                    main += rate
                else:
                    side += rate
        rates[label] = (main, side)
    return rates


def main():
    for name, factors in PROFILES.items():
        path = build_profile(name, factors)
        print(f"Yazildi: {path.name}")
        for period, (main, side) in hourly_rates(path).items():
            print(f"  {period:>10} s: ana yol {main:7.0f} arac/sa, yan yol {side:7.0f} arac/sa")


if __name__ == "__main__":
    main()
