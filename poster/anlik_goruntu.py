# -*- coding: utf-8 -*-
"""Poster gorselleri icin SUMO'dan tek anlik goruntu: arac konumlari + isik durumlari -> poster/gorseller/yeni/anlik.json
Calistirma: py -3.12 poster/anlik_goruntu.py"""
import json, sys
from pathlib import Path
sys.path.append("D:/Sumo/tools")
import traci

KOK = Path(__file__).resolve().parent.parent
CIKTI = KOK / "poster" / "gorseller" / "yeni" / "anlik.json"
ADIM = int(sys.argv[1]) if len(sys.argv) > 1 else 2400

# -c ile acilmaz: cfg dedektorleri yukler ve Detectors/ ciktilarinin ustune yazar
traci.start(["sumo", "-n", str(KOK / "yeni_normal_sure.net.xml"),
             "-r", str(KOK / "arac_talepleri" / "deneme_1.rou.xml"), "--step-length", "1",
             "--no-step-log", "true", "--no-warnings", "true", "--seed", "7"])
for _ in range(ADIM):
    traci.simulationStep()
araclar = []
for v in traci.vehicle.getIDList():
    x, y = traci.vehicle.getPosition(v)
    araclar.append([round(x, 2), round(y, 2), round(traci.vehicle.getAngle(v), 1),
                    traci.vehicle.getLength(v), traci.vehicle.getWidth(v),
                    round(traci.vehicle.getSpeed(v), 2), traci.vehicle.getTypeID(v)])
isiklar = {}
for t in traci.trafficlight.getIDList():
    isiklar[t] = {"durum": traci.trafficlight.getRedYellowGreenState(t),
                  "baglar": [[l[0][0], l[0][1]] if l else None for l in traci.trafficlight.getControlledLinks(t)]}
traci.close()
CIKTI.parent.mkdir(parents=True, exist_ok=True)
json.dump({"adim": ADIM, "araclar": araclar, "isiklar": isiklar}, open(CIKTI, "w", encoding="utf8"))
print(len(araclar), "arac,", len(isiklar), "isik ->", CIKTI)
